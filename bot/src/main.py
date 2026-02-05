import asyncio
import logging
import sys

from datetime import datetime, timedelta, timezone

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

from src.services.notification.broker import nats_broker
from src.services.notification.scheduler import nats_kv_source
from src.services.notification.tasks import create_notification
from src.services.notification.scheduler import notification_scheduler
from src.handlers.handlers import router as notification_router
from src.storage.nats_connect import connect_to_nats

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

dp = Dispatcher()
bot = Bot(token="6574785683:AAG7V0VAJXK6Ht0eIlKDgTsxqWSsqhpAH5Y")


@dp.startup()
async def setup_taskiq(bot: Bot, *_args, **_kwargs) -> None:
    try:
        nc, js = await connect_to_nats(servers="nats://127.0.0.1:4222")
    except Exception as e:
        logging.error(f"Failed to connect to NATS server: {e}")

    kv_tasks = await js.create_key_value(bucket="notification_tasks", history=2)

    nats_broker.state.nats_js = js
    nats_broker.state.nats_kv = kv_tasks
    nats_broker.state.nats_kv_source = nats_kv_source

    await nats_kv_source.startup()
    if not nats_broker.is_worker_process:
        logging.info("Starting Taskiq broker...")
        await nats_broker.startup()

@dp.shutdown()
async def shutdown_taskiq(bot: Bot, *_args, **_kwargs) -> None:
    if not nats_broker.is_worker_process:
        logging.info("Shutting down Taskiq broker...")
        await nats_kv_source.shutdown()
        await nats_broker.shutdown()


# @dp.message(Command(commands=["task"]))
# async def handle_task_command(message: Message) -> None:
#     something = "This is a scheduled notification."
#     await create_notification.schedule_by_time(
#         source=notification_scheduler.sources[0],
#         time=datetime.now(timezone.utc) + timedelta(seconds=30),
#         chat_id=message.chat.id,
#         something=something,
#     )

async def main() -> None:
    dp.include_router(notification_router)
    await dp.start_polling(bot)



if __name__ == "__main__":
    asyncio.run(main())

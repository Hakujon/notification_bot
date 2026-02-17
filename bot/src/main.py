import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from src.services.notification.broker import nats_broker
from src.services.notification.scheduler import nats_kv_source
from src.handlers.handlers import router as notification_router
from src.storage.nats_connect import connect_to_nats
from src.config.config import get_config

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

config = get_config()

dp = Dispatcher()
bot = Bot(token=config.bot.token,
          defatult = DefaultBotProperties(
              parse_mode=ParseMode(config.bot.parse_mode)
          )
)


@dp.startup()
async def setup_taskiq(bot: Bot, *_args, **_kwargs) -> None:
    try:
        nc, js = await connect_to_nats(servers=config.nats.servers)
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


async def main() -> None:
    dp.include_router(notification_router)
    await dp.start_polling(bot)



if __name__ == "__main__":
    asyncio.run(main())

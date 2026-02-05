from aiogram import Bot
from taskiq import TaskiqDepends, Context
from taskiq_nats import NATSKeyValueScheduleSource
from src.services.notification.broker import nats_broker as broker
from src.schemas import BaseNotificationSchema

from datetime import datetime, timedelta, timezone


# @broker.task(task_name="create_notification")
# async def create_notification(chat_id: int, something: str, bot: Bot = TaskiqDepends()) -> None:
#     print(f"Creating notification for chat_id={chat_id} ")
#     await bot.send_message(chat_id, f"Notification: {something}")


@broker.task(task_name="create_notification")
async def create_notification(
    chat_id: int,
    notification: BaseNotificationSchema,
    bot: Bot = TaskiqDepends(),
    context: Context = TaskiqDepends(),
) -> None:
    try:
        await bot.send_message(chat_id, text=f"Notification: {notification.message}")
    except Exception as e:
        print(f"Error sending notification to chat_id={chat_id}: {e}")
        return
    nats_kv_source: NATSKeyValueScheduleSource = context.broker.state.nats_kv_source
    now = datetime.now(tz=timezone.utc)
    next_send = now + timedelta(minutes=1)
    notification.last_sent = now
    notification.next_send = next_send
    current_schedule_id = context.message.labels.get("schedule_id")
    # await create_notification.schedule_by_time(
    #     source=nats_kv_source,
    #     time=next_send,
    #     chat_id=chat_id,
    #     notification=notification,
    #     schedule_id=current_schedule_id,
    # )

    await create_notification.kicker().with_labels(
        schedule_id=current_schedule_id
    ).schedule_by_time(
        source=nats_kv_source,
        time=next_send,
        chat_id=chat_id,
        notification=notification,
    )
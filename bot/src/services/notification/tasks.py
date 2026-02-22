from aiogram import Bot
from taskiq import TaskiqDepends, Context
from taskiq_nats import NATSKeyValueScheduleSource
from src.services.notification.broker import nats_broker as broker
from src.schemas import BaseNotificationSchema
from src.enums import NotificationType
from datetime import datetime, timedelta, timezone
from dateutil.relativedelta import relativedelta
from src.services.notification.NotificationDTO import  NotificationService


def build_notification(notification: BaseNotificationSchema) -> BaseNotificationSchema:
    now = datetime.now(tz=timezone.utc)
    notification.last_sent = now
    if notification.next_send and notification.next_send <= now:
        previous_next_send = notification.next_send.replace(hour=18, minute=0, second=0, microsecond=0)
        match notification.kind:
            case NotificationType.DAILY:
                next_send = previous_next_send + timedelta(days=1)
            case NotificationType.WEEKLY:
                next_send = previous_next_send + relativedelta(weeks=1)
            case NotificationType.MONTHLY:
                next_send = previous_next_send + relativedelta(months=1)
            case NotificationType.ONCE:
                next_send = None
            case _:
                raise Exception("Not correct type")
        notification.next_send = next_send
    return notification


@broker.task(task_name="create_notification")
async def create_notification(
    chat_id: int,
    notification: BaseNotificationSchema,
    bot: Bot = TaskiqDepends(),
    context: Context = TaskiqDepends(),
) -> None:
    try:
        await bot.send_message(chat_id, text=f"Notification: {notification.text}")

    except Exception as e:
        print(f"Error sending notification to chat_id={chat_id}: {e}")

    notification_service = NotificationService()
    nats_kv_source: NATSKeyValueScheduleSource = context.broker.state.nats_kv_source
    notification_after_send = build_notification(notification=notification)

    schedule = await create_notification.schedule_by_time(
        source=nats_kv_source,
        time=notification_after_send.next_send,
        chat_id=chat_id,
        notification=notification_after_send,
    )
    notification_after_send.schedule_id = schedule.schedule_id

    await notification_service.put_notification_to_kv(
        notification=notification_after_send,
        notification_id=notification.id,
    )

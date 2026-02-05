from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from datetime import datetime, timedelta, timezone

from src.schemas import BaseNotificationSchema
from src.enums import NotificationType
from src.services.notification.tasks import create_notification
from src.services.notification.scheduler import notification_scheduler
from src.services.notification.broker import nats_broker
from nats.js.kv import KeyValue

router = Router()


class IDGenerator:
    _id = 0

    @classmethod
    def get_id(cls) -> int:
        cls._id += 1
        return cls._id


@router.message(Command(commands=["task"]))
async def handle_task_command(
    message: Message) -> None:
    if message.text is None:
        await message.answer(
            """
            Usage: /task <kind> <send> <message>
            Example: /task daily 86400 Don't forget to check your tasks!
            Example: /task weekly [1,7] reminder to review
            """
        )
    else:
        message_parts = message.text.split()
        match (message_parts[1]):
            case "daily":
                kind = NotificationType.DAILY
                cron = "0 18 * * *"
            case "weekly":
                kind = NotificationType.WEEKLY
                weekday = int(message_parts[2])
                cron = f"0 18 * * {weekday}"
            case "monthly":
                kind = NotificationType.MONTHLY
                day = int(message_parts[2])
                cron = f"0 18 {day} * *"

        notification = BaseNotificationSchema(
            id=IDGenerator.get_id(),
            chat_id=message.chat.id,
            kind=kind,
            last_sent=None,
            next_send=datetime.now(tz=timezone.utc) + timedelta(minutes=1),
            interval_seconds=int(message_parts[2]),
            message=" ".join(message_parts[3:]),
        )
        # schedule = await create_notification.schedule_by_cron(
        #     source=notification_scheduler.sources[0],
        #     cron=cron,
        #     chat_id=notification.chat_id,
        #     notification=notification,
        # )
        if notification.next_send:
            schedule = await create_notification.schedule_by_time(
                source=notification_scheduler.sources[0],
                time=notification.next_send,
                chat_id=notification.chat_id,
                notification=notification
            )
            nats_kv: KeyValue = nats_broker.state.nats_kv
            await nats_kv.put(
                key=f"task.{notification.chat_id}.{schedule.schedule_id}",
                value=notification.model_dump_json().encode()
            )
            print(f"Scheduled notification: {schedule.schedule_id}")



@router.message()
async def handle_other_messages(message: Message) -> None:
    await message.answer(
        """
        Please use /task to schedule a notification.
        the format is kind (daily, weekly, monthly), interval in seconds, and message
        """
    )
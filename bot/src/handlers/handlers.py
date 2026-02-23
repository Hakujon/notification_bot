from aiogram import Router, F
from typing import Any

from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from datetime import datetime, timedelta, timezone
import calendar

from src.schemas import BaseNotificationSchema
from src.enums import NotificationType
from src.services.notification.tasks import create_notification
from src.services.notification.scheduler import notification_scheduler
from src.services.notification.NotificationDTO import NotificationService
from src.keyboards.inline_keyboards import create_tasks_keyboard
from src.config.config import get_config
from src.filters.notification_filter import NotificationParserFilter
from src.utils.id_generator import IDGenerator

config = get_config()
ADMIN_IDS = config.bot.admin_ids

router = Router()
router.message.filter(F.from_user.id.in_(ADMIN_IDS))


notification_service = NotificationService()


def get_next_weekday(target_weekday: int) -> datetime:
    now = datetime.now(tz=timezone.utc)
    days_ahead = target_weekday - 1 - now.weekday()
    if days_ahead < 0 or (days_ahead == 0 and now.time() >= datetime.strptime("18:00", "%H:%M").time()):
        days_ahead += 7
    next_weekday = now + timedelta(days=days_ahead)
    return next_weekday.replace(hour=18, minute=0, second=0, microsecond=0)


def get_next_daily() -> datetime:
    now = datetime.now(tz=timezone.utc)
    next_daily = now.replace(hour=18, minute=0, second=0, microsecond=0)
    if now.time() >= next_daily.time():
        next_daily += timedelta(days=1)

    return next_daily


def get_next_monthly(target_day: int) -> datetime:
    now = datetime.now(tz=timezone.utc)
    if now.day > target_day or (now.day == target_day and now.time() >= datetime.strptime("18:00", "%H:%M").time()):
        next_month = now.month + 1 if now.month < 12 else 1
        next_year = now.year if now.month < 12 else now.year + 1
    else:
        next_month = now.month
        next_year = now.year
    _, last_day_of_month = calendar.monthrange(now.year, now.month)
    next_day = last_day_of_month if target_day > last_day_of_month else target_day
    next_monthly = datetime(next_year, next_month, next_day, 18, 0, tzinfo=timezone.utc)
    return next_monthly


@router.message(Command(commands=["task"]), NotificationParserFilter())
async def handle_task_command(
    message: Message,
    kind: NotificationType,
    next_send: Any,
    text: str) -> None:

        notification = BaseNotificationSchema(
            id=IDGenerator.get_id(),
            chat_id=message.chat.id,
            kind=kind,
            last_sent=None,
            next_send=next_send,
            text=text
        )

        if notification.next_send:
            schedule = await create_notification.kicker(
            ).schedule_by_time(
                source=notification_scheduler.sources[0],
                time=notification.next_send,
                chat_id=notification.chat_id,
                notification=notification
            )
            notification.schedule_id = schedule.schedule_id

            await notification_service.put_notification_to_kv(
                notification=notification,
                notification_id=notification.id,
            )
            print(f"Scheduled notification: {schedule.schedule_id}")

@router.message(Command(commands=["notification"]))
async def get_my_notifications(message: Message) -> None:
    notifications = await notification_service.get_notifications_of_user(chat_id=message.chat.id)
    if notifications:
        keyboard = create_tasks_keyboard(notifications=notifications)
        await message.answer("Your notifications:", reply_markup=keyboard)
    else:
        await message.answer("You have notifications.")


@router.callback_query(F.data.startswith("delete_"))
async def callback_delete_notification(callback: CallbackQuery) -> None:
    data = callback.data
    notification_id = data.split("_")[1]
    notification = await notification_service.get_notification_by_id(chat_id=callback.message.chat.id, notification_id=int(notification_id))
    if notification is None:
        await callback.answer("Notification not found.")
        return
    await notification_service.delete_notification(chat_id=callback.message.chat.id, notification_id=int(notification_id))
    await callback.answer("Notification deleted.", show_alert=True)





@router.message()
async def handle_other_messages(message: Message) -> None:
    await message.answer(
        """
        Please use /task to schedule a notification.
        the format is kind (daily, weekly, monthly), interval in seconds, and message
        """
    )
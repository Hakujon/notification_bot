from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from src.schemas import BaseNotificationSchema


def create_tasks_keyboard(notifications: list[BaseNotificationSchema]) -> InlineKeyboardMarkup:
    keyboard = []
    for notification in notifications:
        notification_button = InlineKeyboardButton(
            text=f"{notification.text} (next send: {notification.next_send})",
            callback_data=f"notification_{notification.id}"
        )
        notification_delete_button = InlineKeyboardButton(
            text="❌",
            callback_data=f"delete_{notification.id}"
        )
        keyboard.append([notification_button, notification_delete_button])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)

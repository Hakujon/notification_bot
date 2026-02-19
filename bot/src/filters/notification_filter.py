import calendar
from datetime import datetime, timedelta, timezone
from typing import Dict, Any
from aiogram.filters import BaseFilter
from aiogram.types import Message

from src.enums import NotificationType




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


class NotificationParserFilter(BaseFilter):
    async def __call__(self, message: Message) -> bool | Dict[str, Any]:
        if not message.text:
            return False
        parts = message.text.split()
        if len(parts) < 2:
            return False
        kind_str = parts[1].lower()
        if kind_str not in {"daily", "weekly", "monthly", "once"}:
            return False
        try:
            match kind_str:
                case "daily":
                    next_send = get_next_daily()
                    return {"kind": NotificationType.DAILY, "next_send": next_send, "text": " ".join(parts[2:])}
                case "weekly":
                    weekday = int(parts[2])
                    next_send = get_next_weekday(weekday)
                    return {"kind": NotificationType.WEEKLY, "next_send": next_send, "text": " ".join(parts[3:])}
                case "monthly":
                    target_day = int(parts[2])
                    next_send = get_next_monthly(target_day)
                    return {"kind": NotificationType.MONTHLY, "next_send": next_send, "text": " ".join(parts[3:])}
                case "once":
                    next_send = get_next_daily()
                    return {"kind": NotificationType.ONCE, "next_send": next_send, "text": " ".join(parts[2:])}
        except (ValueError, IndexError):
            return False
        return False

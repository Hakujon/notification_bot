from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field
from src.enums import NotificationType


class BaseNotificationSchema(BaseModel):
    id: int
    chat_id: int
    text: str

    kind: NotificationType

    schedule_id: Optional[str] = Field(default=None)
    last_sent: Optional[datetime] = Field(default=None)
    next_send: Optional[datetime] = Field(default=None)

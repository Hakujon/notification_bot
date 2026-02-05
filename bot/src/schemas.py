from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field
from src.enums import NotificationType

class BaseNotificationSchema(BaseModel):
    id: int
    chat_id: int
    message: str

    kind: NotificationType

    last_sent: Optional[datetime] = Field(default=None)
    interval_seconds: Optional[int] = Field(default=None)
    next_send: Optional[datetime] = Field(default=None)

from typing import Any
from taskiq.abc.middleware import TaskiqMiddleware
from taskiq.message import TaskiqMessage
from taskiq.result import TaskiqResult


# class UpdateLastSentMiddleware(TaskiqMiddleware):
#     async def post_execute(self, message: TaskiqMessage, result: TaskiqResult[Any]) -> None :
#         try:
#             if not result.is_err:
#                 nats_kv = self.broker.state.nats_kv
#             schedule_id = message.labels.get("schedule_id")
#             chat_id = message.kwargs.get("chat_id")
#             if schedule_id and chat_id:
#                 key = f"task.{chat_id}.{schedule_id}"
#                 notification_data = await nats_kv.get(key)
#                 if notification_data:
#                     notification_json = notification_data.value.decode()
#                     from src.schemas import BaseNotificationSchema
#                     notification = BaseNotificationSchema.model_validate_json(notification_json)
#                     from datetime import datetime, timezone, timedelta
#                     notification.last_sent = datetime.now(tz=timezone.utc)
#                     notification.next_send = datetime.now(tz=timezone.utc) + timedelta(minutes=1)
#                     await nats_kv.put(
#                         key=key,
#                         value=notification.model_dump_json().encode()
#                     )
#         except Exception as e:
#             print(f"Error in UpdateLastSentMiddleware: {e}")

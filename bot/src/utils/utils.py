from src.services.notification.broker import nats_broker as broker
from src.schemas import BaseNotificationSchema
from nats.js.kv import KeyValue

async def put_notification_to_kv(notification: BaseNotificationSchema, notification_id: int) -> None:
    nats_kv: KeyValue = broker.state.nats_kv
    await nats_kv.put(
        key=f"task.{notification.chat_id}.{notification_id}",
        value=notification.model_dump_json().encode()
  )



class NotificationService:
    @property
    def nats_kv(self) -> KeyValue:
        return broker.state.nats_kv

    async def put_notification_to_kv(self, notification: BaseNotificationSchema, notification_id: int) -> None:
        await self.nats_kv.put(
            key=f"task.{notification.chat_id}.{notification_id}",
            value=notification.model_dump_json().encode()
        )

    async def get_notifications_of_user(self, chat_id: int) -> list[BaseNotificationSchema]:
        notifications = []
        keys = await self.nats_kv.keys(f"task.{chat_id}.*")
        for key in keys:
            entry = await self.nats_kv.get(key)
            notification_data = entry.value.decode()
            notification = BaseNotificationSchema.model_validate_json(notification_data)
            notifications.append(notification)
        return notifications

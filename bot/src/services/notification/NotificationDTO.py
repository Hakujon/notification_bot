from src.services.notification.broker import nats_broker as broker
from src.schemas import BaseNotificationSchema
from nats.js.kv import KeyValue
from nats.js.errors import KeyNotFoundError, NoKeysError
from taskiq_nats import NATSKeyValueScheduleSource

# async def put_notification_to_kv(notification: BaseNotificationSchema, notification_id: int) -> None:
#     nats_kv: KeyValue = broker.state.nats_kv
#     await nats_kv.put(
#         key=f"task.{notification.chat_id}.{notification_id}",
#         value=notification.model_dump_json().encode()
#   )


class NotificationService:
    @property
    def nats_kv(self) -> KeyValue:
        return broker.state.nats_kv

    @property
    def nats_kv_source(self) -> NATSKeyValueScheduleSource:
        return broker.state.nats_kv_source


    async def put_notification_to_kv(self, notification: BaseNotificationSchema, notification_id: int) -> None:
        try:
            entry = await self.nats_kv.get(f"task.{notification.chat_id}.{notification_id}")
            await self.nats_kv.update(
                key=f"task.{notification.chat_id}.{notification_id}",
                value=notification.model_dump_json().encode()
            )
        except KeyNotFoundError:
            await self.nats_kv.put(
                key=f"task.{notification.chat_id}.{notification_id}",
                value=notification.model_dump_json().encode()
            )
            print(f"Added notification to KV: task.{notification.chat_id}.{notification_id}")

    async def get_notifications_of_user(self, chat_id: int) -> list[BaseNotificationSchema] | None:
        notifications = []
        try:
            keys = await self.nats_kv.keys(f"task.{chat_id}.*")
            print(f"keys for chat_id {chat_id}: {keys}")
            for key in keys:
                entry = await self.nats_kv.get(key)
                notification_data = entry.value.decode()
                notification = BaseNotificationSchema.model_validate_json(notification_data)
                notifications.append(notification)
            return notifications
        except NoKeysError:
            return None

    async def get_notification_by_id(self, chat_id: int, notification_id: int) -> BaseNotificationSchema | None:
        try:
            entry = await self.nats_kv.get(f"task.{chat_id}.{notification_id}")
            if entry:
                notification_data = entry.value.decode()
                notification = BaseNotificationSchema.model_validate_json(notification_data)
                return notification
            return None
        except Exception as e:
            print(f"Error getting notification by id: {e}")
            return None

    async def delete_notification(self, chat_id: int, notification_id: int) -> None:
        entry = await self.nats_kv.get(f"task.{chat_id}.{notification_id}")
        if entry:
            notification_json = entry.value.decode()
            notification = BaseNotificationSchema.model_validate_json(notification_json)
            schedule_id = notification.schedule_id
            if schedule_id:
                await self.nats_kv_source.delete_schedule(schedule_id)
            await self.nats_kv.delete(f"task.{chat_id}.{notification_id}")

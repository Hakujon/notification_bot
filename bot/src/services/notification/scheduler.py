from taskiq import TaskiqScheduler
from taskiq_nats import NATSKeyValueScheduleSource

from src.services.notification.broker import nats_broker


nats_kv_source = NATSKeyValueScheduleSource(
    servers=["nats://127.0.0.1:4222"],
    bucket_name="notification_scheduler",
)


notification_scheduler = TaskiqScheduler(
    broker=nats_broker,
    sources=[nats_kv_source],
)

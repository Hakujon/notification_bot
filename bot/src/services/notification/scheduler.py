from taskiq import TaskiqScheduler
from taskiq_nats import NATSKeyValueScheduleSource

from src.services.notification.broker import nats_broker
from src.config.config import get_config


config = get_config()


nats_kv_source = NATSKeyValueScheduleSource(
    servers=config.nats.servers,
    bucket_name="notification_scheduler",
)


notification_scheduler = TaskiqScheduler(
    broker=nats_broker,
    sources=[nats_kv_source],
)

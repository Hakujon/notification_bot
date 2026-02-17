import taskiq_aiogram
from taskiq_nats import PullBasedJetStreamBroker
from taskiq_redis import RedisAsyncResultBackend
from src.config.config import get_config

config = get_config()

nats_broker = PullBasedJetStreamBroker(
    servers=config.nats.servers,
    queue="notification_queue",
).with_result_backend(
    RedisAsyncResultBackend(
        redis_url=f"redis://{config.redis.host}:{config.redis.port}",)
)


taskiq_aiogram.init(
    broker=nats_broker,
    dispatcher="src.main:dp",
    bot="src.main:bot",
)

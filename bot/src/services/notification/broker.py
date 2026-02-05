import taskiq_aiogram
from taskiq_nats import PullBasedJetStreamBroker
from taskiq_redis import RedisAsyncResultBackend



nats_broker = PullBasedJetStreamBroker(
    servers=["nats://127.0.0.1:4222"],
    queue="notification_queue",
).with_result_backend(
    RedisAsyncResultBackend(
        redis_url="redis://127.0.0.1:6379"))


taskiq_aiogram.init(
    broker=nats_broker,
    dispatcher="src.main:dp",
    bot="src.main:bot",
)

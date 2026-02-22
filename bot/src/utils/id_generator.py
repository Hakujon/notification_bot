from redis import Redis
from src.config.config import get_config


config = get_config()

redis = Redis(host=config.redis.host, port=config.redis.port, db=config.redis.database)

class IDGenerator:
    @staticmethod
    def get_id():
        return redis.incr("notification_id_counter")

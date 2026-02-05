from aiogram.enums import ParseMode
from pydantic import BaseModel, Field
from dynaconf import Dynaconf


class LogsConfig(BaseModel):
    level_name: str = Field(default="INFO", description="Logging level name")
    format: str = Field(
        default="%(asctime)s [%(levelname)s] %(message)s",
        description="Logging format string",
    )


class BotConfig(BaseModel):
    token: str = Field(..., description="Telegram bot API token")
    parse_mode: ParseMode = Field(
        ..., description="Default parse mode for messages (e.g., HTML, Markdown)"
    )


class RedisConfig(BaseModel):
    host: str = Field(default="localhost", description="Redis server hostname")
    port: int = Field(default=6379, description="Redis server port")
    database: int = Field(default=0, description="Redis database index")
    username: str | None = Field(default=None, description="Redis optional username")
    password: str | None = Field(default=None, description="Redis optional password")


class NatsConfig(BaseModel):
    servers: str | list[str] = Field(..., description="NATS server URL(s)")
    delayed_consumer_subject: str = Field(..., description="NATS subject for delayed consumer")
    delayed_consumer_stream: str = Field(..., description="NATS stream for delayed messages")
    delayed_consumer_durable_name: str = Field(
        ..., description="Durable consumer name for the delayed processing"
    )


class AppConfig(BaseModel):
    logs: LogsConfig
    bot: BotConfig
    redis: RedisConfig
    nats: NatsConfig


_settings = Dynaconf(
    envvar_prefix=False,
    environments=True,
    env_switcher="ENV_FOR_DYNACONF",
    settings_files=["settings.yaml", ".secrets.yaml"],
    load_dotenv=True,
)


def get_config() -> AppConfig:
    logs = LogsConfig(
        level_name=_settings.logs.level_name,
        format=_settings.logs.format,
    )

    bot = BotConfig(
        token=_settings.bot.token,
        parse_mode=_settings.bot.parse_mode,
    )

    redis = RedisConfig(
        host=_settings.redis.host,
        port=_settings.redis.port,
        database=_settings.redis.database,
        username=_settings.redis_username,
        password=_settings.redis_password,
    )

    nats = NatsConfig(
        servers=_settings.nats.servers,
        delayed_consumer_subject=_settings.nats.delayed_consumer_subject,
        delayed_consumer_stream=_settings.nats.delayed_consumer_stream,
        delayed_consumer_durable_name=_settings.nats.delayed_consumer_durable_name,
    )

    return AppConfig(
        bot=bot,
        redis=redis,
        nats=nats
    )

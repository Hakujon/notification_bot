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
    admin_ids: list[int] = Field(..., description="List of Telegram user IDs with admin access")


class RedisConfig(BaseModel):
    host: str = Field(default="localhost", description="Redis server hostname")
    port: int = Field(default=6379, description="Redis server port")
    database: int = Field(default=0, description="Redis database index")
    username: str | None = Field(default=None, description="Redis optional username")
    password: str | None = Field(default=None, description="Redis optional password")


class NatsConfig(BaseModel):
    servers: str | list[str] = Field(..., description="NATS server URL(s)")


class AppConfig(BaseModel):
    logs: LogsConfig
    bot: BotConfig
    redis: RedisConfig
    nats: NatsConfig


_settings = Dynaconf(
    envvar_prefix=False,
    environments=True,
    env_switcher="ENV_FOR_DYNACONF",
    settings_files=["settings.toml", ".secrets.toml"],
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
        admin_ids=_settings.bot.admin_ids
    )

    redis = RedisConfig(
        host=_settings.redis.host,
        port=_settings.redis.port,
    )

    nats = NatsConfig(
        servers=_settings.nats.servers,
    )

    return AppConfig(
        logs=logs,
        bot=bot,
        redis=redis,
        nats=nats
    )

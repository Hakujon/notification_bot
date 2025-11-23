from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


class Settings(BaseSettings):
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_NAME: str

    model_config = SettingsConfigDict(
        env_file=Path(__file__).parent.parent.parent / ".env",
        extra="ignore"
    )

    @classmethod
    def get_db_url(cls):
        return (f"postgresql+psycopg://{cls.DB_USER}:{cls.DB_PASSWORD}@"
                f"{cls.DB_HOST}/{cls.DB_NAME}")


settings = Settings() # type: ignore

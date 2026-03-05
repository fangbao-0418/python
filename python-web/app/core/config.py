"""App configuration."""
from __future__ import annotations

from functools import lru_cache
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    mysql_host: str = "192.168.10.104"
    mysql_port: int = 30306
    mysql_user: str = "root"
    mysql_password: str = "root123"
    mysql_db: str = "user"
    mysql_charset: str = "utf8mb4"

    mysql_pool_size: int = 10
    mysql_max_overflow: int = 20
    mysql_pool_recycle: int = 1800
    mysql_pool_timeout: int = 30
    mysql_echo: bool = False

    rabbitmq_host: str = "192.168.10.104"
    rabbitmq_port: int = 31673
    rabbitmq_user: str = "admin"
    rabbitmq_password: str = "admin123"
    rabbitmq_vhost: str = "/"
    rabbitmq_queue_export: str = "export_excel"

    celery_broker_url: str | None = None
    celery_result_backend: str = "redis://:redis123@192.168.10.104:32679/1"
    celery_result_expires: int = 86400
    celery_default_queue: str = "export"
    export_dir: str = "exports"

    def _encoded_password(self) -> str:
        return quote_plus(self.mysql_password)

    @property
    def mysql_dsn(self) -> str:
        return (
            f"mysql+asyncmy://{self.mysql_user}:{self._encoded_password()}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}"
            f"?charset={self.mysql_charset}"
        )

    @property
    def rabbitmq_url(self) -> str:
        return (
            f"amqp://{self.rabbitmq_user}:{self.rabbitmq_password}"
            f"@{self.rabbitmq_host}:{self.rabbitmq_port}{self.rabbitmq_vhost}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings: Settings = get_settings()

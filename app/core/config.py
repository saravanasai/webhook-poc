from functools import lru_cache
import os
from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    database_url: str
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: Optional[str] = "us-east-1"
    sqs_queue_url: Optional[str] = None
    celery_broker_url: Optional[str] = "sqs://"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    # Only pass DATABASE_URL if present to avoid passing all env vars to Pydantic
    overrides = {}
    if "DATABASE_URL" in os.environ:
        overrides["database_url"] = os.environ["DATABASE_URL"]
    return Settings(**overrides)


settings = get_settings()

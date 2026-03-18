from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://tickets:password@localhost:5432/tickets_db"
    SECRET_KEY: str = "change-me-in-production"
    SESSION_TTL_SECONDS: int = 3600
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    APP_NAME: str = "Support Ticket API"
    APP_VERSION: str = "1.0.0"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
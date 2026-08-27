from functools import lru_cache

from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration, loaded from environment variables / .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    PROJECT_NAME: str = "DIY Price Calculator API"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str = "postgresql+psycopg://diy:diy@localhost:5432/diy_price_calculator"

    JWT_SECRET_KEY: str = "change-me-in-env"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    FRONTEND_ORIGIN: AnyHttpUrl | str = "http://localhost:3000"

    REDIS_URL: str = "redis://localhost:6379/0"

    DEFAULT_COUNTRY: str = "BE"
    DEFAULT_CURRENCY: str = "EUR"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

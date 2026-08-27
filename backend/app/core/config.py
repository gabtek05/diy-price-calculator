from functools import lru_cache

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

    # Plain str, not a pydantic URL type: AnyHttpUrl normalizes by appending
    # a trailing slash, which would never match the Origin header browsers
    # actually send (never trailing-slashed) and make CORS reject every
    # request regardless of how correctly this is configured.
    FRONTEND_ORIGIN: str = "http://localhost:3000"

    REDIS_URL: str = "redis://localhost:6379/0"

    DEFAULT_COUNTRY: str = "BE"
    DEFAULT_CURRENCY: str = "EUR"

    # Emails allowed to call the internal /admin/* endpoints (e.g. triggering
    # a scrape on demand). No general RBAC system exists yet — this is
    # intentionally minimal since only this one internal use case needs it.
    ADMIN_EMAILS: list[str] = []

    # Minimum seconds between two requests to the same domain, per scraper.
    SCRAPER_MIN_DELAY_SECONDS: float = 2.5
    # Override the Chromium binary Playwright launches (e.g. for a sandbox
    # with a pre-installed browser at a non-default path). Leave unset in
    # production/Docker where `playwright install chromium` puts the browser
    # where Playwright expects it.
    PLAYWRIGHT_EXECUTABLE_PATH: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

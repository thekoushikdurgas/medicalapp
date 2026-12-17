from functools import lru_cache
from urllib.parse import urlsplit

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_PLACEHOLDER_SECRET_MARKERS = (
    "dev-only",
    "replace-with",
    "change-me",
    "changeme",
    "placeholder",
    "insecure",
    "openssl-rand",
)
_WEAK_DB_PASSWORDS = {"", "password", "postgres", "pharmacy"}


class Settings(BaseSettings):
    app_name: str = "Pharmacy Fantasy"
    environment: str = "development"
    debug: bool = False
    secret_key: str = "dev-only-insecure-key-change-before-production-000000"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    database_url: str = "postgresql+asyncpg://pharmacy:change-me@localhost:5432/pharmacy_fantasy"
    redis_url: str = "redis://localhost:6379/0"
    allowed_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    upload_dir: str = "uploads"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    @model_validator(mode="after")
    def validate_production_secrets(self):
        if self.environment.strip().lower() in {"prod", "production"}:
            secret = self.secret_key.strip()
            lower_secret = secret.lower()
            if len(secret) < 32 or any(
                marker in lower_secret for marker in _PLACEHOLDER_SECRET_MARKERS
            ):
                raise ValueError("A strong SECRET_KEY must be configured in production")

            db_password = urlsplit(self.database_url).password
            if db_password is not None:
                lower_pw = db_password.strip().lower()
                if lower_pw in _WEAK_DB_PASSWORDS or any(
                    marker in lower_pw for marker in _PLACEHOLDER_SECRET_MARKERS
                ):
                    raise ValueError(
                        "A non-placeholder DATABASE_URL password must be configured in production"
                    )
        return self

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator

class Settings(BaseSettings):
    app_name: str = "Pharmacy Fantasy"
    environment: str = "development"
    debug: bool = False
    secret_key: str = "dev-only-insecure-key-change-before-production-000000"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    database_url: str = "postgresql+asyncpg://pharmacy:change-me@localhost:5432/pharmacy_fantasy"
    redis_url: str = "redis://localhost:6379/0"
    allowed_origins: str = "http://localhost:3000"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    @model_validator(mode="after")
    def validate_production_secrets(self):
        if self.environment.lower() == "production" and (self.secret_key.startswith("dev-only") or len(self.secret_key) < 32):
            raise ValueError("A strong SECRET_KEY must be configured in production")
        return self

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()

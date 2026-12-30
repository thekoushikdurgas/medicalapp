import os
from functools import lru_cache
from pathlib import Path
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
_BACKEND_DIR = Path(__file__).resolve().parents[2]
_REPO_ROOT = _BACKEND_DIR.parent
_ONLINE_ENV_NAMES = {"online", "production", "prod", "staging"}


def resolve_env_files() -> tuple[str, ...]:
    """Load repo/backend env files. PF_ENV=online selects .env.online; otherwise .env.local."""
    if os.getenv("PF_LOAD_ENV_FILES", "1").strip() == "0":
        return ()
    selected = os.getenv("PF_ENV", "").strip().lower()
    profile = ".env.online" if selected in _ONLINE_ENV_NAMES else ".env.local"
    candidates = (
        _REPO_ROOT / ".env",
        _BACKEND_DIR / ".env",
        _REPO_ROOT / profile,
        _BACKEND_DIR / profile,
    )
    seen: set[Path] = set()
    files: list[str] = []
    for path in candidates:
        resolved = path.resolve()
        if resolved.is_file() and resolved not in seen:
            seen.add(resolved)
            files.append(str(resolved))
    return tuple(files)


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
    model_config = SettingsConfigDict(
        env_file=resolve_env_files(),
        extra="ignore",
        case_sensitive=False,
    )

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

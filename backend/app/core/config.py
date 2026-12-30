"""Runtime settings, read from the environment only (NFR-SEC-03). No credential has a default value."""
from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    app_env: str
    database_url: str
    jwt_secret: str
    access_token_ttl_seconds: int
    refresh_token_ttl_seconds: int
    graphql_max_depth: int = 12
    max_page_size: int = 100
    # Private object storage (ADR-0111). The filesystem driver is for development and tests; an S3-compatible driver is a later slice.
    storage_dir: str = ".data/storage"
    public_base_url: str = "http://localhost:8000"
    upload_url_ttl_seconds: int = 900
    max_upload_bytes: int = 10 * 1024 * 1024
    # OTP delivery (OQ-03 is open): "capture" keeps codes in memory for tests and local work and is refused in production;
    # "none" means no provider is configured, so operations that must send a code fail with DEPENDENCY_UNAVAILABLE.
    otp_delivery: str = "none"
    cors_origins: tuple[str, ...] = ("http://localhost:3000",)

    def derived_key(self, purpose: str) -> bytes:
        """Purpose-separated key material derived from JWT_SECRET, so file URLs and OTP hashes never share a key with token signing."""
        return hmac.new(self.jwt_secret.encode("utf-8"), f"pf:{purpose}:v1".encode(), hashlib.sha256).digest()


def _required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ConfigError(f"environment variable {name} is required (see .env.example)")
    return value


def load_settings() -> Settings:
    secret = _required("JWT_SECRET")
    if len(secret) < 32:
        raise ConfigError("JWT_SECRET must be at least 32 characters")
    env = os.environ.get("APP_ENV", "local")
    otp = os.environ.get("OTP_DELIVERY", "capture" if env in ("local", "test") else "none")
    if otp == "capture" and env == "production":
        raise ConfigError("OTP_DELIVERY=capture is not allowed in production")
    return Settings(
        app_env=env,
        database_url=_required("DATABASE_URL"),
        jwt_secret=secret,
        access_token_ttl_seconds=int(os.environ.get("ACCESS_TOKEN_TTL_SECONDS", "900")),
        refresh_token_ttl_seconds=int(os.environ.get("REFRESH_TOKEN_TTL_SECONDS", str(30 * 24 * 3600))),
        storage_dir=os.environ.get("STORAGE_DIR", ".data/storage"),
        public_base_url=os.environ.get("PUBLIC_BASE_URL", "http://localhost:8000").rstrip("/"),
        otp_delivery=otp,
        cors_origins=tuple(
            origin.strip().rstrip("/")
            for origin in os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")
            if origin.strip()
        ),
    )

"""Private object storage key generation, upload validation, and HMAC signed URLs."""

from __future__ import annotations

import hashlib
import hmac
import re
import time
from pathlib import PurePosixPath
from urllib.parse import parse_qs, quote, unquote, urlparse
from uuid import UUID, uuid4

ALLOWED_MIME_TYPES: frozenset[str] = frozenset(
    {"image/png", "image/jpeg", "image/webp", "application/pdf"}
)
DEFAULT_MAX_BYTES = 10 * 1024 * 1024  # 10 MiB
_SAFE_SEGMENT_RE = re.compile(r"[^a-zA-Z0-9._-]+")


class StorageError(Exception):
    """Domain error for private object storage operations."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def validate_upload(
    mime_type: str,
    size_bytes: int,
    *,
    max_bytes: int = DEFAULT_MAX_BYTES,
) -> None:
    """Validate MIME type against allowlist and enforce positive bounded size."""
    normalized = mime_type.strip().lower()
    if normalized not in ALLOWED_MIME_TYPES:
        raise StorageError("UNSUPPORTED_MIME_TYPE", f"MIME type '{mime_type}' is not allowed")
    if size_bytes <= 0:
        raise StorageError("INVALID_FILE_SIZE", "File size must be greater than zero")
    if size_bytes > max_bytes:
        raise StorageError(
            "FILE_TOO_LARGE",
            f"File size {size_bytes} exceeds maximum allowed {max_bytes} bytes",
        )


def generate_private_object_key(category: str, owner_id: UUID | str, filename: str) -> str:
    """Generate a non-public, traversal-safe object key."""
    safe_category = _SAFE_SEGMENT_RE.sub("_", category.strip("/")) or "misc"
    safe_owner = _SAFE_SEGMENT_RE.sub("_", str(owner_id))
    base_name = PurePosixPath(filename.replace("\\", "/")).name
    safe_name = _SAFE_SEGMENT_RE.sub("_", base_name).lstrip(".") or "file"
    return f"private/{safe_category}/{safe_owner}/{uuid4().hex}-{safe_name}"


def _sign(object_key: str, expires_at: int, secret: str) -> str:
    payload = f"{object_key}:{expires_at}".encode()
    return hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()


def generate_signed_url(
    object_key: str,
    *,
    secret: str,
    expires_in_seconds: int = 300,
    base_url: str = "/api/v1/storage/objects",
    now: int | None = None,
) -> str:
    """Generate an expiring HMAC-SHA256 signed URL for a private object key."""
    if expires_in_seconds <= 0:
        raise StorageError("INVALID_EXPIRY", "expires_in_seconds must be positive")
    current_ts = int(time.time()) if now is None else now
    expires_at = current_ts + expires_in_seconds
    sig = _sign(object_key, expires_at, secret)
    return f"{base_url}?key={quote(object_key, safe='')}&expires={expires_at}&sig={sig}"


def verify_signed_url(
    url: str,
    *,
    secret: str,
    now: int | None = None,
) -> str:
    """Verify an HMAC-signed URL and return the object_key if valid and unexpired."""
    parsed = urlparse(url)
    qs = parse_qs(parsed.query)
    key_vals = qs.get("key")
    exp_vals = qs.get("expires")
    sig_vals = qs.get("sig")
    if not key_vals or not exp_vals or not sig_vals:
        raise StorageError("MALFORMED_SIGNED_URL", "Missing key, expires, or sig parameter")

    object_key = unquote(key_vals[0])
    try:
        expires_at = int(exp_vals[0])
    except ValueError as exc:
        raise StorageError("MALFORMED_SIGNED_URL", "Invalid expires timestamp") from exc

    current_ts = int(time.time()) if now is None else now
    if current_ts > expires_at:
        raise StorageError("URL_EXPIRED", "Signed URL has expired")

    expected_sig = _sign(object_key, expires_at, secret)
    if not hmac.compare_digest(sig_vals[0], expected_sig):
        raise StorageError("INVALID_SIGNATURE", "Signed URL signature mismatch")

    return object_key

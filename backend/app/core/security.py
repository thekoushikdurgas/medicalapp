"""Password hashing (Argon2id), password policy, access tokens (JWT HS256) and refresh tokens (ADR-0112)."""
from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.errors import DomainError, field_error

_hasher = PasswordHasher()  # argon2-cffi defaults: Argon2id
# Verified against when the account does not exist so response time does not reveal which identifiers exist.
_DUMMY_HASH = _hasher.hash("pf-dummy-password-for-timing")

PASSWORD_MIN = 12
PASSWORD_MAX = 128


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str | None, password: str) -> bool:
    try:
        ok = _hasher.verify(password_hash or _DUMMY_HASH, password)
    except (VerificationError, InvalidHashError):
        return False
    return bool(ok) and password_hash is not None


def needs_rehash(password_hash: str) -> bool:
    return _hasher.check_needs_rehash(password_hash)


def check_password_policy(password: str, *, identifiers: tuple[str | None, ...] = ()) -> None:
    problems = []
    if len(password) < PASSWORD_MIN:
        problems.append(field_error("newPassword", "TOO_SHORT", f"Use at least {PASSWORD_MIN} characters."))
    if len(password) > PASSWORD_MAX:
        problems.append(field_error("newPassword", "TOO_LONG", f"Use at most {PASSWORD_MAX} characters."))
    low = password.lower()
    for ident in identifiers:
        if ident and len(ident) >= 4 and ident.lower() in low:
            problems.append(field_error("newPassword", "CONTAINS_IDENTIFIER", "The password must not contain your email, phone or name."))
            break
    if len(set(password)) < 5:
        problems.append(field_error("newPassword", "TOO_SIMPLE", "Use a more varied password."))
    if problems:
        raise DomainError("PASSWORD_POLICY_VIOLATION", fields=problems)


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def new_refresh_token() -> tuple[str, str]:
    """Return (opaque token for the client, sha256 hex stored server-side)."""
    token = secrets.token_urlsafe(48)
    return token, sha256_hex(token)


def constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode(), b.encode())


def issue_access_token(secret: str, *, user_id: str, role: str, session_id: str, ttl_seconds: int, now: datetime | None = None) -> tuple[str, datetime]:
    now = now or datetime.now(timezone.utc)
    exp = now + timedelta(seconds=ttl_seconds)
    # ADR-0112: claims carry user id, role and session id only. Scopes are resolved server-side on each request.
    claims = {"sub": user_id, "role": role, "sid": session_id, "iat": int(now.timestamp()), "exp": int(exp.timestamp()), "jti": secrets.token_hex(8)}
    return jwt.encode(claims, secret, algorithm="HS256"), exp


def decode_access_token(secret: str, token: str) -> dict:
    try:
        return jwt.decode(token, secret, algorithms=["HS256"], options={"require": ["exp", "iat", "sub", "sid", "role"]})
    except jwt.PyJWTError as exc:
        raise DomainError("UNAUTHENTICATED") from exc

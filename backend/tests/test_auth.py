from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.security import (
    ALGORITHM,
    create_access_token,
    create_password_reset_token,
    create_refresh_token,
    decode_access_token,
    decode_password_reset_token,
    decode_refresh_token,
    hash_password_async,
    hash_token,
    verify_password_async,
)
from app.main import app
from app.services.auth_service import (
    MAX_LOGIN_ATTEMPTS,
    AuthError,
    _check_rate_limit,
    _record_failed_attempt,
    clear_login_attempts,
)


@pytest.mark.asyncio
async def test_async_password_hash_round_trip():
    pw = "StrongPharmacyPass#2026"
    hashed = await hash_password_async(pw)
    assert await verify_password_async(pw, hashed) is True
    assert await verify_password_async("WrongPassword#2026", hashed) is False


@pytest.mark.asyncio
async def test_async_short_password_rejected():
    with pytest.raises(ValueError, match="at least 12 characters"):
        await hash_password_async("short123")


def test_access_and_refresh_token_round_trip_and_type_isolation():
    uid = uuid4()
    sid = uuid4()
    access = create_access_token(uid, "ADMIN", session_id=sid)
    refresh = create_refresh_token(uid, "ADMIN", session_id=sid)

    a_claims = decode_access_token(access)
    r_claims = decode_refresh_token(refresh)

    assert a_claims["sub"] == str(uid)
    assert a_claims["sid"] == str(sid)
    assert a_claims["type"] == "access"
    assert "jti" in a_claims

    assert r_claims["sub"] == str(uid)
    assert r_claims["sid"] == str(sid)
    assert r_claims["type"] == "refresh"
    assert "jti" in r_claims

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(refresh)
    with pytest.raises(jwt.InvalidTokenError):
        decode_refresh_token(access)


def test_expired_token_rejected():
    uid = uuid4()
    expired_payload = {
        "sub": str(uid),
        "role": "ADMIN",
        "jti": str(uuid4()),
        "iat": datetime.now(UTC) - timedelta(hours=2),
        "exp": datetime.now(UTC) - timedelta(hours=1),
        "type": "access",
    }
    token = jwt.encode(expired_payload, settings.secret_key, algorithm=ALGORITHM)
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_password_reset_token_round_trip():
    uid = uuid4()
    token = create_password_reset_token(uid)
    claims = decode_password_reset_token(token)
    assert claims["sub"] == str(uid)
    assert claims["type"] == "password_reset"
    assert hash_token(token) != token


def test_login_attempt_lockout():
    clear_login_attempts()
    for _ in range(MAX_LOGIN_ATTEMPTS):
        _record_failed_attempt("user@example.com", "127.0.0.1")
    with pytest.raises(AuthError) as exc_info:
        _check_rate_limit("user@example.com", "127.0.0.1")
    assert exc_info.value.code == "TOO_MANY_ATTEMPTS"
    clear_login_attempts()


def test_security_headers_and_request_id_middleware():
    client = TestClient(app)
    resp = client.get("/health", headers={"X-Request-ID": "test-req-123"})
    assert resp.headers.get("X-Request-ID") == "test-req-123"
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Cache-Control") == "no-store"


class _FakeScalarResult:
    def __init__(self, value):
        self._value = value

    def scalar_one_or_none(self):
        return self._value


class _FakeAsyncSession:
    def __init__(self, results):
        self._results = list(results)
        self.added = []
        self.executed = []
        self.committed = 0

    def add(self, obj):
        self.added.append(obj)

    async def flush(self):
        return None

    async def commit(self):
        self.committed += 1

    async def rollback(self):
        return None

    async def execute(self, stmt):
        self.executed.append(stmt)
        if not self._results:
            return _FakeScalarResult(None)
        return _FakeScalarResult(self._results.pop(0))


@pytest.mark.asyncio
async def test_login_refresh_rotation_and_reuse_detection():
    from types import SimpleNamespace

    from app.db.models import UserRole
    from app.services.auth_service import login_user, refresh_user_tokens

    clear_login_attempts()
    pw_hash = await hash_password_async("StrongPharmacyPass#2026")
    uid = uuid4()
    user = SimpleNamespace(id=uid, role=UserRole.ADMIN, is_active=True, password_hash=pw_hash)

    db_login = _FakeAsyncSession([user])
    access, refresh, logged_user = await login_user(
        db_login,
        identifier="admin@example.com",
        password="StrongPharmacyPass#2026",
        ip_address="127.0.0.1",
    )
    assert logged_user.id == uid
    assert decode_access_token(access)["sub"] == str(uid)
    r_claims = decode_refresh_token(refresh)
    sid = UUID(r_claims["sid"])

    # Valid refresh rotates token
    session_row = SimpleNamespace(
        id=sid,
        user_id=uid,
        revoked_at=None,
        expires_at=datetime.now(UTC) + timedelta(days=1),
        access_jti="old-jti",
    )
    rt_row = SimpleNamespace(
        id=uuid4(),
        session_id=sid,
        user_id=uid,
        token_hash=hash_token(refresh),
        token_family_id=sid,
        used_at=None,
        revoked_at=None,
        expires_at=datetime.now(UTC) + timedelta(days=1),
        replaced_by_token_id=None,
    )
    db_refresh = _FakeAsyncSession([user, session_row, rt_row])
    new_access, new_refresh, _ = await refresh_user_tokens(db_refresh, refresh_token=refresh)
    assert new_refresh != refresh
    assert rt_row.used_at is not None
    assert decode_access_token(new_access)["sid"] == str(sid)

    # Reuse of already-used refresh token revokes session
    db_reuse = _FakeAsyncSession([user, session_row, rt_row])
    with pytest.raises(AuthError) as exc_info:
        await refresh_user_tokens(db_reuse, refresh_token=refresh)
    assert exc_info.value.code == "SESSION_REVOKED"
    assert session_row.revoked_at is not None


@pytest.mark.asyncio
async def test_revoke_session_and_get_context_rejects_revoked(monkeypatch):
    from contextlib import asynccontextmanager
    from types import SimpleNamespace

    from starlette.requests import Request

    from app.db.models import UserRole
    from app.graphql import context as ctx_mod
    from app.services.auth_service import revoke_session

    uid = uuid4()
    sid = uuid4()
    user = SimpleNamespace(id=uid, role=UserRole.SHOPKEEPER, is_active=True)
    token = create_access_token(uid, "SHOPKEEPER", session_id=sid)

    db_revoke = _FakeAsyncSession([])
    assert await revoke_session(db_revoke, user_id=uid, session_id=sid) is True
    assert db_revoke.committed == 1

    # Simulate get_context when UserSession query returns None (revoked)
    fake_db = _FakeAsyncSession([user, None])

    @asynccontextmanager
    async def _fake_session_local():
        yield fake_db

    monkeypatch.setattr(ctx_mod, "AsyncSessionLocal", _fake_session_local)
    scope = {
        "type": "http",
        "headers": [(b"authorization", f"Bearer {token}".encode())],
    }
    req = Request(scope)
    gen = ctx_mod.get_context(req)
    ctx = await gen.__anext__()
    assert ctx["user"] is None
    await gen.aclose()

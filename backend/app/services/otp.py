"""One-time passcodes (FR-IAM-02). Codes are single use, expire, are hashed with a derived key and are never written to logs or audit rows.

Delivery goes through the OtpDelivery interface. The provider and channel are an open owner decision (OQ-03), so this slice ships the interface,
an in-memory capture driver for tests and local work, and a hard failure (DEPENDENCY_UNAVAILABLE) when no provider is configured.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Protocol

from sqlalchemy import and_, func, insert, select, update

from app.core.context import RequestContext
from app.core.errors import DomainError
from app.db import tables as T
from app.services import auth
from app.services.audit import _mask, write_audit, write_security_event

OTP_PURPOSES_WITH_SESSION = ("REGISTER", "LOGIN")


class OtpDelivery(Protocol):
    async def send(self, *, destination: str, purpose: str, code: str) -> None: ...


class CaptureOtpDelivery:
    """Keeps sent codes in memory. Development and tests only; refused in production by configuration."""

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    async def send(self, *, destination: str, purpose: str, code: str) -> None:
        self.sent.append({"destination": destination, "purpose": purpose, "code": code})

    def last_code(self, destination: str) -> str | None:
        return next((m["code"] for m in reversed(self.sent) if m["destination"] == destination), None)


def _code_hash(ctx: RequestContext, challenge_id: uuid.UUID, code: str) -> str:
    return hmac.new(ctx.settings.derived_key("otp"), f"{challenge_id}:{code}".encode(), hashlib.sha256).hexdigest()


def destination_hash(ctx: RequestContext, destination: str) -> str:
    return hmac.new(ctx.settings.derived_key("otp-destination"), destination.encode(), hashlib.sha256).hexdigest()


async def _setting_int(conn, key: str, default: int) -> int:
    return await auth.get_setting_int(conn, key, default)


async def issue(ctx: RequestContext, *, user_id: uuid.UUID | None, purpose: str, destination: str, shop_id: uuid.UUID | None = None) -> tuple[uuid.UUID, str]:
    """Create a challenge in the business transaction and schedule delivery for after commit. Returns (challenge id, masked destination)."""
    conn = ctx.tx
    if ctx.otp_delivery is None:
        raise DomainError("DEPENDENCY_UNAVAILABLE", "No one-time passcode provider is configured.")
    dest_hash = destination_hash(ctx, destination)
    now = datetime.now(timezone.utc)
    limit = await _setting_int(conn, "auth.otp_resend_limit_per_15_minutes", 3)
    ttl = await _setting_int(conn, "auth.otp_ttl_minutes", 5)
    sent = (await conn.execute(select(func.count()).select_from(T.otp_challenges).where(and_(
        T.otp_challenges.c.destination_hash == dest_hash, T.otp_challenges.c.purpose == purpose,
        T.otp_challenges.c.created_at > now - timedelta(minutes=15))))).scalar_one()
    if sent >= limit:
        raise DomainError("OTP_RATE_LIMITED", details={"retryAfterSeconds": 15 * 60})
    # Only the newest code is valid: expire any earlier unconsumed challenge for this destination and purpose.
    await conn.execute(update(T.otp_challenges).where(and_(
        T.otp_challenges.c.destination_hash == dest_hash, T.otp_challenges.c.purpose == purpose,
        T.otp_challenges.c.consumed_at.is_(None), T.otp_challenges.c.expires_at > now)).values(expires_at=now))
    challenge_id = uuid.uuid4()
    code = f"{secrets.randbelow(1_000_000):06d}"
    await conn.execute(insert(T.otp_challenges).values(
        id=challenge_id, user_id=user_id, purpose=purpose, destination_hash=dest_hash, code_hash=_code_hash(ctx, challenge_id, code),
        expires_at=now + timedelta(minutes=ttl), ip_address=ctx.ip_address))
    masked = _mask("phone", destination)
    await write_audit(conn, ctx, action="otp.send", entity_type="otp_challenge", entity_id=challenge_id, after={"purpose": purpose, "destination": masked},
                      shop_id=shop_id, actor_user_id=user_id, actor_role="SHOPKEEPER" if purpose == "REGISTER" else None)

    delivery = ctx.otp_delivery

    async def _deliver() -> None:
        await delivery.send(destination=destination, purpose=purpose, code=code)

    ctx.after_commit.append(_deliver)
    return challenge_id, masked


async def verify(ctx: RequestContext, *, challenge_id: uuid.UUID, code: str) -> dict[str, Any]:
    """Check a code. A wrong code counts an attempt and that count is committed even though the caller gets an error, so it uses its own transaction."""
    now = datetime.now(timezone.utc)
    outcome: str
    async with ctx.db.transaction() as c:
        ch = (await c.execute(select(T.otp_challenges).where(T.otp_challenges.c.id == challenge_id).with_for_update())).mappings().first()
        if ch is None or ch["consumed_at"] is not None or ch["purpose"] not in OTP_PURPOSES_WITH_SESSION or ch["user_id"] is None:
            raise DomainError("OTP_INVALID")  # unknown, already used and unsupported purposes look the same
        if ch["expires_at"] <= now:
            raise DomainError("OTP_EXPIRED")
        if ch["attempts"] >= ch["max_attempts"]:
            raise DomainError("OTP_RATE_LIMITED")
        good = hmac.compare_digest(ch["code_hash"], _code_hash(ctx, challenge_id, code.strip()))
        if not good:
            await c.execute(update(T.otp_challenges).where(T.otp_challenges.c.id == challenge_id).values(attempts=ch["attempts"] + 1))
            await write_security_event(c, ctx, event_type="OTP_FAILURE", user_id=ch["user_id"], detail={"purpose": ch["purpose"], "attempt": ch["attempts"] + 1})
            outcome = "invalid"
        else:
            outcome = "ok"
            await c.execute(update(T.otp_challenges).where(T.otp_challenges.c.id == challenge_id).values(consumed_at=now))
            user = (await c.execute(select(T.users, T.roles.c.code.label("role_code")).select_from(T.users.join(T.roles, T.roles.c.id == T.users.c.role_id))
                                    .where(T.users.c.id == ch["user_id"]).with_for_update(of=T.users))).mappings().one()
            if ch["purpose"] == "REGISTER":
                if user["status"] == "INVITED":
                    await c.execute(update(T.users).where(T.users.c.id == user["id"]).values(status="ACTIVE"))
                elif user["status"] != "ACTIVE":
                    raise DomainError("ACCOUNT_SUSPENDED")
            elif user["status"] != "ACTIVE":
                raise DomainError("ACCOUNT_SUSPENDED")
            _, refresh, access, access_exp = await auth._issue_session(ctx, c, user["id"], user["role_code"], family_id=None, rotated_from=None, device_label="otp")
            await c.execute(update(T.users).where(T.users.c.id == user["id"]).values(failed_login_count=0, locked_until=None, last_login_at=now))
            await write_security_event(c, ctx, event_type="LOGIN_SUCCESS", user_id=user["id"], detail={"via": "otp", "purpose": ch["purpose"]})
            await write_audit(c, ctx, action="otp.verify", entity_type="otp_challenge", entity_id=challenge_id, actor_user_id=user["id"], actor_role=user["role_code"],
                              after={"purpose": ch["purpose"]})
            user = (await c.execute(select(T.users, T.roles.c.code.label("role_code")).select_from(T.users.join(T.roles, T.roles.c.id == T.users.c.role_id))
                                    .where(T.users.c.id == user["id"]))).mappings().one()
            return await auth._auth_payload(ctx, c, user, user["role_code"], access=access, access_exp=access_exp, refresh=refresh)
    if outcome == "invalid":
        raise DomainError("OTP_INVALID")
    raise DomainError("INTERNAL_ERROR")  # unreachable

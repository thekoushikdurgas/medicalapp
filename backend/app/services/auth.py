"""Credential login, refresh-token rotation with reuse detection, sessions and password change (FR-IAM-01, 04, 08; ADR-0112)."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import and_, func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core import security
from app.core.context import RequestContext
from app.core.errors import DomainError
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services.audit import emit_event, write_audit, write_security_event

SECRET_USER_COLS = ("password_hash",)


async def get_setting_int(conn: AsyncConnection, key: str, default: int) -> int:
    v = (await conn.execute(select(T.system_settings.c.value).where(T.system_settings.c.key == key))).scalar_one_or_none()
    return int(v) if isinstance(v, int) and not isinstance(v, bool) else default


def normalise_identifier(identifier: str) -> tuple[str, str]:
    """Return (kind, value). Phone numbers are compared without spaces or dashes; email case-insensitively."""
    ident = identifier.strip()
    if "@" in ident:
        return "email", ident.lower()
    return "phone", "".join(ch for ch in ident if ch not in " -()")


async def find_user_by_identifier(conn: AsyncConnection, identifier: str, *, for_update: bool = False):
    kind, value = normalise_identifier(identifier)
    cond = func.lower(T.users.c.email) == value if kind == "email" else T.users.c.phone == value
    q = select(T.users, T.roles.c.code.label("role_code")).select_from(T.users.join(T.roles, T.roles.c.id == T.users.c.role_id)).where(cond)
    if for_update:
        q = q.with_for_update(of=T.users)
    return (await conn.execute(q)).mappings().first()


async def _record_failure(ctx: RequestContext, user_id: uuid.UUID | None, *, identifier_kind: str) -> None:
    """Persist a failed attempt and apply lockout. Runs in its own transaction because the caller's transaction rolls back on the error."""
    async with ctx.db.transaction() as c:
        max_fail = await get_setting_int(c, "auth.login_max_failures", 5)
        window = await get_setting_int(c, "auth.login_failure_window_minutes", 15)
        lock_min = await get_setting_int(c, "auth.lockout_minutes", 15)
        await write_security_event(c, ctx, event_type="LOGIN_FAILURE", user_id=user_id, detail={"identifierKind": identifier_kind})
        if user_id is None:
            return
        user = (await c.execute(select(T.users.c.locked_until, T.users.c.last_login_at).where(T.users.c.id == user_id).with_for_update())).mappings().one()
        since = datetime.now(timezone.utc) - timedelta(minutes=window)
        if user["locked_until"] and user["locked_until"] > since:
            since = user["locked_until"]  # failures before the previous lock ended do not count again
        if user["last_login_at"] and user["last_login_at"] > since:
            since = user["last_login_at"]
        count = (await c.execute(select(func.count()).select_from(T.security_events).where(and_(
            T.security_events.c.user_id == user_id, T.security_events.c.event_type == "LOGIN_FAILURE", T.security_events.c.created_at > since)))).scalar_one()
        values: dict[str, Any] = {"failed_login_count": count}
        if count >= max_fail:
            values["locked_until"] = datetime.now(timezone.utc) + timedelta(minutes=lock_min)
            await write_security_event(c, ctx, event_type="LOCKOUT", user_id=user_id, detail={"failures": count, "lockMinutes": lock_min})
        await c.execute(update(T.users).where(T.users.c.id == user_id).values(**values))


async def _issue_session(ctx: RequestContext, conn: AsyncConnection, user_id: uuid.UUID, role: str, *, family_id: uuid.UUID | None,
                         rotated_from: uuid.UUID | None, device_label: str | None) -> tuple[uuid.UUID, str, str, datetime]:
    token, token_hash = security.new_refresh_token()
    now = datetime.now(timezone.utc)
    sid = (await conn.execute(insert(T.user_sessions).values(
        user_id=user_id, family_id=family_id or uuid.uuid4(), refresh_token_hash=token_hash, status="ACTIVE", device_label=device_label,
        ip_address=ctx.ip_address, user_agent=ctx.user_agent, issued_at=now, expires_at=now + timedelta(seconds=ctx.settings.refresh_token_ttl_seconds),
        rotated_from_id=rotated_from,
    ).returning(T.user_sessions.c.id))).scalar_one()
    access, access_exp = security.issue_access_token(ctx.settings.jwt_secret, user_id=str(user_id), role=role, session_id=str(sid),
                                                     ttl_seconds=ctx.settings.access_token_ttl_seconds, now=now)
    return sid, token, access, access_exp


async def _auth_payload(ctx: RequestContext, conn: AsyncConnection, user_row, role: str, *, access: str, access_exp: datetime, refresh: str) -> dict[str, Any]:
    from app.services.users import user_record  # local import avoids a cycle
    perms = (await conn.execute(
        select(T.permissions.c.code).select_from(T.role_permissions.join(T.permissions, T.permissions.c.id == T.role_permissions.c.permission_id))
        .where(T.role_permissions.c.role_id == user_row["role_id"]).order_by(T.permissions.c.code))).scalars().all()
    shop = None
    if role == "SHOPKEEPER":
        shop_row = (await conn.execute(select(T.shops).select_from(T.shops.join(T.shop_members, T.shop_members.c.shop_id == T.shops.c.id)).where(and_(
            T.shop_members.c.user_id == user_row["id"], T.shop_members.c.status == "ACTIVE")).order_by(T.shops.c.created_at, T.shops.c.id).limit(1))).mappings().first()
        shop = to_gql(shop_row) if shop_row is not None else None
    return {"accessToken": access, "accessTokenExpiresAt": access_exp, "refreshToken": refresh, "user": await user_record(conn, user_row), "shop": shop,
            "permissions": list(perms), "mustChangePassword": user_row["must_change_password"]}


async def login(ctx: RequestContext, *, identifier: str, password: str, device_label: str | None) -> dict[str, Any]:
    conn = ctx.tx
    kind, _ = normalise_identifier(identifier)
    user = await find_user_by_identifier(conn, identifier)
    now = datetime.now(timezone.utc)
    if user is not None and user["locked_until"] and user["locked_until"] > now:
        raise DomainError("ACCOUNT_LOCKED", details={"lockedUntil": user["locked_until"].isoformat()})
    ok = security.verify_password(user["password_hash"] if user else None, password)
    if not ok:
        await _record_failure(ctx, user["id"] if user else None, identifier_kind=kind)
        raise DomainError("INVALID_CREDENTIALS")
    if user["status"] != "ACTIVE":
        # Only reachable with the correct password, so account state is never revealed to someone who does not know it.
        await write_security_event(conn, ctx, event_type="LOGIN_FAILURE", user_id=user["id"], detail={"reason": f"status:{user['status']}"})
        raise DomainError("ACCOUNT_SUSPENDED")
    if security.needs_rehash(user["password_hash"]):
        await conn.execute(update(T.users).where(T.users.c.id == user["id"]).values(password_hash=security.hash_password(password)))
    _, refresh, access, access_exp = await _issue_session(ctx, conn, user["id"], user["role_code"], family_id=None, rotated_from=None, device_label=device_label)
    await conn.execute(update(T.users).where(T.users.c.id == user["id"]).values(failed_login_count=0, locked_until=None, last_login_at=now))
    await write_security_event(conn, ctx, event_type="LOGIN_SUCCESS", user_id=user["id"], detail={"deviceLabel": device_label})
    await write_audit(conn, ctx, action="auth.login", entity_type="user", entity_id=user["id"], actor_user_id=user["id"], actor_role=user["role_code"])
    # Re-read: the row's version moved with the login stamp, and the client edits with the version it was given here.
    user = (await conn.execute(select(T.users, T.roles.c.code.label("role_code")).select_from(T.users.join(T.roles, T.roles.c.id == T.users.c.role_id))
                               .where(T.users.c.id == user["id"]))).mappings().one()
    return await _auth_payload(ctx, conn, user, user["role_code"], access=access, access_exp=access_exp, refresh=refresh)


async def refresh(ctx: RequestContext, *, refresh_token: str) -> dict[str, Any]:
    """Rotate the refresh token. Uses its own transaction so a detected reuse can commit the family revocation and still answer with an error."""
    h = security.sha256_hex(refresh_token)
    reuse = False
    async with ctx.db.transaction() as conn:
        s = (await conn.execute(select(T.user_sessions).where(T.user_sessions.c.refresh_token_hash == h).with_for_update())).mappings().first()
        if s is None:
            raise DomainError("UNAUTHENTICATED")
        now = datetime.now(timezone.utc)
        if s["status"] == "ROTATED":
            # A rotated token was presented again: revoke the whole family (ADR-0112) and commit that before answering.
            await conn.execute(update(T.user_sessions).where(and_(T.user_sessions.c.family_id == s["family_id"], T.user_sessions.c.status.in_(["ACTIVE", "ROTATED"])))
                               .values(status="REVOKED", revoked_at=now, revoked_reason="TOKEN_REUSE"))
            await write_security_event(conn, ctx, event_type="TOKEN_REUSE", user_id=s["user_id"], detail={"sessionFamilyId": str(s["family_id"])})
            await emit_event(conn, ctx, aggregate_type="session", aggregate_id=s["id"], event_type="TokenReuseDetected",
                             data={"userId": s["user_id"], "sessionFamilyId": s["family_id"]})
            reuse = True
        else:
            if s["status"] != "ACTIVE" or s["expires_at"] <= now:
                raise DomainError("SESSION_REVOKED")
            user = (await conn.execute(select(T.users, T.roles.c.code.label("role_code")).select_from(T.users.join(T.roles, T.roles.c.id == T.users.c.role_id))
                                       .where(T.users.c.id == s["user_id"]))).mappings().one()
            if user["status"] != "ACTIVE":
                raise DomainError("ACCOUNT_SUSPENDED")
            await conn.execute(update(T.user_sessions).where(T.user_sessions.c.id == s["id"]).values(status="ROTATED"))
            _, new_refresh, access, access_exp = await _issue_session(ctx, conn, user["id"], user["role_code"], family_id=s["family_id"], rotated_from=s["id"],
                                                                      device_label=s["device_label"])
            return await _auth_payload(ctx, conn, user, user["role_code"], access=access, access_exp=access_exp, refresh=new_refresh)
    if reuse:
        raise DomainError("TOKEN_REUSED")
    raise DomainError("INTERNAL_ERROR")  # unreachable


async def revoke_user_sessions(conn: AsyncConnection, ctx: RequestContext, user_id: uuid.UUID, *, reason: str, except_session: uuid.UUID | None = None) -> int:
    cond = and_(T.user_sessions.c.user_id == user_id, T.user_sessions.c.status.in_(["ACTIVE", "ROTATED"]))
    if except_session:
        cond = and_(cond, T.user_sessions.c.id != except_session)
    res = await conn.execute(update(T.user_sessions).where(cond).values(status="REVOKED", revoked_at=datetime.now(timezone.utc), revoked_reason=reason)
                             .returning(T.user_sessions.c.id))
    n = len(res.all())
    if n:
        await write_security_event(conn, ctx, event_type="SESSION_REVOKED", user_id=user_id, detail={"count": n, "reason": reason})
    return n


async def active_sessions(ctx: RequestContext) -> list[dict[str, Any]]:
    p = ctx.principal
    rows = (await ctx.tx.execute(select(T.user_sessions).where(and_(T.user_sessions.c.user_id == p.user_id, T.user_sessions.c.status == "ACTIVE",
                                                                    T.user_sessions.c.expires_at > func.now()))
                                 .order_by(T.user_sessions.c.issued_at.desc(), T.user_sessions.c.id))).mappings().all()
    return [to_gql({k: (str(v) if k == "ip_address" and v is not None else v) for k, v in r.items()}, drop=("refresh_token_hash",)) for r in rows]


async def revoke_session(ctx: RequestContext, session_id: uuid.UUID) -> bool:
    p = ctx.principal
    row = (await ctx.tx.execute(select(T.user_sessions.c.id, T.user_sessions.c.status).where(and_(T.user_sessions.c.id == session_id, T.user_sessions.c.user_id == p.user_id))
                                .with_for_update())).mappings().first()
    if row is None:
        raise DomainError("NOT_FOUND")  # another user's session is indistinguishable from a missing one
    if row["status"] in ("ACTIVE", "ROTATED"):
        await ctx.tx.execute(update(T.user_sessions).where(T.user_sessions.c.id == session_id).values(status="REVOKED", revoked_at=func.now(), revoked_reason="USER_REVOKED"))
        await write_security_event(ctx.tx, ctx, event_type="SESSION_REVOKED", user_id=p.user_id, detail={"sessionId": str(session_id)})
        await write_audit(ctx.tx, ctx, action="session.revoke", entity_type="session", entity_id=session_id, reason="USER_REVOKED")
    return True


async def change_password(ctx: RequestContext, *, current_password: str, new_password: str) -> bool:
    conn, p = ctx.tx, ctx.principal
    user = (await conn.execute(select(T.users).where(T.users.c.id == p.user_id))).mappings().one()
    if not security.verify_password(user["password_hash"], current_password):
        await _record_failure(ctx, p.user_id, identifier_kind="password_change")  # own transaction; no row lock is held here
        raise DomainError("INVALID_CREDENTIALS")
    await conn.execute(select(T.users.c.id).where(T.users.c.id == p.user_id).with_for_update())
    security.check_password_policy(new_password, identifiers=(user["email"], user["phone"], user["display_name"]))
    if security.verify_password(user["password_hash"], new_password):
        from app.core.errors import field_error
        raise DomainError("PASSWORD_POLICY_VIOLATION", fields=[field_error("newPassword", "SAME_AS_CURRENT", "Choose a password you have not used for this account.")])
    await conn.execute(update(T.users).where(T.users.c.id == p.user_id).values(password_hash=security.hash_password(new_password), must_change_password=False,
                                                                               failed_login_count=0))
    await revoke_user_sessions(conn, ctx, p.user_id, reason="PASSWORD_CHANGED", except_session=p.session_id)
    await write_security_event(conn, ctx, event_type="PASSWORD_CHANGE", user_id=p.user_id)
    await write_audit(conn, ctx, action="user.change_password", entity_type="user", entity_id=p.user_id)
    return True


async def request_password_reset(ctx: RequestContext, *, identifier: str) -> bool:
    """Issue a PASSWORD_RESET OTP challenge if the identifier maps to an active user. Always returns True to avoid account enumeration."""
    from app.services import otp

    ident = identifier.strip()
    if not ident:
        return True
    user = await find_user_by_identifier(ctx.tx, ident)
    if user is None or user["status"] != "ACTIVE":
        return True
    dest = user["phone"] or user["email"]
    if dest:
        await otp.issue(ctx, user_id=user["id"], purpose="PASSWORD_RESET", destination=dest)
    return True


async def complete_password_reset(ctx: RequestContext, *, token: str, new_password: str) -> bool:
    """Verify a PASSWORD_RESET token (`<challenge_id>:<code>`), set the new password, and revoke all user sessions."""
    import hmac
    from app.services import otp

    parts = token.strip().split(":", 1)
    if len(parts) != 2:
        raise DomainError("OTP_INVALID")
    try:
        challenge_id = uuid.UUID(parts[0].strip())
    except ValueError as exc:
        raise DomainError("OTP_INVALID") from exc
    code = parts[1].strip()
    if not code:
        raise DomainError("OTP_INVALID")

    now = datetime.now(timezone.utc)
    outcome = "ok"
    async with ctx.db.transaction() as c:
        ch = (await c.execute(select(T.otp_challenges).where(T.otp_challenges.c.id == challenge_id).with_for_update())).mappings().first()
        if ch is None or ch["consumed_at"] is not None or ch["purpose"] != "PASSWORD_RESET" or ch["user_id"] is None:
            raise DomainError("OTP_INVALID")
        if ch["expires_at"] <= now:
            raise DomainError("OTP_EXPIRED")
        if ch["attempts"] >= ch["max_attempts"]:
            raise DomainError("OTP_RATE_LIMITED")
        if not hmac.compare_digest(ch["code_hash"], otp._code_hash(ctx, challenge_id, code)):
            await c.execute(update(T.otp_challenges).where(T.otp_challenges.c.id == challenge_id).values(attempts=ch["attempts"] + 1))
            await write_security_event(c, ctx, event_type="OTP_FAILURE", user_id=ch["user_id"], detail={"purpose": "PASSWORD_RESET", "attempt": ch["attempts"] + 1})
            outcome = "invalid"
        else:
            user = (await c.execute(select(T.users).where(T.users.c.id == ch["user_id"]).with_for_update())).mappings().one()
            security.check_password_policy(new_password, identifiers=(user["email"], user["phone"], user["display_name"]))
            await c.execute(update(T.otp_challenges).where(T.otp_challenges.c.id == challenge_id).values(consumed_at=now))
            await c.execute(update(T.users).where(T.users.c.id == user["id"]).values(
                password_hash=security.hash_password(new_password), must_change_password=False, failed_login_count=0, locked_until=None))
            await revoke_user_sessions(c, ctx, user["id"], reason="PASSWORD_RESET")
            await write_security_event(c, ctx, event_type="PASSWORD_RESET", user_id=user["id"])
            await write_audit(c, ctx, action="user.reset_password", entity_type="user", entity_id=user["id"], actor_user_id=user["id"])
            return True
    if outcome == "invalid":
        raise DomainError("OTP_INVALID")
    raise DomainError("INTERNAL_ERROR")


__all__ = [
    "login",
    "refresh",
    "active_sessions",
    "revoke_session",
    "change_password",
    "revoke_user_sessions",
    "request_password_reset",
    "complete_password_reset",
]

import logging
import time
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
from sqlalchemy import func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.permissions import PermissionDeniedError, can_manage_role, can_modify_user
from app.core.security import (
    create_access_token,
    create_password_reset_token,
    create_refresh_token,
    decode_password_reset_token,
    decode_refresh_token,
    hash_password_async,
    hash_token,
    verify_password_async,
)
from app.db import models
from app.db.models import ShopkeeperProfile, ShopkeeperStatus, User, UserRole

logger = logging.getLogger(__name__)

MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_SECONDS = 900  # 15 minutes
_failed_attempts: dict[str, list[float]] = defaultdict(list)


class AuthError(Exception):
    """Domain authentication/validation error."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def clear_login_attempts() -> None:
    """Clear in-memory failed login tracking (useful for tests)."""
    _failed_attempts.clear()


def _attempt_key(identifier: str, ip_address: str | None) -> str:
    return f"{identifier.strip().lower()}:{ip_address or 'unknown'}"


def _check_rate_limit(identifier: str, ip_address: str | None) -> None:
    key = _attempt_key(identifier, ip_address)
    now = time.monotonic()
    cutoff = now - LOCKOUT_SECONDS
    recent = [ts for ts in _failed_attempts[key] if ts > cutoff]
    _failed_attempts[key] = recent
    if len(recent) >= MAX_LOGIN_ATTEMPTS:
        raise AuthError("TOO_MANY_ATTEMPTS", "Too many failed login attempts. Please try again later.")


def _record_failed_attempt(identifier: str, ip_address: str | None) -> None:
    key = _attempt_key(identifier, ip_address)
    _failed_attempts[key].append(time.monotonic())


def _reset_failed_attempts(identifier: str, ip_address: str | None) -> None:
    _failed_attempts.pop(_attempt_key(identifier, ip_address), None)


async def record_audit_event(
    db: AsyncSession,
    *,
    action: str,
    actor_id: UUID | None = None,
    actor_role: str | None = None,
    entity_type: str = "auth",
    entity_id: str | None = None,
    metadata: dict | None = None,
    ip_address: str | None = None,
) -> None:
    audit_cls = getattr(models, "AuditEvent", None)
    if audit_cls is not None:
        actor_type_cls = getattr(models, "ActorType", None)
        actor_type = actor_type_cls.INTERNAL_USER if (actor_type_cls and actor_id) else (actor_type_cls.SYSTEM if actor_type_cls else "SYSTEM")
        event = audit_cls(
            actor_type=actor_type,
            actor_id=actor_id,
            actor_role=actor_role,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            after_state=metadata,
            ip_address=ip_address,
        )
        db.add(event)
    logger.info("audit_event action=%s actor_id=%s entity_type=%s entity_id=%s", action, actor_id, entity_type, entity_id)


async def login_user(
    db: AsyncSession,
    *,
    identifier: str,
    password: str,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> tuple[str, str, User]:
    _check_rate_limit(identifier, ip_address)

    norm = identifier.strip()
    stmt = select(User).where(or_(func.lower(User.email) == norm.lower(), User.phone == norm))
    user = (await db.execute(stmt)).scalar_one_or_none()

    if not user or not user.is_active or not await verify_password_async(password, user.password_hash):
        _record_failed_attempt(identifier, ip_address)
        await record_audit_event(
            db,
            action="auth.login_failed",
            actor_id=user.id if user else None,
            entity_id=norm,
            ip_address=ip_address,
        )
        await db.commit()
        raise AuthError("INVALID_CREDENTIALS", "Invalid credentials")

    _reset_failed_attempts(identifier, ip_address)

    session_id = uuid4()
    access_jti = str(uuid4())
    refresh_jti = str(uuid4())
    access_token = create_access_token(user.id, user.role.value, session_id=session_id, jti=access_jti)
    refresh_token = create_refresh_token(user.id, user.role.value, session_id=session_id, jti=refresh_jti)

    user_session_cls = getattr(models, "UserSession", None)
    refresh_token_cls = getattr(models, "RefreshToken", None)
    actor_type_cls = getattr(models, "ActorType", None)
    if user_session_cls is not None:
        now = datetime.now(UTC)
        session = user_session_cls(
            id=session_id,
            user_id=user.id,
            actor_type=actor_type_cls.INTERNAL_USER if actor_type_cls else "INTERNAL_USER",
            access_jti=access_jti,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=now + timedelta(days=settings.refresh_token_expire_days),
        )
        db.add(session)
        await db.flush()
        if refresh_token_cls is not None:
            db.add(
                refresh_token_cls(
                    session_id=session_id,
                    user_id=user.id,
                    token_hash=hash_token(refresh_token),
                    token_family_id=session_id,
                    expires_at=now + timedelta(days=settings.refresh_token_expire_days),
                )
            )

    await record_audit_event(
        db,
        action="auth.login_success",
        actor_id=user.id,
        actor_role=user.role.value,
        entity_id=str(session_id),
        ip_address=ip_address,
    )
    await db.commit()
    return access_token, refresh_token, user


async def refresh_user_tokens(
    db: AsyncSession,
    *,
    refresh_token: str,
    ip_address: str | None = None,
) -> tuple[str, str, User]:
    try:
        claims = decode_refresh_token(refresh_token)
        user_id = UUID(claims["sub"])
        session_id = UUID(claims["sid"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise AuthError("INVALID_TOKEN", "Invalid or expired refresh token")

    user = (await db.execute(select(User).where(User.id == user_id, User.is_active.is_(True)))).scalar_one_or_none()
    if user is None:
        raise AuthError("INVALID_TOKEN", "User account is inactive or missing")

    user_session_cls = getattr(models, "UserSession", None)
    refresh_token_cls = getattr(models, "RefreshToken", None)
    now = datetime.now(UTC)
    if user_session_cls is not None and refresh_token_cls is not None:
        session = (
            await db.execute(
                select(user_session_cls).where(
                    user_session_cls.id == session_id,
                    user_session_cls.user_id == user_id,
                )
            )
        ).scalar_one_or_none()
        if session is None or session.revoked_at is not None or session.expires_at <= now:
            raise AuthError("SESSION_REVOKED", "Session has been revoked or expired")

        rt_row = (
            await db.execute(
                select(refresh_token_cls).where(
                    refresh_token_cls.session_id == session_id,
                    refresh_token_cls.token_hash == hash_token(refresh_token),
                )
            )
        ).scalar_one_or_none()
        if rt_row is None or rt_row.revoked_at is not None or rt_row.used_at is not None or rt_row.expires_at <= now:
            session.revoked_at = now
            session.revoked_reason = "refresh_reuse_or_invalid"
            await record_audit_event(
                db,
                action="auth.refresh_reuse_detected",
                actor_id=user.id,
                entity_id=str(session_id),
                ip_address=ip_address,
            )
            await db.commit()
            raise AuthError("SESSION_REVOKED", "Refresh token reuse detected; session revoked")

        new_access_jti = str(uuid4())
        new_jti = str(uuid4())
        new_access = create_access_token(user.id, user.role.value, session_id=session_id, jti=new_access_jti)
        new_refresh = create_refresh_token(user.id, user.role.value, session_id=session_id, jti=new_jti)
        new_rt_id = uuid4()
        rt_row.used_at = now
        rt_row.replaced_by_token_id = new_rt_id
        session.access_jti = new_access_jti
        session.expires_at = now + timedelta(days=settings.refresh_token_expire_days)
        db.add(
            refresh_token_cls(
                id=new_rt_id,
                session_id=session_id,
                user_id=user.id,
                token_hash=hash_token(new_refresh),
                token_family_id=rt_row.token_family_id,
                parent_token_id=rt_row.id,
                expires_at=now + timedelta(days=settings.refresh_token_expire_days),
            )
        )
    else:
        new_access = create_access_token(user.id, user.role.value, session_id=session_id)
        new_refresh = create_refresh_token(user.id, user.role.value, session_id=session_id)

    await record_audit_event(
        db,
        action="auth.token_refreshed",
        actor_id=user.id,
        actor_role=user.role.value,
        entity_id=str(session_id),
        ip_address=ip_address,
    )
    await db.commit()
    return new_access, new_refresh, user


async def revoke_session(
    db: AsyncSession,
    *,
    user_id: UUID,
    session_id: UUID | None,
    ip_address: str | None = None,
) -> bool:
    user_session_cls = getattr(models, "UserSession", None)
    if user_session_cls is None or session_id is None:
        return True
    now = datetime.now(UTC)
    await db.execute(
        update(user_session_cls)
        .where(user_session_cls.id == session_id, user_session_cls.user_id == user_id, user_session_cls.revoked_at.is_(None))
        .values(revoked_at=now)
    )
    await record_audit_event(
        db,
        action="auth.logout",
        actor_id=user_id,
        entity_id=str(session_id),
        ip_address=ip_address,
    )
    await db.commit()
    return True


async def request_password_reset(
    db: AsyncSession,
    *,
    identifier: str,
    ip_address: str | None = None,
) -> str | None:
    norm = identifier.strip()
    user = (
        await db.execute(select(User).where(or_(func.lower(User.email) == norm.lower(), User.phone == norm)))
    ).scalar_one_or_none()
    if user is None or not user.is_active:
        return None
    token = create_password_reset_token(user.id)
    await record_audit_event(
        db,
        action="auth.password_reset_requested",
        actor_id=user.id,
        entity_id=str(user.id),
        ip_address=ip_address,
    )
    await db.commit()
    return token


async def reset_password(
    db: AsyncSession,
    *,
    token: str,
    new_password: str,
    ip_address: str | None = None,
) -> bool:
    try:
        claims = decode_password_reset_token(token)
        user_id = UUID(claims["sub"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise AuthError("INVALID_TOKEN", "Invalid or expired password reset token")

    try:
        pw_hash = await hash_password_async(new_password)
    except ValueError as exc:
        raise AuthError("WEAK_PASSWORD", str(exc))

    user = (await db.execute(select(User).where(User.id == user_id, User.is_active.is_(True)))).scalar_one_or_none()
    if user is None:
        raise AuthError("INVALID_TOKEN", "User not found or inactive")

    user.password_hash = pw_hash
    user_session_cls = getattr(models, "UserSession", None)
    if user_session_cls is not None:
        now = datetime.now(UTC)
        await db.execute(
            update(user_session_cls)
            .where(user_session_cls.user_id == user.id, user_session_cls.revoked_at.is_(None))
            .values(revoked_at=now)
        )

    await record_audit_event(
        db,
        action="auth.password_reset_completed",
        actor_id=user.id,
        entity_id=str(user.id),
        ip_address=ip_address,
    )
    await db.commit()
    return True


async def change_password(
    db: AsyncSession,
    *,
    actor: User,
    current_password: str,
    new_password: str,
    ip_address: str | None = None,
) -> bool:
    """Authenticated password change; revokes other active sessions after success."""
    if actor is None or not actor.is_active:
        raise AuthError("UNAUTHENTICATED", "Authentication required")
    if not await verify_password_async(current_password, actor.password_hash):
        raise AuthError("INVALID_CREDENTIALS", "Current password is incorrect")
    try:
        pw_hash = await hash_password_async(new_password)
    except ValueError as exc:
        raise AuthError("WEAK_PASSWORD", str(exc)) from exc
    if current_password == new_password:
        raise AuthError("SAME_PASSWORD", "New password must differ from the current password")

    actor.password_hash = pw_hash
    actor.password_changed_at = datetime.now(UTC)
    user_session_cls = getattr(models, "UserSession", None)
    if user_session_cls is not None:
        now = datetime.now(UTC)
        await db.execute(
            update(user_session_cls)
            .where(user_session_cls.user_id == actor.id, user_session_cls.revoked_at.is_(None))
            .values(revoked_at=now)
        )
    role_val = actor.role.value if hasattr(actor.role, "value") else str(actor.role)
    await record_audit_event(
        db,
        action="auth.password_changed",
        actor_id=actor.id,
        actor_role=role_val,
        entity_id=str(actor.id),
        ip_address=ip_address,
    )
    await db.commit()
    return True


async def update_my_profile(
    db: AsyncSession,
    *,
    actor: User,
    full_name: str,
    ip_address: str | None = None,
) -> User:
    if actor is None or not actor.is_active:
        raise AuthError("UNAUTHENTICATED", "Authentication required")
    cleaned = (full_name or "").strip()
    if len(cleaned) < 2:
        raise AuthError("INVALID_NAME", "Full name must be at least 2 characters")
    before = {"full_name": actor.full_name}
    actor.full_name = cleaned
    role_val = actor.role.value if hasattr(actor.role, "value") else str(actor.role)
    await record_audit_event(
        db,
        action="auth.profile_updated",
        actor_id=actor.id,
        actor_role=role_val,
        entity_id=str(actor.id),
        metadata={"before": before, "after": {"full_name": cleaned}},
        ip_address=ip_address,
    )
    await db.commit()
    await db.refresh(actor)
    return actor


async def verify_contact_otp(
    db: AsyncSession,
    *,
    phone: str,
    code: str,
    ip_address: str | None = None,
) -> dict:
    """Validate a seeded/issued contact OTP and return registration status."""
    cleaned_phone = (phone or "").strip()
    cleaned_code = (code or "").strip()
    if not cleaned_phone or not cleaned_code:
        raise AuthError("BAD_USER_INPUT", "Phone and verification code are required")

    user = (
        await db.execute(select(User).where(User.phone == cleaned_phone, User.deleted_at.is_(None)))
    ).scalar_one_or_none()
    if user is None:
        raise AuthError("NOT_FOUND", "No registration found for that phone number")

    audit_cls = getattr(models, "AuditEvent", None)
    if audit_cls is None:
        raise AuthError("OTP_UNAVAILABLE", "OTP verification is unavailable")

    events = (
        await db.execute(
            select(audit_cls)
            .where(
                audit_cls.action == "auth.contact_otp_issued",
                audit_cls.actor_id == user.id,
            )
            .order_by(audit_cls.occurred_at.desc())
            .limit(5)
        )
    ).scalars().all()
    matched = None
    for event in events:
        state = event.after_state or {}
        if str(state.get("code", "")) == cleaned_code:
            matched = event
            break
    if matched is None:
        raise AuthError("INVALID_OTP", "Verification code is invalid or expired")

    role_val = user.role.value if hasattr(user.role, "value") else str(user.role)
    await record_audit_event(
        db,
        action="auth.contact_otp_verified",
        actor_id=user.id,
        actor_role=role_val,
        entity_id=str(user.id),
        metadata={"phone": cleaned_phone},
        ip_address=ip_address,
    )

    status = "ACTIVE"
    profile = (
        await db.execute(
            select(ShopkeeperProfile).where(
                ShopkeeperProfile.user_id == user.id,
                ShopkeeperProfile.deleted_at.is_(None),
            )
        )
    ).scalar_one_or_none()
    if profile is not None:
        status = profile.verification_status.value if hasattr(profile.verification_status, "value") else str(profile.verification_status)

    await db.commit()
    return {
        "message": "Contact verified",
        "status": status,
        "userId": str(user.id),
    }


async def register_shopkeeper_account(
    db: AsyncSession,
    *,
    full_name: str,
    phone: str,
    password: str,
    shop_name: str,
    shop_address: str,
    email: str | None = None,
    gstin: str | None = None,
    drug_license_no: str | None = None,
    area: str | None = None,
    ip_address: str | None = None,
) -> User:
    if len(phone.strip()) < 10 or not shop_name.strip() or not shop_address.strip():
        raise AuthError("VALIDATION_ERROR", "Valid phone, shop name and address are required")

    try:
        pw_hash = await hash_password_async(password)
    except ValueError as exc:
        raise AuthError("WEAK_PASSWORD", str(exc))

    email_norm = email.strip().lower() if email else None
    existing = await db.execute(
        select(User).where(
            or_(
                User.phone == phone.strip(),
                func.lower(User.email) == (email_norm or ""),
            )
        )
    )
    if existing.scalar_one_or_none():
        raise AuthError("CONFLICT", "An account with this phone or email already exists")

    user = User(
        full_name=full_name.strip(),
        phone=phone.strip(),
        email=email_norm,
        password_hash=pw_hash,
        role=UserRole.SHOPKEEPER,
    )
    db.add(user)
    await db.flush()
    db.add(
        ShopkeeperProfile(
            user_id=user.id,
            shop_name=shop_name.strip(),
            shop_address=shop_address.strip(),
            gstin=gstin,
            drug_license_no=drug_license_no,
            area=area,
            verification_status=ShopkeeperStatus.PENDING,
        )
    )
    await record_audit_event(
        db,
        action="auth.shopkeeper_registered",
        actor_id=user.id,
        entity_type="user",
        entity_id=str(user.id),
        ip_address=ip_address,
    )
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise AuthError("CONFLICT", "Account details already exist")
    return user


async def create_managed_user(
    db: AsyncSession,
    *,
    actor: User,
    full_name: str,
    phone: str,
    password: str,
    role: str,
    email: str | None = None,
    ip_address: str | None = None,
) -> User:
    if not full_name.strip() or len(phone.strip()) < 10:
        raise AuthError("VALIDATION_ERROR", "Valid full_name and phone are required")
    if role not in {r.value for r in UserRole}:
        raise AuthError("VALIDATION_ERROR", f"Invalid internal user role: {role}")

    actor_role = actor.role.value if hasattr(actor.role, "value") else str(actor.role)
    if not can_manage_role(actor_role, role):
        raise PermissionDeniedError(f"Role {actor_role} cannot create users with role {role}")

    try:
        pw_hash = await hash_password_async(password)
    except ValueError as exc:
        raise AuthError("WEAK_PASSWORD", str(exc))

    email_norm = email.strip().lower() if email else None
    user = User(
        full_name=full_name.strip(),
        phone=phone.strip(),
        email=email_norm,
        password_hash=pw_hash,
        role=UserRole(role),
        is_active=True,
    )
    db.add(user)
    await db.flush()
    await record_audit_event(
        db,
        action="user.created",
        actor_id=actor.id,
        actor_role=actor_role,
        entity_type="user",
        entity_id=str(user.id),
        metadata={"role": role},
        ip_address=ip_address,
    )
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise AuthError("CONFLICT", "Account with this phone or email already exists")
    return user


async def update_user_role(
    db: AsyncSession,
    *,
    actor: User,
    target_user_id: UUID,
    new_role: str,
    ip_address: str | None = None,
) -> User:
    if new_role not in {r.value for r in UserRole}:
        raise AuthError("VALIDATION_ERROR", f"Invalid internal user role: {new_role}")

    actor_role = actor.role.value if hasattr(actor.role, "value") else str(actor.role)
    target = (await db.execute(select(User).where(User.id == target_user_id))).scalar_one_or_none()
    if target is None:
        raise AuthError("NOT_FOUND", "Target user not found")

    target_role = target.role.value if hasattr(target.role, "value") else str(target.role)
    if not can_modify_user(actor_role, target_role) or not can_manage_role(actor_role, new_role):
        raise PermissionDeniedError(f"Role {actor_role} cannot modify user role to {new_role}")

    target.role = UserRole(new_role)
    user_session_cls = getattr(models, "UserSession", None)
    if user_session_cls is not None:
        now = datetime.now(UTC)
        await db.execute(
            update(user_session_cls)
            .where(user_session_cls.user_id == target.id, user_session_cls.revoked_at.is_(None))
            .values(revoked_at=now, revoked_reason="role_updated")
        )
    await record_audit_event(
        db,
        action="user.role_updated",
        actor_id=actor.id,
        actor_role=actor_role,
        entity_type="user",
        entity_id=str(target.id),
        metadata={"old_role": target_role, "new_role": new_role},
        ip_address=ip_address,
    )
    await db.commit()
    return target

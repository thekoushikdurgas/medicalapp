from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import Role, require_chemist_access, require_roles
from app.core.security import hash_password_async
from app.db.models import ShopkeeperProfile, ShopkeeperStatus, User, UserRole
from app.services.auth_service import record_audit_event

ZERO = Decimal("0.00")


class ChemistError(Exception):
    """Domain error for chemist onboarding, KYC, and credit governance."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class CreditHeadroom:
    shopkeeper_profile_id: UUID
    user_id: UUID
    credit_limit: Decimal
    outstanding_balance: Decimal
    available_headroom: Decimal
    verification_status: ShopkeeperStatus
    is_serviceable: bool


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


async def register_chemist(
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
    drug_license_expiry: date | None = None,
    fssai_no: str | None = None,
    area: str | None = None,
    city: str = "Durgapur",
    state: str | None = None,
    state_code: str | None = None,
    pincode: str | None = None,
    ip_address: str | None = None,
) -> tuple[User, ShopkeeperProfile]:
    if not full_name.strip() or len(phone.strip()) < 10 or not shop_name.strip() or not shop_address.strip():
        raise ChemistError(
            "VALIDATION_ERROR", "Full name, valid phone, shop name, and shop address are required"
        )
    try:
        pw_hash = await hash_password_async(password)
    except ValueError as exc:
        raise ChemistError("WEAK_PASSWORD", str(exc))

    email_norm = email.strip().lower() if email and email.strip() else None
    dup_filters = [User.phone == phone.strip()]
    if email_norm is not None:
        dup_filters.append(func.lower(User.email) == email_norm)
    existing = (await db.execute(select(User).where(or_(*dup_filters)))).scalar_one_or_none()
    if existing is not None:
        raise ChemistError("CONFLICT", "An account with this phone or email already exists")

    user = User(
        full_name=full_name.strip(),
        phone=phone.strip(),
        email=email_norm,
        password_hash=pw_hash,
        role=UserRole.SHOPKEEPER,
        is_active=True,
    )
    db.add(user)
    await db.flush()

    profile = ShopkeeperProfile(
        user_id=user.id,
        shop_name=shop_name.strip(),
        shop_address=shop_address.strip(),
        gstin=gstin.strip().upper() if gstin and gstin.strip() else None,
        drug_license_no=drug_license_no.strip() if drug_license_no and drug_license_no.strip() else None,
        drug_license_expiry=drug_license_expiry,
        fssai_no=fssai_no.strip() if fssai_no and fssai_no.strip() else None,
        area=area.strip() if area and area.strip() else None,
        city=city.strip() or "Durgapur",
        state=state.strip() if state and state.strip() else None,
        state_code=state_code.strip().upper() if state_code and state_code.strip() else None,
        pincode=pincode.strip() if pincode and pincode.strip() else None,
        credit_limit=ZERO,
        outstanding_balance=ZERO,
        verification_status=ShopkeeperStatus.PENDING,
    )
    db.add(profile)
    await db.flush()

    await record_audit_event(
        db,
        action="chemist.registered",
        actor_id=user.id,
        actor_role=UserRole.SHOPKEEPER.value,
        entity_type="shopkeeper_profile",
        entity_id=str(profile.id),
        metadata={"shop_name": profile.shop_name, "status": profile.verification_status.value},
        ip_address=ip_address,
    )
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise ChemistError("CONFLICT", "Chemist account details already exist")
    return user, profile


async def review_chemist(
    db: AsyncSession,
    *,
    actor,
    shopkeeper_profile_id: UUID,
    approve: bool,
    credit_limit: Decimal | None = None,
    rejection_reason: str | None = None,
    ip_address: str | None = None,
) -> ShopkeeperProfile:
    require_roles(actor, Role.ADMIN, Role.SUPER_ADMIN)
    profile = (
        await db.execute(
            select(ShopkeeperProfile).where(
                ShopkeeperProfile.id == shopkeeper_profile_id,
                ShopkeeperProfile.deleted_at.is_(None),
            )
        )
    ).scalar_one_or_none()
    if profile is None:
        raise ChemistError("NOT_FOUND", "Shopkeeper profile not found")
    if not approve and not (rejection_reason and rejection_reason.strip()):
        raise ChemistError("VALIDATION_ERROR", "Rejection reason is required when rejecting a chemist")
    if credit_limit is not None and credit_limit < ZERO:
        raise ChemistError("VALIDATION_ERROR", "credit_limit cannot be negative")

    now = datetime.now(UTC)
    profile.verification_status = ShopkeeperStatus.APPROVED if approve else ShopkeeperStatus.REJECTED
    profile.verified_by = actor.id
    profile.verified_at = now
    profile.rejection_reason = None if approve else rejection_reason.strip()
    if approve and credit_limit is not None:
        profile.credit_limit = credit_limit

    await record_audit_event(
        db,
        action="chemist.approved" if approve else "chemist.rejected",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="shopkeeper_profile",
        entity_id=str(profile.id),
        metadata={
            "status": profile.verification_status.value,
            "credit_limit": str(profile.credit_limit),
        },
        ip_address=ip_address,
    )
    await db.commit()
    return profile


async def update_credit_limit(
    db: AsyncSession,
    *,
    actor,
    shopkeeper_profile_id: UUID,
    new_credit_limit: Decimal,
    reason: str,
    credit_override_allowed: bool | None = None,
    ip_address: str | None = None,
) -> ShopkeeperProfile:
    require_roles(actor, Role.ADMIN, Role.SUPER_ADMIN)
    if new_credit_limit < ZERO:
        raise ChemistError("VALIDATION_ERROR", "new_credit_limit cannot be negative")
    if not reason or not reason.strip():
        raise ChemistError("VALIDATION_ERROR", "Reason is required when updating credit limit")

    profile = (
        await db.execute(
            select(ShopkeeperProfile).where(
                ShopkeeperProfile.id == shopkeeper_profile_id,
                ShopkeeperProfile.deleted_at.is_(None),
            )
        )
    ).scalar_one_or_none()
    if profile is None:
        raise ChemistError("NOT_FOUND", "Shopkeeper profile not found")

    old_limit = profile.credit_limit
    profile.credit_limit = new_credit_limit
    if credit_override_allowed is not None:
        profile.credit_override_allowed = credit_override_allowed

    await record_audit_event(
        db,
        action="chemist.credit_limit_updated",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="shopkeeper_profile",
        entity_id=str(profile.id),
        metadata={
            "reason": reason.strip(),
            "before": str(old_limit),
            "after": str(new_credit_limit),
        },
        ip_address=ip_address,
    )
    await db.commit()
    return profile


async def get_chemist_profile(
    db: AsyncSession, *, actor, shopkeeper_user_id: UUID
) -> ShopkeeperProfile:
    require_chemist_access(actor, shopkeeper_user_id)
    profile = (
        await db.execute(
            select(ShopkeeperProfile).where(
                ShopkeeperProfile.user_id == shopkeeper_user_id,
                ShopkeeperProfile.deleted_at.is_(None),
            )
        )
    ).scalar_one_or_none()
    if profile is None:
        raise ChemistError("NOT_FOUND", "Shopkeeper profile not found")
    return profile


async def get_credit_headroom(
    db: AsyncSession, *, actor, shopkeeper_user_id: UUID
) -> CreditHeadroom:
    profile = await get_chemist_profile(db, actor=actor, shopkeeper_user_id=shopkeeper_user_id)
    available = max(ZERO, profile.credit_limit - profile.outstanding_balance)
    return CreditHeadroom(
        shopkeeper_profile_id=profile.id,
        user_id=profile.user_id,
        credit_limit=profile.credit_limit,
        outstanding_balance=profile.outstanding_balance,
        available_headroom=available,
        verification_status=profile.verification_status,
        is_serviceable=profile.is_serviceable,
    )

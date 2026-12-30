from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import Role, require_roles, require_supplier_access
from app.db.models import OfferReviewStatus, Supplier, SupplierOffer, SupplierStatus
from app.services.auth_service import record_audit_event


class SupplierError(Exception):
    """Domain error for supplier onboarding and offers."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


async def onboard_supplier(
    db: AsyncSession,
    *,
    code: str,
    business_name: str,
    legal_name: str | None = None,
    contact_name: str | None = None,
    email: str | None = None,
    phone: str | None = None,
    address: str | None = None,
    city: str | None = None,
    state: str | None = None,
    state_code: str | None = None,
    pincode: str | None = None,
    gstin: str | None = None,
    pan: str | None = None,
    drug_license_no: str | None = None,
    drug_license_expiry: date | None = None,
    payment_terms_days: int | None = None,
    actor=None,
    ip_address: str | None = None,
) -> Supplier:
    if not code.strip() or not business_name.strip():
        raise SupplierError("VALIDATION_ERROR", "Supplier code and business_name are required")

    supplier = Supplier(
        code=code.strip().upper(),
        business_name=business_name.strip(),
        legal_name=legal_name.strip() if legal_name else None,
        contact_name=contact_name.strip() if contact_name else None,
        email=email.strip().lower() if email else None,
        phone=phone.strip() if phone else None,
        address=address.strip() if address else None,
        city=city.strip() if city else None,
        state=state.strip() if state else None,
        state_code=state_code.strip().upper() if state_code else None,
        pincode=pincode.strip() if pincode else None,
        gstin=gstin.strip().upper() if gstin else None,
        pan=pan.strip().upper() if pan else None,
        drug_license_no=drug_license_no.strip() if drug_license_no else None,
        drug_license_expiry=drug_license_expiry,
        payment_terms_days=payment_terms_days,
        verification_status=SupplierStatus.PENDING,
        is_active=True,
    )
    db.add(supplier)
    await db.flush()
    await record_audit_event(
        db,
        action="supplier.onboarded",
        actor_id=getattr(actor, "id", None),
        actor_role=_actor_role(actor),
        entity_type="supplier",
        entity_id=str(supplier.id),
        metadata={"code": supplier.code, "business_name": supplier.business_name},
        ip_address=ip_address,
    )
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise SupplierError("CONFLICT", "Supplier with this code already exists")
    return supplier


async def review_supplier(
    db: AsyncSession,
    *,
    actor,
    supplier_id: UUID,
    approve: bool,
    rejection_reason: str | None = None,
    ip_address: str | None = None,
) -> Supplier:
    require_roles(actor, Role.ADMIN, Role.SUPER_ADMIN)
    supplier = (await db.execute(select(Supplier).where(Supplier.id == supplier_id))).scalar_one_or_none()
    if supplier is None:
        raise SupplierError("NOT_FOUND", "Supplier not found")
    if not approve and not (rejection_reason and rejection_reason.strip()):
        raise SupplierError("VALIDATION_ERROR", "Rejection reason is required when rejecting a supplier")

    now = datetime.now(UTC)
    supplier.verification_status = SupplierStatus.APPROVED if approve else SupplierStatus.REJECTED
    supplier.verified_by = actor.id
    supplier.verified_at = now
    supplier.rejection_reason = None if approve else rejection_reason.strip()

    await record_audit_event(
        db,
        action="supplier.approved" if approve else "supplier.rejected",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="supplier",
        entity_id=str(supplier.id),
        metadata={"status": supplier.verification_status.value},
        ip_address=ip_address,
    )
    await db.commit()
    return supplier


async def submit_supplier_offer(
    db: AsyncSession,
    *,
    actor,
    supplier_id: UUID,
    product_id: UUID,
    pack_size: str,
    quoted_rate: Decimal,
    valid_from: date,
    valid_until: date,
    mrp: Decimal | None = None,
    discount_pct: Decimal = Decimal("0.00"),
    min_order_qty: int = 1,
    declared_available_qty: int | None = None,
    lead_time_days: int | None = None,
    supplier_sku_code: str | None = None,
    user_supplier_ids: set[UUID] | None = None,
    ip_address: str | None = None,
) -> SupplierOffer:
    require_supplier_access(actor, supplier_id, user_supplier_ids)

    if quoted_rate < Decimal(0) or min_order_qty < 1:
        raise SupplierError("VALIDATION_ERROR", "quoted_rate must be >= 0 and min_order_qty >= 1")
    if discount_pct < Decimal(0) or discount_pct > Decimal(100):
        raise SupplierError("VALIDATION_ERROR", "discount_pct must be between 0 and 100")
    if valid_until < valid_from:
        raise SupplierError("VALIDATION_ERROR", "valid_until must be on or after valid_from")

    # Supplier offers are commercial quotes only and NEVER create or increment StockBatch.
    offer = SupplierOffer(
        supplier_id=supplier_id,
        product_id=product_id,
        supplier_sku_code=supplier_sku_code.strip() if supplier_sku_code else None,
        pack_size=pack_size.strip(),
        quoted_rate=quoted_rate,
        mrp=mrp,
        discount_pct=discount_pct,
        min_order_qty=min_order_qty,
        declared_available_qty=declared_available_qty,
        lead_time_days=lead_time_days,
        valid_from=valid_from,
        valid_until=valid_until,
        review_status=OfferReviewStatus.SUBMITTED,
    )
    db.add(offer)
    await db.flush()
    await record_audit_event(
        db,
        action="supplier_offer.submitted",
        actor_id=getattr(actor, "id", None),
        actor_role=_actor_role(actor),
        entity_type="supplier_offer",
        entity_id=str(offer.id),
        metadata={"supplier_id": str(supplier_id), "product_id": str(product_id)},
        ip_address=ip_address,
    )
    await db.commit()
    return offer


async def list_supplier_offers(
    db: AsyncSession,
    *,
    actor,
    supplier_id: UUID,
    user_supplier_ids: set[UUID] | None = None,
) -> list[SupplierOffer]:
    require_supplier_access(actor, supplier_id, user_supplier_ids)
    stmt = (
        select(SupplierOffer)
        .where(SupplierOffer.supplier_id == supplier_id)
        .order_by(SupplierOffer.created_at.desc())
    )
    return list((await db.execute(stmt)).scalars().all())

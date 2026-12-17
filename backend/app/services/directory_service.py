"""List/read helpers for staff directories used by stitch-backed screens."""
from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.permissions import PermissionDeniedError, Role, require_roles
from app.db.models import (
    AuditEvent,
    DeliveryAssignment,
    DeliveryStatus,
    Notification,
    Order,
    OrderStatus,
    Payment,
    Product,
    ShopkeeperProfile,
    ShopkeeperStatus,
    StockBatch,
    Supplier,
    SupplierStatus,
    SystemConfig,
    TaxConfiguration,
    User,
    UserRole,
    Warehouse,
)


def _role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else str(role) if role is not None else None


async def list_shopkeepers(
    db: AsyncSession,
    *,
    actor,
    status: str | None = None,
    search: str | None = None,
    limit: int = 50,
) -> list[ShopkeeperProfile]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    stmt = (
        select(ShopkeeperProfile)
        .options(selectinload(ShopkeeperProfile.user))
        .where(ShopkeeperProfile.deleted_at.is_(None))
        .order_by(ShopkeeperProfile.created_at.desc())
        .limit(max(1, min(limit, 100)))
    )
    if status:
        try:
            status_enum = ShopkeeperStatus(status.upper())
        except ValueError as exc:
            raise ValueError(f"Invalid shopkeeper status: {status}") from exc
        stmt = stmt.where(ShopkeeperProfile.verification_status == status_enum)
    if search and search.strip():
        term = f"%{search.strip()}%"
        stmt = stmt.join(User, User.id == ShopkeeperProfile.user_id).where(
            (ShopkeeperProfile.shop_name.ilike(term))
            | (User.full_name.ilike(term))
            | (User.phone.ilike(term))
            | (ShopkeeperProfile.area.ilike(term))
        )
    return list((await db.execute(stmt)).scalars().all())


async def get_shopkeeper(db: AsyncSession, *, actor, shopkeeper_id: UUID) -> ShopkeeperProfile:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE, Role.SHOPKEEPER)
    stmt = (
        select(ShopkeeperProfile)
        .options(selectinload(ShopkeeperProfile.user))
        .where(ShopkeeperProfile.id == shopkeeper_id, ShopkeeperProfile.deleted_at.is_(None))
    )
    profile = (await db.execute(stmt)).scalar_one_or_none()
    if profile is None:
        raise ValueError("Shopkeeper not found")
    role = _role(actor)
    if role == Role.SHOPKEEPER.value and profile.user_id != actor.id:
        raise PermissionDeniedError("Access denied for this chemist resource")
    return profile


async def list_users(
    db: AsyncSession,
    *,
    actor,
    role: str | None = None,
    search: str | None = None,
    limit: int = 50,
) -> list[User]:
    # Warehouse needs DELIVERY rider lookup for assignment (WH-29).
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    stmt = (
        select(User)
        .where(User.deleted_at.is_(None))
        .order_by(User.created_at.desc())
        .limit(max(1, min(limit, 100)))
    )
    actor_role = _role(actor)
    if actor_role == Role.ADMIN.value:
        stmt = stmt.where(User.role != UserRole.SUPER_ADMIN)
    if role:
        try:
            role_enum = UserRole(role.upper())
        except ValueError as exc:
            raise ValueError(f"Invalid role: {role}") from exc
        if actor_role == Role.ADMIN.value and role_enum == UserRole.SUPER_ADMIN:
            raise PermissionDeniedError("Insufficient permissions")
        stmt = stmt.where(User.role == role_enum)
    if search and search.strip():
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            (User.full_name.ilike(term)) | (User.email.ilike(term)) | (User.phone.ilike(term))
        )
    return list((await db.execute(stmt)).scalars().all())


async def get_user(db: AsyncSession, *, actor, user_id: UUID) -> User:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN)
    user = await db.get(User, user_id)
    if user is None or user.deleted_at is not None:
        raise ValueError("User not found")
    if _role(actor) == Role.ADMIN.value and _role(user) == Role.SUPER_ADMIN.value:
        raise PermissionDeniedError("Insufficient permissions")
    return user


async def list_suppliers(
    db: AsyncSession,
    *,
    actor,
    status: str | None = None,
    search: str | None = None,
    limit: int = 50,
) -> list[Supplier]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE, Role.SUPPLIER)
    stmt = select(Supplier).order_by(Supplier.created_at.desc()).limit(max(1, min(limit, 100)))
    role = _role(actor)
    if role == Role.SUPPLIER.value:
        from app.db.models import SupplierUser

        links = (
            await db.execute(select(SupplierUser.supplier_id).where(SupplierUser.user_id == actor.id))
        ).scalars().all()
        if not links:
            return []
        stmt = stmt.where(Supplier.id.in_(list(links)))
    if status:
        try:
            status_enum = SupplierStatus(status.upper())
        except ValueError as exc:
            raise ValueError(f"Invalid supplier status: {status}") from exc
        stmt = stmt.where(Supplier.verification_status == status_enum)
    if search and search.strip():
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            (Supplier.business_name.ilike(term)) | (Supplier.code.ilike(term))
        )
    return list((await db.execute(stmt)).scalars().all())


async def list_stock_batches(
    db: AsyncSession,
    *,
    actor,
    product_id: UUID | None = None,
    include_unallocatable: bool = True,
    limit: int = 100,
) -> list[StockBatch]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    stmt = select(StockBatch).order_by(StockBatch.expiry_date.asc()).limit(max(1, min(limit, 200)))
    if product_id is not None:
        stmt = stmt.where(StockBatch.product_id == product_id)
    if not include_unallocatable:
        stmt = stmt.where(
            StockBatch.is_quarantined.is_(False),
            StockBatch.is_damaged.is_(False),
            StockBatch.is_recalled.is_(False),
            StockBatch.quantity_available > 0,
        )
    return list((await db.execute(stmt)).scalars().all())


async def list_payments(
    db: AsyncSession,
    *,
    actor,
    shopkeeper_profile_id: UUID | None = None,
    limit: int = 50,
) -> list[Payment]:
    role = _role(actor)
    if role == Role.SHOPKEEPER.value:
        own = (
            await db.execute(
                select(ShopkeeperProfile).where(
                    ShopkeeperProfile.user_id == actor.id,
                    ShopkeeperProfile.deleted_at.is_(None),
                )
            )
        ).scalar_one_or_none()
        if own is None:
            return []
        if shopkeeper_profile_id is not None and shopkeeper_profile_id != own.id:
            raise PermissionDeniedError("Cannot view another chemist's payments")
        shopkeeper_profile_id = own.id
    else:
        require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    stmt = select(Payment).order_by(Payment.paid_at.desc()).limit(max(1, min(limit, 100)))
    if shopkeeper_profile_id is not None:
        stmt = stmt.where(Payment.shopkeeper_profile_id == shopkeeper_profile_id)
    return list((await db.execute(stmt)).scalars().all())


async def list_customer_outstanding(
    db: AsyncSession,
    *,
    actor,
    limit: int = 50,
) -> list[ShopkeeperProfile]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    stmt = (
        select(ShopkeeperProfile)
        .options(selectinload(ShopkeeperProfile.user))
        .where(
            ShopkeeperProfile.deleted_at.is_(None),
            ShopkeeperProfile.outstanding_balance > Decimal("0.00"),
        )
        .order_by(ShopkeeperProfile.outstanding_balance.desc())
        .limit(max(1, min(limit, 100)))
    )
    return list((await db.execute(stmt)).scalars().all())


async def list_deliveries_for_staff(
    db: AsyncSession,
    *,
    actor,
    status: str | None = None,
    limit: int = 50,
) -> list[DeliveryAssignment]:
    role = _role(actor)
    if role == Role.DELIVERY.value:
        stmt = (
            select(DeliveryAssignment)
            .where(DeliveryAssignment.delivery_boy_id == actor.id)
            .order_by(DeliveryAssignment.assigned_at.desc())
            .limit(max(1, min(limit, 100)))
        )
    else:
        require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
        stmt = (
            select(DeliveryAssignment)
            .order_by(DeliveryAssignment.assigned_at.desc())
            .limit(max(1, min(limit, 100)))
        )
    if status:
        try:
            status_enum = DeliveryStatus(status.upper())
        except ValueError as exc:
            raise ValueError(f"Invalid delivery status: {status}") from exc
        stmt = stmt.where(DeliveryAssignment.status == status_enum)
    return list((await db.execute(stmt)).scalars().all())


async def get_product(db: AsyncSession, *, actor, product_id: UUID) -> Product:
    if actor is None:
        raise PermissionDeniedError("Authentication required")
    product = await db.get(Product, product_id)
    if product is None or not product.is_active:
        raise ValueError("Product not found")
    return product


async def operations_dashboard_counts(db: AsyncSession, *, actor) -> dict:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)

    pending_orders = (
        await db.execute(
            select(Order).where(
                Order.status.in_(
                    [
                        OrderStatus.PLACED,
                        OrderStatus.CONFIRMED,
                        OrderStatus.PICKING,
                    ]
                )
            )
        )
    ).scalars().all()
    pending_chemists = (
        await db.execute(
            select(ShopkeeperProfile).where(
                ShopkeeperProfile.verification_status == ShopkeeperStatus.PENDING,
                ShopkeeperProfile.deleted_at.is_(None),
            )
        )
    ).scalars().all()
    open_deliveries = (
        await db.execute(
            select(DeliveryAssignment).where(
                DeliveryAssignment.status.in_(
                    [
                        DeliveryStatus.ASSIGNED,
                        DeliveryStatus.PICKED_UP,
                        DeliveryStatus.IN_TRANSIT,
                    ]
                )
            )
        )
    ).scalars().all()
    credit_exceptions = (
        await db.execute(
            select(ShopkeeperProfile).where(
                ShopkeeperProfile.deleted_at.is_(None),
                ShopkeeperProfile.credit_limit > 0,
                ShopkeeperProfile.outstanding_balance
                >= ShopkeeperProfile.credit_limit * Decimal("0.85"),
            )
        )
    ).scalars().all()
    return {
        "pendingOrders": len(pending_orders),
        "pendingChemists": len(pending_chemists),
        "openDeliveries": len(open_deliveries),
        "creditExceptions": len(credit_exceptions),
    }


async def list_activity_events(
    db: AsyncSession,
    *,
    actor,
    limit: int = 50,
) -> list[AuditEvent]:
    """Staff see recent audit events; other roles see only their own actor_id events."""
    if actor is None:
        raise PermissionDeniedError("Authentication required")
    role = _role(actor)
    stmt = select(AuditEvent).order_by(AuditEvent.occurred_at.desc()).limit(max(1, min(limit, 100)))
    if role not in {Role.SUPER_ADMIN.value, Role.ADMIN.value, Role.WAREHOUSE.value}:
        stmt = stmt.where(AuditEvent.actor_id == actor.id)
    return list((await db.execute(stmt)).scalars().all())


async def get_notification(
    db: AsyncSession,
    *,
    actor,
    notification_id: UUID,
) -> Notification:
    if actor is None:
        raise PermissionDeniedError("Authentication required")
    row = await db.get(Notification, notification_id)
    if row is None:
        raise ValueError("Notification not found")
    if row.recipient_user_id != actor.id and _role(actor) not in {
        Role.SUPER_ADMIN.value,
        Role.ADMIN.value,
    }:
        raise PermissionDeniedError("Cannot view another user's notification")
    return row


async def list_warehouses(db: AsyncSession, *, actor, limit: int = 50) -> list[Warehouse]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    stmt = select(Warehouse).order_by(Warehouse.code.asc()).limit(max(1, min(limit, 100)))
    return list((await db.execute(stmt)).scalars().all())


async def list_tax_configurations(
    db: AsyncSession, *, actor, limit: int = 50
) -> list[TaxConfiguration]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN)
    stmt = (
        select(TaxConfiguration)
        .order_by(TaxConfiguration.effective_from.desc())
        .limit(max(1, min(limit, 100)))
    )
    return list((await db.execute(stmt)).scalars().all())


async def list_system_configs(db: AsyncSession, *, actor, limit: int = 50) -> list[SystemConfig]:
    require_roles(actor, Role.SUPER_ADMIN)
    stmt = select(SystemConfig).order_by(SystemConfig.config_key.asc()).limit(max(1, min(limit, 100)))
    return list((await db.execute(stmt)).scalars().all())

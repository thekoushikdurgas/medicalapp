import hashlib
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import Role, require_chemist_access, require_roles
from app.db.models import (
    ActorType,
    AllocationStatus,
    IdempotencyKey,
    IdempotencyStatus,
    Order,
    OrderAllocation,
    OrderItem,
    OrderStatus,
    OrderStatusHistory,
    ShopkeeperProfile,
    ShopkeeperStatus,
    User,
)
from app.services.auth_service import record_audit_event
from app.services.inventory_service import BatchAllocation, release_batch_allocations
from app.services.pricing_service import resolve_product_pricing
from app.utils.gst import money

ZERO = Decimal("0.00")

ALLOWED_ORDER_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.DRAFT: {OrderStatus.PLACED, OrderStatus.CANCELLED},
    OrderStatus.PLACED: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
    OrderStatus.CONFIRMED: {OrderStatus.PICKING, OrderStatus.CANCELLED},
    OrderStatus.PICKING: {OrderStatus.PACKED, OrderStatus.CANCELLED},
    OrderStatus.PACKED: {OrderStatus.DISPATCHED, OrderStatus.CANCELLED},
    OrderStatus.DISPATCHED: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}


class ShopkeeperNotApprovedError(Exception):
    pass


class CreditLimitExceededError(Exception):
    pass


class OrderError(Exception):
    """Domain error for order placement and lifecycle transitions."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class OrderLineInput:
    product_id: UUID
    quantity: int


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


def validate_order_eligibility(profile: ShopkeeperProfile, order_total: Decimal) -> None:
    if profile.verification_status != ShopkeeperStatus.APPROVED:
        raise ShopkeeperNotApprovedError("Shopkeeper account must be approved before ordering")
    if order_total <= Decimal(0):
        raise ValueError("Order total must be positive")
    if profile.outstanding_balance + order_total > profile.credit_limit:
        raise CreditLimitExceededError("Order exceeds the approved credit limit")


def _request_hash(items: list[OrderLineInput], remarks: str | None) -> str:
    canonical = "|".join(f"{line.product_id}:{line.quantity}" for line in items) + f"|{remarks or ''}"
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


async def place_order(
    db: AsyncSession,
    *,
    actor,
    items: list[OrderLineInput],
    idempotency_key: str,
    remarks: str | None = None,
    warehouse_id: UUID | None = None,
    is_inter_state: bool = False,
    ip_address: str | None = None,
) -> Order:
    require_roles(actor, Role.SHOPKEEPER)
    if not idempotency_key or not idempotency_key.strip():
        raise OrderError("VALIDATION_ERROR", "idempotency_key is required")
    if not items:
        raise OrderError("VALIDATION_ERROR", "Order must contain at least one item")
    for line in items:
        if line.quantity <= 0:
            raise OrderError("VALIDATION_ERROR", "Order item quantity must be positive")

    clean_key = idempotency_key.strip()
    existing_idem = (
        await db.execute(
            select(IdempotencyKey).where(
                IdempotencyKey.actor_id == actor.id,
                IdempotencyKey.operation == "order.place",
                IdempotencyKey.key == clean_key,
            )
        )
    ).scalar_one_or_none()
    if existing_idem is not None and existing_idem.resource_id is not None:
        existing_order = (
            await db.execute(select(Order).where(Order.id == existing_idem.resource_id))
        ).scalar_one_or_none()
        if existing_order is not None:
            return existing_order

    user = (
        await db.execute(select(User).where(User.id == actor.id, User.is_active.is_(True)))
    ).scalar_one_or_none()
    if user is None:
        raise OrderError("UNAUTHORIZED", "Active shopkeeper user not found")

    profile = (
        await db.execute(
            select(ShopkeeperProfile)
            .where(ShopkeeperProfile.user_id == actor.id, ShopkeeperProfile.deleted_at.is_(None))
            .with_for_update()
        )
    ).scalar_one_or_none()
    if profile is None:
        raise OrderError("NOT_FOUND", "Shopkeeper profile not found")
    if not profile.is_serviceable:
        raise OrderError("FORBIDDEN", "Shopkeeper account is not currently serviceable")

    total_amount = ZERO
    discount_amount = ZERO
    gst_amount = ZERO
    net_amount = ZERO
    order_items: list[OrderItem] = []

    for line in items:
        pricing = await resolve_product_pricing(
            db,
            actor=actor,
            product_id=line.product_id,
            quantity=line.quantity,
            shopkeeper_profile_id=profile.id,
            customer_tier=profile.customer_tier,
            is_inter_state=is_inter_state,
        )
        total_amount = money(total_amount + pricing.gross_amount)
        discount_amount = money(discount_amount + pricing.total_discount)
        gst_amount = money(gst_amount + pricing.total_tax)
        net_amount = money(net_amount + pricing.line_total)
        order_items.append(
            OrderItem(
                product_id=line.product_id,
                quantity=line.quantity,
                free_quantity=pricing.free_qty,
                unit_rate=pricing.chemist_visible_price,
                discount_pct=pricing.dis1_pct,
                discount2_pct=pricing.dis2_pct,
                tax_rate_cgst=pricing.cgst_pct,
                tax_rate_sgst=pricing.sgst_pct,
                tax_rate_igst=pricing.igst_pct,
                taxable_value=pricing.taxable_value,
                cgst_amount=pricing.cgst_amount,
                sgst_amount=pricing.sgst_amount,
                igst_amount=pricing.igst_amount,
                line_total=pricing.line_total,
            )
        )

    validate_order_eligibility(profile, net_amount)

    now = datetime.now(UTC)
    order = Order(
        order_number=f"ORD-{now.strftime('%Y%m%d')}-{uuid4().hex[:6].upper()}",
        shopkeeper_id=actor.id,
        shopkeeper_profile_id=profile.id,
        warehouse_id=warehouse_id,
        status=OrderStatus.PLACED,
        remarks=remarks.strip() if remarks and remarks.strip() else None,
        total_amount=total_amount,
        discount_amount=discount_amount,
        gst_amount=gst_amount,
        net_amount=net_amount,
        idempotency_key=clean_key,
        placed_at=now,
    )
    db.add(order)
    await db.flush()

    for oi in order_items:
        oi.order_id = order.id
        db.add(oi)

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=None,
            to_status=OrderStatus.PLACED,
            changed_by=actor.id,
            reason="Order submitted",
        )
    )
    db.add(
        IdempotencyKey(
            key=clean_key,
            actor_type=ActorType.INTERNAL_USER,
            actor_id=actor.id,
            operation="order.place",
            request_hash=_request_hash(items, remarks),
            status=IdempotencyStatus.COMPLETED,
            resource_type="order",
            resource_id=order.id,
        )
    )
    await record_audit_event(
        db,
        action="order.placed",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="order",
        entity_id=str(order.id),
        metadata={"order_number": order.order_number, "net_amount": str(order.net_amount)},
        ip_address=ip_address,
    )
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise OrderError("CONFLICT", "Duplicate order submission")
    return order


async def transition_order_status(
    db: AsyncSession,
    *,
    actor,
    order_id: UUID,
    to_status: OrderStatus,
    reason: str | None = None,
    ip_address: str | None = None,
) -> Order:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE, Role.SHOPKEEPER)
    order = (
        await db.execute(select(Order).where(Order.id == order_id).with_for_update())
    ).scalar_one_or_none()
    if order is None:
        raise OrderError("NOT_FOUND", "Order not found")

    if _actor_role(actor) == Role.SHOPKEEPER.value:
        require_chemist_access(actor, order.shopkeeper_id)
        if to_status != OrderStatus.CANCELLED or order.status not in {
            OrderStatus.DRAFT,
            OrderStatus.PLACED,
        }:
            raise OrderError(
                "FORBIDDEN", "Shopkeepers may only cancel orders before warehouse confirmation"
            )

    if to_status not in ALLOWED_ORDER_TRANSITIONS.get(order.status, set()):
        raise OrderError(
            "INVALID_TRANSITION",
            f"Cannot transition order from {order.status.value} to {to_status.value}",
        )

    now = datetime.now(UTC)
    from_status = order.status
    order.status = to_status

    if to_status == OrderStatus.CONFIRMED:
        order.confirmed_by = actor.id
        order.confirmed_at = now
    elif to_status == OrderStatus.PACKED:
        order.packed_at = now
    elif to_status == OrderStatus.DISPATCHED:
        order.dispatched_at = now
    elif to_status == OrderStatus.DELIVERED:
        order.delivered_at = now
    elif to_status == OrderStatus.CANCELLED:
        order.cancelled_at = now
        order.cancellation_reason = reason.strip() if reason and reason.strip() else "cancelled"
        allocs = list(
            (
                await db.execute(
                    select(OrderAllocation)
                    .join(OrderItem, OrderItem.id == OrderAllocation.order_item_id)
                    .where(
                        OrderItem.order_id == order.id,
                        OrderAllocation.status == AllocationStatus.RESERVED,
                    )
                )
            )
            .scalars()
            .all()
        )
        if allocs:
            batch_allocs = [
                BatchAllocation(
                    stock_batch_id=a.stock_batch_id,
                    batch_number="",
                    expiry_date=now.date(),
                    quantity=a.quantity,
                )
                for a in allocs
            ]
            await release_batch_allocations(
                db,
                allocations=batch_allocs,
                actor_id=actor.id,
                reason=order.cancellation_reason,
            )
            for alloc in allocs:
                alloc.status = AllocationStatus.RELEASED
                alloc.released_at = now
                alloc.released_by = actor.id

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=from_status,
            to_status=to_status,
            changed_by=actor.id,
            reason=reason.strip() if reason and reason.strip() else None,
        )
    )
    await record_audit_event(
        db,
        action="order.status_changed",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="order",
        entity_id=str(order.id),
        metadata={
            "from_status": from_status.value,
            "to_status": to_status.value,
            "reason": reason,
        },
        ip_address=ip_address,
    )
    await db.commit()
    return order


async def get_order(db: AsyncSession, *, actor, order_id: UUID) -> Order:
    order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if order is None:
        raise OrderError("NOT_FOUND", "Order not found")
    require_chemist_access(actor, order.shopkeeper_id)
    return order


async def list_orders(
    db: AsyncSession,
    *,
    actor,
    shopkeeper_id: UUID | None = None,
    status: OrderStatus | None = None,
    page: int = 1,
    per_page: int = 20,
) -> list[Order]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE, Role.SHOPKEEPER)
    if page < 1 or per_page < 1 or per_page > 100:
        raise OrderError("VALIDATION_ERROR", "Pagination requires page >= 1 and 1 <= per_page <= 100")

    stmt = select(Order)
    if _actor_role(actor) == Role.SHOPKEEPER.value:
        stmt = stmt.where(Order.shopkeeper_id == actor.id)
    elif shopkeeper_id is not None:
        stmt = stmt.where(Order.shopkeeper_id == shopkeeper_id)
    if status is not None:
        stmt = stmt.where(Order.status == status)
    stmt = stmt.order_by(Order.placed_at.desc()).offset((page - 1) * per_page).limit(per_page)
    return list((await db.execute(stmt)).scalars().all())

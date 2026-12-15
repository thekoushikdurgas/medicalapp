from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import Role, require_roles
from app.db.models import BatchQualityStatus, Product, StockBatch, StockMovement
from app.services.auth_service import record_audit_event


class InsufficientStockError(Exception):
    pass


class InventoryError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class BatchAllocation:
    stock_batch_id: UUID
    batch_number: str
    expiry_date: date
    quantity: int


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


async def allocate_fefo(
    db: AsyncSession,
    product_id: UUID,
    requested_quantity: int,
    *,
    warehouse_id: UUID | None = None,
    today: date | None = None,
) -> list[BatchAllocation]:
    """Reserve valid stock in FEFO order. Caller owns transaction/commit."""
    if requested_quantity <= 0:
        raise ValueError("Requested quantity must be positive")
    current_date = today or date.today()
    stmt = (
        select(StockBatch)
        .join(Product, Product.id == StockBatch.product_id)
        .where(
            StockBatch.product_id == product_id,
            Product.is_active.is_(True),
            Product.deleted_at.is_(None),
            StockBatch.expiry_date > current_date,
            StockBatch.quantity_available > 0,
            StockBatch.is_quarantined.is_(False),
            StockBatch.is_recalled.is_(False),
            StockBatch.is_damaged.is_(False),
            StockBatch.quality_status == BatchQualityStatus.ACCEPTED,
        )
        .order_by(StockBatch.expiry_date.asc(), StockBatch.received_at.asc())
        .with_for_update()
    )
    if warehouse_id is not None:
        stmt = stmt.where(StockBatch.warehouse_id == warehouse_id)

    batches = (await db.execute(stmt)).scalars().all()
    available_total = sum(batch.quantity_available for batch in batches)
    if available_total < requested_quantity:
        raise InsufficientStockError(
            f"Insufficient available stock for product {product_id}; available {available_total}, requested {requested_quantity}"
        )

    remaining = requested_quantity
    allocations: list[BatchAllocation] = []
    for batch in batches:
        if remaining == 0:
            break
        take = min(batch.quantity_available, remaining)
        batch.quantity_available -= take
        batch.quantity_reserved += take
        allocations.append(BatchAllocation(batch.id, batch.batch_number, batch.expiry_date, take))
        remaining -= take
    if remaining:
        raise InsufficientStockError(f"Insufficient available stock for product {product_id}; short by {remaining}")
    return allocations


async def allocate_order_fefo(
    db: AsyncSession,
    *,
    order_items: list[tuple[UUID, int]],
    warehouse_id: UUID | None = None,
    today: date | None = None,
) -> dict[UUID, list[BatchAllocation]]:
    """Allocate multiple products in sorted product_id order to prevent deadlocks."""
    result: dict[UUID, list[BatchAllocation]] = {}
    for product_id, qty in sorted(order_items, key=lambda item: str(item[0])):
        result[product_id] = await allocate_fefo(
            db,
            product_id,
            qty,
            warehouse_id=warehouse_id,
            today=today,
        )
    return result


async def release_batch_allocations(
    db: AsyncSession,
    *,
    allocations: list[BatchAllocation],
    actor_id: UUID | None = None,
    reason: str = "order_cancelled",
) -> None:
    """Release reserved stock back to available on cancellation or reservation expiry."""
    for alloc in allocations:
        batch = (
            await db.execute(select(StockBatch).where(StockBatch.id == alloc.stock_batch_id).with_for_update())
        ).scalar_one_or_none()
        if batch is None:
            continue
        before = batch.quantity_available
        batch.quantity_available += alloc.quantity
        batch.quantity_reserved = max(0, batch.quantity_reserved - alloc.quantity)
        db.add(
            StockMovement(
                stock_batch_id=batch.id,
                warehouse_id=batch.warehouse_id,
                movement_type="RESERVATION_RELEASE",
                quantity_delta=alloc.quantity,
                before_qty=before,
                after_qty=batch.quantity_available,
                reason=reason,
                created_by=actor_id,
            )
        )


async def _get_batch_for_update(db: AsyncSession, batch_id: UUID) -> StockBatch:
    batch = (
        await db.execute(select(StockBatch).where(StockBatch.id == batch_id).with_for_update())
    ).scalar_one_or_none()
    if batch is None:
        raise InventoryError("NOT_FOUND", "Stock batch not found")
    return batch


async def adjust_stock(
    db: AsyncSession,
    *,
    actor,
    batch_id: UUID,
    quantity_delta: int,
    reason: str,
    ip_address: str | None = None,
) -> StockBatch:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if quantity_delta == 0 or not reason.strip():
        raise InventoryError("VALIDATION_ERROR", "Non-zero quantity_delta and reason are required")
    batch = await _get_batch_for_update(db, batch_id)
    after = batch.quantity_available + quantity_delta
    if after < 0:
        raise InventoryError("VALIDATION_ERROR", "Adjustment would result in negative available stock")
    before = batch.quantity_available
    batch.quantity_available = after
    db.add(
        StockMovement(
            stock_batch_id=batch.id,
            warehouse_id=batch.warehouse_id,
            movement_type="ADJUSTMENT",
            quantity_delta=quantity_delta,
            before_qty=before,
            after_qty=after,
            reason=reason.strip(),
            created_by=actor.id,
        )
    )
    await record_audit_event(
        db,
        action="inventory.adjusted",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="stock_batch",
        entity_id=str(batch.id),
        metadata={"delta": quantity_delta, "reason": reason.strip()},
        ip_address=ip_address,
    )
    await db.commit()
    return batch


async def record_damage(
    db: AsyncSession,
    *,
    actor,
    batch_id: UUID,
    damaged_qty: int,
    reason: str,
    ip_address: str | None = None,
) -> StockBatch:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if damaged_qty <= 0 or not reason.strip():
        raise InventoryError("VALIDATION_ERROR", "Positive damaged_qty and reason are required")
    batch = await _get_batch_for_update(db, batch_id)
    if damaged_qty > batch.quantity_available:
        raise InventoryError("VALIDATION_ERROR", "damaged_qty exceeds available quantity")
    before = batch.quantity_available
    batch.quantity_available -= damaged_qty
    batch.quantity_damaged = (batch.quantity_damaged or 0) + damaged_qty
    if batch.quantity_available == 0:
        batch.is_damaged = True
        batch.quality_status = BatchQualityStatus.DAMAGED
    db.add(
        StockMovement(
            stock_batch_id=batch.id,
            warehouse_id=batch.warehouse_id,
            movement_type="DAMAGE",
            quantity_delta=-damaged_qty,
            before_qty=before,
            after_qty=batch.quantity_available,
            reason=reason.strip(),
            created_by=actor.id,
        )
    )
    await record_audit_event(
        db,
        action="inventory.damage_recorded",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="stock_batch",
        entity_id=str(batch.id),
        metadata={"damaged_qty": damaged_qty, "reason": reason.strip()},
        ip_address=ip_address,
    )
    await db.commit()
    return batch


async def quarantine_batch(
    db: AsyncSession,
    *,
    actor,
    batch_id: UUID,
    quarantine: bool,
    reason: str,
    ip_address: str | None = None,
) -> StockBatch:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if not reason.strip():
        raise InventoryError("VALIDATION_ERROR", "Reason is required")
    batch = await _get_batch_for_update(db, batch_id)
    if not quarantine and batch.is_recalled:
        raise InventoryError("VALIDATION_ERROR", "Cannot release a recalled batch from quarantine")
    batch.is_quarantined = quarantine
    if quarantine:
        batch.quality_status = BatchQualityStatus.QUARANTINED
    elif batch.is_damaged:
        batch.quality_status = BatchQualityStatus.DAMAGED
    else:
        batch.quality_status = BatchQualityStatus.ACCEPTED
    await record_audit_event(
        db,
        action="inventory.quarantined" if quarantine else "inventory.quarantine_released",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="stock_batch",
        entity_id=str(batch.id),
        metadata={"reason": reason.strip()},
        ip_address=ip_address,
    )
    await db.commit()
    return batch


async def recall_batch(
    db: AsyncSession,
    *,
    actor,
    batch_id: UUID,
    reason: str,
    ip_address: str | None = None,
) -> StockBatch:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if not reason.strip():
        raise InventoryError("VALIDATION_ERROR", "Reason is required")
    batch = await _get_batch_for_update(db, batch_id)
    batch.is_recalled = True
    batch.quality_status = BatchQualityStatus.RECALLED
    await record_audit_event(
        db,
        action="inventory.recalled",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="stock_batch",
        entity_id=str(batch.id),
        metadata={"reason": reason.strip()},
        ip_address=ip_address,
    )
    await db.commit()
    return batch


async def transfer_stock(
    db: AsyncSession,
    *,
    actor,
    source_batch_id: UUID,
    target_warehouse_id: UUID,
    quantity: int,
    reason: str,
    ip_address: str | None = None,
) -> StockBatch:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if quantity <= 0 or not reason.strip():
        raise InventoryError("VALIDATION_ERROR", "Positive quantity and reason are required")
    src = await _get_batch_for_update(db, source_batch_id)
    if target_warehouse_id == src.warehouse_id:
        raise InventoryError("VALIDATION_ERROR", "Target warehouse must differ from source warehouse")
    if (
        src.is_quarantined
        or src.is_recalled
        or src.is_damaged
        or src.quality_status != BatchQualityStatus.ACCEPTED
        or src.expiry_date <= date.today()
    ):
        raise InventoryError("VALIDATION_ERROR", "Cannot transfer quarantined, recalled, damaged, or expired stock")
    if src.quantity_available < quantity:
        raise InventoryError("VALIDATION_ERROR", "Insufficient available quantity for transfer")

    before = src.quantity_available
    src.quantity_available -= quantity
    target_id = uuid4()
    target = StockBatch(
        id=target_id,
        product_id=src.product_id,
        warehouse_id=target_warehouse_id,
        batch_number=src.batch_number,
        expiry_date=src.expiry_date,
        purchase_rate=src.purchase_rate,
        mrp=src.mrp,
        quantity_received=quantity,
        quantity_available=quantity,
        quality_status=BatchQualityStatus.ACCEPTED,
        received_at=datetime.now(UTC),
    )
    db.add(target)
    db.add(
        StockMovement(
            stock_batch_id=src.id,
            warehouse_id=src.warehouse_id,
            movement_type="TRANSFER_OUT",
            quantity_delta=-quantity,
            before_qty=before,
            after_qty=src.quantity_available,
            reason=reason.strip(),
            created_by=actor.id,
        )
    )
    db.add(
        StockMovement(
            stock_batch_id=target_id,
            warehouse_id=target_warehouse_id,
            movement_type="TRANSFER_IN",
            quantity_delta=quantity,
            before_qty=0,
            after_qty=quantity,
            reason=reason.strip(),
            created_by=actor.id,
        )
    )
    await record_audit_event(
        db,
        action="inventory.transferred",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="stock_batch",
        entity_id=str(src.id),
        metadata={"target_warehouse_id": str(target_warehouse_id), "quantity": quantity},
        ip_address=ip_address,
    )
    await db.commit()
    return target


async def get_expiry_alerts(db: AsyncSession, *, actor, days_ahead: int = 90) -> list[StockBatch]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if days_ahead < 0:
        raise InventoryError("VALIDATION_ERROR", "days_ahead must be non-negative")
    cutoff = date.today() + timedelta(days=days_ahead)
    stmt = (
        select(StockBatch)
        .where(StockBatch.quantity_available > 0, StockBatch.expiry_date <= cutoff)
        .order_by(StockBatch.expiry_date.asc())
    )
    return list((await db.execute(stmt)).scalars().all())


async def get_low_stock_alerts(db: AsyncSession, *, actor, threshold: int = 20) -> list[StockBatch]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if threshold < 0:
        raise InventoryError("VALIDATION_ERROR", "threshold must be non-negative")
    stmt = (
        select(StockBatch)
        .where(
            StockBatch.quantity_available <= threshold,
            StockBatch.is_quarantined.is_(False),
            StockBatch.is_recalled.is_(False),
        )
        .order_by(StockBatch.quantity_available.asc())
    )
    return list((await db.execute(stmt)).scalars().all())

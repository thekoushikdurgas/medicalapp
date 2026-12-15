from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import Role, require_roles
from app.db.models import (
    AllocationStatus,
    ChallanItem,
    ChallanStatus,
    DeliveryChallan,
    Order,
    OrderAllocation,
    OrderItem,
    OrderStatus,
    OrderStatusHistory,
)
from app.services.auth_service import record_audit_event
from app.services.inventory_service import allocate_order_fefo


class WarehouseError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


async def get_warehouse_queue(
    db: AsyncSession,
    *,
    actor,
    status: OrderStatus | None = None,
) -> list[Order]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    stmt = select(Order).order_by(Order.placed_at.asc())
    if status is not None:
        stmt = stmt.where(Order.status == status)
    else:
        stmt = stmt.where(
            Order.status.in_(
                [OrderStatus.PLACED, OrderStatus.CONFIRMED, OrderStatus.PICKING, OrderStatus.PACKED]
            )
        )
    return list((await db.execute(stmt)).scalars().all())


async def confirm_order_and_allocate(
    db: AsyncSession,
    *,
    actor,
    order_id: UUID,
    warehouse_id: UUID | None = None,
    ip_address: str | None = None,
) -> Order:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    order = (await db.execute(select(Order).where(Order.id == order_id).with_for_update())).scalar_one_or_none()
    if order is None:
        raise WarehouseError("NOT_FOUND", "Order not found")
    if order.status != OrderStatus.PLACED:
        raise WarehouseError("INVALID_STATE", f"Cannot confirm order in status {order.status.value}")

    items = list((await db.execute(select(OrderItem).where(OrderItem.order_id == order.id))).scalars().all())
    if not items:
        raise WarehouseError("VALIDATION_ERROR", "Order has no items")

    alloc_map = await allocate_order_fefo(
        db,
        order_items=[(item.product_id, item.quantity) for item in items],
        warehouse_id=warehouse_id or order.warehouse_id,
    )
    for item in items:
        for alloc in alloc_map.get(item.product_id, []):
            db.add(
                OrderAllocation(
                    order_item_id=item.id,
                    stock_batch_id=alloc.stock_batch_id,
                    quantity=alloc.quantity,
                    status=AllocationStatus.RESERVED,
                )
            )

    now = datetime.now(UTC)
    prev = order.status
    order.status = OrderStatus.CONFIRMED
    order.confirmed_by = actor.id
    order.confirmed_at = now
    if warehouse_id is not None:
        order.warehouse_id = warehouse_id

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=prev,
            to_status=OrderStatus.CONFIRMED,
            changed_by=actor.id,
            reason="warehouse_confirmed_fefo_allocated",
        )
    )
    await record_audit_event(
        db,
        action="warehouse.order_confirmed",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="order",
        entity_id=str(order.id),
        ip_address=ip_address,
    )
    await db.commit()
    return order


async def verify_picking(
    db: AsyncSession,
    *,
    actor,
    order_id: UUID,
    picked_items: list[dict],
    ip_address: str | None = None,
) -> Order:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    order = (await db.execute(select(Order).where(Order.id == order_id).with_for_update())).scalar_one_or_none()
    if order is None:
        raise WarehouseError("NOT_FOUND", "Order not found")
    if order.status not in (OrderStatus.CONFIRMED, OrderStatus.PICKING):
        raise WarehouseError("INVALID_STATE", f"Cannot pick order in status {order.status.value}")

    items = list((await db.execute(select(OrderItem).where(OrderItem.order_id == order.id))).scalars().all())
    item_by_id = {item.id: item for item in items}

    for entry in picked_items:
        item_id = entry["order_item_id"]
        picked_qty = int(entry["picked_quantity"])
        short_reason = entry.get("short_pick_reason")
        item = item_by_id.get(item_id)
        if item is None:
            raise WarehouseError("VALIDATION_ERROR", f"OrderItem {item_id} not found on order")
        if picked_qty < 0 or picked_qty > item.quantity:
            raise WarehouseError("VALIDATION_ERROR", "picked_quantity must be between 0 and ordered quantity")
        if picked_qty < item.quantity and not (short_reason and str(short_reason).strip()):
            raise WarehouseError("VALIDATION_ERROR", "short_pick_reason is required when picked_quantity < quantity")
        item.picked_quantity = picked_qty
        item.short_pick_reason = str(short_reason).strip() if short_reason else None

    allocs = list(
        (
            await db.execute(
                select(OrderAllocation).where(
                    OrderAllocation.order_item_id.in_(list(item_by_id.keys())),
                    OrderAllocation.status == AllocationStatus.RESERVED,
                )
            )
        )
        .scalars()
        .all()
    )
    for alloc in allocs:
        alloc.status = AllocationStatus.PICKED

    prev = order.status
    order.status = OrderStatus.PICKING
    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=prev,
            to_status=OrderStatus.PICKING,
            changed_by=actor.id,
            reason="picking_verified",
        )
    )
    await record_audit_event(
        db,
        action="warehouse.picking_verified",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="order",
        entity_id=str(order.id),
        ip_address=ip_address,
    )
    await db.commit()
    return order


async def pack_order(
    db: AsyncSession,
    *,
    actor,
    order_id: UUID,
    total_cartons: int = 1,
    ip_address: str | None = None,
) -> Order:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if total_cartons < 1:
        raise WarehouseError("VALIDATION_ERROR", "total_cartons must be at least 1")
    order = (await db.execute(select(Order).where(Order.id == order_id).with_for_update())).scalar_one_or_none()
    if order is None:
        raise WarehouseError("NOT_FOUND", "Order not found")
    if order.status != OrderStatus.PICKING:
        raise WarehouseError("INVALID_STATE", f"Cannot pack order in status {order.status.value}")

    items = list((await db.execute(select(OrderItem).where(OrderItem.order_id == order.id))).scalars().all())
    for item in items:
        if item.picked_quantity == 0 and not item.short_pick_reason:
            raise WarehouseError("VALIDATION_ERROR", "Cannot mark PACKED until picking checks are complete for all items")

    now = datetime.now(UTC)
    prev = order.status
    order.status = OrderStatus.PACKED
    order.packed_at = now
    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=prev,
            to_status=OrderStatus.PACKED,
            changed_by=actor.id,
            reason=f"packed_cartons_{total_cartons}",
        )
    )
    await record_audit_event(
        db,
        action="warehouse.order_packed",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="order",
        entity_id=str(order.id),
        metadata={"total_cartons": total_cartons},
        ip_address=ip_address,
    )
    await db.commit()
    return order


async def generate_delivery_challan(
    db: AsyncSession,
    *,
    actor,
    order_id: UUID,
    total_cartons: int = 1,
    transporter_name: str | None = None,
    vehicle_number: str | None = None,
    eway_bill_number: str | None = None,
    ip_address: str | None = None,
) -> DeliveryChallan:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if total_cartons < 1:
        raise WarehouseError("VALIDATION_ERROR", "total_cartons must be at least 1")

    order = (await db.execute(select(Order).where(Order.id == order_id).with_for_update())).scalar_one_or_none()
    if order is None:
        raise WarehouseError("NOT_FOUND", "Order not found")
    if order.status != OrderStatus.PACKED:
        raise WarehouseError("INVALID_STATE", f"Cannot generate challan for order in status {order.status.value}")

    items = list((await db.execute(select(OrderItem).where(OrderItem.order_id == order.id))).scalars().all())
    item_by_id = {item.id: item for item in items}
    allocs = list(
        (
            await db.execute(
                select(OrderAllocation).where(
                    OrderAllocation.order_item_id.in_(list(item_by_id.keys())),
                    OrderAllocation.status.in_([AllocationStatus.RESERVED, AllocationStatus.PICKED]),
                )
            )
        )
        .scalars()
        .all()
    )

    challan_id = uuid4()
    now = datetime.now(UTC)
    challan = DeliveryChallan(
        id=challan_id,
        order_id=order.id,
        warehouse_id=order.warehouse_id,
        challan_number=f"DC-{now.strftime('%Y%m%d')}-{str(challan_id)[:8].upper()}",
        challan_date=date.today(),
        transporter_name=transporter_name,
        vehicle_number=vehicle_number,
        total_cartons=total_cartons,
        eway_bill_number=eway_bill_number,
        status=ChallanStatus.ISSUED,
        created_by=actor.id,
    )
    db.add(challan)

    for alloc in allocs:
        order_item = item_by_id[alloc.order_item_id]
        db.add(
            ChallanItem(
                challan_id=challan_id,
                order_item_id=order_item.id,
                product_id=order_item.product_id,
                stock_batch_id=alloc.stock_batch_id,
                quantity=alloc.quantity,
                free_quantity=0,
            )
        )
        alloc.status = AllocationStatus.DISPATCHED

    prev = order.status
    order.status = OrderStatus.DISPATCHED
    order.dispatched_at = now
    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=prev,
            to_status=OrderStatus.DISPATCHED,
            changed_by=actor.id,
            reason=f"challan_{challan.challan_number}",
        )
    )
    await record_audit_event(
        db,
        action="warehouse.challan_generated",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="delivery_challan",
        entity_id=str(challan_id),
        metadata={"order_id": str(order.id), "challan_number": challan.challan_number},
        ip_address=ip_address,
    )
    await db.commit()
    return challan

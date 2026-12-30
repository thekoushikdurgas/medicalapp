"""Pick, verify and pack operations (FR-INV-03, FR-INV-10). Thin handlers; rules in services/picking.py."""
from __future__ import annotations

from sqlalchemy import select

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import many, one
from app.graphql.registry import field, operation
from app.services import picking


@operation("allocateFefoAndPackOrder")
async def allocate_fefo_and_pack_order(ctx: RequestContext, orderId: str, idempotencyKey: str):
    return await picking.allocate_and_open(ctx, orderId=orderId)


@operation("recordPick")
async def record_pick(ctx: RequestContext, pickListId: str, lines: list[dict]):
    return await picking.record_pick(ctx, pickListId=pickListId, lines=lines)


@operation("verifyAndPackOrder")
async def verify_and_pack_order(ctx: RequestContext, pickListId: str, packages: list[dict], idempotencyKey: str):
    return await picking.verify_and_pack(ctx, pickListId=pickListId, packages=packages)


# ------------------------------------------------------------------------------------------------------------------ nested fields
for _type, _fields in {
    "PickList": (("order", "orderId", T.orders), ("warehouse", "warehouseId", T.warehouses)),
    "PickListLine": (("pickList", "pickListId", T.pick_lists), ("reservation", "reservationId", T.stock_reservations)),
    "StockReservation": (("orderItem", "orderItemId", T.order_items),),
    "Package": (("order", "orderId", T.orders),),
}.items():
    for _name, _col, _table in _fields:
        def _make(col=_col, table=_table):
            async def resolve(source: dict, ctx: RequestContext):
                return await one(ctx, table, source.get(col))
            return resolve
        field(_type, _name)(_make())


@field("PickList", "lines")
async def pick_list_lines(source: dict, ctx: RequestContext):
    """In FEFO order: the order a picker walks the shelves."""
    L, R, B = T.pick_list_lines, T.stock_reservations, T.stock_batches
    return await many(ctx, select(L).join(R, R.c.id == L.c.reservation_id).join(B, B.c.id == R.c.batch_id).where(L.c.pick_list_id == source["id"]).order_by(B.c.expiry_date, B.c.id, L.c.id))

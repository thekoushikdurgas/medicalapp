"""Pick, verify and pack (FR-INV-03, FR-INV-10).

`allocateFefoAndPackOrder` opens the pick list of a CONFIRMED order (topping up any stock a partial confirmation could not reserve) and moves the order to PICKING.
`recordPick` records what the picker took against each reservation. `verifyAndPackOrder` is the second-person check: what is put in the cartons must be exactly what was
picked, batch by batch. A short pick gives its unpicked units back to stock. Stock stays reserved until handover (delivery slice); nothing leaves on-hand here.
"""
from __future__ import annotations

import re
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import allocation
from app.services.audit import emit_event, write_audit
from app.services.orders import _history, _items, _order_for, open_exception
from app.services.policy import require_warehouse
from app.services.shops import parse_uuid
from app.services.validate import Problems

PL, PLL, RES, OI, SB, PK, PI, OE = T.pick_lists, T.pick_list_lines, T.stock_reservations, T.order_items, T.stock_batches, T.packages, T.package_items, T.order_exceptions
BARCODE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,39}$")
MAX_PACKAGES, MAX_PACKAGE_ITEMS, MAX_WEIGHT_G = 50, 200, 1_000_000


def _now() -> datetime:
    return datetime.now(timezone.utc)


async def _pick_list(ctx: RequestContext, raw: str, *, write: bool = True) -> Any:
    """The pick list, locked. One outside the caller's warehouse scope does not exist for them."""
    pl = (await ctx.tx.execute(select(PL).where(PL.c.id == parse_uuid(raw, "pickListId")).with_for_update())).mappings().first()
    if pl is None or not ctx.principal.can_see_warehouse(pl["warehouse_id"]):
        raise DomainError("NOT_FOUND")
    return pl


async def _lines(conn, pick_list_id: uuid.UUID) -> list[Any]:
    """Pick lines with their reservation and batch, in FEFO order (the order a picker walks the shelves)."""
    q = (select(PLL, RES.c.order_item_id, RES.c.batch_id, RES.c.quantity.label("reserved_qty"), RES.c.product_id, SB.c.expiry_date, SB.c.batch_no)
         .join(RES, RES.c.id == PLL.c.reservation_id).join(SB, SB.c.id == RES.c.batch_id)
         .where(PLL.c.pick_list_id == pick_list_id).order_by(SB.c.expiry_date, SB.c.id, PLL.c.id))
    return list((await conn.execute(q)).mappings().all())


async def _sync_order_items(conn, order_id: uuid.UUID) -> tuple[int, int]:
    """Set each live line's allocated quantity and status from its ACTIVE reservations. Returns (reserved units, short units) for the order."""
    reserved = short = 0
    sums = dict((await conn.execute(select(RES.c.order_item_id, func.sum(RES.c.quantity)).join(OI, OI.c.id == RES.c.order_item_id)
                                    .where(OI.c.order_id == order_id, RES.c.status == "ACTIVE").group_by(RES.c.order_item_id))).all())
    for it in await _items(conn, order_id):
        got, need = int(sums.get(it["id"], 0)), it["ordered_qty"] + it["bonus_qty"]
        await conn.execute(update(OI).where(OI.c.id == it["id"]).values(allocated_qty=got, status="ALLOCATED" if got == need else "SHORT"))
        reserved += got
        short += max(need - got, 0)
    return reserved, short


# ================================================================================================================================ allocate
async def allocate_and_open(ctx: RequestContext, *, orderId: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    o = await _order_for(ctx, orderId)
    require_warehouse(p, o["warehouse_id"])
    existing = (await conn.execute(select(PL).where(PL.c.order_id == o["id"], PL.c.status != "CANCELLED"))).mappings().first()
    if existing is not None and o["status"] == "PICKING":
        return to_gql(existing)  # opening it again changes nothing
    if o["status"] != "CONFIRMED":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": o["status"], "to": "PICKING"})
    items = await _items(conn, o["id"])
    expires = _now() + await allocation.reservation_timeout(conn, o["warehouse_id"])
    for it in sorted(items, key=lambda i: str(i["product_id"])):  # the same locking order as placing an order
        have = (await conn.execute(select(func.coalesce(func.sum(RES.c.quantity), 0)).where(RES.c.order_item_id == it["id"], RES.c.status == "ACTIVE"))).scalar_one()
        missing = it["ordered_qty"] + it["bonus_qty"] - int(have)
        if missing > 0:
            await allocation.reserve(conn, ctx, order_item=it, warehouse_id=o["warehouse_id"], quantity=missing, expires_at=expires)
    reserved, short = await _sync_order_items(conn, o["id"])
    if reserved == 0:
        raise DomainError("INSUFFICIENT_STOCK", "Nothing can be reserved for this order yet.", details={"shortUnits": short})
    if short:
        open_now = (await conn.execute(select(OE.c.id).where(OE.c.order_id == o["id"], OE.c.exception_type == "SHORT_STOCK", OE.c.status == "OPEN"))).first()
        if open_now is None:
            await open_exception(conn, ctx, o, "SHORT_STOCK", f"{short} unit(s) could not be allocated when picking was opened.")
    pid = (await conn.execute(PL.insert().values(order_id=o["id"], warehouse_id=o["warehouse_id"], status="OPEN").returning(PL.c.id))).scalar_one()
    rows = (await conn.execute(select(RES.c.id).join(OI, OI.c.id == RES.c.order_item_id).join(SB, SB.c.id == RES.c.batch_id)
                               .where(OI.c.order_id == o["id"], RES.c.status == "ACTIVE", OI.c.status != "CANCELLED").order_by(SB.c.expiry_date, SB.c.id, RES.c.id))).all()
    for (rid,) in rows:
        await conn.execute(PLL.insert().values(pick_list_id=pid, reservation_id=rid, status="PENDING"))
    await conn.execute(update(T.orders).where(T.orders.c.id == o["id"]).values(status="PICKING"))
    await _history(conn, o["id"], "CONFIRMED", "PICKING", p.user_id, "Picking started")
    await emit_event(conn, ctx, aggregate_type="order", aggregate_id=o["id"], event_type="StockAllocated",
                     data={"orderId": o["id"], "warehouseId": o["warehouse_id"], "reservedUnits": reserved, "shortUnits": short})
    await write_audit(conn, ctx, action="pick_list.open", entity_type="pick_list", entity_id=pid, warehouse_id=o["warehouse_id"],
                      after={"orderId": o["id"], "lines": len(rows), "reservedUnits": reserved, "shortUnits": short})
    return to_gql((await conn.execute(select(PL).where(PL.c.id == pid))).mappings().one())


# ==================================================================================================================================== pick
async def record_pick(ctx: RequestContext, *, pickListId: str, lines: list[dict]) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pl = await _pick_list(ctx, pickListId)
    require_warehouse(p, pl["warehouse_id"])
    if pl["status"] not in ("OPEN", "IN_PROGRESS"):
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": pl["status"], "to": "IN_PROGRESS"})
    on_list = {r["reservation_id"]: r for r in await _lines(conn, pl["id"])}
    pr = Problems()
    if not lines:
        pr.add("lines", "REQUIRED", "Record at least one line.")
    seen: set[uuid.UUID] = set()
    todo: list[tuple[Any, int, str | None]] = []
    for k, ln in enumerate(lines):
        path = f"lines[{k}]"
        rid = parse_uuid(ln["reservationId"], f"{path}.reservationId")
        row = on_list.get(rid)
        if row is None:
            pr.add(f"{path}.reservationId", "NOT_ON_PICK_LIST", "This stock is not on this pick list.")  # FR-INV-10 AC1
            continue
        if rid in seen:
            pr.add(f"{path}.reservationId", "DUPLICATE", "Each line can appear once.")
            continue
        seen.add(rid)
        qty = pr.integer(ln.get("pickedQty"), f"{path}.pickedQty", 0, row["reserved_qty"], required=True)
        reason = pr.text(ln.get("shortReason"), f"{path}.shortReason", maxlen=200, minlen=3)
        if qty is not None and qty < row["reserved_qty"] and not reason:
            pr.add(f"{path}.shortReason", "REQUIRED", "Say why fewer units were picked.")
        if qty is not None:
            todo.append((row, qty, reason))
    pr.raise_if_any()
    for row, qty, reason in todo:
        short = qty < row["reserved_qty"]
        await conn.execute(update(PLL).where(PLL.c.id == row["id"]).values(picked_qty=qty, status="SHORT" if short else "PICKED", short_reason=reason if short else None))
    await conn.execute(update(PL).where(PL.c.id == pl["id"]).values(status="IN_PROGRESS", started_at=pl["started_at"] or _now(), assigned_to=p.user_id))
    await write_audit(conn, ctx, action="pick_list.record_pick", entity_type="pick_list", entity_id=pl["id"], warehouse_id=pl["warehouse_id"],
                      after={"lines": {str(r["reservation_id"]): {"picked": q, "reason": why} for r, q, why in todo}})
    return to_gql((await conn.execute(select(PL).where(PL.c.id == pl["id"]))).mappings().one())


# ==================================================================================================================================== pack
async def verify_and_pack(ctx: RequestContext, *, pickListId: str, packages: list[dict]) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pl = await _pick_list(ctx, pickListId)
    require_warehouse(p, pl["warehouse_id"])
    if pl["status"] not in ("OPEN", "IN_PROGRESS"):
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": pl["status"], "to": "PACKED"})
    if pl["assigned_to"] == p.user_id:
        raise DomainError("SEPARATION_OF_DUTIES", "A different person must verify and pack what was picked.")
    o = (await conn.execute(select(T.orders).where(T.orders.c.id == pl["order_id"]).with_for_update())).mappings().one()
    if o["status"] != "PICKING":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": o["status"], "to": "PACKED"})
    lines = await _lines(conn, pl["id"])
    pr = Problems()
    waiting = [str(r["id"]) for r in lines if r["status"] == "PENDING"]
    if waiting:
        pr.add("pickListId", "PICK_INCOMPLETE", f"{len(waiting)} line(s) have not been picked yet.")
    picked: dict[tuple[uuid.UUID, uuid.UUID], int] = defaultdict(int)
    for r in lines:
        picked[(r["order_item_id"], r["batch_id"])] += r["picked_qty"]
    packed: dict[tuple[uuid.UUID, uuid.UUID], int] = defaultdict(int)
    if not packages:
        pr.add("packages", "REQUIRED", "Pack at least one carton.")
    if len(packages) > MAX_PACKAGES:
        pr.add("packages", "TOO_MANY", f"At most {MAX_PACKAGES} cartons.")
    barcodes: set[str] = set()
    clean: list[tuple[str | None, int | None, list[tuple[uuid.UUID, uuid.UUID, int]]]] = []
    for k, pkg in enumerate(packages[:MAX_PACKAGES]):
        path = f"packages[{k}]"
        code = pr.pattern(pkg.get("barcode"), f"{path}.barcode", BARCODE, "3 to 40 letters, digits, dots, dashes or underscores", upper=False)
        if code and code in barcodes:
            pr.add(f"{path}.barcode", "DUPLICATE", "Each carton needs its own barcode.")
        if code:
            barcodes.add(code)
        weight = pr.integer(pkg.get("weightGrams"), f"{path}.weightGrams", 1, MAX_WEIGHT_G)
        items = pkg.get("items") or []
        if not items:
            pr.add(f"{path}.items", "REQUIRED", "A carton needs at least one item.")
        if len(items) > MAX_PACKAGE_ITEMS:
            pr.add(f"{path}.items", "TOO_MANY", f"At most {MAX_PACKAGE_ITEMS} items per carton.")
        seen: set[tuple[uuid.UUID, uuid.UUID]] = set()
        out: list[tuple[uuid.UUID, uuid.UUID, int]] = []
        for j, it in enumerate(items[:MAX_PACKAGE_ITEMS]):
            ipath = f"{path}.items[{j}]"
            key = (parse_uuid(it["orderItemId"], f"{ipath}.orderItemId"), parse_uuid(it["batchId"], f"{ipath}.batchId"))
            qty = pr.integer(it.get("quantity"), f"{ipath}.quantity", 1, 100_000, required=True)
            if key not in picked:
                pr.add(f"{ipath}.batchId", "NOT_ON_PICK_LIST", "This batch was not allocated to this order line.")  # FR-INV-10 AC1
            elif key in seen:
                pr.add(f"{ipath}.batchId", "DUPLICATE", "List a batch once per carton.")
            elif qty is not None:
                seen.add(key)
                packed[key] += qty
                out.append((key[0], key[1], qty))
        clean.append((code, weight, out))
    pr.raise_if_any()
    for key, got in sorted(packed.items(), key=lambda kv: str(kv[0])):
        if got > picked[key]:
            pr.add("packages", "EXCEEDS_PICKED", f"More packed than was picked for batch {key[1]} ({got} against {picked[key]}).")
    for key, want in sorted(picked.items(), key=lambda kv: str(kv[0])):
        if want and packed.get(key, 0) < want:
            pr.add("packages", "NOT_FULLY_PACKED", f"Batch {key[1]}: {packed.get(key, 0)} packed but {want} picked; re-pick the line.")  # FR-INV-10 AC2
    if not any(picked.values()):
        pr.add("pickListId", "NOTHING_PICKED", "Nothing was picked, so there is nothing to pack. An administrator can cancel the order.")
    pr.raise_if_any()

    # 1. verify each reservation: its verified quantity is what was picked; the units not picked go back to stock
    released = 0
    for r in lines:
        res = (await conn.execute(select(RES).where(RES.c.id == r["reservation_id"]).with_for_update())).mappings().one()
        gap = res["quantity"] - r["picked_qty"]
        if gap > 0:
            await allocation.release_reservation(conn, ctx, res, gap, "SHORT_PICK")
            released += gap
        await conn.execute(update(PLL).where(PLL.c.id == r["id"]).values(verified_qty=r["picked_qty"], status="VERIFIED"))
    reserved, short = await _sync_order_items(conn, o["id"])
    # 2. cartons
    number = 0
    try:
        for code, weight, items in clean:
            number += 1
            pkg_id = (await conn.execute(PK.insert().values(order_id=o["id"], package_no=number, barcode=code, weight_grams=weight, packed_by=p.user_id).returning(PK.c.id))).scalar_one()
            for item_id, batch_id, qty in items:
                await conn.execute(PI.insert().values(package_id=pkg_id, order_item_id=item_id, batch_id=batch_id, quantity=qty))
    except IntegrityError as exc:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("packages", "BARCODE_TAKEN", "A carton barcode is already in use.")]) from exc
    per_item: dict[uuid.UUID, int] = {}
    for (item_id, _batch), qty in packed.items():
        per_item[item_id] = per_item.get(item_id, 0) + qty
    for item_id, qty in per_item.items():  # what delivery can later count against (order_items.delivered_qty <= packed_qty)
        await conn.execute(update(OI).where(OI.c.id == item_id).values(packed_qty=qty))
    now = _now()
    await conn.execute(update(PL).where(PL.c.id == pl["id"]).values(status="PACKED", verified_by=p.user_id, completed_at=now))
    await conn.execute(update(T.orders).where(T.orders.c.id == o["id"]).values(status="PACKED"))
    await _history(conn, o["id"], "PICKING", "PACKED", p.user_id, f"{number} carton(s)")
    await emit_event(conn, ctx, aggregate_type="order", aggregate_id=o["id"], event_type="OrderPacked", data={"orderId": o["id"], "warehouseId": o["warehouse_id"], "packageCount": number})
    await write_audit(conn, ctx, action="pick_list.verify_pack", entity_type="pick_list", entity_id=pl["id"], warehouse_id=o["warehouse_id"], before={"status": pl["status"]},
                      after={"status": "PACKED", "packages": number, "packedUnits": sum(packed.values()), "releasedShortUnits": released, "shortUnits": short, "picker": pl["assigned_to"]})
    return to_gql((await conn.execute(select(PL).where(PL.c.id == pl["id"]))).mappings().one())

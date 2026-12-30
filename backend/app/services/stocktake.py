"""Inter-warehouse transfers (FR-INV-07) and physical audits (FR-INV-08).

Stock moves only through `stock.post_movement`. A transfer leaves the source on dispatch (TRANSFER_OUT) and enters the destination on receipt (TRANSFER_IN);
what is in transit is the dispatched quantity of transfers still DISPATCHED. A receipt that differs from the dispatch is recorded on the line as a discrepancy
(never a silent correction); only the units actually received enter the destination.

An audit freezes the expected quantity per batch when it starts. Counted variances become POSTED COUNT_CORRECTION adjustments only when a different user approves.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import false, or_, select, update

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import inventory, stock
from app.services.audit import emit_event, write_audit
from app.services.numbering import IST, next_number, today_ist
from app.services.pagination import paginate
from app.services.policy import require_warehouse
from app.services.shops import parse_uuid
from app.services.validate import Problems

TR, TI, AU, AL, ADJ = T.stock_transfers, T.stock_transfer_items, T.stock_audits, T.stock_audit_lines, T.stock_adjustments
B, SB = T.stock_balances, T.stock_batches
MAX_QTY = 1_000_000
ACTIVE_AUDIT = ("OPEN", "COUNTING", "SUBMITTED")


async def _code(conn, wid: uuid.UUID) -> str:
    return (await conn.execute(select(T.warehouses.c.code).where(T.warehouses.c.id == wid))).scalar_one()


def _scope_filter(p, *cols):
    """Rows where any of the columns is a warehouse the caller can see (None for SUPER_ADMIN)."""
    if p.warehouse_ids is None:
        return None
    return or_(*[c.in_(list(p.warehouse_ids)) for c in cols]) if p.warehouse_ids else false()


# ================================================================================================================= transfers
async def _transfer(conn, transfer_id: uuid.UUID, *, lock: bool = False) -> Any:
    q = select(TR).where(TR.c.id == transfer_id)
    row = (await conn.execute(q.with_for_update() if lock else q)).mappings().first()
    return row


def _visible(p, row: Any) -> bool:
    return row is not None and (p.can_see_warehouse(row["from_warehouse_id"]) or p.can_see_warehouse(row["to_warehouse_id"]))


async def list_transfers(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(TR)
    wid = inventory.visible_warehouse(p, f.get("warehouseId"), "filter.warehouseId")
    if wid:
        q = q.where(or_(TR.c.from_warehouse_id == wid, TR.c.to_warehouse_id == wid))
    elif (flt := _scope_filter(p, TR.c.from_warehouse_id, TR.c.to_warehouse_id)) is not None:
        q = q.where(flt)
    if f.get("statuses"):
        q = q.where(TR.c.status.in_(f["statuses"]))
    if f.get("ids"):
        q = q.where(TR.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if s := (f.get("search") or "").strip():
        q = q.where(TR.c.transfer_number.ilike(f"%{s[:100]}%"))
    lo, hi = inventory.day_range(f.get("dateFrom"), f.get("dateTo"))
    if lo:
        q = q.where(TR.c.created_at >= lo)
    if hi:
        q = q.where(TR.c.created_at < hi)
    return await paginate(ctx.tx, q, [TR.c.created_at, TR.c.id], to_gql, first=first, after=after)


async def create_transfer(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    note = pr.text(input.get("note"), "input.note", maxlen=500)
    frm, to = parse_uuid(input["fromWarehouseId"], "input.fromWarehouseId"), parse_uuid(input["toWarehouseId"], "input.toWarehouseId")
    if frm == to:
        pr.add("input.toWarehouseId", "SAME_WAREHOUSE", "Choose a different destination warehouse.")
    items = input.get("items") or []
    if not 1 <= len(items) <= 100:
        pr.add("input.items", "COUNT", "A transfer needs between 1 and 100 lines.")
    lines: list[tuple[uuid.UUID, int]] = []
    seen: set[uuid.UUID] = set()
    for i, it in enumerate(items):
        qty = pr.integer(it.get("quantity"), f"input.items[{i}].quantity", 1, MAX_QTY, required=True)
        bid = parse_uuid(it["batchId"], f"input.items[{i}].batchId")
        if bid in seen:
            pr.add(f"input.items[{i}].batchId", "DUPLICATE", "Each batch can appear once.")
        seen.add(bid)
        lines.append((bid, qty or 0))
    pr.raise_if_any()
    require_warehouse(p, frm)  # the source warehouse owns the transfer
    for wid, path in ((frm, "input.fromWarehouseId"), (to, "input.toWarehouseId")):
        status = (await conn.execute(select(T.warehouses.c.status).where(T.warehouses.c.id == wid))).scalar_one_or_none()
        if status != "ACTIVE":
            raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "WAREHOUSE_NOT_ACTIVE", "This warehouse does not exist or is not active.")])
    today = today_ist()
    resolved: list[tuple[Any, int]] = []
    for i, (bid, qty) in enumerate(lines):
        batch = (await conn.execute(select(SB).where(SB.c.id == bid))).mappings().first()
        if batch is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{i}].batchId", "NOT_FOUND", "This batch does not exist.")])
        if batch["expiry_date"] <= today:
            raise DomainError("BATCH_EXPIRED", fields=[field_error(f"input.items[{i}].batchId", "EXPIRED", "Expired stock cannot be transferred.")])
        bal = (await conn.execute(select(B).where(B.c.warehouse_id == frm, B.c.batch_id == bid))).mappings().first()
        if bal is None or stock.available(bal) < qty:
            raise DomainError("INSUFFICIENT_STOCK", details={"batchId": str(bid), "available": stock.available(bal) if bal else 0})
        resolved.append((batch, qty))
    number = await next_number(conn, "TRANSFER", prefix=f"TRF-{await _code(conn, frm)}-", warehouse_id=frm)
    tid = (await conn.execute(TR.insert().values(transfer_number=number, from_warehouse_id=frm, to_warehouse_id=to, status="DRAFT", created_by=p.user_id, note=note)
                              .returning(TR.c.id))).scalar_one()
    for batch, qty in resolved:
        await conn.execute(TI.insert().values(transfer_id=tid, batch_id=batch["id"], product_id=batch["product_id"], dispatched_qty=qty))
    await write_audit(conn, ctx, action="stock_transfer.create", entity_type="stock_transfer", entity_id=tid, warehouse_id=frm,
                      after={"number": number, "to": to, "lines": len(resolved), "units": sum(q for _, q in resolved)}, reason=note)
    return to_gql((await _transfer(conn, tid)))


async def dispatch_transfer(ctx: RequestContext, *, transferId: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    tr = await _transfer(conn, parse_uuid(transferId, "transferId"), lock=True)
    if not _visible(p, tr):
        raise DomainError("NOT_FOUND")
    require_warehouse(p, tr["from_warehouse_id"])  # dispatch is a source-warehouse act
    if tr["status"] == "DISPATCHED":
        return to_gql(tr)  # the same dispatch again changes nothing
    if tr["status"] != "DRAFT":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": tr["status"], "to": "DISPATCHED"})
    items = (await conn.execute(select(TI).where(TI.c.transfer_id == tr["id"]).order_by(TI.c.id))).mappings().all()
    today = today_ist()
    for it in items:
        expiry = (await conn.execute(select(SB.c.expiry_date).where(SB.c.id == it["batch_id"]))).scalar_one()
        if expiry <= today:
            raise DomainError("BATCH_EXPIRED", details={"batchId": str(it["batch_id"])})
        await stock.post_movement(conn, ctx, warehouse_id=tr["from_warehouse_id"], batch_id=it["batch_id"], product_id=it["product_id"], movement_type="TRANSFER_OUT",
                                  on_hand=-it["dispatched_qty"], reference_type="stock_transfer", reference_id=tr["id"])
    await conn.execute(update(TR).where(TR.c.id == tr["id"]).values(status="DISPATCHED", dispatched_at=datetime.now(IST)))
    await write_audit(conn, ctx, action="stock_transfer.dispatch", entity_type="stock_transfer", entity_id=tr["id"], warehouse_id=tr["from_warehouse_id"],
                      before={"status": "DRAFT"}, after={"status": "DISPATCHED", "units": sum(i["dispatched_qty"] for i in items)})
    await emit_event(conn, ctx, aggregate_type="stock_transfer", aggregate_id=tr["id"], event_type="StockTransferDispatched",
                     data={"transferId": tr["id"], "fromWarehouseId": tr["from_warehouse_id"], "toWarehouseId": tr["to_warehouse_id"]})
    return to_gql(await _transfer(conn, tr["id"]))


async def receive_transfer(ctx: RequestContext, *, transferId: str, lines: list[dict]) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    tr = await _transfer(conn, parse_uuid(transferId, "transferId"), lock=True)
    if not _visible(p, tr):
        raise DomainError("NOT_FOUND")
    require_warehouse(p, tr["to_warehouse_id"])  # receipt is a destination-warehouse act
    if tr["status"] != "DISPATCHED":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": tr["status"], "to": "RECEIVED"})
    items = {i["batch_id"]: i for i in (await conn.execute(select(TI).where(TI.c.transfer_id == tr["id"]))).mappings().all()}
    pr, got = Problems(), {}
    for k, ln in enumerate(lines):
        path = f"lines[{k}]"
        bid = parse_uuid(ln["batchId"], f"{path}.batchId")
        if bid not in items:
            pr.add(f"{path}.batchId", "NOT_ON_TRANSFER", "This batch is not on the transfer.")
            continue
        if bid in got:
            pr.add(f"{path}.batchId", "DUPLICATE", "Each batch can appear once.")
            continue
        sent = items[bid]["dispatched_qty"]
        qty = pr.integer(ln.get("receivedQty"), f"{path}.receivedQty", 0, sent, required=True)  # more than was sent is refused, not absorbed
        why = pr.text(ln.get("discrepancyReason"), f"{path}.discrepancyReason", maxlen=500)
        if qty is not None and qty != sent and not why:
            pr.add(f"{path}.discrepancyReason", "REQUIRED", "Explain why the received quantity differs from the dispatched quantity.")
        got[bid] = (qty, why)
    for bid in items.keys() - got.keys():
        pr.add("lines", "MISSING_LINE", f"Batch {bid} must be confirmed.")
    pr.raise_if_any()
    discrepancies = []
    for bid, it in items.items():
        qty, why = got[bid]
        if qty:
            await stock.post_movement(conn, ctx, warehouse_id=tr["to_warehouse_id"], batch_id=bid, product_id=it["product_id"], movement_type="TRANSFER_IN", on_hand=qty,
                                      reference_type="stock_transfer", reference_id=tr["id"])
        await conn.execute(update(TI).where(TI.c.id == it["id"]).values(received_qty=qty, discrepancy_reason=why if qty != it["dispatched_qty"] else None))
        if qty != it["dispatched_qty"]:
            discrepancies.append({"batchId": bid, "dispatched": it["dispatched_qty"], "received": qty, "reason": why})
    status = "RECEIVED_WITH_DISCREPANCY" if discrepancies else "RECEIVED"
    await conn.execute(update(TR).where(TR.c.id == tr["id"]).values(status=status, received_at=datetime.now(IST), received_by=p.user_id))
    await write_audit(conn, ctx, action="stock_transfer.receive", entity_type="stock_transfer", entity_id=tr["id"], warehouse_id=tr["to_warehouse_id"],
                      before={"status": "DISPATCHED"}, after={"status": status, "discrepancies": discrepancies})
    await emit_event(conn, ctx, aggregate_type="stock_transfer", aggregate_id=tr["id"], event_type="StockTransferReceived",
                     data={"transferId": tr["id"], "hasDiscrepancy": bool(discrepancies)})
    return to_gql(await _transfer(conn, tr["id"]))


# ==================================================================================================================== audits
async def list_audits(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(AU)
    wid = inventory.visible_warehouse(p, f.get("warehouseId"), "filter.warehouseId")
    if wid:
        q = q.where(AU.c.warehouse_id == wid)
    elif (flt := _scope_filter(p, AU.c.warehouse_id)) is not None:
        q = q.where(flt)
    if f.get("statuses"):
        q = q.where(AU.c.status.in_(f["statuses"]))
    if f.get("ids"):
        q = q.where(AU.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if s := (f.get("search") or "").strip():
        q = q.where(AU.c.audit_number.ilike(f"%{s[:100]}%"))
    lo, hi = inventory.day_range(f.get("dateFrom"), f.get("dateTo"))
    if lo:
        q = q.where(AU.c.created_at >= lo)
    if hi:
        q = q.where(AU.c.created_at < hi)
    return await paginate(ctx.tx, q, [AU.c.created_at, AU.c.id], to_gql, first=first, after=after)


async def start_audit(ctx: RequestContext, *, warehouseId: str, auditType: str, zoneId: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    wid = parse_uuid(warehouseId, "warehouseId")
    require_warehouse(p, wid)
    await inventory.active_warehouse(conn, wid)
    zid = None
    if zoneId:
        zid = parse_uuid(zoneId, "zoneId")
        ok = (await conn.execute(select(T.warehouse_zones.c.id).where(T.warehouse_zones.c.id == zid, T.warehouse_zones.c.warehouse_id == wid))).first()
        if ok is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("zoneId", "NOT_IN_WAREHOUSE", "This zone does not belong to the warehouse.")])
    # one live count per warehouse: two overlapping snapshots would both claim the same variance
    busy = (await conn.execute(select(AU.c.audit_number).where(AU.c.warehouse_id == wid, AU.c.status.in_(ACTIVE_AUDIT)))).scalar_one_or_none()
    if busy:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("warehouseId", "AUDIT_IN_PROGRESS", f"Audit {busy} is still open for this warehouse.")])
    number = await next_number(conn, "AUDIT", prefix=f"AUD-{await _code(conn, wid)}-", warehouse_id=wid)
    aid = (await conn.execute(AU.insert().values(audit_number=number, warehouse_id=wid, audit_type=auditType, zone_id=zid, status="OPEN", started_by=p.user_id)
                              .returning(AU.c.id))).scalar_one()
    snapshot = (await conn.execute(select(B.c.batch_id, B.c.product_id, B.c.qty_on_hand).where(B.c.warehouse_id == wid, B.c.qty_on_hand > 0)
                                   .order_by(B.c.batch_id))).mappings().all()
    for row in snapshot:  # expected quantity is frozen here (FR-INV-08 AC1); later movements do not change it
        await conn.execute(AL.insert().values(audit_id=aid, batch_id=row["batch_id"], product_id=row["product_id"], expected_qty=row["qty_on_hand"]))
    await write_audit(conn, ctx, action="stock_audit.start", entity_type="stock_audit", entity_id=aid, warehouse_id=wid,
                      after={"number": number, "type": auditType, "lines": len(snapshot), "zoneId": zid})
    return to_gql((await conn.execute(select(AU).where(AU.c.id == aid))).mappings().one())


async def _audit(conn, audit_id: uuid.UUID, p) -> Any:
    au = (await conn.execute(select(AU).where(AU.c.id == audit_id).with_for_update())).mappings().first()
    if au is None or not p.can_see_warehouse(au["warehouse_id"]):
        raise DomainError("NOT_FOUND")
    return au


async def submit_count(ctx: RequestContext, *, auditId: str, counts: list[dict]) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    au = await _audit(conn, parse_uuid(auditId, "auditId"), p)
    require_warehouse(p, au["warehouse_id"])
    lines = {r["batch_id"]: r for r in (await conn.execute(select(AL).where(AL.c.audit_id == au["id"]))).mappings().all()}
    pr, wanted = Problems(), {}
    for k, c in enumerate(counts):
        path = f"counts[{k}]"
        bid = parse_uuid(c["batchId"], f"{path}.batchId")
        qty = pr.integer(c.get("countedQty"), f"{path}.countedQty", 0, MAX_QTY, required=True)
        if bid not in lines:
            pr.add(f"{path}.batchId", "NOT_IN_AUDIT", "This batch was not in stock when the audit started.")
        elif bid in wanted:
            pr.add(f"{path}.batchId", "DUPLICATE", "Each batch can appear once.")
        wanted[bid] = qty
    if not counts and lines:
        pr.add("counts", "REQUIRED", "Submit at least one count.")
    if au["audit_type"] == "FULL":
        for bid in lines.keys() - wanted.keys():
            pr.add("counts", "MISSING_LINE", f"A full audit must count batch {bid}.")
    if au["status"] == "SUBMITTED":  # the same counts again change nothing; different counts are a conflict
        if not pr.items and all(lines[b]["counted_qty"] == q for b, q in wanted.items()):
            return to_gql(au)
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": "SUBMITTED", "to": "SUBMITTED"})
    if au["status"] not in ("OPEN", "COUNTING"):
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": au["status"], "to": "SUBMITTED"})
    pr.raise_if_any()
    for bid, qty in wanted.items():
        await conn.execute(update(AL).where(AL.c.id == lines[bid]["id"]).values(counted_qty=qty))
    await conn.execute(update(AU).where(AU.c.id == au["id"]).values(status="SUBMITTED", submitted_at=datetime.now(IST)))
    variances = [{"batchId": b, "expected": lines[b]["expected_qty"], "counted": q} for b, q in wanted.items() if q != lines[b]["expected_qty"]]
    await write_audit(conn, ctx, action="stock_audit.submit", entity_type="stock_audit", entity_id=au["id"], warehouse_id=au["warehouse_id"],
                      before={"status": au["status"]}, after={"status": "SUBMITTED", "counted": len(wanted), "variances": variances})
    return to_gql((await conn.execute(select(AU).where(AU.c.id == au["id"]))).mappings().one())


async def decide_audit(ctx: RequestContext, *, auditId: str, decision: str, reason: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    au = await _audit(conn, parse_uuid(auditId, "auditId"), p)
    target = "APPROVED" if decision == "APPROVE" else "CANCELLED"
    if au["status"] == target and au["approved_by"] == p.user_id:
        return to_gql(au)  # the same decision by the same approver again changes nothing
    if au["status"] != "SUBMITTED":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": au["status"], "to": target})
    if au["started_by"] == p.user_id:
        raise DomainError("SEPARATION_OF_DUTIES")
    why = (reason or "").strip() or None
    now = datetime.now(IST)
    if decision == "REJECT":
        if not why:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("reason", "REQUIRED", "Give a reason for rejecting the count.")])
        await conn.execute(update(AU).where(AU.c.id == au["id"]).values(status="CANCELLED", approved_by=p.user_id, approved_at=now))
        await write_audit(conn, ctx, action="stock_audit.reject", entity_type="stock_audit", entity_id=au["id"], warehouse_id=au["warehouse_id"],
                          before={"status": "SUBMITTED"}, after={"status": "CANCELLED"}, reason=why)
        return to_gql((await conn.execute(select(AU).where(AU.c.id == au["id"]))).mappings().one())
    posted = []
    lines = (await conn.execute(select(AL).where(AL.c.audit_id == au["id"], AL.c.counted_qty.isnot(None)).order_by(AL.c.batch_id))).mappings().all()
    code = await _code(conn, au["warehouse_id"])
    for ln in lines:
        delta = ln["counted_qty"] - ln["expected_qty"]
        if delta == 0:
            continue
        number = await next_number(conn, "ADJUSTMENT", prefix=f"ADJ-{code}-", warehouse_id=au["warehouse_id"])
        adj_id = (await conn.execute(ADJ.insert().values(
            adjustment_number=number, warehouse_id=au["warehouse_id"], batch_id=ln["batch_id"], product_id=ln["product_id"], direction="INCREASE" if delta > 0 else "DECREASE",
            quantity=abs(delta), reason_code="COUNT_CORRECTION", note=f"Audit {au['audit_number']}", status="PENDING_APPROVAL", requested_by=au["started_by"])
            .returning(ADJ.c.id))).scalar_one()
        adj = (await conn.execute(select(ADJ).where(ADJ.c.id == adj_id))).mappings().one()
        await inventory.post_adjustment(ctx, adj, approver=p.user_id)  # fails the whole approval if stock moved and the variance can no longer be applied
        await conn.execute(update(AL).where(AL.c.id == ln["id"]).values(adjustment_id=adj_id))
        posted.append({"batchId": ln["batch_id"], "qtyDelta": delta, "adjustmentId": adj_id})
    await conn.execute(update(AU).where(AU.c.id == au["id"]).values(status="APPROVED", approved_by=p.user_id, approved_at=now))
    await write_audit(conn, ctx, action="stock_audit.approve", entity_type="stock_audit", entity_id=au["id"], warehouse_id=au["warehouse_id"],
                      before={"status": "SUBMITTED"}, after={"status": "APPROVED", "adjustments": posted})
    return to_gql((await conn.execute(select(AU).where(AU.c.id == au["id"]))).mappings().one())

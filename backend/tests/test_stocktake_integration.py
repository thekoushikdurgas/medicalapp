"""FR-INV-07 transfers and FR-INV-08 audits through the API. Real database; every stock effect is checked against the ledger."""
from __future__ import annotations

import re
import uuid

import pytest
from sqlalchemy import insert, select, text
from sqlalchemy.exc import DBAPIError

from app.db import tables as T
from app.services import stock
from tests.catalogue_helpers import make_product, refs
from tests.conftest import code_of
from tests.shop_helpers import query_all, query_one
from tests.stock_helpers import assert_reconciled, balance, make_batch, put_stock

pytestmark = pytest.mark.integration

TR_FIELDS = ("id transferNumber fromWarehouseId toWarehouseId status createdBy dispatchedAt receivedAt receivedBy note version fromWarehouse{ id } toWarehouse{ id } "
             "items{ id batchId productId dispatchedQty receivedQty discrepancyReason batch{ batchNo } product{ id } }")
CREATE_TR = "mutation($i: StockTransferInput!, $k: String!){ createStockTransfer(input:$i, idempotencyKey:$k){ " + TR_FIELDS + " } }"
DISPATCH = "mutation($t: ID!){ dispatchStockTransfer(transferId:$t){ " + TR_FIELDS + " } }"
RECEIVE = "mutation($t: ID!, $l: [TransferReceiptLineInput!]!, $k: String!){ receiveTransferReceipt(transferId:$t, lines:$l, idempotencyKey:$k){ " + TR_FIELDS + " } }"
LIST_TR = "query($f: ListFilter){ stockTransfers(filter:$f, first: 50){ totalCount nodes{ id status transferNumber } } }"

AU_FIELDS = "id auditNumber warehouseId auditType zoneId status startedBy submittedAt approvedBy approvedAt version warehouse{ id } zone{ id }"
START = "mutation($w: ID!, $t: AuditType!, $z: ID, $k: String!){ startStockAudit(warehouseId:$w, auditType:$t, zoneId:$z, idempotencyKey:$k){ " + AU_FIELDS + " } }"
COUNT = "mutation($a: ID!, $c: [StockCountInput!]!){ submitStockCount(auditId:$a, counts:$c){ " + AU_FIELDS + " } }"
DECIDE = "mutation($a: ID!, $d: ReviewDecision!, $r: String){ approveStockAudit(auditId:$a, decision:$d, reason:$r){ " + AU_FIELDS + " } }"
LIST_AU = "query($f: ListFilter){ stockAudits(filter:$f, first: 50){ totalCount nodes{ id status auditNumber } } }"


def key() -> str:
    return "tk-" + uuid.uuid4().hex


async def setup(db, world, *, qty=(30,), reserved=None, days=300, warehouse=None):
    prod = await make_product(db, await refs(db), price=None)
    wid = warehouse or world.w1
    batches = []
    for q, r in zip(qty, reserved or (0,) * len(qty), strict=True):
        b = await make_batch(db, prod["id"], days=days)
        await put_stock(db, wid, b, prod["id"], q, reserved=r)
        batches.append(b)
    return prod, batches


def tr_input(world, items, **over):
    base = {"fromWarehouseId": str(world.w1), "toWarehouseId": str(world.w3), "items": [{"batchId": str(b), "quantity": q} for b, q in items]}
    base.update(over)
    return base


async def move_count(db, ref_id, mtype=None):
    q = select(T.stock_movements).where(T.stock_movements.c.reference_id == ref_id)
    if mtype:
        q = q.where(T.stock_movements.c.movement_type == mtype)
    return await query_all(db, q)


# ============================================================================================================== transfers
async def test_transfer_dispatch_and_receipt_with_discrepancy(api, db, world):
    prod, (b1, b2) = await setup(db, world, qty=(30, 10), reserved=(5, 0))
    wh1, wh3 = await api.token(world.users["wh1"]), await api.token(world.users["wh3"])
    inp, k = tr_input(world, [(b1, 20), (b2, 10)], note="restock"), key()
    r = await api.call(CREATE_TR, {"i": inp, "k": k}, token=wh1)
    tr = r["data"]["createStockTransfer"]
    assert tr["status"] == "DRAFT" and re.fullmatch(r"TRF-\S+-\d{4}-\d{2}/\d{6}", tr["transferNumber"]) and tr["note"] == "restock"
    assert {i["batchId"]: i["dispatchedQty"] for i in tr["items"]} == {str(b1): 20, str(b2): 10}
    assert tr["fromWarehouse"]["id"] == str(world.w1) and tr["items"][0]["product"]["id"] == str(prod["id"]) and tr["items"][0]["receivedQty"] is None
    replay = await api.call(CREATE_TR, {"i": inp, "k": k}, token=wh1)
    assert replay["data"]["createStockTransfer"]["id"] == tr["id"] and replay["extensions"]["idempotentReplay"] is True
    assert (await balance(db, world.w1, b1))["qty_on_hand"] == 30  # a draft moves nothing
    tid = uuid.UUID(tr["id"])

    # not dispatched yet: nothing to receive; only the source warehouse dispatches
    assert code_of(await api.call(RECEIVE, {"t": tr["id"], "l": [{"batchId": str(b1), "receivedQty": 20}, {"batchId": str(b2), "receivedQty": 10}], "k": key()}, token=wh3)) == "INVALID_STATE_TRANSITION"
    assert code_of(await api.call(DISPATCH, {"t": tr["id"]}, token=wh3)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(DISPATCH, {"t": tr["id"]}, token=await api.token(world.users["admin_b"]))) == "SCOPE_VIOLATION"
    assert code_of(await api.call(DISPATCH, {"t": str(uuid.uuid4())}, token=wh1)) == "NOT_FOUND"

    d = (await api.call(DISPATCH, {"t": tr["id"]}, token=wh1))["data"]["dispatchStockTransfer"]
    assert d["status"] == "DISPATCHED" and d["dispatchedAt"]
    assert (await api.call(DISPATCH, {"t": tr["id"]}, token=wh1))["data"]["dispatchStockTransfer"]["status"] == "DISPATCHED"  # repeat: no extra effect
    out = await move_count(db, tid, "TRANSFER_OUT")
    assert sorted(m["qty_delta"] for m in out) == [-20, -10] and all(m["warehouse_id"] == world.w1 for m in out)
    assert (await balance(db, world.w1, b1))["qty_on_hand"] == 10 and (await balance(db, world.w1, b2))["qty_on_hand"] == 0
    assert (await balance(db, world.w3, b1))["qty_on_hand"] == 0  # in transit: neither warehouse holds it
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == tid))
    assert [e["event_type"] for e in ev] == ["StockTransferDispatched"]

    # receipt: destination scope only, every line confirmed, never more than was sent, a reason when it differs
    lines = [{"batchId": str(b1), "receivedQty": 18, "discrepancyReason": "2 broken in transit"}, {"batchId": str(b2), "receivedQty": 10}]
    assert code_of(await api.call(RECEIVE, {"t": tr["id"], "l": lines, "k": key()}, token=wh1)) == "SCOPE_VIOLATION"
    for bad in ([lines[1]], lines + [lines[0]], [{"batchId": str(b1), "receivedQty": 21}, lines[1]], [{"batchId": str(b1), "receivedQty": 18}, lines[1]],
                [{"batchId": str(uuid.uuid4()), "receivedQty": 1}, *lines], [{"batchId": str(b1), "receivedQty": -1, "discrepancyReason": "x"}, lines[1]]):
        assert code_of(await api.call(RECEIVE, {"t": tr["id"], "l": bad, "k": key()}, token=wh3)) == "VALIDATION_FAILED", bad
    assert code_of(await api.call(RECEIVE, {"t": tr["id"], "l": lines, "k": key()}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"

    rk = key()
    rec = (await api.call(RECEIVE, {"t": tr["id"], "l": lines, "k": rk}, token=wh3))["data"]["receiveTransferReceipt"]
    assert rec["status"] == "RECEIVED_WITH_DISCREPANCY" and rec["receivedAt"] and rec["receivedBy"]
    got = {i["batchId"]: (i["receivedQty"], i["discrepancyReason"]) for i in rec["items"]}
    assert got == {str(b1): (18, "2 broken in transit"), str(b2): (10, None)}
    assert (await balance(db, world.w3, b1))["qty_on_hand"] == 18 and (await balance(db, world.w3, b2))["qty_on_hand"] == 10
    assert (await balance(db, world.w1, b1))["qty_on_hand"] == 10  # the 2 missing units were not put back: the shortfall is a recorded discrepancy
    for w, b in ((world.w1, b1), (world.w1, b2), (world.w3, b1), (world.w3, b2)):
        await assert_reconciled(db, w, b)
    again = await api.call(RECEIVE, {"t": tr["id"], "l": lines, "k": rk}, token=wh3)
    assert again["extensions"]["idempotentReplay"] is True and len(await move_count(db, tid, "TRANSFER_IN")) == 2
    assert code_of(await api.call(RECEIVE, {"t": tr["id"], "l": lines, "k": key()}, token=wh3)) == "INVALID_STATE_TRANSITION"  # a new attempt on a closed transfer
    assert code_of(await api.call(DISPATCH, {"t": tr["id"]}, token=wh1)) == "INVALID_STATE_TRANSITION"
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == tid).order_by(T.outbox_events.c.created_at))
    assert [e["event_type"] for e in ev] == ["StockTransferDispatched", "StockTransferReceived"] and ev[1]["payload"]["data"]["hasDiscrepancy"] is True
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == tid, T.audit_logs.c.action == "stock_transfer.receive"))
    assert audit["after_data"]["discrepancies"][0]["dispatched"] == 20 and audit["after_data"]["discrepancies"][0]["received"] == 18


async def test_transfer_clean_receipt_and_total_loss(api, db, world):
    prod, (b1, b2) = await setup(db, world, qty=(12, 8))
    wh1, wh3 = await api.token(world.users["wh1"]), await api.token(world.users["wh3"])
    tr = (await api.call(CREATE_TR, {"i": tr_input(world, [(b1, 12), (b2, 8)]), "k": key()}, token=wh1))["data"]["createStockTransfer"]
    await api.call(DISPATCH, {"t": tr["id"]}, token=wh1)
    clean = (await api.call(RECEIVE, {"t": tr["id"], "l": [{"batchId": str(b1), "receivedQty": 12}, {"batchId": str(b2), "receivedQty": 8}], "k": key()}, token=wh3))
    assert clean["data"]["receiveTransferReceipt"]["status"] == "RECEIVED"
    ev = await query_one(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == uuid.UUID(tr["id"]), T.outbox_events.c.event_type == "StockTransferReceived"))
    assert ev["payload"]["data"]["hasDiscrepancy"] is False

    # a line that never arrived: received 0 with a reason, and no stock enters the destination for it
    c1, c2 = (await setup(db, world, qty=(5, 5)))[1]
    t2 = (await api.call(CREATE_TR, {"i": tr_input(world, [(c1, 5), (c2, 5)]), "k": key()}, token=wh1))["data"]["createStockTransfer"]
    await api.call(DISPATCH, {"t": t2["id"]}, token=wh1)
    r2 = (await api.call(RECEIVE, {"t": t2["id"], "l": [{"batchId": str(c1), "receivedQty": 0, "discrepancyReason": "box missing"}, {"batchId": str(c2), "receivedQty": 5}], "k": key()},
                         token=wh3))["data"]["receiveTransferReceipt"]
    assert r2["status"] == "RECEIVED_WITH_DISCREPANCY"
    assert (await balance(db, world.w3, c1))["qty_on_hand"] == 0 and (await balance(db, world.w3, c2))["qty_on_hand"] == 5
    assert [m["batch_id"] for m in await move_count(db, uuid.UUID(t2["id"]), "TRANSFER_IN")] == [c2]


async def test_transfer_validation_scope_and_stock_checks(api, db, world):
    prod, (b1, b2) = await setup(db, world, qty=(10, 10), reserved=(4, 0))
    old = await make_batch(db, prod["id"], days=-1)
    await put_stock(db, world.w1, old, prod["id"], 5)
    wh1, wh3 = await api.token(world.users["wh1"]), await api.token(world.users["wh3"])
    cases = [
        (tr_input(world, [(b2, 1)], toWarehouseId=str(world.w1)), "VALIDATION_FAILED"),  # same warehouse
        (tr_input(world, []), "VALIDATION_FAILED"),
        (tr_input(world, [(b2, 1), (b2, 2)]), "VALIDATION_FAILED"),  # duplicate batch
        (tr_input(world, [(b2, 0)]), "VALIDATION_FAILED"),
        (tr_input(world, [(b2, 1_000_001)]), "VALIDATION_FAILED"),
        (tr_input(world, [(b2, 1)], toWarehouseId=str(uuid.uuid4())), "VALIDATION_FAILED"),  # unknown destination
        (tr_input(world, [(uuid.uuid4(), 1)]), "VALIDATION_FAILED"),  # unknown batch
        (tr_input(world, [(b1, 7)]), "INSUFFICIENT_STOCK"),  # 10 on hand, 4 reserved: 6 available
        (tr_input(world, [(b2, 11)]), "INSUFFICIENT_STOCK"),
        (tr_input(world, [(old, 1)]), "BATCH_EXPIRED"),
        (tr_input(world, [(b2, 1)], note="x" * 501), "VALIDATION_FAILED"),
    ]
    for inp, code in cases:
        assert code_of(await api.call(CREATE_TR, {"i": inp, "k": key()}, token=wh1)) == code, inp
    assert code_of(await api.call(CREATE_TR, {"i": tr_input(world, [(b2, 1)]), "k": key()}, token=wh3)) == "SCOPE_VIOLATION"  # not the caller's warehouse
    for who in ("super", "shop", "rider1"):
        assert code_of(await api.call(CREATE_TR, {"i": tr_input(world, [(b2, 1)]), "k": key()}, token=await api.token(world.users[who]))) == "FORBIDDEN"
    # an ADMIN can create one inside their own scope (w1 -> w2 are both branch A)
    ok = await api.call(CREATE_TR, {"i": tr_input(world, [(b2, 1)], toWarehouseId=str(world.w2)), "k": key()}, token=await api.token(world.users["admin_a"]))
    assert ok["data"]["createStockTransfer"]["status"] == "DRAFT"
    # stock can disappear between creating and dispatching: the dispatch is refused whole and the draft stays a draft
    tr = (await api.call(CREATE_TR, {"i": tr_input(world, [(b2, 10)]), "k": key()}, token=wh1))["data"]["createStockTransfer"]
    async with db.transaction() as c:
        await stock.post_movement(c, None, warehouse_id=world.w1, batch_id=b2, product_id=prod["id"], movement_type="QUARANTINE", quarantined=3)
    r = await api.call(DISPATCH, {"t": tr["id"]}, token=wh1)
    assert code_of(r) == "INSUFFICIENT_STOCK" and (await balance(db, world.w1, b2))["qty_on_hand"] == 10
    assert (await query_one(db, select(T.stock_transfers.c.status).where(T.stock_transfers.c.id == uuid.UUID(tr["id"]))))["status"] == "DRAFT"
    assert await move_count(db, uuid.UUID(tr["id"])) == []


async def test_transfer_listing_scope(api, db, world):
    _, (b1,) = await setup(db, world, qty=(10,))
    wh1, wh3, admin_a, admin_b = [await api.token(world.users[n]) for n in ("wh1", "wh3", "admin_a", "admin_b")]
    to_w3 = (await api.call(CREATE_TR, {"i": tr_input(world, [(b1, 1)]), "k": key()}, token=wh1))["data"]["createStockTransfer"]
    to_w2 = (await api.call(CREATE_TR, {"i": tr_input(world, [(b1, 1)], toWarehouseId=str(world.w2)), "k": key()}, token=admin_a))["data"]["createStockTransfer"]
    ids = [to_w3["id"], to_w2["id"]]

    async def seen(tok, **f):
        r = await api.call(LIST_TR, {"f": {"ids": ids, **f}}, token=tok)
        return {n["id"] for n in ((r.get("data") or {}).get("stockTransfers") or {"nodes": []})["nodes"]}, r
    assert (await seen(wh1))[0] == set(ids)  # source of both
    assert (await seen(wh3))[0] == {to_w3["id"]}  # destination of one, unrelated to the other
    assert (await seen(admin_b))[0] == {to_w3["id"]}
    assert (await seen(admin_a))[0] == set(ids)
    assert (await seen(await api.token(world.users["super"])))[0] == set(ids)
    assert (await seen(wh1, statuses=["DISPATCHED"]))[0] == set()
    assert (await seen(admin_a, statuses=["DRAFT"], warehouseId=str(world.w2)))[0] == {to_w2["id"]}
    assert code_of((await seen(wh1, warehouseId=str(world.w2)))[1]) == "NOT_FOUND"
    assert (await seen(wh1, search=to_w3["transferNumber"].lower()))[0] == {to_w3["id"]}
    assert code_of((await seen(wh1, warehouseId=str(world.w3)))[1]) == "NOT_FOUND"  # w3 is not visible to wh1
    assert code_of((await api.call(LIST_TR, {"f": None}, token=await api.token(world.users["shop"])))) == "FORBIDDEN"
    assert code_of((await api.call(LIST_TR, {"f": {"dateFrom": "2026-01-01", "dateTo": "2020-01-01"}}, token=wh1))) == "VALIDATION_FAILED"


# ================================================================================================================== audits
async def lines_of(db, audit_id):
    return {r["batch_id"]: r for r in await query_all(db, select(T.stock_audit_lines).where(T.stock_audit_lines.c.audit_id == uuid.UUID(audit_id)))}


async def test_audit_freezes_expected_and_applies_variance_only_on_approval(api, db, world):
    prod, (a, b) = await setup(db, world, qty=(50, 20))
    wh1, wh3, admin_a, admin_b = [await api.token(world.users[n]) for n in ("wh1", "wh3", "admin_a", "admin_b")]
    k = key()
    au = (await api.call(START, {"w": str(world.w1), "t": "CYCLE_COUNT", "z": None, "k": k}, token=wh1))["data"]["startStockAudit"]
    aid = au["id"]
    assert au["status"] == "OPEN" and re.fullmatch(r"AUD-\S+-\d{4}-\d{2}/\d{6}", au["auditNumber"]) and au["startedBy"] and au["warehouse"]["id"] == str(world.w1)
    assert (await api.call(START, {"w": str(world.w1), "t": "CYCLE_COUNT", "z": None, "k": k}, token=wh1))["extensions"]["idempotentReplay"] is True
    ln = await lines_of(db, aid)
    assert (ln[a]["expected_qty"], ln[b]["expected_qty"]) == (50, 20) and ln[a]["counted_qty"] is None

    # one live audit per warehouse; scope and role
    assert code_of(await api.call(START, {"w": str(world.w1), "t": "FULL", "z": None, "k": key()}, token=wh1)) == "VALIDATION_FAILED"
    assert code_of(await api.call(START, {"w": str(world.w1), "t": "FULL", "z": None, "k": key()}, token=wh3)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(START, {"w": str(world.w1), "t": "FULL", "z": None, "k": key()}, token=admin_a)) == "FORBIDDEN"

    # stock moves after the start: the frozen expectation does not
    async with db.transaction() as c:
        await stock.post_movement(c, None, warehouse_id=world.w1, batch_id=a, product_id=prod["id"], movement_type="RECEIPT", on_hand=5)
    assert (await lines_of(db, aid))[a]["expected_qty"] == 50

    # counts: only batches of the audit, no negatives or duplicates; nobody else's warehouse
    for bad in ([], [{"batchId": str(uuid.uuid4()), "countedQty": 1}], [{"batchId": str(a), "countedQty": -1}], [{"batchId": str(a), "countedQty": 1}, {"batchId": str(a), "countedQty": 2}]):
        assert code_of(await api.call(COUNT, {"a": aid, "c": bad}, token=wh1)) == "VALIDATION_FAILED", bad
    counts = [{"batchId": str(a), "countedQty": 47}, {"batchId": str(b), "countedQty": 20}]
    assert code_of(await api.call(COUNT, {"a": aid, "c": counts}, token=wh3)) == "NOT_FOUND"
    assert code_of(await api.call(COUNT, {"a": aid, "c": counts}, token=admin_a)) == "FORBIDDEN"
    sub = (await api.call(COUNT, {"a": aid, "c": counts}, token=wh1))["data"]["submitStockCount"]
    assert sub["status"] == "SUBMITTED" and sub["submittedAt"]
    assert (await api.call(COUNT, {"a": aid, "c": counts}, token=wh1))["data"]["submitStockCount"]["status"] == "SUBMITTED"  # same counts again: no change
    assert code_of(await api.call(COUNT, {"a": aid, "c": [{"batchId": str(a), "countedQty": 10}]}, token=wh1)) == "INVALID_STATE_TRANSITION"
    # nothing is applied until approval
    assert (await balance(db, world.w1, a))["qty_on_hand"] == 55
    assert await query_all(db, select(T.stock_adjustments).where(T.stock_adjustments.c.note == f"Audit {au['auditNumber']}")) == []

    # approval: ADMIN in scope only, with a reason to reject
    assert code_of(await api.call(DECIDE, {"a": aid, "d": "APPROVE", "r": None}, token=wh1)) == "FORBIDDEN"
    assert code_of(await api.call(DECIDE, {"a": aid, "d": "APPROVE", "r": None}, token=admin_b)) == "NOT_FOUND"
    assert code_of(await api.call(DECIDE, {"a": aid, "d": "REJECT", "r": " "}, token=admin_a)) == "VALIDATION_FAILED"
    done = (await api.call(DECIDE, {"a": aid, "d": "APPROVE", "r": None}, token=admin_a))["data"]["approveStockAudit"]
    assert done["status"] == "APPROVED" and done["approvedBy"] and done["approvedAt"]
    assert (await api.call(DECIDE, {"a": aid, "d": "APPROVE", "r": None}, token=admin_a))["data"]["approveStockAudit"]["status"] == "APPROVED"  # repeat: same record
    assert code_of(await api.call(DECIDE, {"a": aid, "d": "REJECT", "r": "late"}, token=admin_a)) == "INVALID_STATE_TRANSITION"
    # the variance (47 counted vs 50 expected = -3) is applied to the stock as it is now (55 -> 52); the matching batch gets no adjustment
    assert (await balance(db, world.w1, a))["qty_on_hand"] == 52 and (await balance(db, world.w1, b))["qty_on_hand"] == 20
    ln = await lines_of(db, aid)
    adj = await query_one(db, select(T.stock_adjustments).where(T.stock_adjustments.c.id == ln[a]["adjustment_id"]))
    assert (adj["direction"], adj["quantity"], adj["reason_code"], adj["status"]) == ("DECREASE", 3, "COUNT_CORRECTION", "POSTED")
    assert adj["requested_by"] == uuid.UUID(au["startedBy"]) and adj["approved_by"] == uuid.UUID(done["approvedBy"]) and ln[b]["adjustment_id"] is None
    assert [e["event_type"] for e in await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == adj["id"]))] == ["StockAdjusted"]
    await assert_reconciled(db, world.w1, a)
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(aid), T.audit_logs.c.action == "stock_audit.approve"))
    assert audit["after_data"]["adjustments"][0]["qtyDelta"] == -3

    # a finished audit frees the warehouse for the next one; an increase variance goes the other way
    au2 = (await api.call(START, {"w": str(world.w1), "t": "CYCLE_COUNT", "z": None, "k": key()}, token=wh1))["data"]["startStockAudit"]
    await api.call(COUNT, {"a": au2["id"], "c": [{"batchId": str(b), "countedQty": 25}]}, token=wh1)  # a cycle count may cover only some batches
    await api.call(DECIDE, {"a": au2["id"], "d": "APPROVE", "r": None}, token=admin_a)
    assert (await balance(db, world.w1, b))["qty_on_hand"] == 25 and (await balance(db, world.w1, a))["qty_on_hand"] == 52
    assert (await query_one(db, select(T.stock_adjustments.c.direction).where(T.stock_adjustments.c.id == (await lines_of(db, au2["id"]))[b]["adjustment_id"])))["direction"] == "INCREASE"


async def test_audit_rejection_full_count_and_atomic_failure(api, db, world):
    prod, (a, b) = await setup(db, world, qty=(10, 10), reserved=(8, 0))
    wh1, admin_a = await api.token(world.users["wh1"]), await api.token(world.users["admin_a"])
    # a zone of another warehouse is refused
    async with db.transaction() as c:
        zid = (await c.execute(insert(T.warehouse_zones).values(warehouse_id=world.w3, code="Z" + uuid.uuid4().hex[:6].upper(), name="Z", zone_type="AMBIENT").returning(T.warehouse_zones.c.id))).scalar_one()
    assert code_of(await api.call(START, {"w": str(world.w1), "t": "FULL", "z": str(zid), "k": key()}, token=wh1)) == "VALIDATION_FAILED"

    au = (await api.call(START, {"w": str(world.w1), "t": "FULL", "z": None, "k": key()}, token=wh1))["data"]["startStockAudit"]
    ln = await lines_of(db, au["id"])
    assert au["auditType"] == "FULL" and {a, b} <= ln.keys()
    # a full audit counts every batch
    assert code_of(await api.call(COUNT, {"a": au["id"], "c": [{"batchId": str(a), "countedQty": 1}]}, token=wh1)) == "VALIDATION_FAILED"
    counts = [{"batchId": str(x), "countedQty": r["expected_qty"]} for x, r in ln.items()]
    counts = [c if c["batchId"] != str(a) else {**c, "countedQty": 1} for c in counts]  # 10 expected, 1 counted, but 8 are reserved
    await api.call(COUNT, {"a": au["id"], "c": counts}, token=wh1)
    # the variance (-9) cannot be applied while 8 units are reserved: the whole approval fails and nothing is half-done
    r = await api.call(DECIDE, {"a": au["id"], "d": "APPROVE", "r": None}, token=admin_a)
    assert code_of(r) == "INSUFFICIENT_STOCK"
    assert (await balance(db, world.w1, a))["qty_on_hand"] == 10
    assert (await query_one(db, select(T.stock_audits.c.status).where(T.stock_audits.c.id == uuid.UUID(au["id"]))))["status"] == "SUBMITTED"
    assert all(v["adjustment_id"] is None for v in (await lines_of(db, au["id"])).values())
    # rejecting applies nothing and closes the session
    rej = (await api.call(DECIDE, {"a": au["id"], "d": "REJECT", "r": "recount tomorrow"}, token=admin_a))["data"]["approveStockAudit"]
    assert rej["status"] == "CANCELLED" and (await balance(db, world.w1, a))["qty_on_hand"] == 10
    assert code_of(await api.call(DECIDE, {"a": au["id"], "d": "APPROVE", "r": None}, token=admin_a)) == "INVALID_STATE_TRANSITION"
    # the starter and approver must differ; the roles keep them apart, and the database is the backstop
    with pytest.raises(DBAPIError):
        async with db.transaction() as c:
            await c.execute(text("UPDATE stock_audits SET approved_by = started_by WHERE id = :i"), {"i": uuid.UUID(au["id"])})


async def test_audit_listing_scope(api, db, world):
    await setup(db, world, qty=(3,))
    wh1, wh3, admin_a, admin_b = [await api.token(world.users[n]) for n in ("wh1", "wh3", "admin_a", "admin_b")]
    au = (await api.call(START, {"w": str(world.w1), "t": "CYCLE_COUNT", "z": None, "k": key()}, token=wh1))["data"]["startStockAudit"]

    async def seen(tok, **f):
        r = await api.call(LIST_AU, {"f": {"ids": [au["id"]], **f}}, token=tok)
        return [n["id"] for n in ((r.get("data") or {}).get("stockAudits") or {"nodes": []})["nodes"]], r
    assert (await seen(wh1))[0] == [au["id"]] and (await seen(admin_a))[0] == [au["id"]] and (await seen(await api.token(world.users["super"])))[0] == [au["id"]]
    assert (await seen(wh3))[0] == [] and (await seen(admin_b))[0] == []
    assert (await seen(wh1, statuses=["APPROVED"]))[0] == [] and (await seen(wh1, search=au["auditNumber"]))[0] == [au["id"]]
    assert code_of((await seen(wh3, warehouseId=str(world.w1)))[1]) == "NOT_FOUND"
    assert code_of(await api.call(LIST_AU, {"f": None}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"
    # leave no live audit behind: an open count cannot be decided, so it is submitted first
    counts = [{"batchId": str(b), "countedQty": r["expected_qty"]} for b, r in (await lines_of(db, au["id"])).items()]
    assert code_of(await api.call(DECIDE, {"a": au["id"], "d": "REJECT", "r": "too early"}, token=admin_a)) == "INVALID_STATE_TRANSITION"
    await api.call(COUNT, {"a": au["id"], "c": counts}, token=wh1)
    assert (await api.call(DECIDE, {"a": au["id"], "d": "REJECT", "r": "test cleanup"}, token=admin_a))["data"]["approveStockAudit"]["status"] == "CANCELLED"

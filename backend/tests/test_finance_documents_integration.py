"""FR-FIN-01, FR-FIN-02: delivery challans and GST invoices with immutable ledger posting. Real database; ledger, balances, stops and events are checked in tables."""
from __future__ import annotations

import asyncio
import uuid
from datetime import timedelta
from decimal import Decimal

import pytest
from sqlalchemy import func, select, update

from app.db import tables as T
from app.services.numbering import today_ist
from tests.conftest import code_of
from tests.order_helpers import (ALLOCATE, PACK, RECORD, add_batch, confirmed_order, exposure, fields, full_pick, key, make_scheme, ok, order_status, place, priced_product,
                                 trading_shop)
from tests.shop_helpers import query_all, query_one
from tests.test_delivery_integration import CHALLAN, HANDOVER, assign, make_rider, packed_order, plan
from tests.test_delivery_run_integration import running, short
from tests.conftest import make_user

pytestmark = pytest.mark.integration

D = Decimal
INV_FIELDS = ("id invoiceNumber orderId challanId shopId warehouseId gstRegistrationId invoiceDate dueDate sellerSnapshot buyerSnapshot placeOfSupplyState isInterstate currency taxableTotal "
              "cgstTotal sgstTotal igstTotal roundOff grandTotal generatedBy challan{ id } "
              "lines{ lineNo orderItemId batchId description hsnCode batchNo quantity unitPrice discountAmount taxableValue cgstRate sgstRate igstRate cgstAmount sgstAmount igstAmount lineTotal }")
INVOICE = "mutation($o: ID!, $s: ID, $k: String!){ generateGstInvoice(orderId:$o, stopId:$s, idempotencyKey:$k){ " + INV_FIELDS + " } }"
INVOICES = "query($f: ListFilter, $a: String, $n: Int = 50){ invoices(filter:$f, first:$n, after:$a){ totalCount nodes{ id invoiceNumber grandTotal } pageInfo{ endCursor hasNextPage } } }"
CHALLANS = "query($f: ListFilter, $n: Int = 50){ challans(filter:$f, first:$n){ totalCount nodes{ id challanNumber } } }"
STOP_DOCS = "query($f: ListFilter){ deliveryTrips(filter:$f, first: 5){ nodes{ id } } }"

INV, CH, LE, IB, ORD = T.invoices, T.challans, T.ledger_entries, T.invoice_balances, T.orders


async def tokens(api, world):
    return await api.token(world.users["wh1"]), await api.token(world.users["admin_a"])


async def make_invoice(api, order_id: str, tok: str, k: str | None = None) -> dict:
    return ok(await api.call(INVOICE, {"o": order_id, "s": None, "k": k or key()}, token=tok))


async def account(db, shop_id) -> dict:
    return dict(await query_one(db, select(T.credit_accounts).where(T.credit_accounts.c.shop_id == shop_id)))


async def pack_for(api, db, world, shop, tok, prod, qty) -> dict:
    """A PACKED order for a prepared shop and product (no challan)."""
    o = ok((await place(api, db, world, shop, tok, [(prod, qty)]))[1])
    picker = await api.token(world.users["wh1"])
    verifier = await api.token(await make_user(db, "WAREHOUSE", name="verifier", scopes=[("WAREHOUSE", world.w1)]))
    pl = ok(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=picker))
    ok(await api.call(RECORD, {"p": pl["id"], "l": full_pick(pl)}, token=picker))
    items = [{"orderItemId": o["items"][0]["id"], "batchId": ln["reservation"]["batchId"], "quantity": ln["reservation"]["quantity"]} for ln in pl["lines"]]
    ok(await api.call(PACK, {"p": pl["id"], "g": [{"barcode": "CTN-" + uuid.uuid4().hex[:10].upper(), "weightGrams": 900, "items": items}], "k": key()}, token=verifier))
    assert await order_status(db, o["id"]) == "PACKED"
    return o


def sum_of(lines: list[dict], name: str) -> Decimal:
    return sum((D(x[name]) for x in lines), D("0.00"))


def assert_lines_consistent(inv: dict) -> None:
    """Every line obeys quantity x price - discount = taxable and taxable + tax = total, and the lines add up to the invoice."""
    for ln in inv["lines"]:
        taxable = ln["quantity"] * D(ln["unitPrice"]) - D(ln["discountAmount"])
        assert D(ln["taxableValue"]) == taxable
        assert D(ln["lineTotal"]) == taxable + D(ln["cgstAmount"]) + D(ln["sgstAmount"]) + D(ln["igstAmount"])
    assert sum_of(inv["lines"], "taxableValue") == D(inv["taxableTotal"])
    assert sum_of(inv["lines"], "cgstAmount") == D(inv["cgstTotal"]) and sum_of(inv["lines"], "sgstAmount") == D(inv["sgstTotal"]) and sum_of(inv["lines"], "igstAmount") == D(inv["igstTotal"])
    assert D(inv["grandTotal"]) == D(inv["taxableTotal"]) + D(inv["cgstTotal"]) + D(inv["sgstTotal"]) + D(inv["igstTotal"]) + D(inv["roundOff"])
    assert D(inv["grandTotal"]) == D(inv["grandTotal"]).to_integral_value()  # whole rupees


# ================================================================================================================================ challan
async def test_challan_lists_the_packed_batches_and_is_issued_once(api, db, world):
    wh1, admin = await tokens(api, world)
    early = await confirmed_order(api, db, world, 2, name="ch-early")
    r = await api.call(CHALLAN, {"o": early["order"]["id"], "k": key()}, token=wh1)
    assert code_of(r) == "INVALID_STATE_TRANSITION" and r["errors"][0]["extensions"]["details"]["from"] == "CONFIRMED"  # nothing is packed yet

    ctx = await packed_order(api, db, world, 6, name="ch-a", stock=((4, 100), (10, 200)), challan=False)
    oid = ctx["order"]["id"]
    ch = ok(await api.call(CHALLAN, {"o": oid, "k": key()}, token=wh1))
    assert ch["challanNumber"].startswith("CH-WH-1-") and ch["orderId"] == oid and ch["shopId"] == str(ctx["shop"]["shop_id"]) and ch["warehouseId"] == str(world.w1)
    packed = {(str(r["order_item_id"]), str(r["batch_id"])): r["q"] for r in await query_all(db, select(T.package_items.c.order_item_id, T.package_items.c.batch_id, func.sum(T.package_items.c.quantity).label("q"))
                                                                                          .join(T.packages, T.packages.c.id == T.package_items.c.package_id).where(T.packages.c.order_id == uuid.UUID(oid))
                                                                                          .group_by(T.package_items.c.order_item_id, T.package_items.c.batch_id))}
    assert {(ln["orderItemId"], ln["batchId"]): ln["quantity"] for ln in ch["lines"]} == packed and sum(packed.values()) == 6 and len(packed) == 2

    again = ok(await api.call(CHALLAN, {"o": oid, "k": key()}, token=admin))  # a second request, under another key and another user, returns the challan that exists
    assert again["id"] == ch["id"] and again["challanNumber"] == ch["challanNumber"]
    n = await query_one(db, select(func.count()).select_from(CH).where(CH.c.order_id == uuid.UUID(oid)))
    assert n["count"] == 1
    sent = await query_all(db, select(T.outbox_events.c.event_type).where(T.outbox_events.c.aggregate_id == uuid.UUID(ch["id"])))
    assert [e["event_type"] for e in sent] == ["ChallanGenerated"]
    audit = await query_all(db, select(T.audit_logs.c.action, T.audit_logs.c.warehouse_id).where(T.audit_logs.c.entity_id == uuid.UUID(ch["id"])))
    assert [(a["action"], a["warehouse_id"]) for a in audit] == [("challan.issue", world.w1)]

    # who may ask
    assert code_of(await api.call(CHALLAN, {"o": oid, "k": key()}, token=await api.token(ctx["shop"]["user"]))) == "FORBIDDEN"
    wh3 = await api.token(world.users["wh3"])
    assert code_of(await api.call(CHALLAN, {"o": oid, "k": key()}, token=wh3)) == "NOT_FOUND"  # another warehouse's order does not exist for them
    assert code_of(await api.call(CHALLAN, {"o": str(uuid.uuid4()), "k": key()}, token=wh1)) == "NOT_FOUND"


async def test_challan_is_immutable_once_issued(api, db, world):
    ctx = await packed_order(api, db, world, 2, name="ch-imm")
    cid = uuid.UUID(ctx["challan"]["id"])
    for stmt in (update(CH).where(CH.c.id == cid).values(challan_number="HACKED"), CH.delete().where(CH.c.id == cid), T.challan_lines.delete().where(T.challan_lines.c.challan_id == cid)):
        with pytest.raises(Exception, match="append-only"):
            async with db.transaction() as c:
                await c.execute(stmt)


# ====================================================================================================================== handover needs a document
async def test_handover_needs_a_challan_or_an_invoice(api, db, world):
    wh1, admin = await tokens(api, world)
    a = await packed_order(api, db, world, 3, name="doc-a", challan=False)
    b = await packed_order(api, db, world, 2, name="doc-b", challan=False)
    rider = await make_rider(db, world, name="doc-rider")
    trip = ok(await assign(api, admin, plan([a, b], rider, warehouse=world.w1)))
    cartons = len(await query_all(db, select(T.packages.c.id).where(T.packages.c.order_id.in_([uuid.UUID(a["order"]["id"]), uuid.UUID(b["order"]["id"])]))))
    hand = {"t": trip["id"], "c": {"cartonCount": cartons}, "n": None}

    r = await api.call(HANDOVER, {**hand, "k": key()}, token=wh1)
    assert code_of(r) == "VALIDATION_FAILED" and fields(r) == [("tripId", "DOCUMENT_REQUIRED")]
    assert all(n in r["errors"][0]["extensions"]["fields"][0]["message"] for n in (a["order"]["orderNumber"], b["order"]["orderNumber"]))
    assert await order_status(db, a["order"]["id"]) == "PACKED" and (await query_one(db, select(T.delivery_trips.c.status).where(T.delivery_trips.c.id == uuid.UUID(trip["id"]))))["status"] == "ASSIGNED"

    ok(await api.call(CHALLAN, {"o": a["order"]["id"], "k": key()}, token=wh1))  # one order covered is still not enough
    assert fields(await api.call(HANDOVER, {**hand, "k": key()}, token=wh1)) == [("tripId", "DOCUMENT_REQUIRED")]
    inv = await make_invoice(api, b["order"]["id"], wh1)  # an invoice is as good as a challan
    ok(await api.call(HANDOVER, {**hand, "k": key()}, token=wh1))

    stops = {r["order_id"]: r for r in await query_all(db, select(T.delivery_stops).where(T.delivery_stops.c.trip_id == uuid.UUID(trip["id"])))}
    sa, sb = stops[uuid.UUID(a["order"]["id"])], stops[uuid.UUID(b["order"]["id"])]
    assert (sa["challan_id"], sa["invoice_id"]) == (uuid.UUID(await _challan_of(db, a["order"]["id"])), None)
    assert (sb["invoice_id"], sb["challan_id"]) == (uuid.UUID(inv["id"]), None)


async def _challan_of(db, order_id: str) -> str:
    return str((await query_one(db, select(CH.c.id).where(CH.c.order_id == uuid.UUID(order_id))))["id"])


# ======================================================================================================================== invoice posting
async def test_invoice_is_priced_posted_and_releases_credit_exposure(api, db, world):
    wh1, admin = await tokens(api, world)
    ctx = await packed_order(api, db, world, 6, name="inv-b", stock=((4, 100), (10, 200)), challan=False)
    o, shop_id = ctx["order"], ctx["shop"]["shop_id"]
    before, reserved = await account(db, shop_id), await exposure(db, shop_id)
    assert reserved == D(o["grandTotal"]) and before["outstanding_balance"] == D("0.00")

    inv = await make_invoice(api, o["id"], wh1)
    assert inv["invoiceNumber"].startswith("INV-WH-1-") and inv["orderId"] == o["id"] and inv["currency"] == "INR" and inv["challanId"] is None
    assert inv["invoiceDate"] == today_ist().isoformat() and inv["dueDate"] == (today_ist() + timedelta(days=30)).isoformat()  # credit terms of the shop
    assert inv["isInterstate"] is False and inv["placeOfSupplyState"] == "19" and D(inv["igstTotal"]) == 0
    assert D(inv["taxableTotal"]) == D("600.00") and D(inv["cgstTotal"]) == D("36.00") and D(inv["sgstTotal"]) == D("36.00") and D(inv["grandTotal"]) == D("672.00") == D(o["grandTotal"])
    assert len(inv["lines"]) == 2 and sorted(ln["quantity"] for ln in inv["lines"]) == [2, 4] and [ln["lineNo"] for ln in inv["lines"]] == [1, 2]
    assert all(ln["hsnCode"] and ln["batchNo"] and ln["description"] and D(ln["cgstRate"]) == D("6.00") and D(ln["sgstRate"]) == D("6.00") and D(ln["igstRate"]) == 0 for ln in inv["lines"])
    assert_lines_consistent(inv)
    # the parties are frozen on the invoice
    assert inv["sellerSnapshot"]["gstin"] == "19ABCDE1234F1Z5" and inv["sellerSnapshot"]["warehouse"]["code"] == "WH-1"
    assert inv["buyerSnapshot"]["gstin"] == ctx["shop"]["gstin"] and inv["buyerSnapshot"]["shopId"] == str(shop_id) and inv["buyerSnapshot"]["deliveryAddress"]["state_code"] == "19"

    # the ledger: one debit, the balance moves, reserved exposure is released, the invoice starts unpaid
    iid = uuid.UUID(inv["id"])
    led = await query_all(db, select(LE).where(LE.c.reference_id == iid))
    assert len(led) == 1 and led[0]["entry_type"] == "INVOICE" and led[0]["debit"] == D("672.00") and led[0]["credit"] == 0 and led[0]["shop_id"] == shop_id and led[0]["balance_after"] == D("672.00")
    after = await account(db, shop_id)
    assert after["outstanding_balance"] == D("672.00") and after["reserved_amount"] == D("0.00")
    bal = await query_one(db, select(IB).where(IB.c.invoice_id == iid))
    assert (bal["invoice_total"], bal["amount_paid"], bal["amount_credited"], bal["shop_id"]) == (D("672.00"), D("0.00"), D("0.00"), shop_id)
    order = await query_one(db, select(ORD.c.status, ORD.c.credit_check).where(ORD.c.id == uuid.UUID(o["id"])))
    assert order["status"] == "PACKED" and order["credit_check"]["exposureReserved"] == "0.00" and order["credit_check"]["exposureReleasedOnInvoice"] == "672.00"
    sent = await query_all(db, select(T.outbox_events.c.payload).where(T.outbox_events.c.aggregate_id == iid))
    assert [(e["payload"]["eventType"], e["payload"]["data"]["grandTotal"]) for e in sent] == [("InvoiceGenerated", "672.00")]
    assert (await query_one(db, select(T.audit_logs.c.action).where(T.audit_logs.c.entity_id == iid)))["action"] == "invoice.issue"

    # asking again returns the invoice; nothing is posted twice
    again = await make_invoice(api, o["id"], admin)
    assert again["id"] == inv["id"] and again["invoiceNumber"] == inv["invoiceNumber"]
    assert (await query_one(db, select(func.count()).select_from(LE).where(LE.c.reference_id == iid)))["count"] == 1
    assert (await account(db, shop_id))["outstanding_balance"] == D("672.00")

    # an issued invoice and its lines cannot be changed
    for stmt in (update(INV).where(INV.c.id == iid).values(grand_total=D("1.00")), T.invoice_lines.delete().where(T.invoice_lines.c.invoice_id == iid), update(LE).where(LE.c.reference_id == iid).values(debit=D("1.00"))):
        with pytest.raises(Exception, match="append-only"):
            async with db.transaction() as c:
                await c.execute(stmt)


async def test_invoice_with_a_challan_links_it_and_a_second_invoice_for_the_shop_stacks_the_balance(api, db, world):
    wh1, _ = await tokens(api, world)
    shop = await trading_shop(db, world, name="stack")
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world)
    await add_batch(db, world, prod, 50, days=100)
    first, second = await pack_for(api, db, world, shop, tok, prod, 3), await pack_for(api, db, world, shop, tok, prod, 2)
    ch = ok(await api.call(CHALLAN, {"o": first["id"], "k": key()}, token=wh1))
    i1, i2 = await make_invoice(api, first["id"], wh1), await make_invoice(api, second["id"], wh1)
    assert i1["challanId"] == ch["id"] and i1["challan"]["id"] == ch["id"] and i2["challanId"] is None
    assert (D(i1["grandTotal"]), D(i2["grandTotal"])) == (D("336.00"), D("224.00"))
    led = await query_all(db, select(LE.c.debit, LE.c.balance_after).where(LE.c.shop_id == shop["shop_id"]).order_by(LE.c.created_at, LE.c.id))
    assert [(x["debit"], x["balance_after"]) for x in led] == [(D("336.00"), D("336.00")), (D("224.00"), D("560.00"))]
    acct = await account(db, shop["shop_id"])
    assert acct["outstanding_balance"] == D("560.00") and acct["reserved_amount"] == D("0.00")


async def test_percentage_scheme_is_shared_across_batches_and_matches_the_order(api, db, world):
    wh1, _ = await tokens(api, world)
    shop = await trading_shop(db, world, name="pct")
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world)
    await make_scheme(db, world, prod, pct="10.00", min_qty=5)
    await add_batch(db, world, prod, 6, days=100)
    await add_batch(db, world, prod, 20, days=200)
    o = await pack_for(api, db, world, shop, tok, prod, 10)
    assert D(o["discountTotal"]) == D("100.00") and D(o["grandTotal"]) == D("1008.00")
    inv = await make_invoice(api, o["id"], wh1)
    assert sorted((ln["quantity"], D(ln["discountAmount"]), D(ln["taxableValue"])) for ln in inv["lines"]) == [(4, D("40.00"), D("360.00")), (6, D("60.00"), D("540.00"))]
    assert D(inv["taxableTotal"]) == D(o["subtotal"]) - D(o["discountTotal"]) and D(inv["grandTotal"]) == D(o["grandTotal"]) and D(inv["roundOff"]) == D(o["roundOff"])
    assert_lines_consistent(inv)


async def test_bonus_units_are_free_lines_that_keep_the_taxable_value(api, db, world):
    wh1, _ = await tokens(api, world)
    shop = await trading_shop(db, world, name="bonus")
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world)
    await make_scheme(db, world, prod, kind="BONUS_QUANTITY", min_qty=5, pct=None, bonus=1)
    await add_batch(db, world, prod, 8, days=100)
    await add_batch(db, world, prod, 20, days=200)
    o = await pack_for(api, db, world, shop, tok, prod, 10)  # ten paid and two free units are packed
    assert o["items"][0]["bonusQty"] == 2
    inv = await make_invoice(api, o["id"], wh1)
    lines = sorted(inv["lines"], key=lambda ln: ln["lineNo"])
    assert [(ln["quantity"], D(ln["discountAmount"]), D(ln["taxableValue"])) for ln in lines] == [(8, D("0.00"), D("800.00")), (4, D("200.00"), D("200.00"))]  # free units are shown as a discount
    assert D(inv["taxableTotal"]) == D("1000.00") == D(o["subtotal"]) and D(inv["grandTotal"]) == D(o["grandTotal"]) == D("1120.00")
    assert_lines_consistent(inv)


async def test_interstate_supply_is_taxed_as_igst(api, db, world):
    wh1, _ = await tokens(api, world)
    ctx = await packed_order(api, db, world, 4, name="igst", challan=False)
    oid = uuid.UUID(ctx["order"]["id"])
    snap = dict((await query_one(db, select(ORD.c.delivery_address_snapshot).where(ORD.c.id == oid)))["delivery_address_snapshot"])
    snap["state_code"] = "27"
    async with db.transaction() as c:
        await c.execute(update(ORD).where(ORD.c.id == oid).values(delivery_address_snapshot=snap))
    inv = await make_invoice(api, str(oid), wh1)
    assert inv["isInterstate"] is True and inv["placeOfSupplyState"] == "27"
    assert (D(inv["cgstTotal"]), D(inv["sgstTotal"]), D(inv["igstTotal"])) == (D("0.00"), D("0.00"), D("48.00")) and D(inv["grandTotal"]) == D("448.00")
    assert all(D(ln["igstRate"]) == D("12.00") and D(ln["cgstRate"]) == 0 and D(ln["sgstRate"]) == 0 for ln in inv["lines"])
    assert_lines_consistent(inv)


async def test_units_the_shop_rejected_are_not_billed(api, db, world):
    run = await running(api, db, world)
    await run.deliver(run.sa, rejects=short(run), note="One strip damaged")
    assert await order_status(db, run.a["order"]["id"]) == "PARTIALLY_DELIVERED"
    inv = await make_invoice(api, run.a["order"]["id"], run.wh1)
    assert sum(ln["quantity"] for ln in inv["lines"]) == 5 and sorted(ln["quantity"] for ln in inv["lines"]) == [2, 3]  # six packed, one rejected
    assert D(inv["taxableTotal"]) == D("500.00") and D(inv["grandTotal"]) == D("560.00") and D(inv["grandTotal"]) < D(run.a["order"]["grandTotal"])
    assert inv["challanId"] == run.a["challan"]["id"]  # the challan that travelled with the goods
    assert (await account(db, run.a["shop"]["shop_id"]))["outstanding_balance"] == D("560.00")
    stop = await run.stop_row(run.sa)
    assert stop["invoice_id"] == uuid.UUID(inv["id"]) and stop["challan_id"] == uuid.UUID(run.a["challan"]["id"])  # the stop shows both documents


# ============================================================================================================================ refusals
async def test_invoice_refusals_change_nothing(api, db, world):
    wh1, _ = await tokens(api, world)
    early = await confirmed_order(api, db, world, 2, name="inv-early")
    r = await api.call(INVOICE, {"o": early["order"]["id"], "s": None, "k": key()}, token=wh1)
    assert code_of(r) == "INVALID_STATE_TRANSITION" and r["errors"][0]["extensions"]["details"]["from"] == "CONFIRMED"

    ctx = await packed_order(api, db, world, 3, name="inv-nogst", challan=False)
    o, shop_id = ctx["order"], ctx["shop"]["shop_id"]
    async with db.transaction() as c:
        await c.execute(update(T.shops).where(T.shops.c.id == shop_id).values(gstin=None))
    before = await account(db, shop_id)
    r = await api.call(INVOICE, {"o": o["id"], "s": None, "k": key()}, token=wh1)
    assert code_of(r) == "VALIDATION_FAILED" and fields(r) == [("orderId", "BUYER_GSTIN_MISSING")]
    assert (await query_one(db, select(func.count()).select_from(INV).where(INV.c.order_id == uuid.UUID(o["id"]))))["count"] == 0
    assert await account(db, shop_id) == before and (await query_all(db, select(LE.c.id).where(LE.c.shop_id == shop_id))) == []

    async with db.transaction() as c:  # once the GSTIN is on record the same request works
        await c.execute(update(T.shops).where(T.shops.c.id == shop_id).values(gstin=ctx["shop"]["gstin"]))
    ok(await api.call(INVOICE, {"o": o["id"], "s": None, "k": key()}, token=wh1))

    bad_stop = await api.call(INVOICE, {"o": early["order"]["id"], "s": str(uuid.uuid4()), "k": key()}, token=wh1)
    assert code_of(bad_stop) == "VALIDATION_FAILED" and fields(bad_stop) == [("stopId", "STOP_NOT_ON_ORDER")]
    assert code_of(await api.call(INVOICE, {"o": o["id"], "s": None, "k": key()}, token=await api.token(ctx["shop"]["user"]))) == "FORBIDDEN"
    assert code_of(await api.call(INVOICE, {"o": o["id"], "s": None, "k": key()}, token=await api.token(world.users["wh3"]))) == "NOT_FOUND"


async def test_two_requests_at_once_issue_one_invoice(api, db, world):
    wh1, admin = await tokens(api, world)
    ctx = await packed_order(api, db, world, 5, name="inv-race", challan=False)
    o, shop_id = ctx["order"], ctx["shop"]["shop_id"]
    a, b = await asyncio.gather(api.call(INVOICE, {"o": o["id"], "s": None, "k": key()}, token=wh1), api.call(INVOICE, {"o": o["id"], "s": None, "k": key()}, token=admin))
    a, b = ok(a), ok(b)
    assert a["id"] == b["id"]
    assert (await query_one(db, select(func.count()).select_from(INV).where(INV.c.order_id == uuid.UUID(o["id"]))))["count"] == 1
    assert (await account(db, shop_id))["outstanding_balance"] == D(a["grandTotal"]) and (await account(db, shop_id))["reserved_amount"] == D("0.00")
    assert (await query_one(db, select(func.count()).select_from(LE).where(LE.c.shop_id == shop_id)))["count"] == 1


async def test_idempotent_replay_and_key_reuse(api, db, world):
    wh1, _ = await tokens(api, world)
    ctx = await packed_order(api, db, world, 2, name="inv-key", challan=False)
    k = key()
    first = ok(await api.call(INVOICE, {"o": ctx["order"]["id"], "s": None, "k": k}, token=wh1))
    again = ok(await api.call(INVOICE, {"o": ctx["order"]["id"], "s": None, "k": k}, token=wh1))
    assert first["id"] == again["id"]
    other = await packed_order(api, db, world, 2, name="inv-key2", challan=False)
    reused = await api.call(INVOICE, {"o": other["order"]["id"], "s": None, "k": k}, token=wh1)
    assert code_of(reused) == "IDEMPOTENCY_KEY_REUSED"
    assert (await query_all(db, select(INV.c.id).where(INV.c.order_id == uuid.UUID(other["order"]["id"])))) == []


# ============================================================================================================================== lists
async def test_invoice_and_challan_lists_are_scoped_filtered_and_paged(api, db, world):
    wh1, admin = await tokens(api, world)
    shop = await trading_shop(db, world, name="list")
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world)
    await add_batch(db, world, prod, 50, days=100)
    o1, o2, o3 = [await pack_for(api, db, world, shop, tok, prod, n) for n in (1, 2, 3)]
    c1 = ok(await api.call(CHALLAN, {"o": o1["id"], "k": key()}, token=wh1))
    c2 = ok(await api.call(CHALLAN, {"o": o2["id"], "k": key()}, token=wh1))
    i1, i2, i3 = [await make_invoice(api, o["id"], wh1) for o in (o1, o2, o3)]
    mine = {"ids": [i1["id"], i2["id"], i3["id"]]}

    # staff see their warehouses' documents, newest first, and can page through them
    r = ok(await api.call(INVOICES, {"f": mine}, token=wh1))
    got = [n["id"] for n in r["nodes"]]
    assert r["totalCount"] == 3 and sorted(got) == sorted(mine["ids"]) and got == sorted(got, reverse=True)  # same date, then id descending
    p1 = ok(await api.call(INVOICES, {"f": mine, "n": 2}, token=wh1))
    p2 = ok(await api.call(INVOICES, {"f": mine, "n": 2, "a": p1["pageInfo"]["endCursor"]}, token=wh1))
    assert p1["pageInfo"]["hasNextPage"] and not p2["pageInfo"]["hasNextPage"] and [n["id"] for n in p1["nodes"]] + [n["id"] for n in p2["nodes"]] == got
    # the shop's own, and nobody else's
    assert ok(await api.call(INVOICES, {"f": mine}, token=tok))["totalCount"] == 3
    stranger = await trading_shop(db, world, name="list-stranger")
    assert ok(await api.call(INVOICES, {"f": mine}, token=await api.token(stranger["user"])))["totalCount"] == 0
    assert code_of(await api.call(INVOICES, {"f": {**mine, "shopId": str(shop["shop_id"])}}, token=await api.token(stranger["user"]))) == "NOT_FOUND"
    assert ok(await api.call(INVOICES, {"f": mine}, token=await api.token(world.users["wh3"])))["totalCount"] == 0  # another warehouse
    assert ok(await api.call(INVOICES, {"f": {**mine, "warehouseId": str(world.w1)}}, token=admin))["totalCount"] == 3
    assert code_of(await api.call(INVOICES, {"f": {**mine, "warehouseId": str(world.w3)}}, token=admin)) == "NOT_FOUND"
    # filters
    assert ok(await api.call(INVOICES, {"f": {**mine, "search": i2["invoiceNumber"].lower()}}, token=wh1))["totalCount"] == 1
    assert ok(await api.call(INVOICES, {"f": {**mine, "dateFrom": (today_ist() + timedelta(days=1)).isoformat()}}, token=wh1))["totalCount"] == 0
    assert ok(await api.call(INVOICES, {"f": {**mine, "dateFrom": today_ist().isoformat(), "dateTo": today_ist().isoformat()}}, token=wh1))["totalCount"] == 3
    assert code_of(await api.call(INVOICES, {"f": mine, "n": 101}, token=wh1)) == "PAGE_SIZE_EXCEEDED"

    cl = ok(await api.call(CHALLANS, {"f": {"ids": [c1["id"], c2["id"]]}}, token=wh1))
    assert [n["id"] for n in cl["nodes"]] == [c2["id"], c1["id"]] and cl["totalCount"] == 2  # newest first
    assert ok(await api.call(CHALLANS, {"f": {"ids": [c1["id"], c2["id"]]}}, token=tok))["totalCount"] == 2
    assert ok(await api.call(CHALLANS, {"f": {"ids": [c1["id"], c2["id"]]}}, token=await api.token(stranger["user"])))["totalCount"] == 0
    assert ok(await api.call(CHALLANS, {"f": {"ids": [c1["id"], c2["id"]]}}, token=await api.token(world.users["wh3"])))["totalCount"] == 0

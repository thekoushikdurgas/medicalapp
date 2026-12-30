"""FR-PRC-02/03/05/06: purchase orders, goods receipts that post stock, discrepancies, purchase report. Real database."""
from __future__ import annotations

import re
import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import func, insert, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.db import tables as T
from tests.catalogue_helpers import make_product, make_tax_rate, refs, uid
from tests.conftest import code_of, make_user
from tests.shop_helpers import new_gstin, query_all, query_one
from tests.stock_helpers import assert_reconciled, balance

pytestmark = pytest.mark.integration

PO_FIELDS = """id poNumber supplierId warehouseId status orderDate expectedDate currency subtotal taxTotal grandTotal notes createdBy approvedBy approvedAt version
  supplier{ id name } warehouse{ id } items{ productId orderedQty receivedQty unitCost taxRateId lineTotal product{ id } taxRate{ id } } """
CREATE_PO = "mutation($i: PurchaseOrderInput!, $k: String!){ createPurchaseOrder(input:$i, idempotencyKey:$k){ " + PO_FIELDS + " } }"
DECIDE_PO = "mutation($p: ID!, $d: ReviewDecision!, $r: String){ approvePurchaseOrder(purchaseOrderId:$p, decision:$d, reason:$r){ " + PO_FIELDS + " } }"
LIST_PO = "query($f: ListFilter){ purchaseOrders(filter:$f, first: 50){ totalCount nodes{ id poNumber status items{ productId } } } }"
GRN_FIELDS = """id grnNumber purchaseOrderId supplierId warehouseId supplierInvoiceNo supplierInvoiceDate status receivedBy postedAt version
  purchaseOrder{ id status } supplier{ id } items{ productId batchId receivedQty acceptedQty rejectedQty unitCost poItemId batch{ batchNo expiryDate mrp } product{ id } } """
CREATE_GRN = "mutation($i: SupplierPurchaseInput!, $k: String!){ createSupplierPurchase(input:$i, idempotencyKey:$k){ " + GRN_FIELDS + " } }"
DISCREPANCY = "mutation($i: ReceiptDiscrepancyInput!, $k: String!){ recordReceiptDiscrepancy(input:$i, idempotencyKey:$k){ id goodsReceiptId goodsReceiptItemId discrepancyType quantity note status goodsReceipt{ id } } }"
REPORT = "query($a: Date!, $b: Date!, $w: ID, $s: ID){ purchaseReport(dateFrom:$a, dateTo:$b, warehouseId:$w, supplierId:$s){ columns{ key type } rows generatedAt truncated } }"


def key() -> str:
    return "prc-" + uuid.uuid4().hex


@pytest_asyncio.fixture(scope="module", autouse=True)
async def shelf_life_policy(db, world):
    """w1 refuses stock with less than 90 days of life; restored afterwards (the policy row is shared by other modules)."""
    async with db.transaction() as c:
        for w in (world.w1, world.w2, world.w3):
            await c.execute(pg_insert(T.warehouse_policies).values(warehouse_id=w).on_conflict_do_nothing())
        old = (await c.execute(select(T.warehouse_policies.c.min_receipt_shelf_life_days).where(T.warehouse_policies.c.warehouse_id == world.w1))).scalar_one()
        await c.execute(update(T.warehouse_policies).where(T.warehouse_policies.c.warehouse_id == world.w1).values(min_receipt_shelf_life_days=90))
    yield
    async with db.transaction() as c:
        await c.execute(update(T.warehouse_policies).where(T.warehouse_policies.c.warehouse_id == world.w1).values(min_receipt_shelf_life_days=old))


@pytest_asyncio.fixture(scope="module")
async def admin2(db, world):
    """A second administrator of branch A: purchase orders need an approver other than the creator."""
    return await make_user(db, "ADMIN", name="admin_a2", scopes=[("BRANCH", world.branch_a)])


async def supplier(db, *, status="ACTIVE") -> uuid.UUID:
    g = new_gstin()
    async with db.transaction() as c:
        return (await c.execute(insert(T.suppliers).values(code="SUP-" + uid(), name="Supplier " + uid(), gstin=g, pan=g[2:12], contact_name="Contact", phone="+919830011122", address_line1="1 Road",
                                                           city="Kolkata", state_code="19", status=status).returning(T.suppliers.c.id))).scalar_one()


async def products(db, n=2, **kw):
    ref = await refs(db)
    return [await make_product(db, ref, price=None, **kw) for _ in range(n)], ref


def po_input(world, sup, items, /, **over):
    base = {"supplierId": str(sup), "warehouseId": str(world.w1), "items": items, "submitForApproval": True}
    base.update(over)
    return base


def po_item(prod, tax, qty=10, cost="12.50"):
    return {"productId": str(prod["id"]), "orderedQty": qty, "unitCost": cost, "taxRateId": str(tax)}


async def approved_po(api, db, world, admin2, sup, items):
    admin_a, a2 = await api.token(world.users["admin_a"]), await api.token(admin2)
    po = (await api.call(CREATE_PO, {"i": po_input(world, sup, items), "k": key()}, token=admin_a))["data"]["createPurchaseOrder"]
    return (await api.call(DECIDE_PO, {"p": po["id"], "d": "APPROVE"}, token=a2))["data"]["approvePurchaseOrder"]


def line(prod, **over):
    base = {"productId": str(prod["id"]), "batchNo": "b" + uid(), "expiryDate": str(date.today() + timedelta(days=365)), "mrp": "30.00", "receivedQty": 10, "acceptedQty": 10,
            "rejectedQty": 0, "unitCost": "20.00"}
    base.update(over)
    return base


def grn_input(world, sup, lines, /, **over):
    base = {"warehouseId": str(world.w1), "supplierId": str(sup), "supplierInvoiceNo": "INV-" + uid(), "supplierInvoiceDate": str(date.today()), "lines": lines}
    base.update(over)
    return base


# ============================================================================================================ purchase orders
async def test_purchase_order_totals_numbering_and_idempotency(api, db, world):
    (p1, p2), _ = await products(db)
    t12, t5 = await make_tax_rate(db, "12.00"), await make_tax_rate(db, "5.00")
    sup = await supplier(db)
    admin_a = await api.token(world.users["admin_a"])
    k = key()
    inp = po_input(world, sup, [po_item(p1, t12, 10, "12.50"), po_item(p2, t5, 3, "33.33")], notes="monthly", expectedDate=str(date.today() + timedelta(days=7)))
    po = (await api.call(CREATE_PO, {"i": inp, "k": k}, token=admin_a))["data"]["createPurchaseOrder"]
    assert (po["subtotal"], po["taxTotal"], po["grandTotal"]) == ("224.99", "20.00", "244.99") and po["currency"] == "INR"  # 125.00 + 99.99; 15.00 + 5.00 (4.9995)
    assert po["status"] == "PENDING_APPROVAL" and po["poNumber"].startswith("PO-WH-1-") and po["createdBy"] == str(world.users["admin_a"]["id"]) and po["approvedBy"] is None
    assert {i["productId"]: (i["orderedQty"], i["receivedQty"], i["unitCost"], i["lineTotal"]) for i in po["items"]} == {
        str(p1["id"]): (10, 0, "12.50", "125.00"), str(p2["id"]): (3, 0, "33.33", "99.99")}
    assert po["supplier"]["id"] == str(sup) and po["warehouse"]["id"] == str(world.w1) and po["items"][0]["product"]["id"] and po["items"][0]["taxRate"]["id"]
    replay = await api.call(CREATE_PO, {"i": inp, "k": k}, token=admin_a)
    assert replay["data"]["createPurchaseOrder"]["id"] == po["id"] and replay["extensions"]["idempotentReplay"] is True
    assert code_of(await api.call(CREATE_PO, {"i": {**inp, "notes": "other"}, "k": k}, token=admin_a)) == "IDEMPOTENCY_KEY_REUSED"
    assert len(await query_all(db, select(T.purchase_orders).where(T.purchase_orders.c.id == uuid.UUID(po["id"])))) == 1

    draft = (await api.call(CREATE_PO, {"i": po_input(world, sup, [po_item(p1, t12)], submitForApproval=False), "k": key()}, token=admin_a))["data"]["createPurchaseOrder"]
    n1, n2 = (int(re.search(r"(\d+)$", x["poNumber"]).group(1)) for x in (po, draft))
    assert draft["status"] == "DRAFT" and n2 == n1 + 1  # gapless, same series
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(po["id"]), T.audit_logs.c.action == "purchase_order.create"))
    assert audit["warehouse_id"] == world.w1 and audit["after_data"]["grandTotal"] == "244.99"


async def test_purchase_order_validation_and_authority(api, db, world):
    (p1,), _ = await products(db, 1)
    (dead,), _ = await products(db, 1, status="DRAFT")
    t12 = await make_tax_rate(db, "12.00")
    async with db.transaction() as c:
        ended = (await c.execute(insert(T.tax_rates).values(code="OLD-" + uid(), name="old", rate=Decimal("5.00"), effective_from=date.today() - timedelta(days=90),
                                                            effective_to=date.today() - timedelta(days=1)).returning(T.tax_rates.c.id))).scalar_one()
    sup, off = await supplier(db), await supplier(db, status="INACTIVE")
    admin_a, wh1, sup_admin = await api.token(world.users["admin_a"]), await api.token(world.users["wh1"]), await api.token(world.users["super"])
    ok_items = [po_item(p1, t12)]
    bad = [
        ({"items": []}, "VALIDATION_FAILED"),
        ({"items": [po_item(p1, t12), po_item(p1, t12)]}, "VALIDATION_FAILED"),
        ({"items": [po_item(p1, t12, qty=0)]}, "VALIDATION_FAILED"),
        ({"items": [po_item(p1, t12, cost="-1.00")]}, "VALIDATION_FAILED"),
        ({"items": [po_item(p1, t12, cost="1.005")]}, "VALIDATION_FAILED"),
        ({"items": [po_item(dead, t12)]}, "VALIDATION_FAILED"),
        ({"items": [po_item(p1, ended)]}, "VALIDATION_FAILED"),
        ({"items": [po_item(p1, uuid.uuid4())]}, "VALIDATION_FAILED"),
        ({"items": [po_item(p1, t12, qty=1_000_001)]}, "VALIDATION_FAILED"),
        ({"expectedDate": str(date.today() - timedelta(days=1))}, "VALIDATION_FAILED"),
        ({"supplierId": str(off)}, "VALIDATION_FAILED"),
        ({"supplierId": str(uuid.uuid4())}, "VALIDATION_FAILED"),
        ({"warehouseId": str(world.w3)}, "SCOPE_VIOLATION"),
        ({"warehouseId": str(uuid.uuid4())}, "SCOPE_VIOLATION"),
    ]
    for over, code in bad:
        assert code_of(await api.call(CREATE_PO, {"i": po_input(world, sup, ok_items, **over), "k": key()}, token=admin_a)) == code, over
    assert (await api.call(CREATE_PO, {"i": po_input(world, sup, [po_item(p1, t12, cost="0.00")]), "k": key()}, token=admin_a))["data"]["createPurchaseOrder"]["grandTotal"] == "0.00"  # rate >= 0
    for tok in (wh1, sup_admin):  # only administrators raise purchase orders
        assert code_of(await api.call(CREATE_PO, {"i": po_input(world, sup, ok_items), "k": key()}, token=tok)) == "FORBIDDEN"


async def test_purchase_order_approval_flow(api, db, world, admin2):
    (p1,), _ = await products(db, 1)
    t12 = await make_tax_rate(db, "12.00")
    sup = await supplier(db)
    admin_a, a2, admin_b, wh1 = await api.token(world.users["admin_a"]), await api.token(admin2), await api.token(world.users["admin_b"]), await api.token(world.users["wh1"])
    po = (await api.call(CREATE_PO, {"i": po_input(world, sup, [po_item(p1, t12)]), "k": key()}, token=admin_a))["data"]["createPurchaseOrder"]
    assert code_of(await api.call(DECIDE_PO, {"p": po["id"], "d": "APPROVE"}, token=admin_a)) == "SEPARATION_OF_DUTIES"
    assert code_of(await api.call(DECIDE_PO, {"p": po["id"], "d": "APPROVE"}, token=admin_b)) == "NOT_FOUND"
    assert code_of(await api.call(DECIDE_PO, {"p": po["id"], "d": "APPROVE"}, token=wh1)) == "FORBIDDEN"
    assert code_of(await api.call(DECIDE_PO, {"p": str(uuid.uuid4()), "d": "APPROVE"}, token=a2)) == "NOT_FOUND"
    done = (await api.call(DECIDE_PO, {"p": po["id"], "d": "APPROVE"}, token=a2))["data"]["approvePurchaseOrder"]
    assert done["status"] == "APPROVED" and done["approvedBy"] == str(admin2["id"]) and done["approvedAt"]
    assert (await api.call(DECIDE_PO, {"p": po["id"], "d": "APPROVE"}, token=a2))["data"]["approvePurchaseOrder"]["approvedAt"] == done["approvedAt"]
    assert code_of(await api.call(DECIDE_PO, {"p": po["id"], "d": "REJECT", "r": "changed mind"}, token=a2)) == "INVALID_STATE_TRANSITION"
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == uuid.UUID(po["id"])))
    assert [e["event_type"] for e in ev] == ["PurchaseOrderApproved"] and ev[0]["payload"]["data"]["grandTotal"] == po["grandTotal"]

    other = (await api.call(CREATE_PO, {"i": po_input(world, sup, [po_item(p1, t12)], submitForApproval=False), "k": key()}, token=admin_a))["data"]["createPurchaseOrder"]
    assert code_of(await api.call(DECIDE_PO, {"p": other["id"], "d": "REJECT"}, token=a2)) == "VALIDATION_FAILED"  # a reason is required
    assert (await api.call(DECIDE_PO, {"p": other["id"], "d": "REJECT", "r": "price too high"}, token=a2))["data"]["approvePurchaseOrder"]["status"] == "CANCELLED"
    assert (await api.call(DECIDE_PO, {"p": other["id"], "d": "REJECT", "r": "price too high"}, token=a2))["data"]["approvePurchaseOrder"]["status"] == "CANCELLED"
    assert code_of(await api.call(DECIDE_PO, {"p": other["id"], "d": "APPROVE"}, token=a2)) == "INVALID_STATE_TRANSITION"

    third = (await api.call(CREATE_PO, {"i": po_input(world, sup, [po_item(p1, t12)]), "k": key()}, token=admin_a))["data"]["createPurchaseOrder"]
    async with db.transaction() as c:
        await c.execute(update(T.suppliers).where(T.suppliers.c.id == sup).values(status="INACTIVE"))
    assert code_of(await api.call(DECIDE_PO, {"p": third["id"], "d": "APPROVE"}, token=a2)) == "VALIDATION_FAILED"  # deactivated since it was drafted


async def test_purchase_order_listing_and_scope(api, db, world):
    (p1,), _ = await products(db, 1)
    t12, sup = await make_tax_rate(db, "12.00"), await supplier(db)
    admin_a = await api.token(world.users["admin_a"])
    po = (await api.call(CREATE_PO, {"i": po_input(world, sup, [po_item(p1, t12)]), "k": key()}, token=admin_a))["data"]["createPurchaseOrder"]
    wh1, wh3, admin_b, sup_admin = [await api.token(world.users[n]) for n in ("wh1", "wh3", "admin_b", "super")]
    r = await api.call(LIST_PO, {"f": {"search": po["poNumber"].lower()}}, token=wh1)
    assert [n["id"] for n in r["data"]["purchaseOrders"]["nodes"]] == [po["id"]] and r["data"]["purchaseOrders"]["nodes"][0]["items"] == [{"productId": str(p1["id"])}]
    assert (await api.call(LIST_PO, {"f": {"search": po["poNumber"]}}, token=wh3))["data"]["purchaseOrders"]["totalCount"] == 0
    assert (await api.call(LIST_PO, {"f": {"search": po["poNumber"]}}, token=admin_b))["data"]["purchaseOrders"]["totalCount"] == 0
    assert code_of(await api.call(LIST_PO, {"f": {"warehouseId": str(world.w1)}}, token=admin_b)) == "NOT_FOUND"
    assert (await api.call(LIST_PO, {"f": {"ids": [po["id"]], "statuses": ["APPROVED"]}}, token=sup_admin))["data"]["purchaseOrders"]["totalCount"] == 0
    assert (await api.call(LIST_PO, {"f": {"productId": str(p1["id"]), "statuses": ["PENDING_APPROVAL"]}}, token=sup_admin))["data"]["purchaseOrders"]["totalCount"] == 1
    assert (await api.call(LIST_PO, {"f": {"dateFrom": str(date.today()), "dateTo": str(date.today()), "ids": [po["id"]]}}, token=sup_admin))["data"]["purchaseOrders"]["totalCount"] == 1
    assert code_of(await api.call(LIST_PO, {"f": {"search": "x" * 101}}, token=sup_admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(LIST_PO, {"f": None}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"


# ============================================================================================================== goods receipts
async def test_receipt_posts_stock_quarantines_rejects_and_tracks_the_order(api, db, world, admin2):
    (p1, p2), _ = await products(db)
    t12 = await make_tax_rate(db, "12.00")
    sup = await supplier(db)
    po = await approved_po(api, db, world, admin2, sup, [po_item(p1, t12, 20), po_item(p2, t12, 10)])
    wh1 = await api.token(world.users["wh1"])
    k = key()
    b1, b2 = "LOT" + uid(), "LOT" + uid()
    inp = grn_input(world, sup, [line(p1, batchNo=b1, receivedQty=12, acceptedQty=10, rejectedQty=2, mrp="30.00", unitCost="20.00"), line(p2, batchNo=b2, receivedQty=10, acceptedQty=10)],
                    purchaseOrderId=po["id"])
    r = await api.call(CREATE_GRN, {"i": inp, "k": k}, token=wh1)
    grn = r["data"]["createSupplierPurchase"]
    assert grn["status"] == "POSTED" and grn["grnNumber"].startswith("GRN-WH-1-") and grn["postedAt"] and grn["receivedBy"] == str(world.users["wh1"]["id"]) and grn["purchaseOrder"]["status"] == "PARTIALLY_RECEIVED"
    by_product = {i["productId"]: i for i in grn["items"]}
    i1 = by_product[str(p1["id"])]
    assert (i1["receivedQty"], i1["acceptedQty"], i1["rejectedQty"], i1["unitCost"], i1["batch"]["batchNo"], i1["batch"]["mrp"]) == (12, 10, 2, "20.00", b1.upper(), "30.00") and i1["poItemId"]
    bal = await balance(db, world.w1, uuid.UUID(i1["batchId"]))
    assert (bal["qty_on_hand"], bal["qty_reserved"], bal["qty_quarantined"]) == (12, 0, 2)  # the 2 rejected units are held, never saleable
    await assert_reconciled(db, world.w1, uuid.UUID(i1["batchId"]))
    hold = await query_one(db, select(T.quarantine_holds).where(T.quarantine_holds.c.batch_id == uuid.UUID(i1["batchId"])))
    assert (hold["status"], hold["quantity"], hold["reason"], hold["warehouse_id"]) == ("ACTIVE", 2, "INSPECTION", world.w1) and "GRN-" in hold["note"]
    assert (await balance(db, world.w1, uuid.UUID(by_product[str(p2["id"])]["batchId"])))["qty_quarantined"] == 0
    moves = await query_all(db, select(T.stock_movements).where(T.stock_movements.c.reference_id == uuid.UUID(grn["id"])))
    assert sorted((m["movement_type"], m["qty_delta"]) for m in moves) == [("RECEIPT", 10), ("RECEIPT", 12)]
    po_rows = {r["product_id"]: r["received_qty"] for r in await query_all(db, select(T.purchase_order_items).where(T.purchase_order_items.c.purchase_order_id == uuid.UUID(po["id"])))}
    assert po_rows == {p1["id"]: 12, p2["id"]: 10}  # received counts accepted and rejected units alike
    replay = await api.call(CREATE_GRN, {"i": inp, "k": k}, token=wh1)
    assert replay["data"]["createSupplierPurchase"]["id"] == grn["id"] and replay["extensions"]["idempotentReplay"] is True
    assert (await balance(db, world.w1, uuid.UUID(i1["batchId"])))["qty_on_hand"] == 12  # stock posted once
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == uuid.UUID(grn["id"])))
    assert [e["event_type"] for e in ev] == ["GoodsReceiptPosted"] and ev[0]["payload"]["data"]["lineCount"] == 2
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(grn["id"]), T.audit_logs.c.action == "goods_receipt.post"))
    assert audit["after_data"]["receivedUnits"] == 22 and audit["after_data"]["quarantinedUnits"] == 2

    # a duplicate invoice from the same supplier is refused; the second delivery completes the order
    assert code_of(await api.call(CREATE_GRN, {"i": {**{k_: v for k_, v in inp.items() if k_ != "purchaseOrderId"}, "lines": [line(p1)]}, "k": key()}, token=wh1)) == "DUPLICATE"
    over = grn_input(world, sup, [line(p1, receivedQty=9, acceptedQty=9)], purchaseOrderId=po["id"])
    r = await api.call(CREATE_GRN, {"i": over, "k": key()}, token=wh1)
    assert code_of(r) == "VALIDATION_FAILED" and r["errors"][0]["extensions"]["fields"][0]["code"] == "EXCEEDS_ORDERED"  # 12 + 9 > 20
    rest = await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p1, receivedQty=8, acceptedQty=8)], purchaseOrderId=po["id"]), "k": key()}, token=wh1)
    assert rest["data"]["createSupplierPurchase"]["purchaseOrder"]["status"] == "RECEIVED"  # p1: 12 + 8 = 20 of 20, p2: 10 of 10


async def test_receipt_validation_scope_and_shelf_life(api, db, world, admin2):
    (p1, p2), _ = await products(db)
    (draft,), _ = await products(db, 1, status="DRAFT")
    t12 = await make_tax_rate(db, "12.00")
    sup, other_sup = await supplier(db), await supplier(db)
    wh1, wh3, admin_a = [await api.token(world.users[n]) for n in ("wh1", "wh3", "admin_a")]
    ok = [line(p1)]

    def code_and_field(r):
        return code_of(r), (r["errors"][0]["extensions"].get("fields") or [{}])[0].get("code")

    soon = str(date.today() + timedelta(days=89))
    bad = [
        ({"lines": []}, ("VALIDATION_FAILED", "COUNT")),
        ({"lines": [line(p1, receivedQty=10, acceptedQty=6, rejectedQty=3)]}, ("VALIDATION_FAILED", "QUANTITY_BALANCE")),
        ({"lines": [line(p1, receivedQty=0, acceptedQty=0)]}, ("VALIDATION_FAILED", "RANGE")),
        ({"lines": [line(p1, expiryDate=str(date.today()))]}, ("VALIDATION_FAILED", "EXPIRED")),
        ({"lines": [line(p1, mrp="10.00", unitCost="20.00")]}, ("VALIDATION_FAILED", "MRP_BELOW_COST")),
        ({"lines": [line(p1, mrp=None)]}, ("VALIDATION_FAILED", "REQUIRED")),
        ({"lines": [line(p1, manufacturedOn=str(date.today() + timedelta(days=1)))]}, ("VALIDATION_FAILED", "DATE_ORDER")),
        ({"lines": [line(p1, batchNo="bad batch!")]}, ("VALIDATION_FAILED", "FORMAT")),
        ({"lines": [line(p1, batchNo="same"), line(p1, batchNo="SAME")]}, ("VALIDATION_FAILED", "DUPLICATE")),
        ({"lines": [line(draft)]}, ("VALIDATION_FAILED", "PRODUCT_NOT_ACTIVE")),
        ({"supplierInvoiceNo": "  "}, ("VALIDATION_FAILED", "REQUIRED")),
        ({"supplierInvoiceDate": str(date.today() + timedelta(days=1))}, ("VALIDATION_FAILED", "RANGE")),
        ({"supplierId": str(uuid.uuid4())}, ("VALIDATION_FAILED", "SUPPLIER_NOT_ACTIVE")),
        ({"lines": [line(p1, poItemId=str(uuid.uuid4()))]}, ("VALIDATION_FAILED", "REQUIRED")),  # order item without an order
        ({"lines": [line(p1, expiryDate=soon)]}, ("SHELF_LIFE_TOO_SHORT", None)),  # 89 days < the policy's 90
        ({"lines": [line(p1, expiryDate=soon)], "shelfLifeOverrideReason": "supplier promised a swap next week"}, ("SHELF_LIFE_TOO_SHORT", None)),  # warehouse staff cannot override
    ]
    for over, expect in bad:
        assert code_and_field(await api.call(CREATE_GRN, {"i": grn_input(world, sup, ok, **over), "k": key()}, token=wh1)) == expect, over
    assert code_of(await api.call(CREATE_GRN, {"i": grn_input(world, sup, ok, warehouseId=str(world.w3)), "k": key()}, token=wh1)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(CREATE_GRN, {"i": grn_input(world, sup, ok), "k": key()}, token=wh3)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(CREATE_GRN, {"i": grn_input(world, sup, ok), "k": key()}, token=admin_a)) == "FORBIDDEN"
    near = await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p1, expiryDate=soon)]), "k": key()}, token=wh1)
    assert near["errors"][0]["extensions"]["details"]["minimumDays"] == 90 and near["errors"][0]["extensions"]["details"]["overrideRequiresAdmin"] is True
    async with db.transaction() as c:
        assert (await c.execute(select(func.count()).select_from(T.goods_receipts).where(T.goods_receipts.c.supplier_id == sup))).scalar_one() == 0  # nothing was posted by any refusal

    # purchase order checks
    po = await approved_po(api, db, world, admin2, sup, [po_item(p1, t12, 10)])
    other_po = await approved_po(api, db, world, admin2, other_sup, [po_item(p1, t12, 10)])
    draft_po = (await api.call(CREATE_PO, {"i": po_input(world, sup, [po_item(p1, t12)], submitForApproval=False), "k": key()}, token=admin_a))["data"]["createPurchaseOrder"]
    assert code_and_field(await api.call(CREATE_GRN, {"i": grn_input(world, sup, ok, purchaseOrderId=other_po["id"]), "k": key()}, token=wh1))[0] == "VALIDATION_FAILED"  # other supplier's order
    assert code_of(await api.call(CREATE_GRN, {"i": grn_input(world, sup, ok, purchaseOrderId=draft_po["id"]), "k": key()}, token=wh1)) == "INVALID_STATE_TRANSITION"
    assert code_and_field(await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p2)], purchaseOrderId=po["id"]), "k": key()}, token=wh1)) == ("VALIDATION_FAILED", "NOT_ON_ORDER")
    assert code_of(await api.call(CREATE_GRN, {"i": grn_input(world, sup, ok, purchaseOrderId=str(uuid.uuid4())), "k": key()}, token=wh1)) == "NOT_FOUND"

    # a short-dated batch is accepted when the policy allows it
    async with db.transaction() as c:
        await c.execute(update(T.warehouse_policies).where(T.warehouse_policies.c.warehouse_id == world.w1).values(min_receipt_shelf_life_days=30))
    assert (await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p1, expiryDate=soon)]), "k": key()}, token=wh1))["data"]["createSupplierPurchase"]["status"] == "POSTED"
    async with db.transaction() as c:
        await c.execute(update(T.warehouse_policies).where(T.warehouse_policies.c.warehouse_id == world.w1).values(min_receipt_shelf_life_days=90))


async def test_batch_identity_rules_and_atomic_failure(api, db, world):
    (p1, p2), _ = await products(db)
    sup, other = await supplier(db), await supplier(db)
    wh1 = await api.token(world.users["wh1"])
    lot = "LOT" + uid()
    exp = str(date.today() + timedelta(days=365))
    first = (await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p1, batchNo=lot, expiryDate=exp)]), "k": key()}, token=wh1))["data"]["createSupplierPurchase"]
    bid = first["items"][0]["batchId"]
    # the same supplier cannot deliver the same batch again (FR-PRC-03 AC4); another supplier can top it up, with identical batch data
    assert code_of(await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p1, batchNo=lot, expiryDate=exp)]), "k": key()}, token=wh1)) == "DUPLICATE"
    clash = await api.call(CREATE_GRN, {"i": grn_input(world, other, [line(p1, batchNo=lot, expiryDate=str(date.today() + timedelta(days=500)))]), "k": key()}, token=wh1)
    assert code_of(clash) == "VALIDATION_FAILED" and clash["errors"][0]["extensions"]["fields"][0]["code"] == "BATCH_CONFLICT"
    assert code_of(await api.call(CREATE_GRN, {"i": grn_input(world, other, [line(p1, batchNo=lot, expiryDate=exp, mrp="31.00")]), "k": key()}, token=wh1)) == "VALIDATION_FAILED"
    topped = (await api.call(CREATE_GRN, {"i": grn_input(world, other, [line(p1, batchNo=lot, expiryDate=exp, receivedQty=5, acceptedQty=5)]), "k": key()}, token=wh1))["data"]["createSupplierPurchase"]
    assert topped["items"][0]["batchId"] == bid and (await balance(db, world.w1, uuid.UUID(bid)))["qty_on_hand"] == 15
    await assert_reconciled(db, world.w1, uuid.UUID(bid))

    # one bad line rolls back the whole receipt, and the number it would have used is given back (gapless)
    async def number(inp):
        return int(re.search(r"(\d+)$", (await api.call(CREATE_GRN, {"i": inp, "k": key()}, token=wh1))["data"]["createSupplierPurchase"]["grnNumber"]).group(1))

    n1 = await number(grn_input(world, sup, [line(p2)]))
    inv = "ATOMIC-" + uid()
    failing = grn_input(world, other, [line(p2), line(p1, batchNo=lot, expiryDate=str(date.today() + timedelta(days=500)))], supplierInvoiceNo=inv)
    before_batches = (await query_all(db, select(T.stock_batches).where(T.stock_batches.c.product_id == p2["id"])))
    assert code_of(await api.call(CREATE_GRN, {"i": failing, "k": key()}, token=wh1)) == "VALIDATION_FAILED"
    assert await query_one(db, select(T.goods_receipts).where(T.goods_receipts.c.supplier_invoice_no == inv)) is None
    assert len(await query_all(db, select(T.stock_batches).where(T.stock_batches.c.product_id == p2["id"]))) == len(before_batches)
    n2 = await number(grn_input(world, sup, [line(p2)]))
    assert n2 == n1 + 1


async def test_receipt_discrepancies(api, db, world):
    (p1,), _ = await products(db, 1)
    sup = await supplier(db)
    wh1, wh3, admin_a = [await api.token(world.users[n]) for n in ("wh1", "wh3", "admin_a")]
    grn = (await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p1, receivedQty=10, acceptedQty=10)]), "k": key()}, token=wh1))["data"]["createSupplierPurchase"]
    other = (await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p1, receivedQty=4, acceptedQty=4)]), "k": key()}, token=wh1))["data"]["createSupplierPurchase"]
    item_id = (await query_one(db, select(T.goods_receipt_items.c.id).where(T.goods_receipt_items.c.goods_receipt_id == uuid.UUID(grn["id"]))))["id"]
    other_item = (await query_one(db, select(T.goods_receipt_items.c.id).where(T.goods_receipt_items.c.goods_receipt_id == uuid.UUID(other["id"]))))["id"]
    short = {"goodsReceiptId": grn["id"], "discrepancyType": "SHORT", "quantity": 5, "note": "invoice says 15"}
    k = key()
    r = (await api.call(DISCREPANCY, {"i": short, "k": k}, token=wh1))["data"]["recordReceiptDiscrepancy"]
    assert r["status"] == "OPEN" and r["quantity"] == 5 and r["goodsReceipt"]["id"] == grn["id"] and r["goodsReceiptItemId"] is None
    assert (await api.call(DISCREPANCY, {"i": short, "k": k}, token=wh1))["data"]["recordReceiptDiscrepancy"]["id"] == r["id"]
    assert len(await query_all(db, select(T.receipt_discrepancies).where(T.receipt_discrepancies.c.goods_receipt_id == uuid.UUID(grn["id"])))) == 1
    dmg = {"goodsReceiptId": grn["id"], "goodsReceiptItemId": str(item_id), "discrepancyType": "DAMAGED", "quantity": 3}
    assert (await api.call(DISCREPANCY, {"i": dmg, "k": key()}, token=wh1))["data"]["recordReceiptDiscrepancy"]["goodsReceiptItemId"] == str(item_id)
    for over, code in (({"quantity": 11}, "VALIDATION_FAILED"), ({"quantity": 0}, "VALIDATION_FAILED"), ({"goodsReceiptItemId": str(other_item)}, "VALIDATION_FAILED"),
                       ({"goodsReceiptItemId": None}, "VALIDATION_FAILED"), ({"goodsReceiptId": str(uuid.uuid4())}, "NOT_FOUND")):
        assert code_of(await api.call(DISCREPANCY, {"i": {**dmg, **over}, "k": key()}, token=wh1)) == code, over
    assert code_of(await api.call(DISCREPANCY, {"i": short, "k": key()}, token=wh3)) == "NOT_FOUND"
    assert code_of(await api.call(DISCREPANCY, {"i": short, "k": key()}, token=admin_a)) == "FORBIDDEN"
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == uuid.UUID(grn["id"]), T.outbox_events.c.event_type == "ReceiptDiscrepancyRecorded"))
    assert len(ev) == 2
    assert (await balance(db, world.w1, (await query_one(db, select(T.goods_receipt_items.c.batch_id).where(T.goods_receipt_items.c.id == item_id)))["batch_id"]))["qty_on_hand"] == 10  # recording never moves stock


# ===================================================================================================================== report
async def test_purchase_report_matches_posted_receipts_and_respects_scope(api, db, world):
    (p1, p2), _ = await products(db)
    sup, other = await supplier(db), await supplier(db)
    wh1, admin_a, admin_b, sup_admin = [await api.token(world.users[n]) for n in ("wh1", "admin_a", "admin_b", "super")]
    await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p1, receivedQty=10, acceptedQty=8, rejectedQty=2, unitCost="20.00"), line(p2, receivedQty=4, acceptedQty=4, unitCost="7.50")]), "k": key()}, token=wh1)
    await api.call(CREATE_GRN, {"i": grn_input(world, sup, [line(p1, receivedQty=5, acceptedQty=5, unitCost="20.00")]), "k": key()}, token=wh1)
    await api.call(CREATE_GRN, {"i": grn_input(world, other, [line(p1, receivedQty=3, acceptedQty=3, unitCost="21.00")]), "k": key()}, token=wh1)
    today = str(date.today())
    r = await api.call(REPORT, {"a": today, "b": today, "w": str(world.w1), "s": str(sup)}, token=admin_a)
    rep = r["data"]["purchaseReport"]
    assert [c["key"] for c in rep["columns"]][-1] == "amount" and rep["truncated"] is False and rep["generatedAt"]
    rows = {x["sku"]: x for x in rep["rows"]}
    assert rows[p1["sku"]]["receivedQty"] == 15 and rows[p1["sku"]]["acceptedQty"] == 13 and rows[p1["sku"]]["rejectedQty"] == 2 and rows[p1["sku"]]["amount"] == "300.00"  # 15 x 20.00
    assert rows[p2["sku"]]["amount"] == "30.00" and len(rep["rows"]) == 2
    assert sum(Decimal(x["amount"]) for x in rep["rows"]) == Decimal("330.00")  # equals the sum of the posted lines
    both = (await api.call(REPORT, {"a": today, "b": today, "w": None, "s": str(other)}, token=sup_admin))["data"]["purchaseReport"]["rows"]
    assert [x["amount"] for x in both] == ["63.00"]
    assert (await api.call(REPORT, {"a": today, "b": today, "w": None, "s": str(sup)}, token=admin_b))["data"]["purchaseReport"]["rows"] == []  # another branch sees none of it
    assert code_of(await api.call(REPORT, {"a": today, "b": today, "w": str(world.w1), "s": None}, token=admin_b)) == "NOT_FOUND"
    yesterday = str(date.today() - timedelta(days=1))
    assert (await api.call(REPORT, {"a": yesterday, "b": yesterday, "w": None, "s": str(sup)}, token=sup_admin))["data"]["purchaseReport"]["rows"] == []
    assert code_of(await api.call(REPORT, {"a": today, "b": yesterday, "w": None, "s": None}, token=sup_admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(REPORT, {"a": "2020-01-01", "b": today, "w": None, "s": None}, token=sup_admin)) == "VALIDATION_FAILED"  # span capped at a year
    assert code_of(await api.call(REPORT, {"a": today, "b": today, "w": None, "s": None}, token=wh1)) == "FORBIDDEN"

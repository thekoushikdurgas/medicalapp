"""FR-INV-01: warehouse master, zones, service pincodes, operating policy. Real database."""
from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import insert, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.db import tables as T
from tests.catalogue_helpers import make_product, refs, uid
from tests.conftest import code_of
from tests.shop_helpers import make_shop, query_all, query_one

pytestmark = pytest.mark.integration

WH_FIELDS = "id branchId gstRegistrationId code name status stateCode pincode addressLine1 city phone version branch{ id } gstRegistration{ id } zones{ code name zoneType }"
CREATE = "mutation($i: WarehouseInput!, $k: String!){ createWarehouse(input:$i, idempotencyKey:$k){ " + WH_FIELDS + " } }"
UPDATE = "mutation($id: ID!, $i: WarehouseInput!){ updateWarehouse(id:$id, input:$i){ " + WH_FIELDS + " } }"
POLICIES = "query($w: ID){ warehousePolicies(warehouseId:$w){ id warehouseId reservationTimeoutMinutes nearExpiryDays minReceiptShelfLifeDays allowPartialFulfilment version warehouse{ id } } }"
SET_POLICY = """mutation($w: ID!, $i: WarehousePolicyInput!){ updateWarehousePolicy(warehouseId:$w, input:$i){ id warehouseId reservationTimeoutMinutes nearExpiryDays
  minReceiptShelfLifeDays allowPartialFulfilment version } }"""


@pytest_asyncio.fixture(scope="module", autouse=True)
async def policies_for_fixture_warehouses(db, world):
    """The shared test warehouses were inserted directly; give them the policy row createWarehouse always writes."""
    async with db.transaction() as c:
        for w in (world.w1, world.w2, world.w3):
            await c.execute(pg_insert(T.warehouse_policies).values(warehouse_id=w).on_conflict_do_nothing())


def key() -> str:
    return "wh-" + uuid.uuid4().hex


def pin() -> str:
    return str(uuid.uuid4().int)[:6].rjust(6, "1")


def winput(world, **over) -> dict:
    base = {"code": "WH-" + uid()[:6], "name": "Howrah Depot", "branchId": str(world.branch_a), "gstRegistrationId": str(world.gst_id), "stateCode": "19", "pincode": "711101",
            "addressLine1": "12 GT Road", "city": "Howrah", "phone": "+913322334455", "zones": [{"code": "AMB", "name": "Ambient", "zoneType": "AMBIENT"}, {"code": "COLD", "name": "Cold room", "zoneType": "COLD"}],
            "servicePincodes": [pin(), pin()]}
    base.update(over)
    return base


async def new_warehouse(api, world, **over) -> dict:
    r = await api.call(CREATE, {"i": winput(world, **over), "k": key()}, token=await api.token(world.users["super"]))
    assert "errors" not in r, r
    return r["data"]["createWarehouse"]


# ---------------------------------------------------------------------------------------------------------------------- create
async def test_super_admin_creates_a_complete_warehouse(api, db, world):
    sup = await api.token(world.users["super"])
    inp = winput(world)
    k = key()
    w = (await api.call(CREATE, {"i": inp, "k": k}, token=sup))["data"]["createWarehouse"]
    assert w["status"] == "ACTIVE" and w["version"] == 1 and w["code"] == inp["code"] and w["branch"]["id"] == str(world.branch_a) and w["gstRegistration"]["id"] == str(world.gst_id)
    assert {z["code"] for z in w["zones"]} == {"AMB", "COLD"}
    wid = uuid.UUID(w["id"])
    pol = await query_one(db, select(T.warehouse_policies).where(T.warehouse_policies.c.warehouse_id == wid))
    assert pol is not None and pol["reservation_timeout_minutes"] > 0  # a policy row with the documented defaults exists from day one
    assert {r["pincode"] for r in await query_all(db, select(T.service_area_pincodes).where(T.service_area_pincodes.c.warehouse_id == wid))} == set(inp["servicePincodes"])
    replay = await api.call(CREATE, {"i": inp, "k": k}, token=sup)
    assert replay["data"]["createWarehouse"]["id"] == w["id"] and replay["extensions"]["idempotentReplay"] is True
    assert code_of(await api.call(CREATE, {"i": {**inp, "name": "Other"}, "k": k}, token=sup)) == "IDEMPOTENCY_KEY_REUSED"
    assert len(await query_all(db, select(T.warehouses).where(T.warehouses.c.code == inp["code"]))) == 1
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == wid, T.audit_logs.c.action == "warehouse.create"))
    assert audit["warehouse_id"] == wid and audit["after_data"]["servicePincodes"] == 2
    # an administrator whose branch contains the new warehouse reaches it straight away (scope is resolved per request)
    assert w["id"] in {x["warehouseId"] for x in (await api.call(POLICIES, {"w": None}, token=await api.token(world.users["admin_a"])))["data"]["warehousePolicies"]}


async def test_warehouse_create_validation_and_authority(api, db, world):
    sup, admin = await api.token(world.users["super"]), await api.token(world.users["admin_a"])
    assert code_of(await api.call(CREATE, {"i": winput(world), "k": key()}, token=admin)) == "FORBIDDEN"
    assert code_of(await api.call(CREATE, {"i": winput(world), "k": key()}, token=await api.token(world.users["wh1"]))) == "FORBIDDEN"
    existing = await new_warehouse(api, world)
    assert code_of(await api.call(CREATE, {"i": winput(world, code=existing["code"].lower()), "k": key()}, token=sup)) == "DUPLICATE"
    taken = (await query_all(db, select(T.service_area_pincodes.c.pincode).where(T.service_area_pincodes.c.warehouse_id == uuid.UUID(existing["id"]))))[0]["pincode"]
    clash = await api.call(CREATE, {"i": winput(world, servicePincodes=[taken]), "k": key()}, token=sup)
    assert code_of(clash) == "VALIDATION_FAILED" and clash["errors"][0]["extensions"]["fields"][0]["code"] == "TAKEN"  # a pincode has one serving warehouse
    bad = [{"code": "x"}, {"code": "has space"}, {"name": " "}, {"stateCode": "WB"}, {"stateCode": "27"}, {"pincode": "123"}, {"phone": "12345"}, {"servicePincodes": ["12"]},
           {"servicePincodes": ["700001", "700001"]}, {"status": "CLOSED"}, {"branchId": str(uuid.uuid4())}, {"gstRegistrationId": str(uuid.uuid4())},
           {"zones": [{"code": "A", "name": "a", "zoneType": "AMBIENT"}, {"code": "a", "name": "b", "zoneType": "COLD"}]}]
    for over in bad:
        assert code_of(await api.call(CREATE, {"i": winput(world, **over), "k": key()}, token=sup)) == "VALIDATION_FAILED", over
    async with db.transaction() as c:
        inactive = (await c.execute(insert(T.branches).values(organization_id=world.org_id, code="BR-" + uid()[:5], name="Closed branch", status="INACTIVE").returning(T.branches.c.id))).scalar_one()
    assert code_of(await api.call(CREATE, {"i": winput(world, branchId=str(inactive)), "k": key()}, token=sup)) == "VALIDATION_FAILED"
    assert (await api.call(CREATE, {"i": winput(world, status="INACTIVE", servicePincodes=None, zones=None), "k": key()}, token=sup))["data"]["createWarehouse"]["status"] == "INACTIVE"


# ---------------------------------------------------------------------------------------------------------------------- update
async def test_update_rules_version_scope_and_super_only_fields(api, db, world):
    sup, admin_a, admin_b = await api.token(world.users["super"]), await api.token(world.users["admin_a"]), await api.token(world.users["admin_b"])
    w = await new_warehouse(api, world)
    wid = w["id"]
    base = winput(world, code=w["code"], servicePincodes=None, zones=None)
    cur = {"expectedVersion": w["version"], **base}
    ok = (await api.call(UPDATE, {"id": wid, "i": {**cur, "name": "Howrah Depot (renamed)", "city": "Howrah North", "zones": [{"code": "AMB", "name": "Ambient store", "zoneType": "AMBIENT"}, {"code": "DISP", "name": "Dispatch", "zoneType": "DISPATCH"}]}}, token=admin_a))
    res = ok["data"]["updateWarehouse"]
    assert res["name"] == "Howrah Depot (renamed)" and res["version"] == w["version"] + 1 and {z["code"] for z in res["zones"]} == {"AMB", "COLD", "DISP"}  # zones are added, never removed
    assert next(z for z in res["zones"] if z["code"] == "AMB")["name"] == "Ambient store"
    assert code_of(await api.call(UPDATE, {"id": wid, "i": {**cur, "name": "stale"}}, token=admin_a)) == "VERSION_CONFLICT"
    cur = {**cur, "expectedVersion": res["version"]}
    assert code_of(await api.call(UPDATE, {"id": wid, "i": {k: v for k, v in cur.items() if k != "expectedVersion"}}, token=admin_a)) == "VALIDATION_FAILED"
    assert code_of(await api.call(UPDATE, {"id": wid, "i": {**cur, "code": "WH-NEWCODE"}}, token=admin_a)) == "VALIDATION_FAILED"  # code is immutable
    assert code_of(await api.call(UPDATE, {"id": wid, "i": {**cur, "name": "x"}}, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(UPDATE, {"id": str(uuid.uuid4()), "i": cur}, token=admin_a)) == "NOT_FOUND"
    assert code_of(await api.call(UPDATE, {"id": wid, "i": cur}, token=await api.token(world.users["wh1"]))) == "FORBIDDEN"
    # sensitive changes belong to the super administrator
    other_branch = str(world.branch_b)
    for over in ({"status": "INACTIVE"}, {"branchId": other_branch}, {"servicePincodes": [pin()]}):
        assert code_of(await api.call(UPDATE, {"id": wid, "i": {**cur, **over}}, token=admin_a)) == "FORBIDDEN", over
    new_pin = pin()
    moved = (await api.call(UPDATE, {"id": wid, "i": {**cur, "branchId": other_branch, "servicePincodes": [new_pin]}}, token=sup))["data"]["updateWarehouse"]
    assert moved["branchId"] == other_branch
    assert [r["pincode"] for r in await query_all(db, select(T.service_area_pincodes).where(T.service_area_pincodes.c.warehouse_id == uuid.UUID(wid)))] == [new_pin]  # full replacement
    assert code_of(await api.call(UPDATE, {"id": wid, "i": {**cur, "expectedVersion": moved["version"], "branchId": other_branch, "stateCode": "27"}}, token=sup)) == "VALIDATION_FAILED"  # GST state mismatch
    taken = (await query_all(db, select(T.service_area_pincodes.c.pincode).where(T.service_area_pincodes.c.warehouse_id == world.w1)))
    other = await new_warehouse(api, world)
    steal = await api.call(UPDATE, {"id": other["id"], "i": {**winput(world, code=other["code"]), "expectedVersion": other["version"], "servicePincodes": [taken[0]["pincode"]] if taken else [new_pin]}}, token=sup)
    assert code_of(steal) == "VALIDATION_FAILED"
    actions = [a["action"] for a in await query_all(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(wid)).order_by(T.audit_logs.c.created_at))]
    assert actions.count("warehouse.update") == 2 and "warehouse.create" in actions


async def test_deactivation_is_blocked_by_stock_and_open_orders(api, db, world):
    sup = await api.token(world.users["super"])
    ref = await refs(db)
    w = await new_warehouse(api, world)
    wid = uuid.UUID(w["id"])
    base = winput(world, code=w["code"], servicePincodes=None, zones=None)
    prod = await make_product(db, ref, created_by=world.users["super"]["id"])
    async with db.transaction() as c:
        batch = (await c.execute(insert(T.stock_batches).values(product_id=prod["id"], batch_no="B-" + uid(), expiry_date=date.today() + timedelta(days=300)).returning(T.stock_batches.c.id))).scalar_one()
        await c.execute(insert(T.stock_balances).values(warehouse_id=wid, batch_id=batch, product_id=prod["id"], qty_on_hand=5))
    r = await api.call(UPDATE, {"id": str(wid), "i": {**base, "expectedVersion": w["version"], "status": "INACTIVE"}}, token=sup)
    assert code_of(r) == "VALIDATION_FAILED" and {f["code"] for f in r["errors"][0]["extensions"]["fields"]} == {"HAS_STOCK"}
    async with db.transaction() as c:
        await c.execute(update(T.stock_balances).where(T.stock_balances.c.warehouse_id == wid).values(qty_on_hand=0))
        shop = await make_shop(db, kyc="VERIFIED", name="wh-ord", home_warehouse=wid)
        addr = (await c.execute(insert(T.shop_addresses).values(shop_id=shop["shop_id"], address_type="DELIVERY", line1="x", city="y", state_code="19", pincode="700001").returning(T.shop_addresses.c.id))).scalar_one()
        order = (await c.execute(insert(T.orders).values(order_number="O-" + uid(), shop_id=shop["shop_id"], placed_by=shop["user"]["id"], warehouse_id=wid, status="PLACED", payment_mode="CREDIT",
                                                         subtotal=Decimal("10.00"), tax_total=Decimal("1.20"), grand_total=Decimal("11.20"), delivery_address_id=addr,
                                                         delivery_address_snapshot={"line1": "x"}, placement_key="k-" + uid()).returning(T.orders.c.id))).scalar_one()
    r = await api.call(UPDATE, {"id": str(wid), "i": {**base, "expectedVersion": w["version"], "status": "INACTIVE"}}, token=sup)
    assert {f["code"] for f in r["errors"][0]["extensions"]["fields"]} == {"HAS_OPEN_ORDERS"}
    async with db.transaction() as c:
        await c.execute(update(T.orders).where(T.orders.c.id == order).values(status="DELIVERED"))
    off = (await api.call(UPDATE, {"id": str(wid), "i": {**base, "expectedVersion": w["version"], "status": "CLOSED"}}, token=sup))["data"]["updateWarehouse"]
    assert off["status"] == "CLOSED"
    assert code_of(await api.call(UPDATE, {"id": str(wid), "i": {**base, "expectedVersion": off["version"], "status": "ACTIVE"}}, token=sup)) == "INVALID_STATE_TRANSITION"  # closed is final


# ---------------------------------------------------------------------------------------------------------------------- policy
async def test_policy_listing_scope_and_updates(api, db, world):
    sup, admin_a, admin_b, wh1, wh3 = [await api.token(world.users[n]) for n in ("super", "admin_a", "admin_b", "wh1", "wh3")]
    assert {x["warehouseId"] for x in (await api.call(POLICIES, {"w": None}, token=wh1))["data"]["warehousePolicies"]} == {str(world.w1)}
    one = (await api.call(POLICIES, {"w": str(world.w1)}, token=admin_a))["data"]["warehousePolicies"]
    assert len(one) == 1 and one[0]["warehouse"]["id"] == str(world.w1)
    assert code_of(await api.call(POLICIES, {"w": str(world.w1)}, token=admin_b)) == "NOT_FOUND"
    assert code_of(await api.call(POLICIES, {"w": str(world.w1)}, token=wh3)) == "NOT_FOUND"
    assert {str(world.w1), str(world.w2), str(world.w3)} <= {x["warehouseId"] for x in (await api.call(POLICIES, {"w": None}, token=sup))["data"]["warehousePolicies"]}
    assert code_of(await api.call(POLICIES, {"w": None}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"

    w = await new_warehouse(api, world)
    pol = (await api.call(POLICIES, {"w": w["id"]}, token=sup))["data"]["warehousePolicies"][0]
    upd = (await api.call(SET_POLICY, {"w": w["id"], "i": {"expectedVersion": pol["version"], "reservationTimeoutMinutes": 45, "allowPartialFulfilment": False}}, token=sup))["data"]["updateWarehousePolicy"]
    assert upd["reservationTimeoutMinutes"] == 45 and upd["allowPartialFulfilment"] is False and upd["nearExpiryDays"] == pol["nearExpiryDays"] and upd["version"] == pol["version"] + 1
    assert code_of(await api.call(SET_POLICY, {"w": w["id"], "i": {"expectedVersion": pol["version"], "nearExpiryDays": 10}}, token=sup)) == "VERSION_CONFLICT"
    same = (await api.call(SET_POLICY, {"w": w["id"], "i": {"expectedVersion": upd["version"], "reservationTimeoutMinutes": 45}}, token=sup))["data"]["updateWarehousePolicy"]
    assert same["version"] == upd["version"]  # the same value again is not a change
    assert (await api.call(SET_POLICY, {"w": w["id"], "i": {"expectedVersion": upd["version"], "nearExpiryDays": 0, "minReceiptShelfLifeDays": 90}}, token=admin_a))["data"]["updateWarehousePolicy"]["minReceiptShelfLifeDays"] == 90
    v = (await api.call(POLICIES, {"w": w["id"]}, token=sup))["data"]["warehousePolicies"][0]["version"]
    bad = [{"reservationTimeoutMinutes": 0}, {"reservationTimeoutMinutes": 1441}, {"nearExpiryDays": -1}, {"nearExpiryDays": 731}, {"minReceiptShelfLifeDays": 1096}, {}]
    for over in bad:
        assert code_of(await api.call(SET_POLICY, {"w": w["id"], "i": {"expectedVersion": v, **over}}, token=sup)) == "VALIDATION_FAILED", over
    assert code_of(await api.call(SET_POLICY, {"w": str(world.w1), "i": {"expectedVersion": 1, "nearExpiryDays": 5}}, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(SET_POLICY, {"w": w["id"], "i": {"expectedVersion": v, "nearExpiryDays": 5}}, token=await api.token(world.users["wh1"]))) == "FORBIDDEN"
    assert code_of(await api.call(SET_POLICY, {"w": str(uuid.uuid4()), "i": {"expectedVersion": 1, "nearExpiryDays": 5}}, token=sup)) == "NOT_FOUND"
    log = await query_all(db, select(T.audit_logs).where(T.audit_logs.c.action == "warehouse.policy_update", T.audit_logs.c.warehouse_id == uuid.UUID(w["id"])))
    assert len(log) == 2 and log[0]["before_data"]["reservation_timeout_minutes"] is not None

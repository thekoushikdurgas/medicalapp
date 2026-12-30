"""FR-ORD-10 schemes and offers; FR-PRC-01 supplier records. Real database."""
from __future__ import annotations

import uuid
from datetime import timedelta

import pytest
import pytest_asyncio
from sqlalchemy import select, update

from app.db import tables as T
from tests.catalogue_helpers import iso_now, make_product, refs, uid
from tests.conftest import code_of
from tests.shop_helpers import make_shop, new_gstin, query_all, query_one

pytestmark = pytest.mark.integration

UPSERT_SCHEME = """mutation($i: SchemeInput!){ upsertScheme(input:$i){ id code name schemeType productId minQty discountPct bonusQty warehouseId validFrom validTo status createdBy version
  product{ id } warehouse{ id } } }"""
SCHEMES = "query($f: ListFilter){ schemes(filter:$f, first: 50){ totalCount nodes{ id code status warehouseId } } }"
UPSERT_SUPPLIER = "mutation($i: SupplierInput!){ upsertSupplier(input:$i){ id code name gstin pan contactName phone email addressLine1 city stateCode paymentTermsDays status version } }"
SUPPLIERS = "query($f: ListFilter){ suppliers(filter:$f, first: 50){ totalCount nodes{ id code status } } }"


@pytest_asyncio.fixture(scope="module")
async def ref(db):
    return await refs(db)


def scheme(product, **over) -> dict:
    base = {"code": "SC-" + uid(), "name": "Buy 10 get 5 percent off", "schemeType": "PERCENT_DISCOUNT", "productId": str(product["id"]), "minQty": 10, "discountPct": "5.0000",
            "validFrom": iso_now(timedelta(hours=-1)), "validTo": iso_now(timedelta(days=30))}
    base.update(over)
    return base


# ------------------------------------------------------------------------------------------------------------------ schemes
async def test_scheme_shape_authority_and_natural_key(api, db, world, ref):
    prod = await make_product(db, ref, created_by=world.users["super"]["id"])
    sup, admin_a, admin_b, wh = (await api.token(world.users["super"]), await api.token(world.users["admin_a"]), await api.token(world.users["admin_b"]), await api.token(world.users["wh1"]))
    glob = scheme(prod)
    created = (await api.call(UPSERT_SCHEME, {"i": glob}, token=sup))["data"]["upsertScheme"]
    assert created["status"] == "DRAFT" and created["warehouseId"] is None and created["product"]["id"] == str(prod["id"]) and created["discountPct"] == "5.0000"
    assert created["createdBy"] == str(world.users["super"]["id"])
    retry = (await api.call(UPSERT_SCHEME, {"i": glob}, token=sup))["data"]["upsertScheme"]
    assert retry["id"] == created["id"] and retry["version"] == created["version"]  # a retry finds the scheme, changes nothing
    # global schemes are for the super administrator; an administrator works inside the assigned scope
    assert code_of(await api.call(UPSERT_SCHEME, {"i": scheme(prod)}, token=admin_a)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(UPSERT_SCHEME, {"i": scheme(prod, warehouseId=str(world.w3))}, token=admin_a)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(UPSERT_SCHEME, {"i": {**glob, "code": glob["code"], "name": "taken over"}}, token=admin_a)) == "SCOPE_VIOLATION"  # not theirs to edit
    mine = (await api.call(UPSERT_SCHEME, {"i": scheme(prod, warehouseId=str(world.w1))}, token=admin_a))["data"]["upsertScheme"]
    assert mine["warehouse"]["id"] == str(world.w1)
    assert code_of(await api.call(UPSERT_SCHEME, {"i": {**scheme(prod, warehouseId=str(world.w1)), "code": mine["code"]}}, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(UPSERT_SCHEME, {"i": scheme(prod)}, token=wh)) == "FORBIDDEN"
    assert code_of(await api.call(UPSERT_SCHEME, {"i": scheme(prod)}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"
    bad = [{"discountPct": None}, {"discountPct": "0.0000"}, {"discountPct": "100.0001"}, {"discountPct": "5.00001"}, {"bonusQty": 2}, {"minQty": 0}, {"code": "x"}, {"name": " "},
           {"validTo": iso_now(timedelta(days=-3))}, {"validFrom": "2030-01-01T00:00:00"}, {"productId": str(uuid.uuid4())},
           {"schemeType": "BONUS_QUANTITY", "discountPct": None}, {"schemeType": "BONUS_QUANTITY", "discountPct": None, "bonusQty": 0},
           {"schemeType": "BONUS_QUANTITY", "bonusQty": 3}]
    for over in bad:
        assert code_of(await api.call(UPSERT_SCHEME, {"i": scheme(prod, **over)}, token=sup)) == "VALIDATION_FAILED", over
    bonus = (await api.call(UPSERT_SCHEME, {"i": scheme(prod, schemeType="BONUS_QUANTITY", discountPct=None, bonusQty=2, minQty=20)}, token=sup))["data"]["upsertScheme"]
    assert bonus["bonusQty"] == 2 and bonus["discountPct"] is None


async def test_scheme_lifecycle_locks_terms_and_forbids_stacking(api, db, world, ref):
    prod = await make_product(db, ref, created_by=world.users["super"]["id"])
    sup = await api.token(world.users["super"])
    a = (await api.call(UPSERT_SCHEME, {"i": scheme(prod, status="ACTIVE")}, token=sup))["data"]["upsertScheme"]
    assert a["status"] == "ACTIVE"
    # no stacking: a second active scheme for the same product and an overlapping period is refused
    clash = await api.call(UPSERT_SCHEME, {"i": scheme(prod, status="ACTIVE", minQty=50)}, token=sup)
    assert code_of(clash) == "VALIDATION_FAILED" and clash["errors"][0]["extensions"]["fields"][0]["code"] == "SCHEME_OVERLAP"
    draft = (await api.call(UPSERT_SCHEME, {"i": scheme(prod, minQty=50)}, token=sup))["data"]["upsertScheme"]  # a draft may coexist
    non_overlap = (await api.call(UPSERT_SCHEME, {"i": scheme(prod, status="ACTIVE", validFrom=iso_now(timedelta(days=60)), validTo=iso_now(timedelta(days=90)))}, token=sup))
    assert "errors" not in non_overlap
    # terms of an active scheme cannot change, except the end
    locked = await api.call(UPSERT_SCHEME, {"i": {**scheme(prod, status="ACTIVE"), "code": a["code"], "minQty": 99, "validFrom": a["validFrom"]}}, token=sup)
    assert code_of(locked) == "VALIDATION_FAILED" and locked["errors"][0]["extensions"]["fields"][0]["code"] == "LOCKED_WHILE_ACTIVE"
    shorten = await api.call(UPSERT_SCHEME, {"i": {**scheme(prod, status="ACTIVE"), "code": a["code"], "validFrom": a["validFrom"], "validTo": iso_now(timedelta(days=5))}}, token=sup)
    assert shorten["data"]["upsertScheme"]["validTo"] != a["validTo"]
    ended = (await api.call(UPSERT_SCHEME, {"i": {**scheme(prod), "code": a["code"], "validFrom": a["validFrom"], "validTo": iso_now(timedelta(days=5)), "status": "ENDED"}}, token=sup))["data"]["upsertScheme"]
    assert ended["status"] == "ENDED"
    assert code_of(await api.call(UPSERT_SCHEME, {"i": {**scheme(prod), "code": a["code"], "validFrom": a["validFrom"], "status": "ACTIVE"}}, token=sup)) == "INVALID_STATE_TRANSITION"
    assert code_of(await api.call(UPSERT_SCHEME, {"i": {**scheme(prod, name="renamed"), "code": a["code"], "validFrom": a["validFrom"], "status": "ENDED"}}, token=sup)) == "INVALID_STATE_TRANSITION"
    # with the first one ended, the draft can now be activated
    assert (await api.call(UPSERT_SCHEME, {"i": {**scheme(prod, minQty=50, status="ACTIVE"), "id": draft["id"], "code": draft["code"], "validFrom": draft["validFrom"], "validTo": draft["validTo"]}}, token=sup))["data"]["upsertScheme"]["status"] == "ACTIVE"
    assert code_of(await api.call(UPSERT_SCHEME, {"i": {**scheme(prod), "code": "SC-NEW" + uid(), "status": "ENDED"}}, token=sup)) == "INVALID_STATE_TRANSITION"  # cannot be born ended
    # code is immutable
    assert code_of(await api.call(UPSERT_SCHEME, {"i": {**scheme(prod), "id": draft["id"], "code": "SC-OTHER-" + uid()}}, token=sup)) == "VALIDATION_FAILED"


async def test_scheme_visibility_per_role(api, db, world, ref):
    prod = await make_product(db, ref, created_by=world.users["super"]["id"])
    sup = await api.token(world.users["super"])
    g = (await api.call(UPSERT_SCHEME, {"i": scheme(prod, status="ACTIVE")}, token=sup))["data"]["upsertScheme"]
    prod2 = await make_product(db, ref, created_by=world.users["super"]["id"])
    w1 = (await api.call(UPSERT_SCHEME, {"i": scheme(prod2, status="ACTIVE", warehouseId=str(world.w1))}, token=sup))["data"]["upsertScheme"]
    w3 = (await api.call(UPSERT_SCHEME, {"i": scheme(prod2, status="ACTIVE", warehouseId=str(world.w3))}, token=sup))["data"]["upsertScheme"]
    future = (await api.call(UPSERT_SCHEME, {"i": scheme(prod2, status="DRAFT")}, token=sup))["data"]["upsertScheme"]
    not_yet = (await api.call(UPSERT_SCHEME, {"i": scheme(await make_product(db, ref, created_by=world.users["super"]["id"]), status="ACTIVE", validFrom=iso_now(timedelta(days=3)))}, token=sup))["data"]["upsertScheme"]

    async def ids(user, flt=None):
        res = await api.call(SCHEMES, {"f": flt}, token=await api.token(user))
        assert "errors" not in res, res
        return {n["id"] for n in res["data"]["schemes"]["nodes"]}

    s = await ids(world.users["super"])
    assert {g["id"], w1["id"], w3["id"], future["id"], not_yet["id"]} <= s
    a = await ids(world.users["admin_a"])
    assert {g["id"], w1["id"], future["id"]} <= a and w3["id"] not in a  # ADMIN: global plus the assigned scope
    assert w3["id"] in await ids(world.users["admin_b"]) and w1["id"] not in await ids(world.users["admin_b"])
    assert w1["id"] in await ids(world.users["wh1"]) and w3["id"] not in await ids(world.users["wh1"])
    assert code_of(await api.call(SCHEMES, {"f": {"warehouseId": str(world.w3)}}, token=await api.token(world.users["admin_a"]))) == "NOT_FOUND"
    only = await ids(world.users["super"], {"statuses": ["DRAFT"], "productId": str(prod2["id"])})
    assert only == {future["id"]}
    chemist = await make_shop(db, kyc="VERIFIED", name="sch", home_warehouse=world.w1)
    seen = await ids(chemist["user"])
    assert g["id"] in seen and w1["id"] in seen  # global and the serving warehouse's own
    assert not ({w3["id"], future["id"], not_yet["id"]} & seen)  # other warehouses, drafts and not-yet-started offers stay hidden
    assert (await ids(chemist["user"], {"statuses": ["DRAFT"]})) == seen  # a chemist cannot widen the view
    nowh = await make_shop(db, kyc="VERIFIED", name="sch2")
    seen2 = await ids(nowh["user"])
    assert g["id"] in seen2 and w1["id"] not in seen2
    assert code_of(await api.call(SCHEMES, {"f": None}, token=await api.token((await make_shop(db, name="sch3"))["user"]))) == "KYC_NOT_VERIFIED"
    async with db.transaction() as c:
        await c.execute(update(T.trade_schemes).where(T.trade_schemes.c.id == uuid.UUID(g["id"])).values(valid_to=None))


# ---------------------------------------------------------------------------------------------------------------- suppliers
def supplier(**over) -> dict:
    base = {"code": "SUP-" + uid(), "name": "Eastern Pharma Distributors", "gstin": new_gstin(), "contactName": "R. Sen", "phone": "+919830011122", "addressLine1": "4 Strand Road",
            "city": "Kolkata", "stateCode": "19", "paymentTermsDays": 30}
    base.update(over)
    return base


async def test_supplier_create_validation_and_gstin_uniqueness(api, db, world):
    admin, wh, sup = await api.token(world.users["admin_a"]), await api.token(world.users["wh1"]), await api.token(world.users["super"])
    inp = supplier()
    s = (await api.call(UPSERT_SUPPLIER, {"i": inp}, token=admin))["data"]["upsertSupplier"]
    assert s["status"] == "ACTIVE" and s["version"] == 1 and s["paymentTermsDays"] == 30 and s["gstin"] == inp["gstin"]
    assert code_of(await api.call(UPSERT_SUPPLIER, {"i": supplier(gstin=inp["gstin"])}, token=admin)) == "DUPLICATE"  # GSTIN unique among active suppliers
    assert code_of(await api.call(UPSERT_SUPPLIER, {"i": supplier(code=inp["code"].lower())}, token=admin)) == "DUPLICATE"
    bad = [{"gstin": None}, {"gstin": "19ABCDE1234F1Z0"}, {"gstin": "NOPE"}, {"pan": "BADPAN"}, {"pan": "ABCDE1234F"}, {"phone": None, "email": None}, {"phone": "12345"},
           {"email": "not-an-email"}, {"contactName": None}, {"addressLine1": None}, {"city": ""}, {"stateCode": "WB"}, {"name": ""}, {"code": "!"}, {"paymentTermsDays": 366}, {"paymentTermsDays": -1}]
    for over in bad:
        assert code_of(await api.call(UPSERT_SUPPLIER, {"i": supplier(**over)}, token=admin)) == "VALIDATION_FAILED", over
    g = new_gstin()
    ok = await api.call(UPSERT_SUPPLIER, {"i": supplier(gstin=g, pan=g[2:12], phone=None, email="Accounts@Example.com")}, token=sup)
    assert ok["data"]["upsertSupplier"]["pan"] == g[2:12] and ok["data"]["upsertSupplier"]["email"] == "accounts@example.com"
    assert code_of(await api.call(UPSERT_SUPPLIER, {"i": supplier()}, token=wh)) == "FORBIDDEN"
    assert code_of(await api.call(UPSERT_SUPPLIER, {"i": supplier()}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"


async def test_supplier_update_versioning_deactivation_and_visibility(api, db, world):
    admin, wh = await api.token(world.users["admin_a"]), await api.token(world.users["wh1"])
    inp = supplier()
    s = (await api.call(UPSERT_SUPPLIER, {"i": inp}, token=admin))["data"]["upsertSupplier"]
    edit = {**inp, "id": s["id"], "expectedVersion": s["version"], "city": "Howrah"}
    s2 = (await api.call(UPSERT_SUPPLIER, {"i": edit}, token=admin))["data"]["upsertSupplier"]
    assert s2["city"] == "Howrah" and s2["version"] == s["version"] + 1
    assert code_of(await api.call(UPSERT_SUPPLIER, {"i": edit}, token=admin)) == "VERSION_CONFLICT"  # stale
    assert (await api.call(UPSERT_SUPPLIER, {"i": {**edit, "expectedVersion": s2["version"]}}, token=admin))["data"]["upsertSupplier"]["version"] == s2["version"]  # no-op
    assert code_of(await api.call(UPSERT_SUPPLIER, {"i": {k: v for k, v in edit.items() if k != "expectedVersion"}}, token=admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(UPSERT_SUPPLIER, {"i": {**edit, "expectedVersion": s2["version"], "code": "SUP-CHANGED"}}, token=admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(UPSERT_SUPPLIER, {"i": {**edit, "id": str(uuid.uuid4())}}, token=admin)) == "NOT_FOUND"
    assert s["id"] in {n["id"] for n in (await api.call(SUPPLIERS, {"f": {"search": inp["code"].lower()}}, token=wh))["data"]["suppliers"]["nodes"]}
    off = (await api.call(UPSERT_SUPPLIER, {"i": {**edit, "expectedVersion": s2["version"], "status": "INACTIVE"}}, token=admin))["data"]["upsertSupplier"]
    assert off["status"] == "INACTIVE"
    # deactivation keeps history, hides the supplier from warehouse staff, and frees the GSTIN for a new active record
    assert s["id"] not in {n["id"] for n in (await api.call(SUPPLIERS, {"f": {"search": inp["code"]}}, token=wh))["data"]["suppliers"]["nodes"]}
    assert s["id"] in {n["id"] for n in (await api.call(SUPPLIERS, {"f": {"statuses": ["INACTIVE"], "search": inp["code"]}}, token=admin))["data"]["suppliers"]["nodes"]}
    assert "errors" not in await api.call(UPSERT_SUPPLIER, {"i": supplier(gstin=inp["gstin"])}, token=admin)
    assert code_of(await api.call(UPSERT_SUPPLIER, {"i": {**edit, "expectedVersion": off["version"], "status": "ACTIVE"}}, token=admin)) == "DUPLICATE"  # cannot reactivate beside the new one
    assert len(await query_all(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(s["id"])))) == 3
    assert code_of(await api.call(SUPPLIERS, {"f": {"search": "x" * 101}}, token=admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(SUPPLIERS, {"f": None}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"
    row = await query_one(db, select(T.suppliers).where(T.suppliers.c.id == uuid.UUID(s["id"])))
    assert row["status"] == "INACTIVE"

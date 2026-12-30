"""FR-ONB-06/07: profile changes after verification, delivery addresses, rider onboarding and verification. Real database."""
from __future__ import annotations

import uuid
from datetime import date, timedelta

import pytest
from sqlalchemy import select, update

from app.db import tables as T
from tests.conftest import code_of, make_user
from tests.shop_helpers import PIN, add_clean_file, make_shop, new_gstin, query_all, query_one

pytestmark = pytest.mark.integration

CHANGE = """mutation($i: ShopProfileChangeInput!, $k: String!){ requestShopProfileChange(input:$i, idempotencyKey:$k){
  id shopId changeGroup proposed status requestedBy reviewedBy decisionReason shop{ id } } }"""
DECIDE = "mutation($r: ID!, $d: ReviewDecision!, $n: String){ reviewShopProfileChange(requestId:$r, decision:$d, reason:$n){ id status reviewedBy decisionReason } }"
ADDRESS = "mutation($i: DeliveryAddressInput!, $k: String!){ upsertDeliveryAddress(input:$i, idempotencyKey:$k){ id shopId addressType status isDefault line1 pincode } }"
RIDER_SUBMIT = "mutation($i: RiderOnboardingInput!){ submitRiderOnboarding(input:$i){ id userId verificationStatus vehicleType homeWarehouseId } }"
RIDER_DECIDE = "mutation($p: ID!, $d: ReviewDecision!, $r: String){ reviewRiderVerification(riderProfileId:$p, decision:$d, reason:$r){ id verificationStatus verifiedBy decisionReason } }"
RIDERS = "query($f: ListFilter){ riderProfiles(filter:$f, first: 50){ totalCount nodes{ id userId verificationStatus homeWarehouse{ id } } } }"


def key() -> str:
    return "pk-" + uuid.uuid4().hex


def tomorrow(days=400) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def licence(**over) -> dict:
    return {"changeGroup": "LICENCE", "proposed": {"licenceType": "DRUG_LICENCE_RETAIL", "licenceNo": "RENEW-" + uuid.uuid4().hex[:6], "issuedOn": date.today().isoformat(),
                                                  "validUntil": tomorrow(), "isPrimary": True, **over}}


async def verified(db, world, name="pc", **kw):
    return await make_shop(db, kyc="VERIFIED", name=name, home_warehouse=world.w1, **kw)


# ----------------------------------------------------------------------------------------------------------- profile changes
async def test_changes_stay_pending_until_an_admin_approves(api, db, world):
    shop = await verified(db, world)
    token, admin = await api.token(shop["user"]), await api.token(world.users["admin_a"])
    before = await query_one(db, select(T.shops).where(T.shops.c.id == shop["shop_id"]))
    new_gst, k = new_gstin(), key()
    r = await api.call(CHANGE, {"i": {"changeGroup": "GST", "proposed": {"gstin": new_gst}}, "k": k}, token=token)
    req = r["data"]["requestShopProfileChange"]
    assert req["status"] == "PENDING" and req["proposed"] == {"gstin": new_gst} and req["shop"]["id"] == str(shop["shop_id"])
    assert (await query_one(db, select(T.shops.c.gstin).where(T.shops.c.id == shop["shop_id"])))["gstin"] == before["gstin"]  # nothing applied yet
    replay = await api.call(CHANGE, {"i": {"changeGroup": "GST", "proposed": {"gstin": new_gst}}, "k": k}, token=token)
    assert replay["data"]["requestShopProfileChange"]["id"] == req["id"] and replay["extensions"]["idempotentReplay"] is True
    again = await api.call(CHANGE, {"i": {"changeGroup": "GST", "proposed": {"gstin": new_gstin()}}, "k": key()}, token=token)
    assert code_of(again) == "DUPLICATE"  # one pending request per change group
    other_group = await api.call(CHANGE, {"i": {"changeGroup": "LEGAL_NAME", "proposed": {"legalName": "Renamed Chemist Pvt Ltd"}}, "k": key()}, token=token)
    assert "errors" not in other_group

    assert code_of(await api.call(DECIDE, {"r": req["id"], "d": "APPROVE", "n": None}, token=token)) == "FORBIDDEN"
    assert code_of(await api.call(DECIDE, {"r": req["id"], "d": "APPROVE", "n": None}, token=await api.token(world.users["admin_b"]))) == "SCOPE_VIOLATION"
    assert code_of(await api.call(DECIDE, {"r": str(uuid.uuid4()), "d": "APPROVE", "n": None}, token=admin)) == "NOT_FOUND"
    assert code_of(await api.call(DECIDE, {"r": req["id"], "d": "REJECT", "n": "no"}, token=admin)) == "VALIDATION_FAILED"
    ok = (await api.call(DECIDE, {"r": req["id"], "d": "APPROVE", "n": None}, token=admin))["data"]["reviewShopProfileChange"]
    assert ok["status"] == "APPROVED" and ok["reviewedBy"] == str(world.users["admin_a"]["id"])
    after = await query_one(db, select(T.shops).where(T.shops.c.id == shop["shop_id"]))
    assert after["gstin"] == new_gst and after["pan"] == new_gst[2:12]
    assert (await api.call(DECIDE, {"r": req["id"], "d": "APPROVE", "n": None}, token=admin))["data"]["reviewShopProfileChange"]["status"] == "APPROVED"  # repeat is a no-op
    assert code_of(await api.call(DECIDE, {"r": req["id"], "d": "REJECT", "n": "changed my mind afterwards"}, token=admin)) == "INVALID_STATE_TRANSITION"

    legal = (await query_one(db, select(T.shop_profile_change_requests).where(T.shop_profile_change_requests.c.id == uuid.UUID(other_group["data"]["requestShopProfileChange"]["id"]))))
    rej = await api.call(DECIDE, {"r": str(legal["id"]), "d": "REJECT", "n": "Name does not match the licence"}, token=admin)
    assert rej["data"]["reviewShopProfileChange"]["status"] == "REJECTED"
    assert (await query_one(db, select(T.shops.c.legal_name).where(T.shops.c.id == shop["shop_id"])))["legal_name"] == before["legal_name"]  # rejected: unchanged
    types = [e["event_type"] for e in await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == shop["shop_id"]))]
    assert types.count("ShopProfileChangeRequested") == 2 and types.count("ShopProfileChangeDecided") == 2
    # the same GSTIN cannot be claimed by another shop
    rival = await verified(db, world, "pc-rival")
    clash = await api.call(CHANGE, {"i": {"changeGroup": "GST", "proposed": {"gstin": new_gst}}, "k": key()}, token=await api.token(rival["user"]))
    assert code_of(clash) == "DUPLICATE"


async def test_changes_need_a_verified_shop_and_valid_content(api, db, world):
    draft = await make_shop(db, name="pc-draft")
    assert code_of(await api.call(CHANGE, {"i": {"changeGroup": "GST", "proposed": {"gstin": new_gstin()}}, "k": key()}, token=await api.token(draft["user"]))) == "KYC_NOT_VERIFIED"
    shop = await verified(db, world, "pc-val")
    token = await api.token(shop["user"])
    bad = [
        ({"changeGroup": "GST", "proposed": {"gstin": "NOPE"}}, "GSTIN_INVALID"),
        ({"changeGroup": "GST", "proposed": {"gstin": new_gstin(), "legalName": "x"}}, "UNKNOWN_FIELD"),
        ({"changeGroup": "LEGAL_NAME", "proposed": {"legalName": "  "}}, "REQUIRED"),
        ({"changeGroup": "ADDRESS", "proposed": {"addressType": "DELIVERY", "line1": "x", "city": "y", "stateCode": "19", "pincode": PIN}}, "TYPE"),
        ({"changeGroup": "LICENCE", "proposed": {"licenceType": "NOPE", "licenceNo": "x"}}, "UNKNOWN"),
        ({"changeGroup": "LICENCE", "proposed": {**licence()["proposed"], "validUntil": (date.today() - timedelta(days=1)).isoformat()}}, "NOT_IN_FUTURE"),
    ]
    for inp, expect in bad:
        r = await api.call(CHANGE, {"i": inp, "k": key()}, token=token)
        assert code_of(r) == "VALIDATION_FAILED", (inp, r)
        assert expect in {f["code"] for f in r["errors"][0]["extensions"]["fields"]}, (inp, r)
    r = await api.call(CHANGE, {"i": {"changeGroup": "GST", "proposed": "text"}, "k": key()}, token=token)
    assert code_of(r) == "VALIDATION_FAILED"
    assert not await query_all(db, select(T.shop_profile_change_requests).where(T.shop_profile_change_requests.c.shop_id == shop["shop_id"]))


async def test_licence_renewal_releases_a_trade_hold(api, db, world):
    shop = await verified(db, world, "pc-hold", licence_valid_until=date.today() - timedelta(days=5), trade_hold=True)
    token, admin = await api.token(shop["user"]), await api.token(world.users["admin_a"])
    pol = (await api.call("query{ tradeAccessPolicy{ canOrder blockedReasons } }", token=token))["data"]["tradeAccessPolicy"]
    assert pol["canOrder"] is False
    req = (await api.call(CHANGE, {"i": licence(), "k": key()}, token=token))["data"]["requestShopProfileChange"]
    assert (await query_one(db, select(T.shops.c.trade_hold).where(T.shops.c.id == shop["shop_id"])))["trade_hold"] is True  # still held while pending
    assert (await api.call(DECIDE, {"r": req["id"], "d": "APPROVE", "n": None}, token=admin))["data"]["reviewShopProfileChange"]["status"] == "APPROVED"
    row = await query_one(db, select(T.shops).where(T.shops.c.id == shop["shop_id"]))
    assert row["trade_hold"] is False and row["trade_hold_reason"] is None
    prim = await query_all(db, select(T.shop_licences).where(T.shop_licences.c.shop_id == shop["shop_id"], T.shop_licences.c.is_primary.is_(True)))
    assert len(prim) == 1 and prim[0]["valid_until"] > date.today()  # the renewed licence is now the only primary
    assert (await api.call("query{ tradeAccessPolicy{ canOrder blockedReasons } }", token=token))["data"]["tradeAccessPolicy"]["canOrder"] is True
    types = [e["event_type"] for e in await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == shop["shop_id"]))]
    assert "TradeHoldReleased" in types


async def test_approved_registered_address_replaces_the_default(api, db, world):
    shop = await verified(db, world, "pc-adr")
    async with db.transaction() as c:
        await c.execute(T.shop_addresses.insert().values(shop_id=shop["shop_id"], address_type="REGISTERED", line1="Old Road", city="Kolkata", state_code="19", pincode=PIN, is_default=True, status="CONFIRMED"))
    token, admin = await api.token(shop["user"]), await api.token(world.users["admin_a"])
    prop = {"addressType": "REGISTERED", "line1": "99 New Road", "city": "Kolkata", "stateCode": "19", "pincode": PIN, "latitude": "22.5726", "longitude": "88.3639"}
    req = (await api.call(CHANGE, {"i": {"changeGroup": "ADDRESS", "proposed": prop}, "k": key()}, token=token))["data"]["requestShopProfileChange"]
    assert req["proposed"]["latitude"] == "22.5726"
    assert "errors" not in await api.call(DECIDE, {"r": req["id"], "d": "APPROVE", "n": None}, token=admin)
    rows = await query_all(db, select(T.shop_addresses).where(T.shop_addresses.c.shop_id == shop["shop_id"], T.shop_addresses.c.address_type == "REGISTERED"))
    by_status = {r["line1"]: (r["status"], r["is_default"]) for r in rows}
    assert by_status == {"Old Road": ("INACTIVE", False), "99 New Road": ("CONFIRMED", True)}  # history kept, one default


async def test_separation_of_duties_on_a_staff_owned_shop(api, db, world):
    shop = await verified(db, world, "pc-sod")
    token = await api.token(shop["user"])
    req = (await api.call(CHANGE, {"i": {"changeGroup": "LEGAL_NAME", "proposed": {"legalName": "Self Reviewed Pharma"}}, "k": key()}, token=token))["data"]["requestShopProfileChange"]
    async with db.transaction() as c:  # the requester is (artificially) an admin in scope: they may not approve their own request
        await c.execute(update(T.shop_profile_change_requests).where(T.shop_profile_change_requests.c.id == uuid.UUID(req["id"])).values(requested_by=world.users["admin_a"]["id"]))
    assert code_of(await api.call(DECIDE, {"r": req["id"], "d": "APPROVE", "n": None}, token=await api.token(world.users["admin_a"]))) == "SEPARATION_OF_DUTIES"
    assert (await api.call(DECIDE, {"r": req["id"], "d": "APPROVE", "n": None}, token=await api.token(world.users["super"])))["data"]["reviewShopProfileChange"]["status"] == "APPROVED"


# ------------------------------------------------------------------------------------------------------- delivery addresses
def addr(**over) -> dict:
    return {"addressType": "DELIVERY", "line1": "5 Lake Road", "city": "Kolkata", "stateCode": "19", "pincode": PIN, "isDefault": True, **over}


async def test_delivery_addresses_start_pending_and_are_owned(api, db, world):
    shop, other = await verified(db, world, "da"), await verified(db, world, "da-o")
    token, other_token = await api.token(shop["user"]), await api.token(other["user"])
    k = key()
    first = (await api.call(ADDRESS, {"i": addr(), "k": k}, token=token))["data"]["upsertDeliveryAddress"]
    assert first["status"] == "PENDING_CONFIRMATION" and first["isDefault"] is True and first["addressType"] == "DELIVERY"
    replay = await api.call(ADDRESS, {"i": addr(), "k": k}, token=token)
    assert replay["data"]["upsertDeliveryAddress"]["id"] == first["id"]
    assert code_of(await api.call(ADDRESS, {"i": addr(line1="Different"), "k": k}, token=token)) == "IDEMPOTENCY_KEY_REUSED"
    second = (await api.call(ADDRESS, {"i": addr(line1="7 Canal Street"), "k": key()}, token=token))["data"]["upsertDeliveryAddress"]
    rows = {r["id"]: r for r in await query_all(db, select(T.shop_addresses).where(T.shop_addresses.c.shop_id == shop["shop_id"], T.shop_addresses.c.address_type == "DELIVERY"))}
    assert rows[uuid.UUID(second["id"])]["is_default"] is True and rows[uuid.UUID(first["id"])]["is_default"] is False  # a single default
    edit = (await api.call(ADDRESS, {"i": addr(id=first["id"], line1="5A Lake Road", isDefault=False), "k": key()}, token=token))["data"]["upsertDeliveryAddress"]
    assert edit["line1"] == "5A Lake Road" and edit["status"] == "PENDING_CONFIRMATION"
    assert code_of(await api.call(ADDRESS, {"i": addr(id=first["id"]), "k": key()}, token=other_token)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(ADDRESS, {"i": addr(id=str(uuid.uuid4())), "k": key()}, token=token)) == "NOT_FOUND"
    assert code_of(await api.call(ADDRESS, {"i": addr(shopId=str(other["shop_id"])), "k": key()}, token=token)) == "SCOPE_VIOLATION"
    for bad in (addr(addressType="REGISTERED"), addr(addressType="BILLING"), addr(pincode="12"), addr(stateCode="WB"), addr(line1=" ")):
        assert code_of(await api.call(ADDRESS, {"i": bad, "k": key()}, token=token)) == "VALIDATION_FAILED", bad
    assert code_of(await api.call(ADDRESS, {"i": addr(), "k": key()}, token=await api.token(world.users["admin_a"]))) == "FORBIDDEN"
    audit = await query_all(db, select(T.audit_logs).where(T.audit_logs.c.shop_id == shop["shop_id"], T.audit_logs.c.action == "shop.address_upsert"))
    assert len(audit) == 3  # first, second, edit; the replay wrote nothing


# ------------------------------------------------------------------------------------------------------------------ riders
async def make_rider(db, world, name, *, scope=None):
    return await make_user(db, "DELIVERY", name=name, scopes=[("WAREHOUSE", scope or world.w1)])


async def rider_files(db, settings, rider, kinds=("DRIVING_LICENCE", "ID_PROOF", "VEHICLE_REGISTRATION")):
    fake = {"shop_id": None, "user": rider}
    return [{"fileId": str(await add_clean_file(db, settings, fake, purpose="RIDER_DOCUMENT", uploaded_by=rider["id"], owner_shop=False)), "documentType": k} for k in kinds]


def rider_input(docs, **over) -> dict:
    return {"vehicleType": "BIKE", "vehicleNumber": "WB02AB1234", "drivingLicenceNo": "DL-0420110012345", "documents": docs, **over}


async def test_rider_submission_requires_documents_and_clean_files(api, db, world, settings):
    rider = await make_rider(db, world, "rd1")
    token = await api.token(rider)
    docs = await rider_files(db, settings, rider)
    r = await api.call(RIDER_SUBMIT, {"i": rider_input(docs[:1])}, token=token)
    assert code_of(r) == "VALIDATION_FAILED" and {f["code"] for f in r["errors"][0]["extensions"]["fields"]} == {"MISSING"}
    assert code_of(await api.call(RIDER_SUBMIT, {"i": rider_input(docs, vehicleNumber=None)}, token=token)) == "VALIDATION_FAILED"
    assert code_of(await api.call(RIDER_SUBMIT, {"i": rider_input(docs, drivingLicenceNo=" ")}, token=token)) == "VALIDATION_FAILED"
    assert code_of(await api.call(RIDER_SUBMIT, {"i": rider_input(docs + docs[:1])}, token=token)) == "VALIDATION_FAILED"
    # somebody else's file, a KYC file, and a file that is not clean are all refused
    stranger = await make_rider(db, world, "rd1-x")
    foreign = await rider_files(db, settings, stranger, ("DRIVING_LICENCE",))
    assert code_of(await api.call(RIDER_SUBMIT, {"i": rider_input([*foreign, *docs[1:]])}, token=token)) == "VALIDATION_FAILED"
    shop_doc = await add_clean_file(db, settings, {"shop_id": uuid.uuid4(), "user": rider}, purpose="KYC_DOCUMENT", uploaded_by=rider["id"], owner_shop=False)
    assert code_of(await api.call(RIDER_SUBMIT, {"i": rider_input([{"fileId": str(shop_doc), "documentType": "DRIVING_LICENCE"}, *docs[1:]])}, token=token)) == "VALIDATION_FAILED"
    async with db.transaction() as c:
        await c.execute(update(T.files).where(T.files.c.id == uuid.UUID(docs[0]["fileId"])).values(scan_status="PENDING_SCAN"))
    assert code_of(await api.call(RIDER_SUBMIT, {"i": rider_input(docs)}, token=token)) == "FILE_NOT_CLEAN"
    async with db.transaction() as c:
        await c.execute(update(T.files).where(T.files.c.id == uuid.UUID(docs[0]["fileId"])).values(scan_status="CLEAN"))
    assert code_of(await api.call(RIDER_SUBMIT, {"i": rider_input(docs, homeWarehouseId=str(world.w3))}, token=token)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(RIDER_SUBMIT, {"i": rider_input(docs)}, token=await api.token(world.users["admin_a"]))) == "FORBIDDEN"
    ok = (await api.call(RIDER_SUBMIT, {"i": rider_input(docs, homeWarehouseId=str(world.w1))}, token=token))["data"]["submitRiderOnboarding"]
    assert ok["verificationStatus"] == "SUBMITTED" and ok["userId"] == str(rider["id"]) and ok["homeWarehouseId"] == str(world.w1)
    assert len(await query_all(db, select(T.rider_documents).where(T.rider_documents.c.rider_profile_id == uuid.UUID(ok["id"])))) == 3
    # a bicycle needs neither a vehicle number nor a registration
    cyclist = await make_rider(db, world, "rd1-cyc")
    cdocs = await rider_files(db, settings, cyclist, ("DRIVING_LICENCE", "ID_PROOF"))
    cyc = await api.call(RIDER_SUBMIT, {"i": rider_input(cdocs, vehicleType="BICYCLE", vehicleNumber=None)}, token=await api.token(cyclist))
    assert cyc["data"]["submitRiderOnboarding"]["verificationStatus"] == "SUBMITTED"


async def test_rider_review_scope_reasons_and_resubmission(api, db, world, settings):
    rider = await make_rider(db, world, "rd2")
    token, admin_a, admin_b, wh1 = (await api.token(rider), await api.token(world.users["admin_a"]), await api.token(world.users["admin_b"]), await api.token(world.users["wh1"]))
    prof = (await api.call(RIDER_SUBMIT, {"i": rider_input(await rider_files(db, settings, rider), homeWarehouseId=str(world.w1))}, token=token))["data"]["submitRiderOnboarding"]
    pid = prof["id"]
    assert code_of(await api.call(RIDER_DECIDE, {"p": pid, "d": "APPROVE", "r": None}, token=token)) == "FORBIDDEN"
    assert code_of(await api.call(RIDER_DECIDE, {"p": pid, "d": "APPROVE", "r": None}, token=wh1)) == "FORBIDDEN"
    assert code_of(await api.call(RIDER_DECIDE, {"p": pid, "d": "APPROVE", "r": None}, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(RIDER_DECIDE, {"p": str(uuid.uuid4()), "d": "APPROVE", "r": None}, token=admin_a)) == "NOT_FOUND"
    assert code_of(await api.call(RIDER_DECIDE, {"p": pid, "d": "REJECT", "r": "bad"}, token=admin_a)) == "VALIDATION_FAILED"
    rej = (await api.call(RIDER_DECIDE, {"p": pid, "d": "REJECT", "r": "Driving licence photo is unreadable"}, token=admin_a))["data"]["reviewRiderVerification"]
    assert rej["verificationStatus"] == "REJECTED" and rej["decisionReason"].startswith("Driving licence")
    # a rejected rider can correct and resubmit (FR-ONB-07), then be approved
    docs2 = await rider_files(db, settings, rider)
    again = (await api.call(RIDER_SUBMIT, {"i": rider_input(docs2, homeWarehouseId=str(world.w1))}, token=token))["data"]["submitRiderOnboarding"]
    assert again["id"] == pid and again["verificationStatus"] == "SUBMITTED"
    ok = (await api.call(RIDER_DECIDE, {"p": pid, "d": "APPROVE", "r": None}, token=admin_a))["data"]["reviewRiderVerification"]
    assert ok["verificationStatus"] == "VERIFIED" and ok["verifiedBy"] == str(world.users["admin_a"]["id"])
    assert (await api.call(RIDER_DECIDE, {"p": pid, "d": "APPROVE", "r": None}, token=admin_a))["data"]["reviewRiderVerification"]["verificationStatus"] == "VERIFIED"
    assert code_of(await api.call(RIDER_DECIDE, {"p": pid, "d": "REJECT", "r": "second thoughts about this rider"}, token=admin_a)) == "INVALID_STATE_TRANSITION"
    assert code_of(await api.call(RIDER_SUBMIT, {"i": rider_input(await rider_files(db, settings, rider))}, token=token)) == "INVALID_STATE_TRANSITION"
    statuses = [r["review_status"] for r in await query_all(db, select(T.rider_documents).where(T.rider_documents.c.rider_profile_id == uuid.UUID(pid)))]
    assert statuses and set(statuses) == {"ACCEPTED"}
    types = [e["event_type"] for e in await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == uuid.UUID(pid)))]
    assert types == ["RiderVerificationDecided", "RiderVerificationDecided"]


async def test_rider_list_is_self_for_riders_and_scoped_for_staff(api, db, world, settings):
    r1, r3 = await make_rider(db, world, "rd3a"), await make_rider(db, world, "rd3b", scope=world.w3)
    p1 = (await api.call(RIDER_SUBMIT, {"i": rider_input(await rider_files(db, settings, r1), homeWarehouseId=str(world.w1))}, token=await api.token(r1)))["data"]["submitRiderOnboarding"]["id"]
    p3 = (await api.call(RIDER_SUBMIT, {"i": rider_input(await rider_files(db, settings, r3), homeWarehouseId=str(world.w3))}, token=await api.token(r3)))["data"]["submitRiderOnboarding"]["id"]

    async def ids(user, flt=None):
        res = await api.call(RIDERS, {"f": flt}, token=await api.token(user))
        assert "errors" not in res, res
        return {n["id"] for n in res["data"]["riderProfiles"]["nodes"]}

    assert await ids(r1) == {p1}  # a rider sees only their own profile
    a = await ids(world.users["admin_a"])
    assert p1 in a and p3 not in a
    b = await ids(world.users["admin_b"])
    assert p3 in b and p1 not in b
    s = await ids(world.users["super"])
    assert {p1, p3} <= s
    assert await ids(world.users["super"], {"statuses": ["VERIFIED"], "ids": [p1]}) == set()
    assert await ids(world.users["super"], {"ids": [p1, p3], "statuses": ["SUBMITTED"]}) == {p1, p3}
    assert code_of(await api.call(RIDERS, {"f": {"warehouseId": str(world.w3)}}, token=await api.token(world.users["admin_a"]))) == "NOT_FOUND"
    assert code_of(await api.call(RIDERS, {"f": None}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"

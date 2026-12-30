"""FR-CRD-01..04: applications, effective-dated terms, dual-control threshold, holds, ledger view. Money is Decimal throughout."""
from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import insert, select, update

from app.db import tables as T
from tests.conftest import code_of
from tests.shop_helpers import make_shop, query_all, query_one

pytestmark = pytest.mark.integration

APPLY = """mutation($l: Decimal!, $d: Int!, $n: String, $k: String!){ submitCreditApplication(requestedLimit:$l, requestedTermsDays:$d, note:$n, idempotencyKey:$k){
  id shopId requestedLimit requestedTermsDays status submittedBy approvedLimit shop{ id kycStatus } } }"""
DECIDE = """mutation($a: ID!, $d: ReviewDecision!, $l: Decimal, $t: Int, $n: String){ reviewCreditApplication(applicationId:$a, decision:$d, approvedLimit:$l, approvedTermsDays:$t, note:$n){
  id status approvedLimit approvedTermsDays decidedBy decisionNote } }"""
SETLIMIT = """mutation($s: ID!, $l: Decimal!, $t: Int!, $r: String!, $k: String!){ updateRetailerCreditLimit(shopId:$s, creditLimit:$l, paymentTermsDays:$t, reason:$r, idempotencyKey:$k){
  id shopId creditLimit paymentTermsDays effectiveFrom approvedBy applicationId } }"""
PLACE = "mutation($s: ID!, $t: HoldType!, $r: String!){ placeCreditHold(shopId:$s, holdType:$t, reason:$r){ id shopId holdType reason releasedAt placedBy } }"
RELEASE = "mutation($h: ID!, $r: String!){ releaseCreditHold(holdId:$h, reason:$r){ id releasedAt releasedBy } }"
LEDGER = """query($s: ID, $f: Int){ retailerLedger(shopId:$s, first:$f){ currentBalance reservedAmount creditLimit availableCredit paymentTermsDays
  entries{ id debit credit balanceAfter currency entryType } pageInfo{ hasNextPage endCursor } activeHolds{ id holdType } } }"""
APPS = "query($f: ListFilter){ creditApplications(filter:$f, first: 50){ totalCount nodes{ id shopId status requestedLimit } } }"
POLICY = "query{ tradeAccessPolicy{ canOrder canUseCredit blockedReasons } }"
SHOP_TERMS = "query{ tradeAccessPolicy{ shopId } }"


def key() -> str:
    return "ck-" + uuid.uuid4().hex


@pytest_asyncio.fixture
async def threshold(db):
    """Sets credit.dual_control_threshold for one test and restores the seeded NULL afterwards (the setting is global)."""
    async def set_to(value):
        async with db.transaction() as c:
            await c.execute(update(T.system_settings).where(T.system_settings.c.key == "credit.dual_control_threshold").values(value=value))
    yield set_to
    await set_to(None)


async def verified(db, world, name="cr"):
    shop = await make_shop(db, kyc="VERIFIED", name=name, home_warehouse=world.w1)
    return shop


async def test_only_verified_shops_apply_and_only_one_application_stays_open(api, db, world):
    draft = await make_shop(db, name="cr-draft")
    assert code_of(await api.call(APPLY, {"l": "50000.00", "d": 30, "n": None, "k": key()}, token=await api.token(draft["user"]))) == "KYC_NOT_VERIFIED"
    shop = await verified(db, world)
    token = await api.token(shop["user"])
    k = key()
    r = await api.call(APPLY, {"l": "50000.00", "d": 30, "n": "Expanding the pharmacy", "k": k}, token=token)
    app = r["data"]["submitCreditApplication"]
    assert app["status"] == "SUBMITTED" and app["requestedLimit"] == "50000.00" and app["shop"]["kycStatus"] == "VERIFIED"
    replay = await api.call(APPLY, {"l": "50000.00", "d": 30, "n": "Expanding the pharmacy", "k": k}, token=token)
    assert replay["data"]["submitCreditApplication"]["id"] == app["id"] and replay["extensions"]["idempotentReplay"] is True
    assert code_of(await api.call(APPLY, {"l": "60000.00", "d": 30, "n": None, "k": k}, token=token)) == "IDEMPOTENCY_KEY_REUSED"
    second = await api.call(APPLY, {"l": "60000.00", "d": 30, "n": None, "k": key()}, token=token)
    assert code_of(second) == "DUPLICATE"
    assert len(await query_all(db, select(T.credit_applications).where(T.credit_applications.c.shop_id == shop["shop_id"]))) == 1
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == uuid.UUID(app["id"])))
    assert ev[0]["event_type"] == "CreditApplicationSubmitted" and ev[0]["payload"]["data"]["requestedLimit"] == "50000.00"


@pytest.mark.parametrize("amount", ["0", "0.00", "-5.00", "10.123", "99999999999.00", "abc"])
async def test_application_amount_validation(api, db, world, amount):
    shop = await verified(db, world, "cr-amt")
    r = await api.call(APPLY, {"l": amount, "d": 30, "n": None, "k": key()}, token=await api.token(shop["user"]))
    assert code_of(r) == "VALIDATION_FAILED", r


async def test_money_must_not_arrive_as_a_float(api, db, world):
    shop = await verified(db, world, "cr-flt")
    r = await api.client.post("/graphql", json={"query": "mutation{ submitCreditApplication(requestedLimit: 100.5, requestedTermsDays: 30, idempotencyKey:\"fl-key-12345\"){ id } }"},
                              headers={"Authorization": f"Bearer {await api.token(shop['user'])}"})
    assert r.json()["errors"], r.json()


async def test_terms_days_range(api, db, world):
    shop = await verified(db, world, "cr-days")
    token = await api.token(shop["user"])
    assert code_of(await api.call(APPLY, {"l": "100.00", "d": -1, "n": None, "k": key()}, token=token)) == "VALIDATION_FAILED"
    assert code_of(await api.call(APPLY, {"l": "100.00", "d": 366, "n": None, "k": key()}, token=token)) == "VALIDATION_FAILED"


async def test_decision_rules_scope_and_effective_dated_terms(api, db, world, threshold):
    shop = await verified(db, world, "cr-dec")
    token, admin, super_, admin_b = (await api.token(shop["user"]), await api.token(world.users["admin_a"]), await api.token(world.users["super"]), await api.token(world.users["admin_b"]))
    app_id = (await api.call(APPLY, {"l": "75000.00", "d": 45, "n": None, "k": key()}, token=token))["data"]["submitCreditApplication"]["id"]
    listed = await api.call(APPS, {"f": {"statuses": ["SUBMITTED"]}}, token=admin)
    assert app_id in {n["id"] for n in listed["data"]["creditApplications"]["nodes"]}
    assert app_id not in {n["id"] for n in (await api.call(APPS, {"f": {"shopId": str(shop["shop_id"])}}, token=admin_b))["data"]["creditApplications"]["nodes"]}
    assert code_of(await api.call(DECIDE, {"a": app_id, "d": "APPROVE", "l": None, "t": None, "n": None}, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(DECIDE, {"a": app_id, "d": "APPROVE", "l": None, "t": None, "n": None}, token=token)) == "FORBIDDEN"
    # OQ-06: the threshold is not set, so an ADMIN cannot approve any limit
    no_threshold = await api.call(DECIDE, {"a": app_id, "d": "APPROVE", "l": None, "t": None, "n": None}, token=admin)
    assert code_of(no_threshold) == "APPROVAL_REQUIRED" and no_threshold["errors"][0]["extensions"]["details"]["thresholdConfigured"] is False
    assert not await query_all(db, select(T.credit_terms).where(T.credit_terms.c.shop_id == shop["shop_id"]))
    await threshold(100000)
    over = await api.call(DECIDE, {"a": app_id, "d": "APPROVE", "l": "100000.01", "t": 30, "n": None}, token=admin)
    assert code_of(over) == "APPROVAL_REQUIRED" and over["errors"][0]["extensions"]["details"]["thresholdConfigured"] is True
    assert code_of(await api.call(DECIDE, {"a": app_id, "d": "REJECT", "l": None, "t": None, "n": "no"}, token=admin)) == "VALIDATION_FAILED"
    ok = await api.call(DECIDE, {"a": app_id, "d": "APPROVE", "l": "60000.00", "t": 30, "n": "Adjusted after payment history review"}, token=admin)
    res = ok["data"]["reviewCreditApplication"]
    assert res["status"] == "APPROVED" and res["approvedLimit"] == "60000.00" and res["approvedTermsDays"] == 30 and res["decidedBy"] == str(world.users["admin_a"]["id"])
    terms = await query_all(db, select(T.credit_terms).where(T.credit_terms.c.shop_id == shop["shop_id"]))
    assert len(terms) == 1 and terms[0]["credit_limit"] == Decimal("60000.00") and str(terms[0]["application_id"]) == app_id
    assert await query_one(db, select(T.credit_accounts).where(T.credit_accounts.c.shop_id == shop["shop_id"])) is not None
    again = await api.call(DECIDE, {"a": app_id, "d": "APPROVE", "l": "60000.00", "t": 30, "n": None}, token=admin)
    assert again["data"]["reviewCreditApplication"]["status"] == "APPROVED"
    assert len(await query_all(db, select(T.credit_terms).where(T.credit_terms.c.shop_id == shop["shop_id"]))) == 1  # the same decision creates nothing new
    assert code_of(await api.call(DECIDE, {"a": app_id, "d": "REJECT", "l": None, "t": None, "n": "decided differently now"}, token=super_)) == "INVALID_STATE_TRANSITION"
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == shop["shop_id"], T.outbox_events.c.event_type == "CreditTermsChanged"))
    assert len(ev) == 1 and ev[0]["payload"]["data"]["creditLimit"] == "60000.00"

    # a limit change supersedes the term: a new row, the old one is untouched, the latest effective_from is current (FR-CRD-02 AC1)
    first_terms_id = terms[0]["id"]
    upd = await api.call(SETLIMIT, {"s": str(shop["shop_id"]), "l": "250000.00", "t": 60, "r": "Annual review: strong payment record", "k": key()}, token=super_)
    assert "errors" not in upd, upd
    rows = await query_all(db, select(T.credit_terms).where(T.credit_terms.c.shop_id == shop["shop_id"]).order_by(T.credit_terms.c.effective_from))
    assert len(rows) == 2 and rows[0]["id"] == first_terms_id and rows[0]["credit_limit"] == Decimal("60000.00") and rows[1]["credit_limit"] == Decimal("250000.00")
    ledger = (await api.call(LEDGER, {"s": None, "f": 10}, token=token))["data"]["retailerLedger"]
    assert ledger["creditLimit"] == "250000.00" and ledger["paymentTermsDays"] == 60 and ledger["availableCredit"] == "250000.00"
    audit = await query_all(db, select(T.audit_logs).where(T.audit_logs.c.shop_id == shop["shop_id"], T.audit_logs.c.action == "credit.limit_update"))
    assert audit[0]["reason"].startswith("Annual review") and audit[0]["before_data"]["creditLimit"] == "60000.00" and audit[0]["after_data"]["creditLimit"] == "250000.00"


async def test_limit_updates_need_authority_reason_and_a_verified_shop(api, db, world, threshold):
    shop = await verified(db, world, "cr-lim")
    admin, sup = await api.token(world.users["admin_a"]), await api.token(world.users["super"])
    args = {"s": str(shop["shop_id"]), "l": "1000.00", "t": 15, "r": "Initial limit after site visit", "k": key()}
    assert code_of(await api.call(SETLIMIT, args, token=admin)) == "APPROVAL_REQUIRED"  # threshold unset
    await threshold(5000)
    assert "errors" not in await api.call(SETLIMIT, {**args, "k": key()}, token=admin)
    assert code_of(await api.call(SETLIMIT, {**args, "l": "5000.01", "k": key()}, token=admin)) == "APPROVAL_REQUIRED"
    assert "errors" not in await api.call(SETLIMIT, {**args, "l": "0.00", "k": key()}, token=sup)  # zero switches credit off
    assert code_of(await api.call(SETLIMIT, {**args, "r": "short", "k": key()}, token=sup)) == "VALIDATION_FAILED"
    assert code_of(await api.call(SETLIMIT, {**args, "l": "-1.00", "k": key()}, token=sup)) == "VALIDATION_FAILED"
    assert code_of(await api.call(SETLIMIT, {**args, "s": str(uuid.uuid4()), "k": key()}, token=sup)) == "NOT_FOUND"
    draft = await make_shop(db, name="cr-lim-draft")
    assert code_of(await api.call(SETLIMIT, {**args, "s": str(draft["shop_id"]), "k": key()}, token=sup)) == "KYC_NOT_VERIFIED"
    assert code_of(await api.call(SETLIMIT, {**args, "s": str((await make_shop(db, kyc="VERIFIED", name="cr-oos", home_warehouse=world.w3))["shop_id"]), "k": key()}, token=admin)) == "SCOPE_VIOLATION"
    k = key()
    a = await api.call(SETLIMIT, {**args, "l": "0.00", "k": k}, token=sup)
    b = await api.call(SETLIMIT, {**args, "l": "0.00", "k": k}, token=sup)
    assert a["data"]["updateRetailerCreditLimit"]["id"] == b["data"]["updateRetailerCreditLimit"]["id"] and b["extensions"]["idempotentReplay"] is True


async def test_rejection_needs_a_reason_and_keeps_credit_off(api, db, world, threshold):
    shop = await verified(db, world, "cr-rej")
    token, sup = await api.token(shop["user"]), await api.token(world.users["super"])
    app_id = (await api.call(APPLY, {"l": "20000.00", "d": 7, "n": None, "k": key()}, token=token))["data"]["submitCreditApplication"]["id"]
    rej = await api.call(DECIDE, {"a": app_id, "d": "REJECT", "l": None, "t": None, "n": "Insufficient trading history so far"}, token=sup)
    assert rej["data"]["reviewCreditApplication"]["status"] == "REJECTED"
    assert not await query_all(db, select(T.credit_terms).where(T.credit_terms.c.shop_id == shop["shop_id"]))
    # a rejected application no longer blocks a new one
    assert "errors" not in await api.call(APPLY, {"l": "10000.00", "d": 7, "n": None, "k": key()}, token=token)


async def test_holds_block_credit_and_are_audited(api, db, world):
    shop = await verified(db, world, "cr-hold")
    token, admin, admin_b, sup = (await api.token(shop["user"]), await api.token(world.users["admin_a"]), await api.token(world.users["admin_b"]), await api.token(world.users["super"]))
    await api.call(SETLIMIT, {"s": str(shop["shop_id"]), "l": "10000.00", "t": 30, "r": "Starting limit for the account", "k": key()}, token=sup)
    assert (await api.call(POLICY, token=token))["data"]["tradeAccessPolicy"]["canUseCredit"] is True
    args = {"s": str(shop["shop_id"]), "t": "MANUAL", "r": "Cheque bounced on the last invoice"}
    assert code_of(await api.call(PLACE, args, token=token)) == "FORBIDDEN"
    assert code_of(await api.call(PLACE, args, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(PLACE, {**args, "t": "OVERDUE"}, token=admin)) == "VALIDATION_FAILED"  # system hold types
    assert code_of(await api.call(PLACE, {**args, "r": "short"}, token=admin)) == "VALIDATION_FAILED"
    placed = (await api.call(PLACE, args, token=admin))["data"]["placeCreditHold"]
    assert placed["holdType"] == "MANUAL" and placed["releasedAt"] is None and placed["placedBy"] == str(world.users["admin_a"]["id"])
    assert (await api.call(PLACE, args, token=sup))["data"]["placeCreditHold"]["id"] == placed["id"]  # already in place: same hold
    pol = (await api.call(POLICY, token=token))["data"]["tradeAccessPolicy"]
    assert pol["canOrder"] is True and pol["canUseCredit"] is False and pol["blockedReasons"] == ["CREDIT_HOLD"]  # holds block credit, not cash purchases
    ledger = (await api.call(LEDGER, {"s": None, "f": 10}, token=token))["data"]["retailerLedger"]
    assert [h["id"] for h in ledger["activeHolds"]] == [placed["id"]]
    assert code_of(await api.call(RELEASE, {"h": placed["id"], "r": "ok"}, token=admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(RELEASE, {"h": placed["id"], "r": "Payment received in full today"}, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(RELEASE, {"h": str(uuid.uuid4()), "r": "Payment received in full today"}, token=admin)) == "NOT_FOUND"
    rel = (await api.call(RELEASE, {"h": placed["id"], "r": "Payment received in full today"}, token=admin))["data"]["releaseCreditHold"]
    assert rel["releasedAt"] and rel["releasedBy"] == str(world.users["admin_a"]["id"])
    assert (await api.call(RELEASE, {"h": placed["id"], "r": "Payment received in full today"}, token=sup))["data"]["releaseCreditHold"]["releasedAt"] == rel["releasedAt"]
    assert (await api.call(POLICY, token=token))["data"]["tradeAccessPolicy"]["canUseCredit"] is True
    again = (await api.call(PLACE, args, token=admin))["data"]["placeCreditHold"]
    assert again["id"] != placed["id"]  # a new hold after release is a new record
    actions = [a["action"] for a in await query_all(db, select(T.audit_logs).where(T.audit_logs.c.shop_id == shop["shop_id"]).order_by(T.audit_logs.c.created_at))]
    assert actions.count("credit.hold_place") == 2 and actions.count("credit.hold_release") == 1
    types = [e["event_type"] for e in await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == shop["shop_id"]).order_by(T.outbox_events.c.created_at))]
    assert types.count("CreditHoldPlaced") == 2 and types.count("CreditHoldReleased") == 1


async def test_ledger_reconciles_to_the_paisa_and_respects_visibility(api, db, world):
    shop = await verified(db, world, "cr-led")
    other = await verified(db, world, "cr-led2")
    token, other_token = await api.token(shop["user"]), await api.token(other["user"])
    sup, admin_b, wh1, wh3 = (await api.token(world.users["super"]), await api.token(world.users["admin_b"]), await api.token(world.users["wh1"]), await api.token(world.users["wh3"]))
    await api.call(SETLIMIT, {"s": str(shop["shop_id"]), "l": "10000.00", "t": 30, "r": "Starting limit for the account", "k": key()}, token=sup)
    async with db.transaction() as c:
        bal = Decimal("0.00")
        for i, amt in enumerate(("1234.56", "0.07", "2500.10")):
            bal += Decimal(amt)
            await c.execute(insert(T.ledger_entries).values(shop_id=shop["shop_id"], entry_type="INVOICE", entry_date=date.today(), debit=Decimal(amt), credit=Decimal("0.00"),
                                                            balance_after=bal, reference_type="TEST", reference_id=uuid.uuid4(), narration=f"inv {i}",
                                                            created_at=datetime.now(timezone.utc) - timedelta(minutes=10 - i)))  # ordering is by created_at: one instant per entry
        await c.execute(update(T.credit_accounts).where(T.credit_accounts.c.shop_id == shop["shop_id"]).values(outstanding_balance=bal, reserved_amount=Decimal("300.33")))
    led = (await api.call(LEDGER, {"s": None, "f": 2}, token=token))["data"]["retailerLedger"]
    assert led["currentBalance"] == "3734.73" and led["reservedAmount"] == "300.33"
    assert led["availableCredit"] == str(Decimal("10000.00") - Decimal("3734.73") - Decimal("300.33"))  # 5964.94, exact, no float
    assert len(led["entries"]) == 2 and led["pageInfo"]["hasNextPage"] is True
    page2 = (await api.call("query($c:String){ retailerLedger(first:2, after:$c){ entries{ balanceAfter } pageInfo{ hasNextPage } } }", {"c": led["pageInfo"]["endCursor"]}, token=token))
    assert [e["balanceAfter"] for e in page2["data"]["retailerLedger"]["entries"]] == ["3734.73"] and page2["data"]["retailerLedger"]["pageInfo"]["hasNextPage"] is False
    assert (await api.call(LEDGER, {"s": str(shop["shop_id"]), "f": 5}, token=sup))["data"]["retailerLedger"]["currentBalance"] == "3734.73"
    # visibility: another chemist and out-of-scope staff learn nothing (NOT_FOUND), staff must name a shop, riders have no access
    assert code_of(await api.call(LEDGER, {"s": str(shop["shop_id"]), "f": 5}, token=other_token)) == "NOT_FOUND"
    assert code_of(await api.call(LEDGER, {"s": str(shop["shop_id"]), "f": 5}, token=admin_b)) == "NOT_FOUND"
    assert code_of(await api.call(LEDGER, {"s": str(shop["shop_id"]), "f": 5}, token=wh3)) == "NOT_FOUND"
    assert code_of(await api.call(LEDGER, {"s": None, "f": 5}, token=sup)) == "VALIDATION_FAILED"
    assert code_of(await api.call(LEDGER, {"s": None, "f": 101}, token=token)) == "PAGE_SIZE_EXCEEDED"
    assert (await api.call(LEDGER, {"s": str(shop["shop_id"]), "f": 5}, token=wh1))["data"]["retailerLedger"]["creditLimit"] == "10000.00"  # in-scope warehouse staff may view
    nothing = (await api.call(LEDGER, {"s": None, "f": 5}, token=other_token))["data"]["retailerLedger"]
    assert nothing["creditLimit"] is None and nothing["availableCredit"] is None and nothing["currentBalance"] == "0.00" and nothing["entries"] == []

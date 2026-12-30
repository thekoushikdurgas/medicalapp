"""FR-ONB-01 chemist registration and FR-IAM-02 one-time passcodes, against a real database."""
from __future__ import annotations

import secrets
import uuid
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from sqlalchemy import select, update

from app.db import tables as T
from app.main import create_app
from tests.conftest import code_of
from tests.shop_helpers import query_all, query_one

pytestmark = pytest.mark.integration

REGISTER = """mutation($i: RegisterChemistInput!){ registerChemist(input:$i){ challengeId shopId destinationMasked } }"""
VERIFY = """mutation($c: ID!, $code: String!){ verifyOtp(challengeId:$c, code:$code){ accessToken refreshToken permissions user{ id status role{code} } shop{ id kycStatus legalName } } }"""
POLICY = "query{ tradeAccessPolicy{ shopId kycStatus canOrder canViewPrices canUseCredit blockedReasons } }"


def phone() -> str:
    return "+9197" + "".join(secrets.choice("0123456789") for _ in range(8))


def reg_input(**over) -> dict:
    base = {"ownerName": "Asha Rao", "phone": phone(), "email": None, "password": "Strong-Passw0rd-77", "shopLegalName": "Rao Medical Store", "acceptedTermsVersion": "2026-12"}
    base.update(over)
    return {k: v for k, v in base.items() if v is not None}


async def register(api, **over) -> tuple[dict, dict]:
    inp = reg_input(**over)
    return inp, await api.call(REGISTER, {"i": inp})


async def test_registration_creates_draft_shop_without_tokens_and_sends_a_hashed_code(api, db, otp_box):
    inp, r = await register(api, email=f"asha.{uuid.uuid4().hex[:6]}@example.test")
    assert "errors" not in r, r
    out = r["data"]["registerChemist"]
    assert set(out) == {"challengeId", "shopId", "destinationMasked"}  # FR-ONB-01 AC3: nothing that grants access
    assert out["destinationMasked"].endswith(inp["phone"][-4:]) and inp["phone"] not in out["destinationMasked"]
    user = await query_one(db, select(T.users).where(T.users.c.phone == inp["phone"]))
    shop = await query_one(db, select(T.shops).where(T.shops.c.id == uuid.UUID(out["shopId"])))
    case = await query_one(db, select(T.kyc_cases).where(T.kyc_cases.c.shop_id == shop["id"]))
    member = await query_one(db, select(T.shop_members).where(T.shop_members.c.shop_id == shop["id"]))
    assert user["status"] == "INVITED" and user["password_hash"].startswith("$argon2id$")
    assert shop["kyc_status"] == "DRAFT" and shop["owner_user_id"] == user["id"] and shop["code"].startswith("SHP-")
    assert case["status"] == "DRAFT" and case["attempt_no"] == 1
    assert member["member_role"] == "OWNER" and member["status"] == "ACTIVE"
    code = otp_box.last_code(inp["phone"])
    assert code and len(code) == 6
    ch = await query_one(db, select(T.otp_challenges).where(T.otp_challenges.c.id == uuid.UUID(out["challengeId"])))
    assert code not in ch["code_hash"] and inp["phone"] not in ch["destination_hash"]
    # The code and the raw phone must never be written to the audit trail.
    audits = await query_all(db, select(T.audit_logs).where(T.audit_logs.c.shop_id == shop["id"]))
    assert {a["action"] for a in audits} >= {"shop.register", "otp.send"}
    assert code not in str([a["after_data"] for a in audits]) and inp["phone"] not in str([a["after_data"] for a in audits])
    events = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == shop["id"]))
    assert [e["event_type"] for e in events] == ["ShopRegistered"]
    # Not usable before the code is verified: login is refused with the right password (account is INVITED).
    login = await api.login(inp["phone"], inp["password"])
    assert code_of(login) == "ACCOUNT_SUSPENDED"


async def test_verify_activates_account_issues_session_and_trade_stays_blocked(api, db, otp_box):
    inp, r = await register(api)
    cid = r["data"]["registerChemist"]["challengeId"]
    code = otp_box.last_code(inp["phone"])
    wrong = "000000" if code != "000000" else "111111"
    bad = await api.call(VERIFY, {"c": cid, "code": wrong})
    assert code_of(bad) == "OTP_INVALID"
    ch = await query_one(db, select(T.otp_challenges).where(T.otp_challenges.c.id == uuid.UUID(cid)))
    assert ch["attempts"] == 1 and ch["consumed_at"] is None  # the failed attempt was counted even though the call failed
    ok = await api.call(VERIFY, {"c": cid, "code": code})
    assert "errors" not in ok, ok
    payload = ok["data"]["verifyOtp"]
    assert payload["user"]["status"] == "ACTIVE" and payload["user"]["role"]["code"] == "SHOPKEEPER"
    assert payload["shop"]["kycStatus"] == "DRAFT" and payload["shop"]["legalName"] == "Rao Medical Store"
    assert payload["accessToken"] and payload["refreshToken"]
    replay = await api.call(VERIFY, {"c": cid, "code": code})
    assert code_of(replay) == "OTP_INVALID"  # single use (FR-IAM-02 AC1)
    pol = await api.call(POLICY, token=payload["accessToken"])
    p = pol["data"]["tradeAccessPolicy"]
    assert p["kycStatus"] == "DRAFT" and p["canOrder"] is False and p["canViewPrices"] is False and "KYC_NOT_VERIFIED" in p["blockedReasons"]
    login = await api.login(inp["phone"], inp["password"])
    assert "errors" not in login and login["data"]["loginWithCredentials"]["accessToken"]


async def test_attempts_are_limited_even_for_the_correct_code(api, db, otp_box):
    inp, r = await register(api)
    cid = r["data"]["registerChemist"]["challengeId"]
    code = otp_box.last_code(inp["phone"])
    wrong = "000000" if code != "000000" else "111111"
    for _ in range(5):
        assert code_of(await api.call(VERIFY, {"c": cid, "code": wrong})) == "OTP_INVALID"
    assert code_of(await api.call(VERIFY, {"c": cid, "code": code})) == "OTP_RATE_LIMITED"
    events = await query_all(db, select(T.security_events).where(T.security_events.c.event_type == "OTP_FAILURE"))
    assert len(events) >= 5


async def test_expired_code_and_unknown_challenge(api, db, otp_box):
    inp, r = await register(api)
    cid = r["data"]["registerChemist"]["challengeId"]
    code = otp_box.last_code(inp["phone"])
    async with db.transaction() as c:
        await c.execute(update(T.otp_challenges).where(T.otp_challenges.c.id == uuid.UUID(cid)).values(expires_at=datetime.now(timezone.utc) - timedelta(seconds=1)))
    assert code_of(await api.call(VERIFY, {"c": cid, "code": code})) == "OTP_EXPIRED"
    assert code_of(await api.call(VERIFY, {"c": str(uuid.uuid4()), "code": "123456"})) == "OTP_INVALID"
    assert code_of(await api.call(VERIFY, {"c": "not-a-uuid", "code": "123456"})) == "OTP_INVALID"


async def test_same_request_resends_within_limit_and_a_different_request_is_a_duplicate(api, db, otp_box):
    inp, first = await register(api)
    a = first["data"]["registerChemist"]
    again = await api.call(REGISTER, {"i": inp})
    b = again["data"]["registerChemist"]
    assert b["shopId"] == a["shopId"] and b["challengeId"] != a["challengeId"]  # no second account (OTP catalogue note)
    users = await query_all(db, select(T.users).where(T.users.c.phone == inp["phone"]))
    assert len(users) == 1
    # The newest code is the only valid one.
    newest = otp_box.last_code(inp["phone"])
    old = await api.call(VERIFY, {"c": a["challengeId"], "code": newest})
    assert code_of(old) in ("OTP_EXPIRED", "OTP_INVALID")
    third = await api.call(REGISTER, {"i": inp})
    assert "errors" not in third
    fourth = await api.call(REGISTER, {"i": inp})
    assert code_of(fourth) == "OTP_RATE_LIMITED"  # 3 per 15 minutes per destination (FR-IAM-02 AC2)
    other = await api.call(REGISTER, {"i": {**inp, "shopLegalName": "Somebody Else"}})
    assert code_of(other) == "DUPLICATE" and other["errors"][0]["extensions"]["fields"][0]["path"] == "input.phone"
    wrong_pw = await api.call(REGISTER, {"i": {**inp, "password": "Another-Passw0rd-99"}})
    assert code_of(wrong_pw) == "DUPLICATE"  # a different password is not the same request, so the phone is simply taken


async def test_duplicate_email_is_a_field_error(api):
    email = f"dup.{uuid.uuid4().hex[:6]}@example.test"
    _, ok = await register(api, email=email)
    assert "errors" not in ok
    _, dup = await register(api, email=email.upper())
    assert code_of(dup) == "DUPLICATE" and dup["errors"][0]["extensions"]["fields"][0]["path"] == "input.email"


@pytest.mark.parametrize("over,path", [
    ({"phone": "98300 12345"}, "input.phone"),
    ({"phone": "+0123"}, "input.phone"),
    ({"email": "not-an-email"}, "input.email"),
    ({"ownerName": "   "}, "input.ownerName"),
    ({"shopLegalName": ""}, "input.shopLegalName"),
    ({"acceptedTermsVersion": " "}, "input.acceptedTermsVersion"),
])
async def test_registration_validation(api, over, path):
    _, r = await register(api, **over)
    assert code_of(r) == "VALIDATION_FAILED"
    assert path in [f["path"] for f in r["errors"][0]["extensions"]["fields"]]


async def test_weak_password_is_refused_on_the_password_field(api):
    _, r = await register(api, password="short")
    assert code_of(r) == "PASSWORD_POLICY_VIOLATION"
    assert {f["path"] for f in r["errors"][0]["extensions"]["fields"]} == {"input.password"}


async def test_registration_fails_cleanly_when_no_otp_provider_is_configured(settings, db):
    app = create_app(settings.__class__(**{**settings.__dict__, "otp_delivery": "none"}), db)
    app.state.settings = settings.__class__(**{**settings.__dict__, "otp_delivery": "none"})
    app.state.db = db
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        inp = reg_input()
        r = (await c.post("/graphql", json={"query": REGISTER, "variables": {"i": inp}})).json()
    assert code_of(r) == "DEPENDENCY_UNAVAILABLE"
    assert await query_one(db, select(T.users).where(T.users.c.phone == inp["phone"])) is None  # nothing was created

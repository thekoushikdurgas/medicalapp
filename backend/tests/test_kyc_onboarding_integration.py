"""FR-ONB-02..05: wizard steps, private document upload, submission checks, KYC review, trade access. Real database, real filesystem storage."""
from __future__ import annotations

import secrets
import uuid
from datetime import date, timedelta

import pytest
import pytest_asyncio
from sqlalchemy import insert, select, update

from app.db import tables as T
from app.services import storage as st
from tests.conftest import code_of
from tests.shop_helpers import PIN, ensure_served_pincode, jpeg_bytes, make_shop, new_gstin, path_and_query, pdf_bytes, png_bytes, query_all, query_one, sha

pytestmark = pytest.mark.integration

STEP = """mutation($i: OnboardingStepInput!){ saveOnboardingStep(input:$i){ id shopId status onboardingStep version attemptNo draftData } }"""
UPLOAD = """mutation($c:ID!,$t:LicenceType!,$ct:String!,$s:Int!,$h:String!,$k:String!){
  uploadOnboardingDocument(kycCaseId:$c, documentType:$t, contentType:$ct, sizeBytes:$s, sha256:$h, idempotencyKey:$k){ fileId method uploadUrl headers expiresAt } }"""
SUBMIT = "mutation($c: ID!){ submitOnboarding(kycCaseId:$c){ id status submittedAt attemptNo } }"
REVIEW = """mutation($i: ReviewKycInput!){ reviewRetailerKyc(input:$i){ id status reviewerUserId decidedAt decisionReason attemptNo shop{ id kycStatus verifiedAt tradeHold } } }"""
RETAILERS = "query($f: ListFilter){ retailers(filter:$f, first: 50){ totalCount nodes{ id code kycStatus legalName gstin licences{ licenceNo isPrimary verificationStatus } addresses{ addressType status } } } }"
POLICY = "query{ tradeAccessPolicy{ shopId kycStatus tradeHold canOrder canViewPrices canUseCredit blockedReasons } }"


def future(days=400) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def step_input(case_id, *, step=2, gstin=None, licence_until=None, **extra) -> dict:
    inp = {"kycCaseId": str(case_id), "step": step,
           "shop": {"legalName": "Rao Medical Store", "tradeName": "Rao Meds", "gstin": gstin or new_gstin(), "phone": "+9198" + "".join(secrets.choice("0123456789") for _ in range(8))},
           "licences": [{"licenceType": "DRUG_LICENCE_RETAIL", "licenceNo": "WB/20B/" + uuid.uuid4().hex[:6], "issuedOn": "2024-01-01", "validUntil": licence_until or future(), "isPrimary": True},
                        {"licenceType": "GST_CERTIFICATE", "licenceNo": "GSTC-1"}],
           "addresses": [{"addressType": "REGISTERED", "line1": "12 Park Street", "city": "Kolkata", "stateCode": "19", "pincode": PIN, "isDefault": True},
                         {"addressType": "DELIVERY", "line1": "12 Park Street", "city": "Kolkata", "stateCode": "19", "pincode": PIN, "isDefault": True}]}
    inp.update(extra)
    return inp


@pytest_asyncio.fixture(scope="module", autouse=True)
async def served(db, world):
    await ensure_served_pincode(db, world.w1)


async def put_file(client, target: dict, data: bytes, ctype: str):
    return await client.put(path_and_query(target["uploadUrl"]), content=data, headers={"Content-Type": ctype})


async def upload(api, client, token, case_id, dtype, data, ctype, *, expect_status=204) -> str:
    r = await api.call(UPLOAD, {"c": str(case_id), "t": dtype, "ct": ctype, "s": len(data), "h": sha(data), "k": "k-" + uuid.uuid4().hex}, token=token)
    assert "errors" not in r, r
    target = r["data"]["uploadOnboardingDocument"]
    resp = await put_file(client, target, data, ctype)
    assert resp.status_code == expect_status, resp.text
    return target["fileId"]


async def fill_draft(api, client, shop, token, **kw) -> dict:
    """Save the wizard and upload the three required, clean documents."""
    r = await api.call(STEP, {"i": step_input(shop["case_id"], **kw)}, token=token)
    assert "errors" not in r, r
    for dtype, data, ctype in (("DRUG_LICENCE_RETAIL", pdf_bytes("dl"), "application/pdf"), ("GST_CERTIFICATE", jpeg_bytes(), "image/jpeg"), ("OWNER_ID_PROOF", png_bytes(), "image/png")):
        await upload(api, client, token, shop["case_id"], dtype, data, ctype)
    return r["data"]["saveOnboardingStep"]


async def submitted_shop(api, client, db, name="subm"):
    shop = await make_shop(db, name=name)
    token = await api.token(shop["user"])
    await fill_draft(api, client, shop, token)
    r = await api.call(SUBMIT, {"c": str(shop["case_id"])}, token=token)
    assert "errors" not in r, r
    return shop, token


async def doc_ids(db, case_id):
    return [r["id"] for r in await query_all(db, select(T.kyc_case_documents).where(T.kyc_case_documents.c.kyc_case_id == case_id))]


def approve_input(case_id, docs, **over):
    return {"kycCaseId": str(case_id), "decision": "APPROVE", "documentDecisions": [{"kycDocumentId": str(d), "review": "ACCEPTED"} for d in docs], **over}


# ------------------------------------------------------------------------------------------------------------------ wizard
async def test_wizard_steps_save_independently_and_validate(api, db, world):
    shop = await make_shop(db, name="wiz")
    token = await api.token(shop["user"])
    r = await api.call(STEP, {"i": {"kycCaseId": str(shop["case_id"]), "step": 1, "shop": {"legalName": "New Name Pharma"}}}, token=token)
    case = r["data"]["saveOnboardingStep"]
    assert case["status"] == "DRAFT" and case["onboardingStep"] == 1 and case["draftData"]["lastSavedStep"] == 1
    stored = await query_one(db, select(T.shops).where(T.shops.c.id == shop["shop_id"]))
    assert stored["legal_name"] == "New Name Pharma" and stored["gstin"] is None  # steps save independently
    full = await api.call(STEP, {"i": step_input(shop["case_id"], step=3, expectedVersion=case["version"])}, token=token)
    assert "errors" not in full, full
    assert full["data"]["saveOnboardingStep"]["onboardingStep"] == 3
    lic = await query_all(db, select(T.shop_licences).where(T.shop_licences.c.shop_id == shop["shop_id"]))
    adr = await query_all(db, select(T.shop_addresses).where(T.shop_addresses.c.shop_id == shop["shop_id"]))
    assert {x["licence_type"] for x in lic} == {"DRUG_LICENCE_RETAIL", "GST_CERTIFICATE"} and len(adr) == 2
    assert all(a["status"] == "PENDING_CONFIRMATION" for a in adr)
    # replacing the licence list is a full-state save: a licence that is not listed again is removed
    again = step_input(shop["case_id"], step=3)
    again["licences"] = [again["licences"][0]]
    assert "errors" not in await api.call(STEP, {"i": again}, token=token)
    assert len(await query_all(db, select(T.shop_licences).where(T.shop_licences.c.shop_id == shop["shop_id"]))) == 1


@pytest.mark.parametrize("mutate,path,code", [
    (lambda i: i["shop"].update(gstin="19ABCDE1234F1Z0"), "input.shop.gstin", "GSTIN_INVALID"),
    (lambda i: i["shop"].update(pan="BADPAN"), "input.shop.pan", "PAN_INVALID"),
    (lambda i: i["shop"].update(phone="12345"), "input.shop.phone", "PHONE_FORMAT"),
    (lambda i: i["licences"][0].update(validUntil=(date.today() - timedelta(days=1)).isoformat()), "input.licences[0].validUntil", "NOT_IN_FUTURE"),
    (lambda i: i["licences"][0].update(issuedOn="2030-01-01", validUntil="2031-01-01") or i["licences"][0].update(issuedOn="2032-01-01"), "input.licences[0].issuedOn", "AFTER_VALID_UNTIL"),
    (lambda i: i["licences"][0].pop("issuedOn"), "input.licences[0].issuedOn", "REQUIRED"),
    (lambda i: i["licences"][0].update(licenceNo=" "), "input.licences[0].licenceNo", "REQUIRED"),
    (lambda i: i["addresses"][0].update(pincode="7000"), "input.addresses[0].pincode", "PIN_FORMAT"),
    (lambda i: i["addresses"][0].update(stateCode="WB"), "input.addresses[0].stateCode", "STATE_FORMAT"),
    (lambda i: i.update(step=0), "input.step", "RANGE"),
])
async def test_wizard_validation(api, db, mutate, path, code):
    shop = await make_shop(db, name="val")
    token = await api.token(shop["user"])
    inp = step_input(shop["case_id"])
    mutate(inp)
    r = await api.call(STEP, {"i": inp}, token=token)
    assert code_of(r) == "VALIDATION_FAILED", r
    assert (path, code) in [(f["path"], f["code"]) for f in r["errors"][0]["extensions"]["fields"]]


async def test_duplicate_gstin_and_stale_version_and_foreign_cases(api, db):
    a = await make_shop(db, name="a1")
    b = await make_shop(db, name="b1")
    ta, tb = await api.token(a["user"]), await api.token(b["user"])
    g = new_gstin()
    assert "errors" not in await api.call(STEP, {"i": step_input(a["case_id"], gstin=g)}, token=ta)
    dup = await api.call(STEP, {"i": step_input(b["case_id"], gstin=g)}, token=tb)
    assert code_of(dup) == "DUPLICATE" and dup["errors"][0]["extensions"]["fields"][0]["path"] == "input.shop.gstin"
    stale = await api.call(STEP, {"i": step_input(a["case_id"], expectedVersion=1)}, token=ta)
    assert code_of(stale) == "VERSION_CONFLICT"
    assert code_of(await api.call(STEP, {"i": step_input(a["case_id"])}, token=tb)) == "SCOPE_VIOLATION"  # another chemist's case
    assert code_of(await api.call(STEP, {"i": step_input(uuid.uuid4())}, token=ta)) == "NOT_FOUND"


# ------------------------------------------------------------------------------------------------------------------ upload
async def test_upload_targets_validate_what_is_declared(api, db):
    shop = await make_shop(db, name="upv")
    token = await api.token(shop["user"])

    def call(ct="application/pdf", size=100, h=None, case=None):
        return api.call(UPLOAD, {"c": str(case or shop["case_id"]), "t": "PAN", "ct": ct, "s": size, "h": h or "a" * 64, "k": "k-" + uuid.uuid4().hex}, token=token)
    assert code_of(await call(ct="text/html")) == "FILE_REJECTED"
    assert code_of(await call(ct="application/x-msdownload")) == "FILE_REJECTED"
    assert code_of(await call(size=10 * 1024 * 1024 + 1)) == "FILE_TOO_LARGE"
    assert code_of(await call(size=0)) == "VALIDATION_FAILED"
    assert code_of(await call(h="xyz")) == "VALIDATION_FAILED"
    assert code_of(await call(case=uuid.uuid4())) == "NOT_FOUND"
    ok = await call(size=10 * 1024 * 1024)
    assert "errors" not in ok  # exactly 10 MB is accepted
    assert ok["data"]["uploadOnboardingDocument"]["method"] == "PUT"


async def test_upload_endpoint_accepts_clean_files_and_rejects_everything_else(api, client, db, settings):
    shop = await make_shop(db, name="upl")
    token = await api.token(shop["user"])
    data = pdf_bytes("ok")
    r = await api.call(UPLOAD, {"c": str(shop["case_id"]), "t": "PAN", "ct": "application/pdf", "s": len(data), "h": sha(data), "k": "k-fixed-key-1"}, token=token)
    target = r["data"]["uploadOnboardingDocument"]
    fid = uuid.UUID(target["fileId"])
    row = await query_one(db, select(T.files).where(T.files.c.id == fid))
    assert row["scan_status"] == "PENDING_SCAN" and row["owner_shop_id"] == shop["shop_id"] and "pan" not in row["storage_key"].lower().split("/")[-1]
    # a replay with the same key and input returns the same target and creates no second file
    again = await api.call(UPLOAD, {"c": str(shop["case_id"]), "t": "PAN", "ct": "application/pdf", "s": len(data), "h": sha(data), "k": "k-fixed-key-1"}, token=token)
    assert again["data"]["uploadOnboardingDocument"]["fileId"] == target["fileId"] and again["extensions"]["idempotentReplay"] is True
    reused = await api.call(UPLOAD, {"c": str(shop["case_id"]), "t": "PAN", "ct": "application/pdf", "s": len(data) + 1, "h": sha(data), "k": "k-fixed-key-1"}, token=token)
    assert code_of(reused) == "IDEMPOTENCY_KEY_REUSED"
    # not reviewable and not downloadable before the content arrives
    assert (await client.get(f"/v1/files/{fid}/content", headers={"Authorization": f"Bearer {token}"})).status_code == 422

    url = path_and_query(target["uploadUrl"])
    assert (await client.put(url.replace("sig=", "sig=0"), content=data, headers={"Content-Type": "application/pdf"})).status_code == 403  # tampered signature
    bad = await client.put(url, content=data + b"x", headers={"Content-Type": "application/pdf"})
    assert bad.status_code == 400 and bad.json()["code"] == "FILE_REJECTED"  # size differs from the declaration
    wrong_type = await client.put(url, content=data, headers={"Content-Type": "image/png"})
    assert wrong_type.status_code == 400
    ok = await client.put(url, content=data, headers={"Content-Type": "application/pdf"})
    assert ok.status_code == 204
    assert (await query_one(db, select(T.files.c.scan_status).where(T.files.c.id == fid)))["scan_status"] == "CLEAN"
    assert (await client.put(url, content=data, headers={"Content-Type": "application/pdf"})).status_code == 409  # one upload per target

    got = await client.get(f"/v1/files/{fid}/content", headers={"Authorization": f"Bearer {token}"})
    assert got.status_code == 200 and got.content == data
    assert got.headers["cache-control"] == "private, no-store" and "attachment" in got.headers["content-disposition"] and got.headers["x-content-type-options"] == "nosniff"
    assert (await client.get(f"/v1/files/{fid}/content")).status_code == 401
    other = await make_shop(db, name="oth")
    assert (await client.get(f"/v1/files/{fid}/content", headers={"Authorization": f"Bearer {await api.token(other['user'])}"})).status_code == 404
    audit = await query_all(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == fid))
    assert {"kyc.document_target", "file.upload", "file.download"} <= {a["action"] for a in audit}


async def test_expired_link_content_mismatch_and_active_pdf_are_rejected(api, client, db, settings):
    shop = await make_shop(db, name="rej")
    token = await api.token(shop["user"])

    async def target_for(data, ctype):
        r = await api.call(UPLOAD, {"c": str(shop["case_id"]), "t": "OTHER", "ct": ctype, "s": len(data), "h": sha(data), "k": "k-" + uuid.uuid4().hex}, token=token)
        return r["data"]["uploadOnboardingDocument"]
    # expired link: sign with a past expiry using the server key
    data = pdf_bytes("late")
    t = await target_for(data, "application/pdf")
    fid = uuid.UUID(t["fileId"])
    exp, sig = st.sign_upload(settings.derived_key("files"), file_id=fid, sha256=sha(data), size=len(data), content_type="application/pdf", ttl_seconds=-5)
    assert (await client.put(f"/v1/uploads/{fid}?exp={exp}&sig={sig}", content=data, headers={"Content-Type": "application/pdf"})).status_code == 403
    # declared PDF but the bytes are a PNG: refused and marked REJECTED
    png = png_bytes()
    t = await target_for(png, "application/pdf")
    r = await client.put(path_and_query(t["uploadUrl"]), content=png, headers={"Content-Type": "application/pdf"})
    assert r.status_code == 400 and (await query_one(db, select(T.files.c.scan_status).where(T.files.c.id == uuid.UUID(t["fileId"]))))["scan_status"] == "REJECTED"
    # a PDF with active content never becomes CLEAN and is not stored
    evil = b"%PDF-1.4\n1 0 obj\n<< /OpenAction << /S /JavaScript /JS (app.alert(1)) >> >>\nendobj\n%%EOF\n"
    t = await target_for(evil, "application/pdf")
    r = await client.put(path_and_query(t["uploadUrl"]), content=evil, headers={"Content-Type": "application/pdf"})
    assert r.status_code == 400
    row = await query_one(db, select(T.files).where(T.files.c.id == uuid.UUID(t["fileId"])))
    assert row["scan_status"] == "REJECTED" and not await st.FilesystemStorage(settings.storage_dir).exists(row["storage_key"])
    # a truncated JPEG fails the structure check
    cut = jpeg_bytes()[:-2]
    t = await target_for(cut, "image/jpeg")
    assert (await client.put(path_and_query(t["uploadUrl"]), content=cut, headers={"Content-Type": "image/jpeg"})).status_code == 400


# ---------------------------------------------------------------------------------------------------------------- submission
async def test_submit_lists_every_missing_item_then_requires_clean_documents(api, client, db):
    shop = await make_shop(db, name="sub")
    token = await api.token(shop["user"])
    empty = await api.call(SUBMIT, {"c": str(shop["case_id"])}, token=token)
    assert code_of(empty) == "VALIDATION_FAILED"
    codes = {(f["path"]) for f in empty["errors"][0]["extensions"]["fields"]}
    assert {"shop.gstin", "licences", "addresses", "documents.DRUG_LICENCE_RETAIL", "documents.GST_CERTIFICATE", "documents.OWNER_ID_PROOF"} <= codes
    await api.call(STEP, {"i": step_input(shop["case_id"])}, token=token)
    # documents exist but the content has not been uploaded yet: still PENDING_SCAN
    for dtype in ("DRUG_LICENCE_RETAIL", "GST_CERTIFICATE", "OWNER_ID_PROOF"):
        d = pdf_bytes(dtype)
        r = await api.call(UPLOAD, {"c": str(shop["case_id"]), "t": dtype, "ct": "application/pdf", "s": len(d), "h": sha(d), "k": "k-" + uuid.uuid4().hex}, token=token)
        assert "errors" not in r
    pending = await api.call(SUBMIT, {"c": str(shop["case_id"])}, token=token)
    assert code_of(pending) == "FILE_NOT_CLEAN"
    async with db.transaction() as c:
        await c.execute(update(T.files).where(T.files.c.owner_shop_id == shop["shop_id"]).values(scan_status="CLEAN"))
    ok = await api.call(SUBMIT, {"c": str(shop["case_id"])}, token=token)
    assert ok["data"]["submitOnboarding"]["status"] == "SUBMITTED" and ok["data"]["submitOnboarding"]["submittedAt"]
    assert (await query_one(db, select(T.shops.c.kyc_status).where(T.shops.c.id == shop["shop_id"])))["kyc_status"] == "SUBMITTED"
    again = await api.call(SUBMIT, {"c": str(shop["case_id"])}, token=token)
    assert again["data"]["submitOnboarding"]["status"] == "SUBMITTED"  # natural idempotency
    assert code_of(await api.call(STEP, {"i": step_input(shop["case_id"])}, token=token)) == "INVALID_STATE_TRANSITION"
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.event_type == "KycSubmitted", T.outbox_events.c.aggregate_id == shop["case_id"]))
    assert len(ev) == 1 and ev[0]["payload"]["data"]["attemptNo"] == 1


# ------------------------------------------------------------------------------------------------------------------ review
async def test_review_scope_roles_and_approval_requirements(api, client, db, world):
    shop, shop_token = await submitted_shop(api, client, db, "rv")
    admin_a, admin_b = await api.token(world.users["admin_a"]), await api.token(world.users["admin_b"])
    wh, sup = await api.token(world.users["wh1"]), await api.token(world.users["super"])
    docs = await doc_ids(db, shop["case_id"])

    ids = lambda r: {n["id"] for n in r["data"]["retailers"]["nodes"]}  # noqa: E731
    seen_a = await api.call(RETAILERS, {"f": {"statuses": ["SUBMITTED"]}}, token=admin_a)
    assert str(shop["shop_id"]) in ids(seen_a)  # no home warehouse yet: reachable through the served PIN code
    node = next(n for n in seen_a["data"]["retailers"]["nodes"] if n["id"] == str(shop["shop_id"]))
    assert node["licences"] and node["addresses"]
    assert str(shop["shop_id"]) not in ids(await api.call(RETAILERS, {"f": {"statuses": ["SUBMITTED"]}}, token=admin_b))
    assert str(shop["shop_id"]) in ids(await api.call(RETAILERS, {"f": {"search": "Rao"}}, token=sup))
    assert code_of(await api.call(RETAILERS, token=wh)) == "FORBIDDEN"
    assert code_of(await api.call(RETAILERS, token=shop_token)) == "FORBIDDEN"

    assert code_of(await api.call(REVIEW, {"i": approve_input(shop["case_id"], docs)}, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(REVIEW, {"i": approve_input(shop["case_id"], docs)}, token=wh)) == "FORBIDDEN"
    assert code_of(await api.call(REVIEW, {"i": approve_input(shop["case_id"], docs)}, token=shop_token)) == "FORBIDDEN"
    no_docs = await api.call(REVIEW, {"i": {"kycCaseId": str(shop["case_id"]), "decision": "APPROVE"}}, token=admin_a)
    assert code_of(no_docs) == "VALIDATION_FAILED" and any(f["code"] == "REQUIRED_DOCUMENT_NOT_ACCEPTED" for f in no_docs["errors"][0]["extensions"]["fields"])
    assert code_of(await api.call(REVIEW, {"i": {"kycCaseId": str(shop["case_id"]), "decision": "REJECT", "reason": "too short"}}, token=admin_a)) == "VALIDATION_FAILED"
    assert code_of(await api.call(REVIEW, {"i": {"kycCaseId": str(shop["case_id"]), "decision": "ON_HOLD"}}, token=admin_a)) == "VALIDATION_FAILED"
    stranger = await api.call(REVIEW, {"i": {"kycCaseId": str(uuid.uuid4()), "decision": "REJECT", "reason": "nothing to see here"}}, token=admin_a)
    assert code_of(stranger) == "NOT_FOUND"

    ok = await api.call(REVIEW, {"i": approve_input(shop["case_id"], docs, reason="All documents verified against originals")}, token=admin_a)
    assert "errors" not in ok, ok
    res = ok["data"]["reviewRetailerKyc"]
    assert res["status"] == "VERIFIED" and res["shop"]["kycStatus"] == "VERIFIED" and res["shop"]["verifiedAt"] and res["reviewerUserId"] == str(world.users["admin_a"]["id"])
    stored = await query_one(db, select(T.shops).where(T.shops.c.id == shop["shop_id"]))
    assert stored["home_warehouse_id"] == world.w1 and stored["verified_by"] == world.users["admin_a"]["id"]
    assert {x["verification_status"] for x in await query_all(db, select(T.shop_licences).where(T.shop_licences.c.shop_id == shop["shop_id"]))} == {"ACCEPTED"}
    assert {a["status"] for a in await query_all(db, select(T.shop_addresses).where(T.shop_addresses.c.shop_id == shop["shop_id"]))} == {"CONFIRMED"}
    hist = [(e["from_status"], e["to_status"]) for e in await query_all(db, select(T.kyc_case_events).where(T.kyc_case_events.c.kyc_case_id == shop["case_id"]).order_by(T.kyc_case_events.c.created_at))]
    assert hist[-2:] == [("SUBMITTED", "UNDER_REVIEW"), ("UNDER_REVIEW", "VERIFIED")]
    # FR-ONB-04 AC3: KYC does not create or change any credit state
    assert not await query_all(db, select(T.credit_terms).where(T.credit_terms.c.shop_id == shop["shop_id"]))
    assert not await query_all(db, select(T.credit_applications).where(T.credit_applications.c.shop_id == shop["shop_id"]))
    assert not await query_all(db, select(T.credit_accounts).where(T.credit_accounts.c.shop_id == shop["shop_id"]))
    pol = (await api.call(POLICY, token=shop_token))["data"]["tradeAccessPolicy"]
    assert pol["canOrder"] is True and pol["canViewPrices"] is True and pol["canUseCredit"] is False and pol["blockedReasons"] == ["NO_CREDIT_TERMS"]
    assert (await api.call(REVIEW, {"i": approve_input(shop["case_id"], docs)}, token=admin_a))["data"]["reviewRetailerKyc"]["status"] == "VERIFIED"  # same decision again
    assert code_of(await api.call(REVIEW, {"i": {"kycCaseId": str(shop["case_id"]), "decision": "REJECT", "reason": "changed my mind later"}}, token=admin_a)) == "INVALID_STATE_TRANSITION"
    audit = await query_all(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == shop["case_id"]))
    assert {"kyc.submit", "kyc.decide"} <= {a["action"] for a in audit}
    events = {e["event_type"] for e in await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == shop["case_id"]))}
    assert {"KycSubmitted", "KycDecided"} <= events


async def test_document_download_follows_review_scope(api, client, db, world):
    shop, shop_token = await submitted_shop(api, client, db, "dl")
    fid = (await query_one(db, select(T.files.c.id).where(T.files.c.owner_shop_id == shop["shop_id"])))["id"]
    get = lambda token: client.get(f"/v1/files/{fid}/content", headers={"Authorization": f"Bearer {token}"})  # noqa: E731
    assert (await get(await api.token(world.users["admin_a"]))).status_code == 200
    assert (await get(await api.token(world.users["super"]))).status_code == 200
    assert (await get(await api.token(world.users["admin_b"]))).status_code == 404  # outside the reviewer's scope
    assert (await get(await api.token(world.users["wh1"]))).status_code == 404  # warehouse staff do not review KYC
    assert (await get(await api.token(world.users["rider1"]))).status_code == 404
    audits = await query_all(db, select(T.audit_logs).where(T.audit_logs.c.action == "file.download", T.audit_logs.c.entity_id == fid))
    assert len(audits) == 2 and {a["actor_role"] for a in audits} == {"ADMIN", "SUPER_ADMIN"}


async def test_reject_then_resubmit_opens_a_new_attempt_and_keeps_accepted_documents(api, client, db, world):
    shop, token = await submitted_shop(api, client, db, "rs")
    admin = await api.token(world.users["admin_a"])
    docs = await doc_ids(db, shop["case_id"])
    first_doc_type = (await query_one(db, select(T.kyc_case_documents).where(T.kyc_case_documents.c.id == docs[0])))["document_type"]
    rej = await api.call(REVIEW, {"i": {"kycCaseId": str(shop["case_id"]), "decision": "REJECT", "reason": "Licence photo is unreadable, upload again",
                                       "documentDecisions": [{"kycDocumentId": str(docs[0]), "review": "REJECTED", "note": "blurred"},
                                                             {"kycDocumentId": str(docs[1]), "review": "ACCEPTED"}, {"kycDocumentId": str(docs[2]), "review": "ACCEPTED"}]}}, token=admin)
    assert rej["data"]["reviewRetailerKyc"]["status"] == "REJECTED" and rej["data"]["reviewRetailerKyc"]["shop"]["kycStatus"] == "REJECTED"
    pol = (await api.call(POLICY, token=token))["data"]["tradeAccessPolicy"]
    assert pol["canOrder"] is False and "KYC_NOT_VERIFIED" in pol["blockedReasons"]  # FR-ONB-05 AC1
    assert code_of(await api.call(SUBMIT, {"c": str(shop["case_id"])}, token=token)) == "INVALID_STATE_TRANSITION"  # must edit first
    edit = await api.call(STEP, {"i": {"kycCaseId": str(shop["case_id"]), "step": 2, "shop": {"tradeName": "Rao Meds Two"}}}, token=token)
    new_case = edit["data"]["saveOnboardingStep"]
    assert new_case["id"] != str(shop["case_id"]) and new_case["attemptNo"] == 2 and new_case["status"] == "DRAFT"
    assert (await query_one(db, select(T.shops.c.kyc_status).where(T.shops.c.id == shop["shop_id"])))["kyc_status"] == "DRAFT"
    kept = await query_all(db, select(T.kyc_case_documents).where(T.kyc_case_documents.c.kyc_case_id == uuid.UUID(new_case["id"])))
    assert len(kept) == 2 and first_doc_type not in {k["document_type"] for k in kept}
    missing = await api.call(SUBMIT, {"c": new_case["id"]}, token=token)
    assert code_of(missing) == "VALIDATION_FAILED" and [f["path"] for f in missing["errors"][0]["extensions"]["fields"]] == [f"documents.{first_doc_type}"]
    await upload(api, client, token, new_case["id"], first_doc_type, pdf_bytes("again"), "application/pdf")
    done = await api.call(SUBMIT, {"c": new_case["id"]}, token=token)
    assert done["data"]["submitOnboarding"]["status"] == "SUBMITTED" and done["data"]["submitOnboarding"]["attemptNo"] == 2
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == uuid.UUID(new_case["id"]), T.outbox_events.c.event_type == "KycSubmitted"))
    assert ev[0]["payload"]["data"]["attemptNo"] == 2
    old = await query_one(db, select(T.kyc_cases).where(T.kyc_cases.c.id == shop["case_id"]))
    assert old["status"] == "REJECTED" and old["decision_reason"].startswith("Licence photo")  # history is kept


async def test_reviewer_cannot_review_their_own_shop_and_on_hold_needs_a_reason(api, db, world):
    # a shop whose owner account is the reviewing ADMIN: the policy refuses before anything changes (AZ-10)
    admin = world.users["admin_a"]
    async with db.transaction() as c:
        sid = (await c.execute(insert(T.shops).values(code="OWN-" + uuid.uuid4().hex[:6], legal_name="Admin Own Shop", owner_user_id=admin["id"], kyc_status="SUBMITTED",
                                                      home_warehouse_id=world.w1).returning(T.shops.c.id))).scalar_one()
        cid = (await c.execute(insert(T.kyc_cases).values(shop_id=sid, status="SUBMITTED").returning(T.kyc_cases.c.id))).scalar_one()
    r = await api.call(REVIEW, {"i": {"kycCaseId": str(cid), "decision": "REJECT", "reason": "reviewing my own shop"}}, token=await api.token(admin))
    assert code_of(r) == "SEPARATION_OF_DUTIES"
    assert (await query_one(db, select(T.kyc_cases.c.status).where(T.kyc_cases.c.id == cid)))["status"] == "SUBMITTED"
    sup = await api.token(world.users["super"])
    hold = await api.call(REVIEW, {"i": {"kycCaseId": str(cid), "decision": "ON_HOLD", "reason": "Waiting for the original licence copy"}}, token=sup)
    assert hold["data"]["reviewRetailerKyc"]["status"] == "ON_HOLD"
    # ON_HOLD can still be decided later
    rej = await api.call(REVIEW, {"i": {"kycCaseId": str(cid), "decision": "REJECT", "reason": "The licence could not be verified"}}, token=sup)
    assert rej["data"]["reviewRetailerKyc"]["status"] == "REJECTED"


# ---------------------------------------------------------------------------------------------------------- trade access
async def test_trade_access_is_decided_by_the_server_at_call_time(api, db, world):
    async def policy(**kw):
        shop = await make_shop(db, **kw)
        return (await api.call(POLICY, token=await api.token(shop["user"])))["data"]["tradeAccessPolicy"], shop

    p, _ = await policy(kyc="VERIFIED", name="ta1")
    assert p["canOrder"] and p["canViewPrices"] and p["blockedReasons"] == ["NO_CREDIT_TERMS"]
    for status in ("DRAFT", "SUBMITTED", "UNDER_REVIEW", "REJECTED", "ON_HOLD"):
        p, _ = await policy(kyc=status, name=f"ta-{status}")
        assert not p["canOrder"] and not p["canViewPrices"] and "KYC_NOT_VERIFIED" in p["blockedReasons"], status
    p, _ = await policy(kyc="VERIFIED", name="ta2", trade_hold=True)
    assert not p["canOrder"] and p["tradeHold"] is True and "TRADE_HOLD" in p["blockedReasons"]
    p, shop = await policy(kyc="VERIFIED", name="ta3", licence_valid_until=date.today() + timedelta(days=1))
    assert p["canOrder"]
    # the licence lapses: no job has run, yet the very next call refuses (FR-ONB-05 AC2, checked at call time)
    async with db.transaction() as c:
        await c.execute(update(T.shop_licences).where(T.shop_licences.c.shop_id == shop["shop_id"]).values(valid_until=date.today() - timedelta(days=1)))
    p = (await api.call(POLICY, token=await api.token(shop["user"])))["data"]["tradeAccessPolicy"]
    assert not p["canOrder"] and "LICENCE_EXPIRED" in p["blockedReasons"]
    p, _ = await policy(kyc="VERIFIED", name="ta4", shop_status="SUSPENDED")
    assert not p["canOrder"] and "SHOP_NOT_ACTIVE" in p["blockedReasons"]
    # staff have no shop of their own
    assert code_of(await api.call(POLICY, token=await api.token(world.users["admin_a"]))) == "NOT_FOUND"


async def test_require_trade_access_raises_the_contract_error_codes(db):
    from app.core.errors import DomainError
    from app.services.shops import require_trade_access
    for kw, expected in (({"kyc": "DRAFT"}, "KYC_NOT_VERIFIED"), ({"kyc": "VERIFIED", "trade_hold": True}, "TRADE_HOLD"),
                         ({"kyc": "VERIFIED", "licence_valid_until": date.today() - timedelta(days=2)}, "LICENCE_EXPIRED")):
        shop = await make_shop(db, name="rta", **kw)
        async with db.transaction() as c:
            row = (await c.execute(select(T.shops).where(T.shops.c.id == shop["shop_id"]))).mappings().one()
            with pytest.raises(DomainError) as ex:
                await require_trade_access(c, row)
        assert ex.value.code == expected
    ok = await make_shop(db, kyc="VERIFIED", name="rta-ok")
    async with db.transaction() as c:
        await require_trade_access(c, (await c.execute(select(T.shops).where(T.shops.c.id == ok["shop_id"]))).mappings().one())


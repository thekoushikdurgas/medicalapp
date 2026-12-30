"""Chemist and rider onboarding, KYC review, post-verification profile changes (FR-ONB-01..07).

Rules enforced here, on the server: KYC state machine, mandatory-item check, reviewer separation, scope, documents only from the private store
after a clean scan. KYC verification never touches credit (FR-ONB-04 AC3, DEC-012).
"""
from __future__ import annotations

import secrets
import uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

from sqlalchemy import and_, delete, exists, false, func, insert, or_, select, text, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core import security
from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import otp
from app.services import storage as st
from app.services.audit import emit_event, write_audit
from app.services.pagination import paginate
from app.services.policy import Principal, effective_scope
from app.services.shops import (
    clean_address,
    clean_email,
    clean_gstin,
    clean_licence,
    clean_pan,
    clean_phone,
    own_shop,
    parse_uuid,
    reason_required,
    shop_record,
    shop_scope_clause,
    staff_shop,
    today_ist,
    trade_access,
)

REQUIRED_DOC_TYPES = ("DRUG_LICENCE_RETAIL", "GST_CERTIFICATE", "OWNER_ID_PROOF")
MAX_DOCS_PER_CASE = 30
_CODE_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _dupe(path: str, what: str) -> DomainError:
    return DomainError("DUPLICATE", fields=[field_error(path, "DUPLICATE", f"{what} is already registered.")])


async def _advisory(conn: AsyncConnection, key: str) -> None:
    """Serialise writers of a value that has no unique index (GSTIN, shop phone) so two requests cannot both pass the duplicate check."""
    await conn.execute(text("SELECT pg_advisory_xact_lock(hashtext(:k))"), {"k": key})


async def _case_event(conn, case_id, from_status, to_status, actor, reason=None) -> None:
    await conn.execute(insert(T.kyc_case_events).values(kyc_case_id=case_id, from_status=from_status, to_status=to_status, actor_user_id=actor, reason=reason))


# ============================================================================================================ registration
async def register_chemist(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    conn = ctx.tx
    owner, legal, terms = input["ownerName"].strip(), input["shopLegalName"].strip(), input["acceptedTermsVersion"].strip()
    problems = []
    if not owner or len(owner) > 120:
        problems.append(field_error("input.ownerName", "REQUIRED", "The owner name is required (up to 120 characters)."))
    if not legal or len(legal) > 200:
        problems.append(field_error("input.shopLegalName", "REQUIRED", "The shop legal name is required (up to 200 characters)."))
    if not terms:
        problems.append(field_error("input.acceptedTermsVersion", "REQUIRED", "Accept the current terms."))
    if problems:
        raise DomainError("VALIDATION_FAILED", fields=problems)
    phone = clean_phone(input["phone"], "input.phone", required=True)
    email = clean_email(input.get("email"), "input.email")
    password = input["password"]
    try:
        security.check_password_policy(password, identifiers=(phone, email, owner))
    except DomainError as exc:
        for f in exc.fields or []:
            f["path"] = "input.password"
        raise

    await _advisory(conn, f"register:{phone}")
    existing = (await conn.execute(select(T.users, T.roles.c.code.label("role_code")).select_from(T.users.join(T.roles, T.roles.c.id == T.users.c.role_id))
                                   .where(or_(T.users.c.phone == phone, *([T.users.c.email == email] if email else []))))).mappings().all()
    if existing:
        mine = next((u for u in existing if u["phone"] == phone), None)
        if mine is not None and len(existing) == 1 and mine["role_code"] == "SHOPKEEPER" and mine["status"] == "INVITED" and security.verify_password(mine["password_hash"], password):
            shop = (await conn.execute(select(T.shops).where(T.shops.c.owner_user_id == mine["id"]))).mappings().first()
            if shop is not None and shop["legal_name"] == legal:
                # The same unverified registration again: re-send the code within the rate limit instead of creating a second account.
                cid, masked = await otp.issue(ctx, user_id=mine["id"], purpose="REGISTER", destination=phone, shop_id=shop["id"])
                return {"challengeId": cid, "shopId": shop["id"], "destinationMasked": masked}
        dup_phone = any(u["phone"] == phone for u in existing)
        raise _dupe("input.phone" if dup_phone else "input.email", "This phone number" if dup_phone else "This email")

    role_id = (await conn.execute(select(T.roles.c.id).where(T.roles.c.code == "SHOPKEEPER"))).scalar_one()
    try:
        uid = (await conn.execute(insert(T.users).values(role_id=role_id, email=email, phone=phone, display_name=owner, status="INVITED", must_change_password=False,
                                                         password_hash=security.hash_password(password)).returning(T.users.c.id))).scalar_one()
    except IntegrityError as exc:
        raise _dupe("input.phone", "This phone number or email") from exc
    shop_id = None
    for _ in range(8):
        code = "SHP-" + "".join(secrets.choice(_CODE_ALPHABET) for _ in range(8))
        shop_id = (await conn.execute(pg_insert(T.shops).values(code=code, legal_name=legal, owner_user_id=uid, phone=phone, email=email)
                                      .on_conflict_do_nothing(index_elements=["code"]).returning(T.shops.c.id))).scalar_one_or_none()
        if shop_id:
            break
    if shop_id is None:
        raise DomainError("INTERNAL_ERROR")
    await conn.execute(insert(T.shop_members).values(shop_id=shop_id, user_id=uid, member_role="OWNER", status="ACTIVE"))
    case_id = (await conn.execute(insert(T.kyc_cases).values(shop_id=shop_id, attempt_no=1, status="DRAFT", onboarding_step=1).returning(T.kyc_cases.c.id))).scalar_one()
    await _case_event(conn, case_id, None, "DRAFT", uid, "REGISTERED")
    cid, masked = await otp.issue(ctx, user_id=uid, purpose="REGISTER", destination=phone, shop_id=shop_id)
    await write_audit(conn, ctx, action="shop.register", entity_type="shop", entity_id=shop_id, shop_id=shop_id, actor_user_id=uid, actor_role="SHOPKEEPER",
                      after={"ownerName": owner, "shopLegalName": legal, "phone": phone, "email": email, "acceptedTermsVersion": terms})
    await emit_event(conn, ctx, aggregate_type="shop", aggregate_id=shop_id, event_type="ShopRegistered", data={"shopId": shop_id, "ownerUserId": uid})
    return {"challengeId": cid, "shopId": shop_id, "destinationMasked": masked}


# ================================================================================================================ KYC case
async def _latest_attempt(conn, shop_id: uuid.UUID) -> int:
    return (await conn.execute(select(func.max(T.kyc_cases.c.attempt_no)).where(T.kyc_cases.c.shop_id == shop_id))).scalar_one() or 0


async def _reopen(conn, ctx: RequestContext, shop, old) -> Any:
    """Resubmission after a rejection opens a new attempt that keeps the documents the reviewer accepted (FR-ONB-03)."""
    new_id = (await conn.execute(insert(T.kyc_cases).values(shop_id=shop["id"], attempt_no=old["attempt_no"] + 1, status="DRAFT", onboarding_step=old["onboarding_step"],
                                                           draft_data=old["draft_data"]).returning(T.kyc_cases.c.id))).scalar_one()
    kept = (await conn.execute(select(T.kyc_case_documents).where(and_(T.kyc_case_documents.c.kyc_case_id == old["id"], T.kyc_case_documents.c.review_status == "ACCEPTED")))).mappings().all()
    for d in kept:
        await conn.execute(insert(T.kyc_case_documents).values(kyc_case_id=new_id, file_id=d["file_id"], document_type=d["document_type"], review_status="ACCEPTED", review_note=d["review_note"]))
    await _case_event(conn, new_id, "REJECTED", "DRAFT", ctx.principal.user_id, "RESUBMISSION")
    await conn.execute(update(T.shops).where(T.shops.c.id == shop["id"]).values(kyc_status="DRAFT"))
    await write_audit(conn, ctx, action="kyc.reopen", entity_type="kyc_case", entity_id=new_id, shop_id=shop["id"], before={"caseId": old["id"], "status": "REJECTED"},
                      after={"attemptNo": old["attempt_no"] + 1})
    return (await conn.execute(select(T.kyc_cases).where(T.kyc_cases.c.id == new_id).with_for_update())).mappings().one()


async def _case_for_write(conn, ctx: RequestContext, shop, case_id: uuid.UUID) -> tuple[Any, bool]:
    """The caller's editable KYC case, locked. Returns (case, opened_new_attempt)."""
    case = (await conn.execute(select(T.kyc_cases).where(T.kyc_cases.c.id == case_id).with_for_update())).mappings().first()
    if case is None:
        raise DomainError("NOT_FOUND")
    if case["shop_id"] != shop["id"]:
        raise DomainError("SCOPE_VIOLATION")
    if case["status"] == "DRAFT":
        return case, False
    if case["status"] == "REJECTED" and case["attempt_no"] == await _latest_attempt(conn, shop["id"]):
        return await _reopen(conn, ctx, shop, case), True
    raise DomainError("INVALID_STATE_TRANSITION", details={"status": case["status"]})


async def _case_record(conn, case_id: uuid.UUID) -> dict[str, Any]:
    return to_gql((await conn.execute(select(T.kyc_cases).where(T.kyc_cases.c.id == case_id))).mappings().one())


async def _apply_shop_draft(conn, shop, d: dict) -> dict[str, Any]:
    values: dict[str, Any] = {}
    gstin = shop["gstin"]
    if d.get("legalName") is not None:
        v = d["legalName"].strip()
        if not v or len(v) > 200:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.shop.legalName", "REQUIRED", "The legal name is required (up to 200 characters).")])
        values["legal_name"] = v
    if d.get("tradeName") is not None:
        v = d["tradeName"].strip()
        if len(v) > 200:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.shop.tradeName", "TOO_LONG", "Use up to 200 characters.")])
        values["trade_name"] = v or None
    if d.get("gstin") is not None:
        gstin = clean_gstin(d["gstin"], "input.shop.gstin")
        await _advisory(conn, f"gstin:{gstin}")
        if (await conn.execute(select(T.shops.c.id).where(and_(T.shops.c.gstin == gstin, T.shops.c.id != shop["id"])).limit(1))).first():
            raise _dupe("input.shop.gstin", "This GSTIN")
        values["gstin"] = gstin
    if d.get("pan") is not None:
        values["pan"] = clean_pan(d["pan"], "input.shop.pan", gstin)
    elif "gstin" in values and shop["pan"] and shop["pan"] != gstin[2:12]:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.shop.pan", "PAN_GSTIN_MISMATCH", "The PAN must match the PAN inside the GSTIN.")])
    for key, col, cleaner in (("phone", "phone", lambda v: clean_phone(v, "input.shop.phone")), ("email", "email", lambda v: clean_email(v, "input.shop.email"))):
        if d.get(key) is not None:
            val = cleaner(d[key])
            if val:
                await _advisory(conn, f"shop-{key}:{val}")
                if (await conn.execute(select(T.shops.c.id).where(and_(getattr(T.shops.c, col) == val, T.shops.c.id != shop["id"])).limit(1))).first():
                    raise _dupe(f"input.shop.{key}", f"This {key}")
            values[col] = val
    if values:
        await conn.execute(update(T.shops).where(T.shops.c.id == shop["id"]).values(**values))
    return values


async def _sync_licences(conn, shop, items: list[dict]) -> None:
    cleaned = [clean_licence(it, f"input.licences[{i}]") for i, it in enumerate(items)]
    keys = [(c["licence_type"], c["licence_no"]) for c in cleaned]
    if len(set(keys)) != len(keys):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.licences", "DUPLICATE", "A licence is listed more than once.")])
    primaries = [c for c in cleaned if c["is_primary"]]
    if len(primaries) > 1 or any(c["licence_type"] != "DRUG_LICENCE_RETAIL" for c in primaries):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.licences", "PRIMARY", "Mark at most one drug licence as primary.")])
    L = T.shop_licences
    existing = {(r["licence_type"], r["licence_no"]): r for r in (await conn.execute(select(L).where(L.c.shop_id == shop["id"]).with_for_update())).mappings().all()}
    for key, row in existing.items():
        if key not in keys:
            await conn.execute(delete(L).where(L.c.id == row["id"]))
    for c in cleaned:
        key = (c["licence_type"], c["licence_no"])
        if key in existing:
            await conn.execute(update(L).where(L.c.id == existing[key]["id"]).values(issued_on=c["issued_on"], valid_until=c["valid_until"], is_primary=c["is_primary"]))
        else:
            await conn.execute(insert(L).values(shop_id=shop["id"], **c))


async def _sync_addresses(conn, shop, items: list[dict]) -> None:
    A = T.shop_addresses
    existing = {r["id"]: r for r in (await conn.execute(select(A).where(and_(A.c.shop_id == shop["id"], A.c.status != "INACTIVE")).with_for_update())).mappings().all()}
    defaults: dict[str, int] = {}
    prepared = []
    for i, it in enumerate(items):
        path = f"input.addresses[{i}]"
        if it.get("shopId") and parse_uuid(it["shopId"], f"{path}.shopId") != shop["id"]:
            raise DomainError("SCOPE_VIOLATION")
        vals = clean_address(it, path)
        vals["address_type"] = it["addressType"]
        aid = parse_uuid(it["id"], f"{path}.id") if it.get("id") else None
        if aid is not None and aid not in existing:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{path}.id", "UNKNOWN", "This address does not belong to the shop.")])
        if it.get("isDefault"):
            defaults[it["addressType"]] = defaults.get(it["addressType"], 0) + 1
        prepared.append((aid, vals, bool(it.get("isDefault"))))
    if any(n > 1 for n in defaults.values()):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.addresses", "DEFAULT", "Only one default address per type.")])
    keep = {aid for aid, _, _ in prepared if aid}
    for aid in existing:
        if aid not in keep:  # history is kept: an address that is no longer listed becomes inactive
            await conn.execute(update(A).where(A.c.id == aid).values(status="INACTIVE", is_default=False))
    for aid, vals, default in prepared:
        if aid:
            await conn.execute(update(A).where(A.c.id == aid).values(**vals, is_default=False))
        else:
            aid = (await conn.execute(insert(A).values(shop_id=shop["id"], **vals).returning(A.c.id))).scalar_one()
        if default:
            await conn.execute(update(A).where(and_(A.c.shop_id == shop["id"], A.c.address_type == vals["address_type"], A.c.is_default.is_(True), A.c.id != aid))
                               .values(is_default=False))
            await conn.execute(update(A).where(A.c.id == aid).values(is_default=True))


async def save_onboarding_step(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    shop = await own_shop(conn, p, lock=True)
    case, reopened = await _case_for_write(conn, ctx, shop, parse_uuid(input["kycCaseId"], "input.kycCaseId"))
    if input.get("expectedVersion") is not None and not reopened and input["expectedVersion"] != case["version"]:
        raise DomainError("VERSION_CONFLICT")
    step = input["step"]
    if not 1 <= step <= 20:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.step", "RANGE", "The step must be between 1 and 20.")])
    shop = await _refetch(conn, shop["id"])
    changed: list[str] = []
    if input.get("shop"):
        changed += sorted((await _apply_shop_draft(conn, shop, input["shop"])).keys())
    if input.get("licences") is not None:
        await _sync_licences(conn, shop, input["licences"])
        changed.append("licences")
    if input.get("addresses") is not None:
        await _sync_addresses(conn, shop, input["addresses"])
        changed.append("addresses")
    draft = dict(case["draft_data"] or {})
    draft.update({"lastSavedStep": step, "savedAt": _now().isoformat()})
    await conn.execute(update(T.kyc_cases).where(T.kyc_cases.c.id == case["id"]).values(onboarding_step=step, draft_data=draft))
    await write_audit(conn, ctx, action="kyc.save_step", entity_type="kyc_case", entity_id=case["id"], shop_id=shop["id"], after={"step": step, "changed": changed})
    return await _case_record(conn, case["id"])


async def _refetch(conn, shop_id):
    return (await conn.execute(select(T.shops).where(T.shops.c.id == shop_id))).mappings().one()


async def upload_onboarding_document(ctx: RequestContext, *, kycCaseId: str, documentType: str, contentType: str, sizeBytes: int, sha256: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    ctype = contentType.strip().lower()
    if ctype not in st.ALLOWED_TYPES:
        raise DomainError("FILE_REJECTED", "Only PDF, JPEG and PNG files are accepted.")
    if sizeBytes <= 0:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("sizeBytes", "MIN", "The file is empty.")])
    if sizeBytes > ctx.settings.max_upload_bytes:
        raise DomainError("FILE_TOO_LARGE")
    digest = sha256.strip().lower()
    if not st.valid_sha256(digest):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("sha256", "FORMAT", "Give the SHA-256 as 64 hexadecimal characters.")])
    shop = await own_shop(conn, p, lock=True)
    case, _ = await _case_for_write(conn, ctx, shop, parse_uuid(kycCaseId, "kycCaseId"))
    count = (await conn.execute(select(func.count()).select_from(T.kyc_case_documents).where(T.kyc_case_documents.c.kyc_case_id == case["id"]))).scalar_one()
    if count >= MAX_DOCS_PER_CASE:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("kycCaseId", "TOO_MANY_DOCUMENTS", f"A case can hold up to {MAX_DOCS_PER_CASE} documents.")])
    file_id = uuid.uuid4()
    await conn.execute(insert(T.files).values(id=file_id, storage_key=st.storage_key("KYC_DOCUMENT", shop["id"], file_id), content_type=ctype, size_bytes=sizeBytes, sha256=digest,
                                              purpose="KYC_DOCUMENT", uploaded_by=p.user_id, owner_shop_id=shop["id"]))
    await conn.execute(insert(T.kyc_case_documents).values(kyc_case_id=case["id"], file_id=file_id, document_type=documentType))
    exp, sig = st.sign_upload(ctx.settings.derived_key("files"), file_id=file_id, sha256=digest, size=sizeBytes, content_type=ctype, ttl_seconds=ctx.settings.upload_url_ttl_seconds)
    await write_audit(conn, ctx, action="kyc.document_target", entity_type="file", entity_id=file_id, shop_id=shop["id"],
                      after={"kycCaseId": case["id"], "documentType": documentType, "contentType": ctype, "sizeBytes": sizeBytes})
    return {"fileId": file_id, "method": "PUT", "uploadUrl": f"{ctx.settings.public_base_url}/v1/uploads/{file_id}?exp={exp}&sig={sig}",
            "headers": {"Content-Type": ctype}, "expiresAt": datetime.fromtimestamp(exp, timezone.utc)}


async def _mandatory_problems(conn, shop, case) -> tuple[list[dict], list[dict]]:
    """(missing items, documents that exist but are not clean). Both are listed so the chemist can fix everything in one pass (FR-ONB-03 AC2)."""
    missing: list[dict] = []
    if not (shop["legal_name"] or "").strip():
        missing.append(field_error("shop.legalName", "REQUIRED", "The legal name is required."))
    if not shop["gstin"]:
        missing.append(field_error("shop.gstin", "REQUIRED", "The GSTIN is required."))
    if not shop["phone"]:
        missing.append(field_error("shop.phone", "REQUIRED", "A business phone is required."))
    lic = (await conn.execute(select(T.shop_licences).where(T.shop_licences.c.shop_id == shop["id"]))).mappings().all()
    if not any(x["licence_type"] == "DRUG_LICENCE_RETAIL" and x["is_primary"] and x["valid_until"] and x["valid_until"] >= today_ist() for x in lic):
        missing.append(field_error("licences", "PRIMARY_DRUG_LICENCE", "A primary retail drug licence that is still valid is required."))
    types = {a for a in (await conn.execute(select(T.shop_addresses.c.address_type).where(and_(T.shop_addresses.c.shop_id == shop["id"], T.shop_addresses.c.status != "INACTIVE")))).scalars()}
    for need in ("REGISTERED", "DELIVERY"):
        if need not in types:
            missing.append(field_error("addresses", f"{need}_ADDRESS", f"A {need.lower()} address is required."))
    docs = (await conn.execute(select(T.kyc_case_documents.c.document_type, T.files.c.scan_status).select_from(
        T.kyc_case_documents.join(T.files, T.files.c.id == T.kyc_case_documents.c.file_id)).where(T.kyc_case_documents.c.kyc_case_id == case["id"]))).all()
    not_clean: list[dict] = []
    for need in REQUIRED_DOC_TYPES:
        statuses = [s for t, s in docs if t == need]
        if not statuses:
            missing.append(field_error(f"documents.{need}", "MISSING", f"Upload the {need.replace('_', ' ').lower()}."))
        elif "CLEAN" not in statuses:
            not_clean.append(field_error(f"documents.{need}", "NOT_CLEAN", f"The {need.replace('_', ' ').lower()} has not passed the security scan ({statuses[0]})."))
    return missing, not_clean


async def submit_onboarding(ctx: RequestContext, *, kycCaseId: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    shop = await own_shop(conn, p, lock=True)
    case_id = parse_uuid(kycCaseId, "kycCaseId")
    case = (await conn.execute(select(T.kyc_cases).where(T.kyc_cases.c.id == case_id).with_for_update())).mappings().first()
    if case is None:
        raise DomainError("NOT_FOUND")
    if case["shop_id"] != shop["id"]:
        raise DomainError("SCOPE_VIOLATION")
    if case["status"] in ("SUBMITTED", "UNDER_REVIEW"):
        return to_gql(case)  # natural idempotency: submitting again changes nothing
    if case["status"] != "DRAFT":
        raise DomainError("INVALID_STATE_TRANSITION", details={"status": case["status"]})
    missing, not_clean = await _mandatory_problems(conn, shop, case)
    if missing:
        raise DomainError("VALIDATION_FAILED", "Some mandatory items are missing.", fields=missing + not_clean)
    if not_clean:
        raise DomainError("FILE_NOT_CLEAN", fields=not_clean)
    await conn.execute(update(T.kyc_cases).where(T.kyc_cases.c.id == case_id).values(status="SUBMITTED", submitted_at=_now(), decision_reason=None))
    await conn.execute(update(T.shops).where(T.shops.c.id == shop["id"]).values(kyc_status="SUBMITTED"))
    await _case_event(conn, case_id, "DRAFT", "SUBMITTED", p.user_id, "RESUBMISSION" if case["attempt_no"] > 1 else None)
    await write_audit(conn, ctx, action="kyc.submit", entity_type="kyc_case", entity_id=case_id, shop_id=shop["id"], before={"status": "DRAFT"},
                      after={"status": "SUBMITTED", "attemptNo": case["attempt_no"]})
    await emit_event(conn, ctx, aggregate_type="kyc_case", aggregate_id=case_id, event_type="KycSubmitted",
                     data={"kycCaseId": case_id, "shopId": shop["id"], "attemptNo": case["attempt_no"]})
    return await _case_record(conn, case_id)


# ================================================================================================================ review
async def list_retailers(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(T.shops)
    clause = shop_scope_clause(p)
    if clause is not None:
        q = q.where(clause)
    if f.get("ids"):
        q = q.where(T.shops.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if f.get("statuses"):
        q = q.where(T.shops.c.kyc_status.in_(f["statuses"]))
    if f.get("warehouseId"):
        w = parse_uuid(f["warehouseId"], "filter.warehouseId")
        if not p.can_see_warehouse(w):
            raise DomainError("NOT_FOUND")
        q = q.where(T.shops.c.home_warehouse_id == w)
    if f.get("search"):
        like = f"%{f['search'].strip().lower()}%"
        q = q.where(or_(func.lower(T.shops.c.legal_name).like(like), func.lower(func.coalesce(T.shops.c.trade_name, "")).like(like), func.lower(T.shops.c.code).like(like),
                        func.lower(func.coalesce(T.shops.c.gstin, "")).like(like)))
    return await paginate(ctx.tx, q, [T.shops.c.created_at, T.shops.c.id], shop_record, first=first, after=after)


async def review_retailer_kyc(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    case_id = parse_uuid(input["kycCaseId"], "input.kycCaseId")
    case0 = (await conn.execute(select(T.kyc_cases.c.shop_id).where(T.kyc_cases.c.id == case_id))).first()
    if case0 is None:
        raise DomainError("NOT_FOUND")
    shop = await staff_shop(conn, p, case0[0], lock=True)
    case = (await conn.execute(select(T.kyc_cases).where(T.kyc_cases.c.id == case_id).with_for_update())).mappings().one()
    if shop["owner_user_id"] == p.user_id:
        raise DomainError("SEPARATION_OF_DUTIES", "A reviewer cannot review their own shop.")
    decision = input["decision"]
    reason = (input.get("reason") or "").strip() or None
    if decision == "REJECT":
        reason = reason_required(reason, "input.reason")
    if decision == "ON_HOLD":
        reason = reason_required(reason, "input.reason")
    target = {"APPROVE": "VERIFIED", "REJECT": "REJECTED", "ON_HOLD": "ON_HOLD"}[decision]
    if case["status"] == target:
        return to_gql(case)  # natural idempotency: the same decision again changes nothing
    if case["status"] not in ("SUBMITTED", "UNDER_REVIEW", "ON_HOLD"):
        raise DomainError("INVALID_STATE_TRANSITION", details={"status": case["status"]})

    D = T.kyc_case_documents
    docs = {r["id"]: r for r in (await conn.execute(select(D).where(D.c.kyc_case_id == case_id).with_for_update())).mappings().all()}
    for i, dd in enumerate(input.get("documentDecisions") or []):
        did = parse_uuid(dd["kycDocumentId"], f"input.documentDecisions[{i}].kycDocumentId")
        if did not in docs:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.documentDecisions[{i}].kycDocumentId", "UNKNOWN", "This document is not part of the case.")])
        await conn.execute(update(D).where(D.c.id == did).values(review_status=dd["review"], review_note=(dd.get("note") or "").strip() or None))
    if decision == "APPROVE":
        await _require_approvable(conn, shop, case_id)

    before = case["status"]
    if before == "SUBMITTED":
        await conn.execute(update(T.kyc_cases).where(T.kyc_cases.c.id == case_id).values(status="UNDER_REVIEW", reviewer_user_id=p.user_id))
        await _case_event(conn, case_id, "SUBMITTED", "UNDER_REVIEW", p.user_id)
        before = "UNDER_REVIEW"
    await conn.execute(update(T.kyc_cases).where(T.kyc_cases.c.id == case_id).values(status=target, reviewer_user_id=p.user_id, decided_at=_now(), decision_reason=reason))
    await _case_event(conn, case_id, before, target, p.user_id, reason)
    shop_values: dict[str, Any] = {"kyc_status": target}
    released = False
    if decision == "APPROVE":
        shop_values.update(verified_at=_now(), verified_by=p.user_id)
        if shop["trade_hold"]:
            shop_values.update(trade_hold=False, trade_hold_reason=None)
            released = True
        if shop["home_warehouse_id"] is None:
            served = (await conn.execute(select(T.service_area_pincodes.c.warehouse_id).distinct().select_from(
                T.service_area_pincodes.join(T.shop_addresses, T.shop_addresses.c.pincode == T.service_area_pincodes.c.pincode))
                .where(and_(T.shop_addresses.c.shop_id == shop["id"], T.shop_addresses.c.status != "INACTIVE")))).scalars().all()
            if len(served) == 1:
                shop_values["home_warehouse_id"] = served[0]
        await conn.execute(update(T.shop_licences).where(T.shop_licences.c.shop_id == shop["id"]).values(verification_status="ACCEPTED"))
        await conn.execute(update(T.shop_addresses).where(and_(T.shop_addresses.c.shop_id == shop["id"], T.shop_addresses.c.status == "PENDING_CONFIRMATION"))
                           .values(status="CONFIRMED", confirmed_at=_now()))
    await conn.execute(update(T.shops).where(T.shops.c.id == shop["id"]).values(**shop_values))
    await write_audit(conn, ctx, action="kyc.decide", entity_type="kyc_case", entity_id=case_id, shop_id=shop["id"], before={"status": case["status"]},
                      after={"status": target, "documentDecisions": len(input.get("documentDecisions") or [])}, reason=reason)
    await emit_event(conn, ctx, aggregate_type="kyc_case", aggregate_id=case_id, event_type="KycDecided",
                     data={"kycCaseId": case_id, "shopId": shop["id"], "decision": decision, "reason": reason or ""})
    if released:
        await emit_event(conn, ctx, aggregate_type="shop", aggregate_id=shop["id"], event_type="TradeHoldReleased", data={"shopId": shop["id"]})
    return await _case_record(conn, case_id)


async def _require_approvable(conn, shop, case_id: uuid.UUID) -> None:
    D = T.kyc_case_documents
    rows = (await conn.execute(select(D.c.document_type, D.c.review_status, T.files.c.scan_status).select_from(D.join(T.files, T.files.c.id == D.c.file_id))
                               .where(D.c.kyc_case_id == case_id))).all()
    problems = [field_error("documentDecisions", "REQUIRED_DOCUMENT_NOT_ACCEPTED", f"Accept a clean {need.replace('_', ' ').lower()} before approving.")
                for need in REQUIRED_DOC_TYPES if not any(t == need and r == "ACCEPTED" and s == "CLEAN" for t, r, s in rows)]
    lic = (await conn.execute(select(T.shop_licences).where(T.shop_licences.c.shop_id == shop["id"]))).mappings().all()
    if not any(x["licence_type"] == "DRUG_LICENCE_RETAIL" and x["is_primary"] and x["valid_until"] and x["valid_until"] >= today_ist() for x in lic):
        problems.append(field_error("licences", "PRIMARY_DRUG_LICENCE", "A primary retail drug licence that is still valid is required."))
    if problems:
        raise DomainError("VALIDATION_FAILED", fields=problems)


async def trade_access_policy(ctx: RequestContext) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    if not p.shop_ids:
        raise DomainError("NOT_FOUND", "No shop is linked to this account.")
    shop = await own_shop(conn, p, owner_only=False)
    return await trade_access(conn, shop)


# ================================================================================================================== riders
def _rider_scope_clause(p: Principal):
    if p.warehouse_ids is None:
        return None
    wh = list(p.warehouse_ids)
    if not wh:
        return false()
    a = T.user_scope_assignments
    branch_of_my_wh = select(T.warehouses.c.branch_id).where(T.warehouses.c.id.in_(wh))
    assigned = exists().where(and_(a.c.user_id == T.rider_profiles.c.user_id, a.c.is_active.is_(True),
                                   or_(and_(a.c.scope_type == "WAREHOUSE", a.c.warehouse_id.in_(wh)), and_(a.c.scope_type == "BRANCH", a.c.branch_id.in_(branch_of_my_wh)))))
    return or_(T.rider_profiles.c.home_warehouse_id.in_(wh), assigned)


async def rider_in_scope(conn, p: Principal, profile) -> bool:
    clause = _rider_scope_clause(p)
    if clause is None:
        return True
    return (await conn.execute(select(T.rider_profiles.c.id).where(and_(T.rider_profiles.c.id == profile["id"], clause)))).first() is not None


async def submit_rider_onboarding(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    vtype = input["vehicleType"]
    vnum = (input.get("vehicleNumber") or "").strip() or None
    dl = (input["drivingLicenceNo"] or "").strip()
    problems = []
    if not dl or len(dl) > 32:
        problems.append(field_error("input.drivingLicenceNo", "REQUIRED", "The driving licence number is required (up to 32 characters)."))
    if vtype != "BICYCLE" and not vnum:
        problems.append(field_error("input.vehicleNumber", "REQUIRED", "The vehicle number is required for a motor vehicle."))
    if vnum and len(vnum) > 20:
        problems.append(field_error("input.vehicleNumber", "TOO_LONG", "Use up to 20 characters."))
    docs = input["documents"]
    ids = [parse_uuid(d["fileId"], f"input.documents[{i}].fileId") for i, d in enumerate(docs)]
    if len(set(ids)) != len(ids):
        problems.append(field_error("input.documents", "DUPLICATE", "A file is listed more than once."))
    need = {"DRIVING_LICENCE", "ID_PROOF"} | ({"VEHICLE_REGISTRATION"} if vtype != "BICYCLE" else set())
    for n in sorted(need - {d["documentType"] for d in docs}):
        problems.append(field_error("input.documents", "MISSING", f"Add the {n.replace('_', ' ').lower()}."))
    if problems:
        raise DomainError("VALIDATION_FAILED", fields=problems)

    home = parse_uuid(input["homeWarehouseId"], "input.homeWarehouseId") if input.get("homeWarehouseId") else None
    if home is not None and home not in (await effective_scope(conn, p.user_id))[0]:
        raise DomainError("SCOPE_VIOLATION")
    files = {r["id"]: r for r in (await conn.execute(select(T.files).where(T.files.c.id.in_(ids)).with_for_update())).mappings().all()}
    for i, fid in enumerate(ids):
        f = files.get(fid)
        if f is None or f["uploaded_by"] != p.user_id or f["purpose"] != "RIDER_DOCUMENT":
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.documents[{i}].fileId", "UNKNOWN", "This file was not uploaded by you as a rider document.")])
        if f["scan_status"] != "CLEAN":
            raise DomainError("FILE_NOT_CLEAN", fields=[field_error(f"input.documents[{i}].fileId", "NOT_CLEAN", "The file has not passed the security scan.")])

    prof = (await conn.execute(select(T.rider_profiles).where(T.rider_profiles.c.user_id == p.user_id).with_for_update())).mappings().first()
    if prof is not None and prof["verification_status"] in ("VERIFIED", "SUSPENDED"):
        raise DomainError("INVALID_STATE_TRANSITION", details={"status": prof["verification_status"]})
    values = dict(home_warehouse_id=home, vehicle_type=vtype, vehicle_number=vnum, driving_licence_no=dl, verification_status="SUBMITTED", decision_reason=None,
                  verified_by=None, verified_at=None)
    if prof is None:
        pid = (await conn.execute(insert(T.rider_profiles).values(user_id=p.user_id, **values).returning(T.rider_profiles.c.id))).scalar_one()
    else:
        pid = prof["id"]
        await conn.execute(update(T.rider_profiles).where(T.rider_profiles.c.id == pid).values(**values))
        await conn.execute(delete(T.rider_documents).where(T.rider_documents.c.rider_profile_id == pid))
    in_use = (await conn.execute(select(T.rider_documents.c.file_id).where(T.rider_documents.c.file_id.in_(ids)).limit(1))).first()
    if in_use:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.documents", "FILE_IN_USE", "A file is already attached to a rider profile.")])
    for d, fid in zip(docs, ids, strict=True):
        await conn.execute(insert(T.rider_documents).values(rider_profile_id=pid, file_id=fid, document_type=d["documentType"]))
    await write_audit(conn, ctx, action="rider.submit", entity_type="rider_profile", entity_id=pid, before={"status": prof["verification_status"] if prof else None},
                      after={"status": "SUBMITTED", "vehicleType": vtype, "homeWarehouseId": home, "documents": len(docs)}, warehouse_id=home)
    return to_gql((await conn.execute(select(T.rider_profiles).where(T.rider_profiles.c.id == pid))).mappings().one())


async def review_rider_verification(ctx: RequestContext, *, riderProfileId: str, decision: str, reason: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pid = parse_uuid(riderProfileId, "riderProfileId")
    prof = (await conn.execute(select(T.rider_profiles).where(T.rider_profiles.c.id == pid).with_for_update())).mappings().first()
    if prof is None:
        raise DomainError("NOT_FOUND")
    if not await rider_in_scope(conn, p, prof):
        raise DomainError("SCOPE_VIOLATION")
    target = "VERIFIED" if decision == "APPROVE" else "REJECTED"
    note = (reason or "").strip() or None
    if decision == "REJECT":
        note = reason_required(note)
    if prof["verification_status"] == target:
        return to_gql(prof)  # natural idempotency
    if prof["verification_status"] != "SUBMITTED":
        raise DomainError("INVALID_STATE_TRANSITION", details={"status": prof["verification_status"]})
    await conn.execute(update(T.rider_profiles).where(T.rider_profiles.c.id == pid).values(
        verification_status=target, verified_by=p.user_id, verified_at=_now() if target == "VERIFIED" else None, decision_reason=note))
    await conn.execute(update(T.rider_documents).where(T.rider_documents.c.rider_profile_id == pid).values(review_status="ACCEPTED" if target == "VERIFIED" else "REJECTED"))
    await write_audit(conn, ctx, action="rider.decide", entity_type="rider_profile", entity_id=pid, warehouse_id=prof["home_warehouse_id"], before={"status": "SUBMITTED"},
                      after={"status": target}, reason=note)
    await emit_event(conn, ctx, aggregate_type="rider_profile", aggregate_id=pid, event_type="RiderVerificationDecided",
                     data={"riderProfileId": pid, "userId": prof["user_id"], "decision": decision})
    return to_gql((await conn.execute(select(T.rider_profiles).where(T.rider_profiles.c.id == pid))).mappings().one())


async def list_rider_profiles(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(T.rider_profiles)
    if p.role == "DELIVERY":
        q = q.where(T.rider_profiles.c.user_id == p.user_id)
    else:
        clause = _rider_scope_clause(p)
        if clause is not None:
            q = q.where(clause)
    if f.get("ids"):
        q = q.where(T.rider_profiles.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if f.get("statuses"):
        q = q.where(T.rider_profiles.c.verification_status.in_(f["statuses"]))
    if f.get("warehouseId"):
        w = parse_uuid(f["warehouseId"], "filter.warehouseId")
        if not p.can_see_warehouse(w):
            raise DomainError("NOT_FOUND")
        q = q.where(T.rider_profiles.c.home_warehouse_id == w)
    if f.get("userId") and p.role != "DELIVERY":
        q = q.where(T.rider_profiles.c.user_id == parse_uuid(f["userId"], "filter.userId"))
    if f.get("search"):
        like = f"%{f['search'].strip().lower()}%"
        q = q.where(or_(func.lower(func.coalesce(T.rider_profiles.c.vehicle_number, "")).like(like), func.lower(func.coalesce(T.rider_profiles.c.driving_licence_no, "")).like(like)))
    return await paginate(ctx.tx, q, [T.rider_profiles.c.created_at, T.rider_profiles.c.id], to_gql, first=first, after=after)


# ================================================================================================= profile change requests
def _clean_change(group: str, proposed: Any) -> dict[str, Any]:
    if not isinstance(proposed, dict):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.proposed", "OBJECT", "The proposed change must be an object.")])
    allowed = {"GST": {"gstin"}, "LEGAL_NAME": {"legalName"}, "LICENCE": {"licenceType", "licenceNo", "issuedOn", "validUntil", "isPrimary"},
               "ADDRESS": {"addressType", "line1", "line2", "landmark", "city", "stateCode", "pincode", "latitude", "longitude", "id"}}[group]
    extra = set(proposed) - allowed
    if extra:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.proposed.{k}", "UNKNOWN_FIELD", "This field is not part of this change.") for k in sorted(extra)])
    path = "input.proposed"
    if group == "GST":
        return {"gstin": clean_gstin(str(proposed.get("gstin") or ""), f"{path}.gstin")}
    if group == "LEGAL_NAME":
        v = str(proposed.get("legalName") or "").strip()
        if not v or len(v) > 200:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{path}.legalName", "REQUIRED", "The legal name is required (up to 200 characters).")])
        return {"legalName": v}
    if group == "LICENCE":
        item = dict(proposed)
        for k in ("issuedOn", "validUntil"):
            if isinstance(item.get(k), str):
                try:
                    item[k] = datetime.strptime(item[k], "%Y-%m-%d").date()
                except ValueError as exc:
                    raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{path}.{k}", "DATE_FORMAT", "Use YYYY-MM-DD.")]) from exc
        if item.get("licenceType") not in ("DRUG_LICENCE_RETAIL", "GST_CERTIFICATE", "PAN", "OWNER_ID_PROOF", "SHOP_PHOTO", "OTHER"):
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{path}.licenceType", "UNKNOWN", "Not a known licence type.")])
        c = clean_licence(item, path)
        return {"licenceType": c["licence_type"], "licenceNo": c["licence_no"], "issuedOn": c["issued_on"].isoformat() if c["issued_on"] else None,
                "validUntil": c["valid_until"].isoformat() if c["valid_until"] else None, "isPrimary": c["is_primary"]}
    if proposed.get("addressType") not in ("REGISTERED", "BILLING"):
        raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{path}.addressType", "TYPE", "Only registered and billing addresses need approval; use upsertDeliveryAddress for delivery addresses.")])
    item = dict(proposed)
    for k in ("latitude", "longitude"):
        if item.get(k) is not None:
            try:
                item[k] = Decimal(str(item[k]))
            except InvalidOperation as exc:
                raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{path}.{k}", "NUMBER", "Not a number.")]) from exc
    a = clean_address(item, path)
    out = {"addressType": proposed["addressType"], **{k: v for k, v in a.items() if k != "state_code"}, "stateCode": a["state_code"]}
    for k in ("latitude", "longitude"):
        out[k] = str(out[k]) if out.get(k) is not None else None
    return out


async def request_shop_profile_change(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    shop = await own_shop(conn, p, lock=True)
    if shop["kyc_status"] != "VERIFIED":
        raise DomainError("KYC_NOT_VERIFIED", "Edit your details in the onboarding wizard until KYC is verified.")
    group = input["changeGroup"]
    proposed = _clean_change(group, input["proposed"])
    if group == "GST":
        await _advisory(conn, f"gstin:{proposed['gstin']}")
        if (await conn.execute(select(T.shops.c.id).where(and_(T.shops.c.gstin == proposed["gstin"], T.shops.c.id != shop["id"])).limit(1))).first():
            raise _dupe("input.proposed.gstin", "This GSTIN")
    pending = (await conn.execute(select(T.shop_profile_change_requests.c.id).where(and_(
        T.shop_profile_change_requests.c.shop_id == shop["id"], T.shop_profile_change_requests.c.change_group == group,
        T.shop_profile_change_requests.c.status == "PENDING")))).first()
    if pending:
        raise DomainError("DUPLICATE", "A change of this kind is already waiting for review.", fields=[field_error("input.changeGroup", "PENDING_EXISTS", "Wait for the pending change to be reviewed.")])
    rid = (await conn.execute(insert(T.shop_profile_change_requests).values(shop_id=shop["id"], change_group=group, proposed=proposed, requested_by=p.user_id)
                              .returning(T.shop_profile_change_requests.c.id))).scalar_one()
    await write_audit(conn, ctx, action="shop.change_request", entity_type="shop_profile_change_request", entity_id=rid, shop_id=shop["id"], after={"changeGroup": group, "proposed": proposed})
    await emit_event(conn, ctx, aggregate_type="shop", aggregate_id=shop["id"], event_type="ShopProfileChangeRequested", data={"requestId": rid, "shopId": shop["id"], "changeGroup": group})
    return to_gql((await conn.execute(select(T.shop_profile_change_requests).where(T.shop_profile_change_requests.c.id == rid))).mappings().one())


async def review_shop_profile_change(ctx: RequestContext, *, requestId: str, decision: str, reason: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    R = T.shop_profile_change_requests
    rid = parse_uuid(requestId, "requestId")
    req = (await conn.execute(select(R).where(R.c.id == rid).with_for_update())).mappings().first()
    if req is None:
        raise DomainError("NOT_FOUND")
    shop = await staff_shop(conn, p, req["shop_id"], lock=True)
    target = "APPROVED" if decision == "APPROVE" else "REJECTED"
    note = (reason or "").strip() or None
    if decision == "REJECT":
        note = reason_required(note)
    if req["status"] == target:
        return to_gql(req)  # natural idempotency
    if req["status"] != "PENDING":
        raise DomainError("INVALID_STATE_TRANSITION", details={"status": req["status"]})
    if req["requested_by"] == p.user_id:
        raise DomainError("SEPARATION_OF_DUTIES")
    released = False
    if target == "APPROVED":
        released = await _apply_change(conn, shop, req)
    await conn.execute(update(R).where(R.c.id == rid).values(status=target, reviewed_by=p.user_id, reviewed_at=_now(), decision_reason=note))
    await write_audit(conn, ctx, action="shop.change_decide", entity_type="shop_profile_change_request", entity_id=rid, shop_id=shop["id"], before={"status": "PENDING"},
                      after={"status": target, "changeGroup": req["change_group"]}, reason=note)
    await emit_event(conn, ctx, aggregate_type="shop", aggregate_id=shop["id"], event_type="ShopProfileChangeDecided", data={"requestId": rid, "shopId": shop["id"], "decision": decision})
    if released:
        await emit_event(conn, ctx, aggregate_type="shop", aggregate_id=shop["id"], event_type="TradeHoldReleased", data={"shopId": shop["id"]})
    return to_gql((await conn.execute(select(R).where(R.c.id == rid))).mappings().one())


async def _apply_change(conn, shop, req) -> bool:
    """Make an approved change effective. Returns True when a licence renewal released a trade hold."""
    prop, group = req["proposed"], req["change_group"]
    if group == "GST":
        gstin = clean_gstin(prop["gstin"], "proposed.gstin")
        await _advisory(conn, f"gstin:{gstin}")
        if (await conn.execute(select(T.shops.c.id).where(and_(T.shops.c.gstin == gstin, T.shops.c.id != shop["id"])).limit(1))).first():
            raise _dupe("proposed.gstin", "This GSTIN")
        await conn.execute(update(T.shops).where(T.shops.c.id == shop["id"]).values(gstin=gstin, pan=gstin[2:12]))
        return False
    if group == "LEGAL_NAME":
        await conn.execute(update(T.shops).where(T.shops.c.id == shop["id"]).values(legal_name=prop["legalName"]))
        return False
    L = T.shop_licences
    if group == "LICENCE":
        issued = datetime.strptime(prop["issuedOn"], "%Y-%m-%d").date() if prop.get("issuedOn") else None
        until = datetime.strptime(prop["validUntil"], "%Y-%m-%d").date() if prop.get("validUntil") else None
        if until is not None and until < today_ist():
            raise DomainError("VALIDATION_FAILED", fields=[field_error("proposed.validUntil", "NOT_IN_FUTURE", "The licence has already expired; ask the chemist to submit a current one.")])
        if prop["isPrimary"] and prop["licenceType"] == "DRUG_LICENCE_RETAIL":
            await conn.execute(update(L).where(and_(L.c.shop_id == shop["id"], L.c.licence_type == "DRUG_LICENCE_RETAIL")).values(is_primary=False))
        up = pg_insert(L).values(shop_id=shop["id"], licence_type=prop["licenceType"], licence_no=prop["licenceNo"], issued_on=issued, valid_until=until,
                                 is_primary=bool(prop["isPrimary"]), verification_status="ACCEPTED")
        await conn.execute(up.on_conflict_do_update(index_elements=["shop_id", "licence_type", "licence_no"],
                                                    set_=dict(issued_on=issued, valid_until=until, is_primary=bool(prop["isPrimary"]), verification_status="ACCEPTED")))
        if shop["trade_hold"] and prop["licenceType"] == "DRUG_LICENCE_RETAIL" and prop["isPrimary"] and until is not None and until >= today_ist():
            await conn.execute(update(T.shops).where(T.shops.c.id == shop["id"]).values(trade_hold=False, trade_hold_reason=None))
            return True
        return False
    A = T.shop_addresses
    vals = dict(address_type=prop["addressType"], line1=prop["line1"], line2=prop.get("line2"), landmark=prop.get("landmark"), city=prop["city"], state_code=prop["stateCode"],
                pincode=prop["pincode"], latitude=Decimal(prop["latitude"]) if prop.get("latitude") else None,
                longitude=Decimal(prop["longitude"]) if prop.get("longitude") else None, status="CONFIRMED", confirmed_at=_now())
    current = (await conn.execute(select(A.c.id).where(and_(A.c.shop_id == shop["id"], A.c.address_type == prop["addressType"], A.c.is_default.is_(True))))).scalar_one_or_none()
    if current:
        await conn.execute(update(A).where(A.c.id == current).values(is_default=False, status="INACTIVE"))
    await conn.execute(insert(A).values(shop_id=shop["id"], is_default=True, **vals))
    return False


# ========================================================================================================== delivery address
async def upsert_delivery_address(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    shop = await own_shop(conn, p, shop_id=parse_uuid(input["shopId"], "input.shopId") if input.get("shopId") else None, lock=True)
    if input["addressType"] != "DELIVERY":
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.addressType", "TYPE", "Use requestShopProfileChange for registered and billing addresses.")])
    vals = clean_address(input, "input")
    A = T.shop_addresses
    # A new or edited delivery address is usable only after first-use confirmation or admin approval (OQ-05 default): it starts as PENDING_CONFIRMATION.
    vals.update(address_type="DELIVERY", status="PENDING_CONFIRMATION", confirmed_at=None)
    if input.get("id"):
        aid = parse_uuid(input["id"], "input.id")
        row = (await conn.execute(select(A).where(A.c.id == aid).with_for_update())).mappings().first()
        if row is None:
            raise DomainError("NOT_FOUND")
        if row["shop_id"] != shop["id"]:
            raise DomainError("SCOPE_VIOLATION")
        before = {"line1": row["line1"], "city": row["city"], "pincode": row["pincode"], "status": row["status"]}
        await conn.execute(update(A).where(A.c.id == aid).values(**vals, is_default=False))
    else:
        before = None
        aid = (await conn.execute(insert(A).values(shop_id=shop["id"], **vals).returning(A.c.id))).scalar_one()
    if input.get("isDefault"):
        await conn.execute(update(A).where(and_(A.c.shop_id == shop["id"], A.c.address_type == "DELIVERY", A.c.is_default.is_(True), A.c.id != aid)).values(is_default=False))
        await conn.execute(update(A).where(A.c.id == aid).values(is_default=True))
    await write_audit(conn, ctx, action="shop.address_upsert", entity_type="shop_address", entity_id=aid, shop_id=shop["id"], before=before,
                      after={"line1": vals["line1"], "city": vals["city"], "pincode": vals["pincode"], "status": "PENDING_CONFIRMATION", "isDefault": bool(input.get("isDefault"))})
    return to_gql((await conn.execute(select(A).where(A.c.id == aid))).mappings().one())


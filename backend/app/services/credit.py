"""Credit applications, terms, holds and the retailer ledger view (FR-CRD-01..04). All money is Decimal INR; terms are effective-dated and never edited.

Credit approval is independent of KYC (DEC-012) but a shop must be KYC-verified to apply for or be given credit (FR-CRD-01 AC1).
Dual control (OQ-06, PROPOSED): the threshold setting `credit.dual_control_threshold` is not set by the owner yet. Until it is set, only SUPER_ADMIN may
approve any limit; once set, an ADMIN may approve up to and including it. The contract has no separate second-approval operation, so the rule is
"above the threshold needs SUPER_ADMIN" and `second_approver_id` stays empty.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation
from typing import Any

from sqlalchemy import and_, func, insert, or_, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services.audit import emit_event, write_audit
from app.services.pagination import paginate
from app.services.shops import current_credit_terms, own_shop, parse_uuid, reason_required, shop_scope_clause, staff_shop

MAX_LIMIT = Decimal("9999999999.99")
OPEN = ("SUBMITTED", "UNDER_REVIEW")
MANUAL_ONLY = "MANUAL"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def money(value: Any, path: str, *, allow_zero: bool = False) -> Decimal:
    try:
        d = Decimal(str(value))
    except InvalidOperation as exc:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "NUMBER", "Not a valid amount.")]) from exc
    if not d.is_finite() or d != d.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN):
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "SCALE", "Use at most two decimal places.")])
    if d < 0 or (d == 0 and not allow_zero) or d > MAX_LIMIT:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "RANGE", "The amount is outside the allowed range.")])
    return d.quantize(Decimal("0.01"))


def terms_days(value: int, path: str) -> int:
    if not 0 <= value <= 365:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "RANGE", "Payment terms must be between 0 and 365 days.")])
    return value


async def _threshold(conn: AsyncConnection) -> Decimal | None:
    v = (await conn.execute(select(T.system_settings.c.value).where(T.system_settings.c.key == "credit.dual_control_threshold"))).scalar_one_or_none()
    return None if v in (None, "") else Decimal(str(v))


async def _require_limit_authority(conn: AsyncConnection, p, limit: Decimal) -> None:
    if p.role == "SUPER_ADMIN":
        return
    threshold = await _threshold(conn)
    if threshold is None or limit > threshold:
        raise DomainError("APPROVAL_REQUIRED", details={"thresholdConfigured": threshold is not None})


async def _ensure_account(conn: AsyncConnection, shop_id: uuid.UUID) -> None:
    await conn.execute(pg_insert(T.credit_accounts).values(shop_id=shop_id).on_conflict_do_nothing(index_elements=["shop_id"]))


async def _new_terms(conn: AsyncConnection, *, shop_id: uuid.UUID, application_id: uuid.UUID, limit: Decimal, days: int, actor: uuid.UUID, reason: str | None) -> uuid.UUID:
    await _ensure_account(conn, shop_id)
    return (await conn.execute(insert(T.credit_terms).values(shop_id=shop_id, application_id=application_id, credit_limit=limit, payment_terms_days=days, approved_by=actor,
                                                               reason=reason).returning(T.credit_terms.c.id))).scalar_one()


async def _app_record(conn, app_id: uuid.UUID) -> dict[str, Any]:
    return to_gql((await conn.execute(select(T.credit_applications).where(T.credit_applications.c.id == app_id))).mappings().one())


# ------------------------------------------------------------------------------------------------------------ applications
async def submit_credit_application(ctx: RequestContext, *, requestedLimit: Any, requestedTermsDays: int, note: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    limit = money(requestedLimit, "requestedLimit")
    days = terms_days(requestedTermsDays, "requestedTermsDays")
    shop = await own_shop(conn, p, lock=True)
    if shop["kyc_status"] != "VERIFIED":
        raise DomainError("KYC_NOT_VERIFIED")
    if (await conn.execute(select(T.credit_applications.c.id).where(and_(T.credit_applications.c.shop_id == shop["id"], T.credit_applications.c.status.in_(OPEN))).limit(1))).first():
        raise DomainError("DUPLICATE", "An application for this shop is already open.", fields=[field_error("shopId", "OPEN_APPLICATION", "Wait for the open application to be decided.")])
    note = (note or "").strip() or None
    aid = (await conn.execute(insert(T.credit_applications).values(shop_id=shop["id"], requested_limit=limit, requested_terms_days=days, submitted_by=p.user_id, decision_note=None)
                              .returning(T.credit_applications.c.id))).scalar_one()
    await write_audit(conn, ctx, action="credit.apply", entity_type="credit_application", entity_id=aid, shop_id=shop["id"],
                      after={"requestedLimit": limit, "requestedTermsDays": days, "note": note})
    await emit_event(conn, ctx, aggregate_type="credit_application", aggregate_id=aid, event_type="CreditApplicationSubmitted",
                     data={"applicationId": aid, "shopId": shop["id"], "requestedLimit": format(limit, "f")})
    return await _app_record(conn, aid)


async def review_credit_application(ctx: RequestContext, *, applicationId: str, decision: str, approvedLimit: Any, approvedTermsDays: int | None, note: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    A = T.credit_applications
    aid = parse_uuid(applicationId, "applicationId")
    app = (await conn.execute(select(A).where(A.c.id == aid).with_for_update())).mappings().first()
    if app is None:
        raise DomainError("NOT_FOUND")
    shop = await staff_shop(conn, p, app["shop_id"], lock=True)
    target = "APPROVED" if decision == "APPROVE" else "REJECTED"
    if app["status"] == target:
        return to_gql(app)  # natural idempotency
    if app["status"] not in OPEN:
        raise DomainError("INVALID_STATE_TRANSITION", details={"status": app["status"]})
    if app["submitted_by"] == p.user_id:
        raise DomainError("SEPARATION_OF_DUTIES")
    text_note = (note or "").strip() or None
    if decision == "REJECT":
        text_note = reason_required(text_note, "note")
        await conn.execute(update(A).where(A.c.id == aid).values(status="REJECTED", decided_by=p.user_id, decided_at=_now(), decision_note=text_note))
        await write_audit(conn, ctx, action="credit.decide", entity_type="credit_application", entity_id=aid, shop_id=shop["id"], before={"status": app["status"]},
                          after={"status": "REJECTED"}, reason=text_note)
        return await _app_record(conn, aid)
    if shop["kyc_status"] != "VERIFIED":
        raise DomainError("KYC_NOT_VERIFIED")
    limit = money(approvedLimit if approvedLimit is not None else app["requested_limit"], "approvedLimit", allow_zero=True)
    days = terms_days(approvedTermsDays if approvedTermsDays is not None else app["requested_terms_days"], "approvedTermsDays")
    await _require_limit_authority(conn, p, limit)
    tid = await _new_terms(conn, shop_id=shop["id"], application_id=aid, limit=limit, days=days, actor=p.user_id, reason=text_note)
    await conn.execute(update(A).where(A.c.id == aid).values(status="APPROVED", decided_by=p.user_id, decided_at=_now(), approved_limit=limit, approved_terms_days=days, decision_note=text_note))
    await write_audit(conn, ctx, action="credit.decide", entity_type="credit_application", entity_id=aid, shop_id=shop["id"], before={"status": app["status"]},
                      after={"status": "APPROVED", "approvedLimit": limit, "approvedTermsDays": days, "termsId": tid}, reason=text_note)
    await emit_event(conn, ctx, aggregate_type="shop", aggregate_id=shop["id"], event_type="CreditTermsChanged",
                     data={"shopId": shop["id"], "creditLimit": format(limit, "f"), "paymentTermsDays": days, "applicationId": aid})
    return await _app_record(conn, aid)


async def update_retailer_credit_limit(ctx: RequestContext, *, shopId: str, creditLimit: Any, paymentTermsDays: int, reason: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    limit = money(creditLimit, "creditLimit", allow_zero=True)
    days = terms_days(paymentTermsDays, "paymentTermsDays")
    why = reason_required(reason)
    shop = await staff_shop(conn, p, parse_uuid(shopId, "shopId"), lock=True)
    if shop["kyc_status"] != "VERIFIED":
        raise DomainError("KYC_NOT_VERIFIED")
    await _require_limit_authority(conn, p, limit)
    previous = await current_credit_terms(conn, shop["id"])
    # A direct change is recorded as an approved application so every term row has an application and a decision trail.
    aid = (await conn.execute(insert(T.credit_applications).values(
        shop_id=shop["id"], requested_limit=max(limit, Decimal("0.01")), requested_terms_days=days, status="APPROVED", submitted_by=p.user_id, decided_by=p.user_id, decided_at=_now(),
        approved_limit=limit, approved_terms_days=days, decision_note=why).returning(T.credit_applications.c.id))).scalar_one()
    tid = await _new_terms(conn, shop_id=shop["id"], application_id=aid, limit=limit, days=days, actor=p.user_id, reason=why)
    await write_audit(conn, ctx, action="credit.limit_update", entity_type="shop", entity_id=shop["id"], shop_id=shop["id"],
                      before={"creditLimit": previous["credit_limit"], "paymentTermsDays": previous["payment_terms_days"]} if previous else None,
                      after={"creditLimit": limit, "paymentTermsDays": days, "termsId": tid}, reason=why)
    await emit_event(conn, ctx, aggregate_type="shop", aggregate_id=shop["id"], event_type="CreditTermsChanged",
                     data={"shopId": shop["id"], "creditLimit": format(limit, "f"), "paymentTermsDays": days, "applicationId": aid})
    return to_gql((await conn.execute(select(T.credit_terms).where(T.credit_terms.c.id == tid))).mappings().one())


async def list_credit_applications(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    A = T.credit_applications
    q = select(A)
    clause = shop_scope_clause(p)
    if clause is not None:
        q = q.where(A.c.shop_id.in_(select(T.shops.c.id).where(clause)))
    if f.get("ids"):
        q = q.where(A.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if f.get("shopId"):
        q = q.where(A.c.shop_id == parse_uuid(f["shopId"], "filter.shopId"))
    if f.get("statuses"):
        q = q.where(A.c.status.in_(f["statuses"]))
    if f.get("dateFrom"):
        q = q.where(A.c.created_at >= datetime.combine(f["dateFrom"], datetime.min.time(), tzinfo=timezone.utc))
    if f.get("dateTo"):
        q = q.where(A.c.created_at < datetime.combine(f["dateTo"], datetime.min.time(), tzinfo=timezone.utc) + timedelta(days=1))
    if f.get("search"):
        like = f"%{f['search'].strip().lower()}%"
        q = q.where(A.c.shop_id.in_(select(T.shops.c.id).where(or_(func.lower(T.shops.c.legal_name).like(like), func.lower(T.shops.c.code).like(like)))))
    return await paginate(ctx.tx, q, [A.c.created_at, A.c.id], to_gql, first=first, after=after)


# ------------------------------------------------------------------------------------------------------------------ holds
async def place_credit_hold(ctx: RequestContext, *, shopId: str, holdType: str, reason: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    why = reason_required(reason)
    if holdType != MANUAL_ONLY:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("holdType", "SYSTEM_HOLD", "Overdue, licence and KYC holds are set by the system; place a MANUAL hold.")])
    shop = await staff_shop(conn, p, parse_uuid(shopId, "shopId"), lock=True)
    H = T.credit_holds
    active = (await conn.execute(select(H).where(and_(H.c.shop_id == shop["id"], H.c.hold_type == holdType, H.c.released_at.is_(None))))).mappings().first()
    if active is not None:
        return to_gql(active)  # natural idempotency: the hold is already in place
    hid = (await conn.execute(insert(H).values(shop_id=shop["id"], hold_type=holdType, reason=why, placed_by=p.user_id).returning(H.c.id))).scalar_one()
    await write_audit(conn, ctx, action="credit.hold_place", entity_type="credit_hold", entity_id=hid, shop_id=shop["id"], after={"holdType": holdType}, reason=why)
    await emit_event(conn, ctx, aggregate_type="shop", aggregate_id=shop["id"], event_type="CreditHoldPlaced", data={"shopId": shop["id"], "holdType": holdType, "reason": why})
    return to_gql((await conn.execute(select(H).where(H.c.id == hid))).mappings().one())


async def release_credit_hold(ctx: RequestContext, *, holdId: str, reason: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    why = reason_required(reason)
    H = T.credit_holds
    hid = parse_uuid(holdId, "holdId")
    hold = (await conn.execute(select(H).where(H.c.id == hid).with_for_update())).mappings().first()
    if hold is None:
        raise DomainError("NOT_FOUND")
    shop = await staff_shop(conn, p, hold["shop_id"], lock=True)
    if hold["released_at"] is not None:
        return to_gql(hold)  # natural idempotency
    await conn.execute(update(H).where(H.c.id == hid).values(released_by=p.user_id, released_at=_now()))
    await write_audit(conn, ctx, action="credit.hold_release", entity_type="credit_hold", entity_id=hid, shop_id=shop["id"], before={"holdType": hold["hold_type"]}, reason=why)
    await emit_event(conn, ctx, aggregate_type="shop", aggregate_id=shop["id"], event_type="CreditHoldReleased", data={"shopId": shop["id"], "holdType": hold["hold_type"]})
    return to_gql((await conn.execute(select(H).where(H.c.id == hid))).mappings().one())


# ----------------------------------------------------------------------------------------------------------------- ledger
async def retailer_ledger(ctx: RequestContext, *, shopId: str | None, dateFrom, dateTo, first: int | None, after: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    if p.role == "SHOPKEEPER":
        shop = await own_shop(conn, p, shop_id=parse_uuid(shopId, "shopId") if shopId else None, owner_only=False, read=True)
    else:
        if not shopId:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("shopId", "REQUIRED", "Give the shop whose ledger you want to see.")])
        shop = await staff_shop(conn, p, parse_uuid(shopId, "shopId"), read=True)
    L = T.ledger_entries
    q = select(L).where(L.c.shop_id == shop["id"])
    if dateFrom:
        q = q.where(L.c.entry_date >= dateFrom)
    if dateTo:
        q = q.where(L.c.entry_date <= dateTo)
    page = await paginate(conn, q, [L.c.created_at, L.c.id], to_gql, first=first, after=after)
    acct = (await conn.execute(select(T.credit_accounts).where(T.credit_accounts.c.shop_id == shop["id"]))).mappings().first()
    terms = await current_credit_terms(conn, shop["id"])
    balance = acct["outstanding_balance"] if acct else Decimal("0.00")
    reserved = acct["reserved_amount"] if acct else Decimal("0.00")
    available = (terms["credit_limit"] - balance - reserved) if terms else None
    holds = (await conn.execute(select(T.credit_holds).where(and_(T.credit_holds.c.shop_id == shop["id"], T.credit_holds.c.released_at.is_(None)))
                                .order_by(T.credit_holds.c.placed_at, T.credit_holds.c.id))).mappings().all()
    return {"entries": page["nodes"], "pageInfo": page["pageInfo"], "currentBalance": balance, "reservedAmount": reserved,
            "creditLimit": terms["credit_limit"] if terms else None, "availableCredit": available,
            "paymentTermsDays": terms["payment_terms_days"] if terms else None, "activeHolds": [to_gql(h) for h in holds]}


async def credit_position(conn: AsyncConnection, shop_id: uuid.UUID, *, lock: bool = False) -> dict[str, Any]:
    """FR-CRD-03: available credit = approved limit - outstanding invoices - exposure already reserved by open orders.

    With `lock` the account row is locked for the rest of the transaction, so two orders for one shop check and reserve one after the other.
    `terms` is None when the shop has no approved terms (credit cannot be used); `held` is True while an unreleased credit hold exists."""
    await _ensure_account(conn, shop_id)
    q = select(T.credit_accounts).where(T.credit_accounts.c.shop_id == shop_id)
    acct = (await conn.execute(q.with_for_update() if lock else q)).mappings().one()
    terms = await current_credit_terms(conn, shop_id)
    held = (await conn.execute(select(T.credit_holds.c.id).where(and_(T.credit_holds.c.shop_id == shop_id, T.credit_holds.c.released_at.is_(None))).limit(1))).first() is not None
    limit = terms["credit_limit"] if terms else Decimal("0.00")
    return {"limit": limit, "outstanding": acct["outstanding_balance"], "reserved": acct["reserved_amount"], "available": limit - acct["outstanding_balance"] - acct["reserved_amount"],
            "terms": terms, "held": held}


async def adjust_exposure(conn: AsyncConnection, shop_id: uuid.UUID, delta: Decimal) -> None:
    """Change the exposure reserved by open orders. The account row must already be locked by the caller (credit_position(lock=True))."""
    await conn.execute(update(T.credit_accounts).where(T.credit_accounts.c.shop_id == shop_id).values(reserved_amount=T.credit_accounts.c.reserved_amount + delta))

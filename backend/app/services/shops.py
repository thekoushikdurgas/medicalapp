"""Shop (chemist) domain helpers shared by onboarding, credit and, later, ordering: validators, scope, ownership and the trade-access policy.

Trade access (FR-ONB-05) is decided here, on the server, at call time. KYC verification and credit are independent (DEC-012).
"""
from __future__ import annotations

import re
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any

from sqlalchemy import and_, exists, false, or_, select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services.policy import Principal

IST = timezone(timedelta(hours=5, minutes=30))
MIN_REASON = 10

_GSTIN_RE = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")
_PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
_PHONE_RE = re.compile(r"^\+[1-9][0-9]{7,14}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
_PIN_RE = re.compile(r"^[0-9]{6}$")
_STATE_RE = re.compile(r"^[0-9]{2}$")
_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def today_ist() -> date:
    return datetime.now(IST).date()


def gstin_check_char(first14: str) -> str:
    total = 0
    for i, ch in enumerate(first14):
        prod = _ALPHABET.index(ch) * (1 if i % 2 == 0 else 2)
        total += prod // 36 + prod % 36
    return _ALPHABET[(36 - total % 36) % 36]


def valid_gstin(v: str) -> bool:
    return bool(_GSTIN_RE.match(v)) and gstin_check_char(v[:14]) == v[14] and (1 <= int(v[:2]) <= 38 or v[:2] in ("97", "99"))


def reason_required(value: str | None, name: str = "reason", minimum: int = MIN_REASON) -> str:
    text = (value or "").strip()
    if len(text) < minimum:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(name, "TOO_SHORT", f"Give a reason of at least {minimum} characters.")])
    return text


def clean_phone(v: str | None, path: str, *, required: bool = False) -> str | None:
    if v is None or not v.strip():
        if required:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "REQUIRED", "A phone number is required.")])
        return None
    n = "".join(ch for ch in v if ch not in " -()")
    if not _PHONE_RE.match(n):
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "PHONE_FORMAT", "Use international format, for example +919830012345.")])
    return n


def clean_email(v: str | None, path: str) -> str | None:
    if v is None or not v.strip():
        return None
    n = v.strip().lower()
    if not _EMAIL_RE.match(n) or len(n) > 254:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "EMAIL_FORMAT", "Enter a valid email address.")])
    return n


def clean_gstin(v: str, path: str) -> str:
    n = v.strip().upper()
    if not valid_gstin(n):
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "GSTIN_INVALID", "The GSTIN format or check digit is not valid.")])
    return n


def clean_pan(v: str, path: str, gstin: str | None = None) -> str:
    n = v.strip().upper()
    if not _PAN_RE.match(n):
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "PAN_INVALID", "The PAN format is not valid.")])
    if gstin and gstin[2:12] != n:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "PAN_GSTIN_MISMATCH", "The PAN must match the PAN inside the GSTIN.")])
    return n


def clean_address(a: dict, path: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    problems = []
    for key in ("line1", "city"):
        val = (a.get(key) or "").strip()
        if not val or len(val) > 200:
            problems.append(field_error(f"{path}.{key}", "REQUIRED", f"{key} is required (up to 200 characters)."))
        out[key] = val
    pin = (a.get("pincode") or "").strip()
    if not _PIN_RE.match(pin):
        problems.append(field_error(f"{path}.pincode", "PIN_FORMAT", "A PIN code has 6 digits."))
    out["pincode"] = pin
    state = (a.get("stateCode") or "").strip()
    if not _STATE_RE.match(state):
        problems.append(field_error(f"{path}.stateCode", "STATE_FORMAT", "Use the 2-digit GST state code."))
    out["state_code"] = state
    out["line2"] = (a.get("line2") or "").strip() or None
    out["landmark"] = (a.get("landmark") or "").strip() or None
    lat, lon = a.get("latitude"), a.get("longitude")
    if (lat is None) != (lon is None):
        problems.append(field_error(f"{path}.latitude", "PAIR", "Give both latitude and longitude, or neither."))
    elif lat is not None and not (-90 <= lat <= 90 and -180 <= lon <= 180):
        problems.append(field_error(f"{path}.latitude", "RANGE", "Coordinates are out of range."))
    out["latitude"], out["longitude"] = lat, lon
    if problems:
        raise DomainError("VALIDATION_FAILED", fields=problems)
    return out


def clean_licence(item: dict, path: str, *, today: date | None = None) -> dict[str, Any]:
    today = today or today_ist()
    problems = []
    no = (item.get("licenceNo") or "").strip()
    if not no or len(no) > 64:
        problems.append(field_error(f"{path}.licenceNo", "REQUIRED", "A licence number is required (up to 64 characters)."))
    issued, until = item.get("issuedOn"), item.get("validUntil")
    ltype = item["licenceType"]
    if ltype == "DRUG_LICENCE_RETAIL":
        if issued is None:
            problems.append(field_error(f"{path}.issuedOn", "REQUIRED", "The issue date is required for a drug licence."))
        if until is None:
            problems.append(field_error(f"{path}.validUntil", "REQUIRED", "The validity end date is required for a drug licence."))
    if until is not None and until < today:
        problems.append(field_error(f"{path}.validUntil", "NOT_IN_FUTURE", "The licence validity must end today or later."))
    if issued is not None and until is not None and issued > until:
        problems.append(field_error(f"{path}.issuedOn", "AFTER_VALID_UNTIL", "The issue date must not be after the validity end date."))
    if problems:
        raise DomainError("VALIDATION_FAILED", fields=problems)
    return {"licence_type": ltype, "licence_no": no, "issued_on": issued, "valid_until": until, "is_primary": bool(item.get("isPrimary"))}


# ------------------------------------------------------------------------------------------------------------- records
def shop_record(row) -> dict[str, Any]:
    return to_gql(row)


# ------------------------------------------------------------------------------------------------------------- scope
def shop_scope_clause(p: Principal):
    """SQL predicate for the shops a staff principal may reach. SUPER_ADMIN none (all); ADMIN/WAREHOUSE: home warehouse in scope, or, while no home
    warehouse is assigned, a shop address whose PIN code is served by a warehouse in scope (so a new application is reviewable)."""
    if p.warehouse_ids is None:
        return None
    wh = list(p.warehouse_ids)
    if not wh:
        return false()
    served = exists().where(and_(T.shop_addresses.c.shop_id == T.shops.c.id, T.shop_addresses.c.status != "INACTIVE",
                                 T.service_area_pincodes.c.pincode == T.shop_addresses.c.pincode, T.service_area_pincodes.c.warehouse_id.in_(wh)))
    return or_(T.shops.c.home_warehouse_id.in_(wh), and_(T.shops.c.home_warehouse_id.is_(None), served))


async def get_shop(conn: AsyncConnection, shop_id: uuid.UUID, *, lock: bool = False):
    q = select(T.shops).where(T.shops.c.id == shop_id)
    if lock:
        q = q.with_for_update()
    return (await conn.execute(q)).mappings().first()


async def staff_shop(conn: AsyncConnection, p: Principal, shop_id: uuid.UUID, *, lock: bool = False, read: bool = False):
    """A shop a staff principal acts on. Missing -> NOT_FOUND. Out of scope -> NOT_FOUND for reads, SCOPE_VIOLATION for writes."""
    shop = await get_shop(conn, shop_id, lock=lock)
    if shop is None:
        raise DomainError("NOT_FOUND")
    clause = shop_scope_clause(p)
    if clause is not None:
        ok = (await conn.execute(select(T.shops.c.id).where(and_(T.shops.c.id == shop_id, clause)))).first()
        if ok is None:
            raise DomainError("NOT_FOUND" if read else "SCOPE_VIOLATION")
    return shop


async def own_shop(conn: AsyncConnection, p: Principal, *, shop_id: uuid.UUID | None = None, lock: bool = False, owner_only: bool = True, read: bool = False):
    """The SHOPKEEPER's shop. A supplied shop id must be one of the caller's shops. Owner-only operations refuse staff members of the shop."""
    if not p.shop_ids:
        raise DomainError("NOT_FOUND", "No shop is linked to this account.")
    target = shop_id or p.shop_id
    if target not in p.shop_ids:
        raise DomainError("NOT_FOUND" if read else "SCOPE_VIOLATION")
    if owner_only:
        owner = (await conn.execute(select(T.shop_members.c.user_id).where(and_(
            T.shop_members.c.shop_id == target, T.shop_members.c.user_id == p.user_id, T.shop_members.c.member_role == "OWNER", T.shop_members.c.status == "ACTIVE")))).first()
        if owner is None:
            raise DomainError("FORBIDDEN", "Only the shop owner can do this.")
    shop = await get_shop(conn, target, lock=lock)
    if shop is None:
        raise DomainError("NOT_FOUND")
    return shop


# --------------------------------------------------------------------------------------------------------- trade access
async def trade_access(conn: AsyncConnection, shop, *, today: date | None = None) -> dict[str, Any]:
    """The server-side trade-access decision (FR-ONB-05, FR-CRD-03). Licence validity is checked now, not trusted from a stored flag."""
    today = today or today_ist()
    reasons: list[str] = []
    if shop["status"] != "ACTIVE":
        reasons.append("SHOP_NOT_ACTIVE")
    if shop["kyc_status"] != "VERIFIED":
        reasons.append("KYC_NOT_VERIFIED")
    if shop["trade_hold"]:
        reasons.append("TRADE_HOLD")
    if shop["kyc_status"] == "VERIFIED":
        lic = (await conn.execute(select(T.shop_licences.c.valid_until).where(and_(
            T.shop_licences.c.shop_id == shop["id"], T.shop_licences.c.licence_type == "DRUG_LICENCE_RETAIL", T.shop_licences.c.is_primary.is_(True),
            T.shop_licences.c.verification_status == "ACCEPTED")))).scalars().all()
        if not any(v is not None and v >= today for v in lic):
            reasons.append("LICENCE_EXPIRED")
    can_order = not reasons
    credit_reasons: list[str] = []
    if can_order:
        if (await conn.execute(select(T.credit_holds.c.id).where(and_(T.credit_holds.c.shop_id == shop["id"], T.credit_holds.c.released_at.is_(None))).limit(1))).first():
            credit_reasons.append("CREDIT_HOLD")
        if (await current_credit_terms(conn, shop["id"])) is None:
            credit_reasons.append("NO_CREDIT_TERMS")
    return {"shopId": shop["id"], "kycStatus": shop["kyc_status"], "tradeHold": bool(shop["trade_hold"]), "holdReason": shop["trade_hold_reason"],
            "canViewPrices": can_order, "canOrder": can_order, "canUseCredit": can_order and not credit_reasons,
            "blockedReasons": reasons + credit_reasons}


_REASON_TO_ERROR = {"SHOP_NOT_ACTIVE": "TRADE_HOLD", "KYC_NOT_VERIFIED": "KYC_NOT_VERIFIED", "TRADE_HOLD": "TRADE_HOLD", "LICENCE_EXPIRED": "LICENCE_EXPIRED"}


async def require_trade_access(conn: AsyncConnection, shop) -> None:
    """Refuse trade operations (price, cart, order, credit) for a shop that may not trade. Later slices call this before any trade action."""
    policy = await trade_access(conn, shop)
    for reason in policy["blockedReasons"]:
        if reason in _REASON_TO_ERROR:
            raise DomainError(_REASON_TO_ERROR[reason], details={"blockedReasons": policy["blockedReasons"]})


async def current_credit_terms(conn: AsyncConnection, shop_id: uuid.UUID):
    return (await conn.execute(select(T.credit_terms).where(and_(T.credit_terms.c.shop_id == shop_id, T.credit_terms.c.effective_from <= datetime.now(timezone.utc)))
                               .order_by(T.credit_terms.c.effective_from.desc(), T.credit_terms.c.created_at.desc()).limit(1))).mappings().first()


def parse_uuid(value, name: str) -> uuid.UUID:
    try:
        return uuid.UUID(str(value))
    except ValueError as exc:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(name, "INVALID_ID", "Not a valid identifier.")]) from exc

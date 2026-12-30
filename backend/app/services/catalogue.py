"""Catalogue master data: products, effective-dated trade prices, categories, manufacturers and brands, schemes, favourites, public view (FR-ORD-01/02/09/10, FR-PUB-02).

Decisions (see docs/architecture/phase3-slice3a-report.md):
- The schema has no source / verified-by columns for products (FR-ORD-01 AC1). "Verified" is modelled by the product status: WAREHOUSE staff can only draft and edit,
  an ADMIN or SUPER_ADMIN activates, and a product can be activated only when a trade price is in force. Only ACTIVE products are visible to chemists and the public.
- A chemist sees the catalogue only when the shop may trade (KYC verified, no hold, licence valid), reusing `require_trade_access` (AZ-02).
- Trade prices are effective-dated and never edited: closing the open row and opening a new one happens in one transaction; the exclusion constraint is the backstop.
- The contract has no price or availability field on Product, so they are not returned (contract gap, reported).
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import and_, delete, exists, func, insert, or_, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services.audit import write_audit
from app.services.pagination import paginate
from app.services.policy import require_warehouse
from app.services.shops import own_shop, parse_uuid, require_trade_access, today_ist
from app.services.validate import Problems, like_pattern, search_term

P = T.products
_SKU = re.compile(r"^[A-Z0-9][A-Z0-9._/-]{1,39}$")
_HSN = re.compile(r"^[0-9]{4,8}$")
_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_SCHEME_CODE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{2,31}$")
_BARCODE = re.compile(r"^[0-9A-Za-z-]{4,64}$")
PRICE_PAST_TOLERANCE = timedelta(minutes=5)
PRICE_HORIZON = timedelta(days=366)
MAX_FAVOURITES = 500
MAX_CATEGORY_DEPTH = 6
STAFF_APPROVERS = ("SUPER_ADMIN", "ADMIN")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _dupe(path: str, what: str) -> DomainError:
    return DomainError("DUPLICATE", fields=[field_error(path, "DUPLICATE", f"{what} already exists.")])


async def _shopper_gate(conn: AsyncConnection, p) -> Any:
    """A chemist browses the catalogue only when the shop may trade (FR-ORD-02, AZ-02). Returns the shop row."""
    shop = await own_shop(conn, p, owner_only=False, read=True)
    await require_trade_access(conn, shop)
    return shop


# ================================================================================================================ categories
async def _category_in_use(conn: AsyncConnection, category_id: uuid.UUID) -> str | None:
    if (await conn.execute(select(P.c.id).where(and_(P.c.category_id == category_id, P.c.status == "ACTIVE")).limit(1))).first():
        return "ACTIVE_PRODUCTS"
    if (await conn.execute(select(T.categories.c.id).where(and_(T.categories.c.parent_id == category_id, T.categories.c.status == "ACTIVE")).limit(1))).first():
        return "ACTIVE_CHILDREN"
    return None


async def upsert_category(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    conn, C = ctx.tx, T.categories
    pr = Problems()
    name = pr.text(input.get("name"), "input.name", required=True, maxlen=120)
    slug = pr.pattern(input.get("slug"), "input.slug", _SLUG, "slug (lowercase letters, digits and hyphens)", required=True)
    sort_order = pr.integer(input.get("sortOrder"), "input.sortOrder", 0, 10000)
    status = input.get("status")
    pr.raise_if_any()
    parent_id = parse_uuid(input["parentId"], "input.parentId") if input.get("parentId") else None

    row = None
    if input.get("id"):
        row = (await conn.execute(select(C).where(C.c.id == parse_uuid(input["id"], "input.id")).with_for_update())).mappings().first()
        if row is None:
            raise DomainError("NOT_FOUND")
    else:
        row = (await conn.execute(select(C).where(C.c.slug == slug).with_for_update())).mappings().first()  # natural key
    if row is not None and row["slug"] != slug:
        if (await conn.execute(select(C.c.id).where(and_(C.c.slug == slug, C.c.id != row["id"])))).first():
            raise _dupe("input.slug", "A category with this slug")

    if parent_id is not None:
        parent = (await conn.execute(select(C).where(C.c.id == parent_id))).mappings().first()
        if parent is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.parentId", "UNKNOWN", "The parent category does not exist.")])
        depth, cursor, seen = 1, parent, set()
        while cursor is not None:
            if row is not None and cursor["id"] == row["id"]:
                raise DomainError("VALIDATION_FAILED", fields=[field_error("input.parentId", "CYCLE", "A category cannot sit below itself.")])
            if cursor["id"] in seen:
                break
            seen.add(cursor["id"])
            depth += 1
            cursor = (await conn.execute(select(C).where(C.c.id == cursor["parent_id"]))).mappings().first() if cursor["parent_id"] else None
        if depth > MAX_CATEGORY_DEPTH:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.parentId", "TOO_DEEP", f"Categories can be at most {MAX_CATEGORY_DEPTH} levels deep.")])

    values = {"name": name, "slug": slug, "parent_id": parent_id}
    if sort_order is not None:
        values["sort_order"] = sort_order
    if status is not None:
        values["status"] = status
    if row is None:
        try:
            new_id = (await conn.execute(insert(C).values(**values).returning(C.c.id))).scalar_one()
        except IntegrityError as exc:
            raise _dupe("input.slug", "A category with this slug") from exc
        await write_audit(conn, ctx, action="category.create", entity_type="category", entity_id=new_id, after={"name": name, "slug": slug, "parentId": parent_id})
        return to_gql((await conn.execute(select(C).where(C.c.id == new_id))).mappings().one())
    if status == "INACTIVE" and row["status"] == "ACTIVE":
        used = await _category_in_use(conn, row["id"])
        if used:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.status", "IN_USE", "The category still has active products or active sub-categories.")], details={"reason": used})
    changed = {k: v for k, v in values.items() if row[k] != v}
    if changed:
        try:
            await conn.execute(update(C).where(C.c.id == row["id"]).values(**changed))
        except IntegrityError as exc:
            raise _dupe("input.slug", "A category with this slug") from exc
        await write_audit(conn, ctx, action="category.update", entity_type="category", entity_id=row["id"],
                          before={k: row[k] for k in changed}, after=changed)
    return to_gql((await conn.execute(select(C).where(C.c.id == row["id"]))).mappings().one())


# ========================================================================================================= manufacturers, brands
async def upsert_manufacturer(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    conn, M, B = ctx.tx, T.manufacturers, T.brands
    pr = Problems()
    name = pr.text(input.get("name"), "input.name", required=True, maxlen=200)
    brands_in = input.get("brands") or []
    clean_brands: list[dict] = []
    seen: set[str] = set()
    for i, b in enumerate(brands_in):
        bn = pr.text(b.get("name"), f"input.brands[{i}].name", required=True, maxlen=120)
        if bn and bn.lower() in seen:
            pr.add(f"input.brands[{i}].name", "DUPLICATE", "This brand is listed more than once.")
        if bn:
            seen.add(bn.lower())
        clean_brands.append({"id": b.get("id"), "name": bn, "status": b.get("status")})
    pr.raise_if_any()

    if input.get("id"):
        row = (await conn.execute(select(M).where(M.c.id == parse_uuid(input["id"], "input.id")).with_for_update())).mappings().first()
        if row is None:
            raise DomainError("NOT_FOUND")
    else:
        row = (await conn.execute(select(M).where(func.lower(M.c.name) == name.lower()).with_for_update())).mappings().first()  # natural key
    status = input.get("status")
    if row is None:
        try:
            mid = (await conn.execute(insert(M).values(name=name, **({"status": status} if status else {})).returning(M.c.id))).scalar_one()
        except IntegrityError as exc:
            raise _dupe("input.name", "A manufacturer with this name") from exc
        before = None
    else:
        mid = row["id"]
        before = {"name": row["name"], "status": row["status"]}
        if name.lower() != row["name"].lower() and (await conn.execute(select(M.c.id).where(and_(func.lower(M.c.name) == name.lower(), M.c.id != mid)))).first():
            raise _dupe("input.name", "A manufacturer with this name")
        if status == "INACTIVE" and row["status"] == "ACTIVE" and (await conn.execute(select(P.c.id).where(and_(P.c.manufacturer_id == mid, P.c.status == "ACTIVE")).limit(1))).first():
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.status", "IN_USE", "The manufacturer still has active products.")])
        keep_case = name.lower() == row["name"].lower()  # a retry that differs only in letter case is the same manufacturer, not a rename
        upd = {k: v for k, v in (("name", None if keep_case else name), ("status", status)) if v is not None and row[k] != v}
        if upd:
            await conn.execute(update(M).where(M.c.id == mid).values(**upd))

    for i, b in enumerate(clean_brands):
        existing = None
        if b["id"]:
            existing = (await conn.execute(select(B).where(and_(B.c.id == parse_uuid(b["id"], f"input.brands[{i}].id"), B.c.manufacturer_id == mid)).with_for_update())).mappings().first()
            if existing is None:
                raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.brands[{i}].id", "UNKNOWN", "This brand does not belong to the manufacturer.")])
        else:
            existing = (await conn.execute(select(B).where(and_(B.c.manufacturer_id == mid, func.lower(B.c.name) == b["name"].lower())).with_for_update())).mappings().first()
        if existing is None:
            await conn.execute(insert(B).values(manufacturer_id=mid, name=b["name"], **({"status": b["status"]} if b["status"] else {})))
            continue
        if b["name"].lower() != existing["name"].lower() and (await conn.execute(select(B.c.id).where(and_(B.c.manufacturer_id == mid, func.lower(B.c.name) == b["name"].lower(), B.c.id != existing["id"])))).first():
            raise _dupe(f"input.brands[{i}].name", "A brand with this name")
        if b["status"] == "INACTIVE" and existing["status"] == "ACTIVE" and (await conn.execute(select(P.c.id).where(and_(P.c.brand_id == existing["id"], P.c.status == "ACTIVE")).limit(1))).first():
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.brands[{i}].status", "IN_USE", "The brand still has active products.")])
        same_name = b["name"].lower() == existing["name"].lower()
        upd = {k: v for k, v in (("name", None if same_name else b["name"]), ("status", b["status"])) if v is not None and existing[k] != v}
        if upd:
            await conn.execute(update(B).where(B.c.id == existing["id"]).values(**upd))
    after = (await conn.execute(select(M).where(M.c.id == mid))).mappings().one()
    await write_audit(conn, ctx, action="manufacturer.create" if row is None else "manufacturer.update", entity_type="manufacturer", entity_id=mid, before=before,
                      after={"name": after["name"], "status": after["status"], "brandsTouched": len(clean_brands)})
    return to_gql(after)


async def categories_and_manufacturers(ctx: RequestContext) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    only_active = p.role == "SHOPKEEPER"
    if only_active:
        await _shopper_gate(conn, p)

    def scoped(table):
        q = select(table)
        return q.where(table.c.status == "ACTIVE") if only_active else q
    cats = (await conn.execute(scoped(T.categories).order_by(T.categories.c.sort_order, T.categories.c.name, T.categories.c.id))).mappings().all()
    mans = (await conn.execute(scoped(T.manufacturers).order_by(func.lower(T.manufacturers.c.name), T.manufacturers.c.id))).mappings().all()
    brands = (await conn.execute(scoped(T.brands).order_by(func.lower(T.brands.c.name), T.brands.c.id))).mappings().all()
    return {"categories": [to_gql(r) for r in cats], "manufacturers": [to_gql(r) for r in mans], "brands": [to_gql(r) for r in brands]}


# ================================================================================================================== products
async def _current_price(conn: AsyncConnection, product_id: uuid.UUID, now: datetime):
    return (await conn.execute(select(T.product_prices).where(and_(
        T.product_prices.c.product_id == product_id, T.product_prices.c.effective_from <= now,
        or_(T.product_prices.c.effective_to.is_(None), T.product_prices.c.effective_to > now))).limit(1))).mappings().first()


async def _highest_open_price(conn: AsyncConnection, product_id: uuid.UUID, now: datetime) -> Decimal | None:
    return (await conn.execute(select(func.max(T.product_prices.c.trade_price)).where(and_(
        T.product_prices.c.product_id == product_id, or_(T.product_prices.c.effective_to.is_(None), T.product_prices.c.effective_to > now))))).scalar_one()


async def upsert_product(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    sku = pr.pattern(input.get("sku"), "input.sku", _SKU, "SKU (2 to 40 letters, digits, . _ / -)", required=True, upper=True)
    name = pr.text(input.get("name"), "input.name", required=True, maxlen=200)
    generic = pr.text(input.get("genericName"), "input.genericName", maxlen=200)
    hsn = pr.pattern(input.get("hsnCode"), "input.hsnCode", _HSN, "HSN code (4 to 8 digits)", required=True)
    units = pr.integer(input.get("unitsPerPack"), "input.unitsPerPack", 1, 100000, required=True)
    mrp = pr.money(input.get("mrp"), "input.mrp")
    shelf = pr.integer(input.get("minDispatchShelfLifeDays"), "input.minDispatchShelfLifeDays", 0, 3650)
    pack = pr.text(input.get("packLabel"), "input.packLabel", maxlen=60)
    desc = pr.text(input.get("description"), "input.description", maxlen=2000)
    barcode = pr.pattern(input.get("barcode"), "input.barcode", _BARCODE, "barcode (4 to 64 letters, digits or hyphens)")
    pr.raise_if_any()
    manufacturer_id = parse_uuid(input["manufacturerId"], "input.manufacturerId")
    category_id = parse_uuid(input["categoryId"], "input.categoryId")
    tax_rate_id = parse_uuid(input["taxRateId"], "input.taxRateId")
    brand_id = parse_uuid(input["brandId"], "input.brandId") if input.get("brandId") else None
    new_status = input.get("status")
    now = _now()

    row = None
    if input.get("id"):
        row = (await conn.execute(select(P).where(P.c.id == parse_uuid(input["id"], "input.id")).with_for_update())).mappings().first()
        if row is None:
            raise DomainError("NOT_FOUND")
        if input.get("expectedVersion") is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.expectedVersion", "REQUIRED", "Give the version you are editing.")])
        if row["version"] != input["expectedVersion"]:
            raise DomainError("VERSION_CONFLICT")
        if row["sku"] != sku:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.sku", "IMMUTABLE", "The SKU cannot be changed after the product is created.")])

    # references must exist and be usable; unchanged references on an existing product are not re-checked
    def changed(col: str, value) -> bool:
        return row is None or row[col] != value
    problems = Problems()
    if changed("manufacturer_id", manufacturer_id):
        m = (await conn.execute(select(T.manufacturers.c.status).where(T.manufacturers.c.id == manufacturer_id))).scalar_one_or_none()
        if m != "ACTIVE":
            problems.add("input.manufacturerId", "UNKNOWN" if m is None else "INACTIVE", "Choose an active manufacturer.")
    if brand_id is not None and (changed("brand_id", brand_id) or changed("manufacturer_id", manufacturer_id)):
        b = (await conn.execute(select(T.brands).where(T.brands.c.id == brand_id))).mappings().first()
        if b is None or b["manufacturer_id"] != manufacturer_id or b["status"] != "ACTIVE":
            problems.add("input.brandId", "INVALID", "Choose an active brand of the selected manufacturer.")
    if changed("category_id", category_id):
        c = (await conn.execute(select(T.categories.c.status).where(T.categories.c.id == category_id))).scalar_one_or_none()
        if c != "ACTIVE":
            problems.add("input.categoryId", "UNKNOWN" if c is None else "INACTIVE", "Choose an active category.")
    if changed("tax_rate_id", tax_rate_id):
        t = (await conn.execute(select(T.tax_rates).where(T.tax_rates.c.id == tax_rate_id))).mappings().first()
        today = today_ist()
        if t is None or t["effective_from"] > today or (t["effective_to"] is not None and t["effective_to"] < today):
            problems.add("input.taxRateId", "UNKNOWN" if t is None else "NOT_EFFECTIVE", "Choose a tax rate that is in effect today.")
    problems.raise_if_any()

    values: dict[str, Any] = {"sku": sku, "name": name, "generic_name": generic, "manufacturer_id": manufacturer_id, "brand_id": brand_id, "category_id": category_id,
                              "hsn_code": hsn, "tax_rate_id": tax_rate_id, "pack_label": pack, "units_per_pack": units, "mrp": mrp, "barcode": barcode, "description": desc}
    for col, val in (("min_dispatch_shelf_life_days", shelf), ("drug_schedule", input.get("drugSchedule")), ("requires_cold_chain", input.get("requiresColdChain"))):
        if val is not None:
            values[col] = val
        elif row is None:
            values[col] = {"min_dispatch_shelf_life_days": 0, "drug_schedule": "NONE", "requires_cold_chain": False}[col]

    if row is None:
        if new_status not in (None, "DRAFT"):
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.status", "STATUS_ON_CREATE", "Create the product as a draft, set its trade price, then activate it.")])
        if barcode and (await conn.execute(select(P.c.id).where(P.c.barcode == barcode))).first():
            raise _dupe("input.barcode", "A product with this barcode")
        try:
            pid = (await conn.execute(insert(P).values(**values, status="DRAFT").returning(P.c.id))).scalar_one()
        except IntegrityError as exc:
            raise _dupe("input.sku", "A product with this SKU or barcode") from exc
        await write_audit(conn, ctx, action="product.create", entity_type="product", entity_id=pid, after={"sku": sku, "name": name, "mrp": mrp, "status": "DRAFT"})
        return to_gql((await conn.execute(select(P).where(P.c.id == pid))).mappings().one())

    # ------------------------------------------------------------------------------------------------- update of an existing product
    target_status = new_status or row["status"]
    approver = p.role in STAFF_APPROVERS
    if target_status != row["status"]:
        if not approver:
            raise DomainError("FORBIDDEN", "Only an administrator can change a product's status.")
        allowed = {("DRAFT", "ACTIVE"), ("ACTIVE", "DISCONTINUED"), ("DISCONTINUED", "ACTIVE")}
        if (row["status"], target_status) not in allowed:
            raise DomainError("INVALID_STATE_TRANSITION", details={"from": row["status"], "to": target_status})
        if target_status == "ACTIVE" and await _current_price(conn, row["id"], now) is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.status", "PRICE_REQUIRED", "Set a trade price that is in force before activating the product.")])
    if not approver and row["status"] != "DRAFT":
        for key, col in (("mrp", "mrp"), ("taxRateId", "tax_rate_id"), ("hsnCode", "hsn_code")):
            if values[col] != row[col]:
                raise DomainError("FORBIDDEN", f"Only an administrator can change {key} of a product that is no longer a draft.")
    if mrp != row["mrp"]:
        top = await _highest_open_price(conn, row["id"], now)
        if top is not None and mrp < top:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.mrp", "BELOW_TRADE_PRICE", f"The MRP cannot be below the trade price {top}.")])
    if barcode and barcode != row["barcode"] and (await conn.execute(select(P.c.id).where(and_(P.c.barcode == barcode, P.c.id != row["id"])))).first():
        raise _dupe("input.barcode", "A product with this barcode")
    values["status"] = target_status
    diff = {k: v for k, v in values.items() if row[k] != v}
    if not diff:
        return to_gql(row)  # nothing changed: no new version, no audit noise
    try:
        await conn.execute(update(P).where(P.c.id == row["id"]).values(**diff))
    except IntegrityError as exc:
        raise _dupe("input.barcode", "A product with this barcode") from exc
    await write_audit(conn, ctx, action="product.update", entity_type="product", entity_id=row["id"], before={k: row[k] for k in diff}, after=diff)
    return to_gql((await conn.execute(select(P).where(P.c.id == row["id"]))).mappings().one())


def _product_filters(q, f: dict, *, staff: bool):
    if f.get("ids"):
        q = q.where(P.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if staff and f.get("statuses"):
        q = q.where(P.c.status.in_(f["statuses"]))
    if f.get("categoryId"):
        q = q.where(P.c.category_id == parse_uuid(f["categoryId"], "filter.categoryId"))
    if f.get("manufacturerId"):
        q = q.where(P.c.manufacturer_id == parse_uuid(f["manufacturerId"], "filter.manufacturerId"))
    term = search_term(f)
    if term:
        like = like_pattern(term)
        q = q.where(or_(func.lower(P.c.name).like(like, escape="\\"), func.lower(func.coalesce(P.c.generic_name, "")).like(like, escape="\\"),
                        func.lower(P.c.sku).like(like, escape="\\"), func.lower(func.coalesce(P.c.barcode, "")).like(like, escape="\\")))
    return q


async def list_products(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, conn, f = ctx.principal, ctx.tx, filter or {}
    q = select(P)
    if p.role == "SHOPKEEPER":
        await _shopper_gate(conn, p)
        q = q.where(P.c.status == "ACTIVE")
    q = _product_filters(q, f, staff=p.role != "SHOPKEEPER")
    return await paginate(conn, q, [P.c.name, P.c.id], to_gql, first=first, after=after)


# ================================================================================================================== prices
async def set_product_price(ctx: RequestContext, *, productId: str, tradePrice, effectiveFrom: datetime) -> dict[str, Any]:
    conn, PP = ctx.tx, T.product_prices
    pid = parse_uuid(productId, "productId")
    product = (await conn.execute(select(P).where(P.c.id == pid).with_for_update())).mappings().first()  # serialises price writers for this product
    if product is None:
        raise DomainError("NOT_FOUND")
    pr = Problems()
    price = pr.money(tradePrice, "tradePrice")
    eff = pr.aware(effectiveFrom, "effectiveFrom")
    now = _now()
    if eff is not None:
        if eff < now - PRICE_PAST_TOLERANCE:
            pr.add("effectiveFrom", "IN_PAST", "A price cannot start in the past; invoices already issued must not change.")
        elif eff > now + PRICE_HORIZON:
            pr.add("effectiveFrom", "TOO_FAR", "A price can be scheduled at most one year ahead.")
    if price is not None and price > product["mrp"]:
        pr.add("tradePrice", "ABOVE_MRP", f"The trade price cannot exceed the MRP {product['mrp']}.")
    pr.raise_if_any()
    eff = max(eff, now)
    rows = (await conn.execute(select(PP).where(PP.c.product_id == pid).order_by(PP.c.effective_from.desc()))).mappings().all()
    if any(r["effective_from"] >= eff for r in rows):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("effectiveFrom", "OVERLAPS_FUTURE_PRICE", "A price already starts at or after this time; choose a later time.")])
    current = next((r for r in rows if r["effective_to"] is None or r["effective_to"] > eff), None)
    if current is not None:
        await conn.execute(update(PP).where(PP.c.id == current["id"]).values(effective_to=eff))
    new_id = (await conn.execute(insert(PP).values(product_id=pid, trade_price=price, effective_from=eff, created_by=ctx.principal.user_id).returning(PP.c.id))).scalar_one()
    await write_audit(conn, ctx, action="product.price_set", entity_type="product", entity_id=pid,
                      before={"tradePrice": current["trade_price"] if current else None, "effectiveFrom": current["effective_from"] if current else None},
                      after={"tradePrice": price, "effectiveFrom": eff, "priceId": new_id})
    return to_gql((await conn.execute(select(PP).where(PP.c.id == new_id))).mappings().one())


# ================================================================================================================== schemes
S = T.trade_schemes


def _scheme_scope(p, warehouse_id: uuid.UUID | None) -> None:
    """A scheme with no warehouse applies everywhere and can only be managed by SUPER_ADMIN; ADMIN manages schemes inside the assigned scope."""
    if warehouse_id is None:
        if p.role != "SUPER_ADMIN":
            raise DomainError("SCOPE_VIOLATION", "Only a super administrator can manage schemes that apply to every warehouse.")
        return
    require_warehouse(p, warehouse_id)


async def upsert_scheme(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    code = pr.pattern(input.get("code"), "input.code", _SCHEME_CODE, "scheme code (3 to 32 letters, digits, _ -)", required=True, upper=True)
    name = pr.text(input.get("name"), "input.name", required=True, maxlen=200)
    stype = input.get("schemeType")
    min_qty = pr.integer(input.get("minQty"), "input.minQty", 1, 100000, required=True)
    discount = pr.money(input.get("discountPct"), "input.discountPct", required=False, scale=4, maximum=Decimal("100"))
    bonus = pr.integer(input.get("bonusQty"), "input.bonusQty", 1, 100000)
    valid_from = pr.aware(input.get("validFrom"), "input.validFrom")
    valid_to = pr.aware(input.get("validTo"), "input.validTo", required=False)
    if stype == "PERCENT_DISCOUNT":
        if discount is None:
            pr.add("input.discountPct", "REQUIRED", "A percentage scheme needs a discount between 0 and 100.")
        if bonus is not None:
            pr.add("input.bonusQty", "NOT_ALLOWED", "A percentage scheme has no bonus quantity.")
    elif stype == "BONUS_QUANTITY":
        if bonus is None:
            pr.add("input.bonusQty", "REQUIRED", "A bonus scheme needs a bonus quantity.")
        if input.get("discountPct") is not None:
            pr.add("input.discountPct", "NOT_ALLOWED", "A bonus scheme has no percentage.")
    if valid_from and valid_to and valid_to <= valid_from:
        pr.add("input.validTo", "BEFORE_START", "The end must be after the start.")
    pr.raise_if_any()
    product_id = parse_uuid(input["productId"], "input.productId")
    warehouse_id = parse_uuid(input["warehouseId"], "input.warehouseId") if input.get("warehouseId") else None
    status = input.get("status")
    now = _now()

    row = None
    if input.get("id"):
        row = (await conn.execute(select(S).where(S.c.id == parse_uuid(input["id"], "input.id")).with_for_update())).mappings().first()
        if row is None:
            raise DomainError("NOT_FOUND")
        if row["code"] != code:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.code", "IMMUTABLE", "The scheme code cannot be changed.")])
    else:
        row = (await conn.execute(select(S).where(S.c.code == code).with_for_update())).mappings().first()  # natural key: a retry finds the scheme it created
    if row is not None:
        _scheme_scope(p, row["warehouse_id"])  # you must be able to manage what exists today ...
    _scheme_scope(p, warehouse_id)  # ... and what it will become

    prod = (await conn.execute(select(P.c.status).where(P.c.id == product_id))).scalar_one_or_none()
    if prod is None or prod == "DISCONTINUED":
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.productId", "UNKNOWN" if prod is None else "DISCONTINUED", "Choose a product that is not discontinued.")])

    terms = {"product_id": product_id, "scheme_type": stype, "min_qty": min_qty, "discount_pct": discount, "bonus_qty": bonus, "warehouse_id": warehouse_id, "valid_from": valid_from}
    target = status or (row["status"] if row else "DRAFT")
    if row is None:
        if target == "ENDED":
            raise DomainError("INVALID_STATE_TRANSITION", details={"from": None, "to": "ENDED"})
    else:
        allowed = {("DRAFT", "DRAFT"), ("DRAFT", "ACTIVE"), ("DRAFT", "ENDED"), ("ACTIVE", "ACTIVE"), ("ACTIVE", "ENDED"), ("ENDED", "ENDED")}
        if (row["status"], target) not in allowed:
            raise DomainError("INVALID_STATE_TRANSITION", details={"from": row["status"], "to": target})
        locked = {k for k, v in terms.items() if row[k] != v} | ({"name"} if row["name"] != name else set())
        if row["status"] == "ENDED" and (locked or valid_to != row["valid_to"]):
            raise DomainError("INVALID_STATE_TRANSITION", "An ended scheme cannot be edited.")
        if row["status"] == "ACTIVE" and locked:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input." + k, "LOCKED_WHILE_ACTIVE", "The terms of an active scheme cannot change; end it and create a new one.") for k in sorted(locked)])
    if target == "ACTIVE":
        if valid_to is not None and valid_to <= now and (row is None or row["status"] != "ACTIVE" or valid_to != row["valid_to"]):
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.validTo", "ALREADY_ENDED", "An active scheme must end in the future.")])
        clash = (await conn.execute(select(S.c.code, S.c.id).where(and_(
            S.c.product_id == product_id, S.c.status == "ACTIVE", *( [S.c.id != row["id"]] if row else []),
            or_(S.c.warehouse_id.is_(None), S.c.warehouse_id == warehouse_id) if warehouse_id else True,
            or_(S.c.valid_to.is_(None), S.c.valid_to > valid_from),
            *( [S.c.valid_from < valid_to] if valid_to else []))))).mappings().first()
        if clash:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.status", "SCHEME_OVERLAP", f"Scheme {clash['code']} already applies to this product in the same period (schemes do not stack).")])
    values = {**terms, "name": name, "valid_to": valid_to, "status": target}
    if row is None:
        try:
            sid = (await conn.execute(insert(S).values(code=code, created_by=p.user_id, **values).returning(S.c.id))).scalar_one()
        except IntegrityError as exc:
            raise _dupe("input.code", "A scheme with this code") from exc
        await write_audit(conn, ctx, action="scheme.create", entity_type="trade_scheme", entity_id=sid, warehouse_id=warehouse_id, after={"code": code, **values})
        return to_gql((await conn.execute(select(S).where(S.c.id == sid))).mappings().one())
    diff = {k: v for k, v in values.items() if row[k] != v}
    if diff:
        await conn.execute(update(S).where(S.c.id == row["id"]).values(**diff))
        await write_audit(conn, ctx, action="scheme.update", entity_type="trade_scheme", entity_id=row["id"], warehouse_id=warehouse_id or row["warehouse_id"],
                          before={k: row[k] for k in diff}, after=diff)
    return to_gql((await conn.execute(select(S).where(S.c.id == row["id"]))).mappings().one())


async def list_schemes(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, conn, f = ctx.principal, ctx.tx, filter or {}
    q = select(S)
    if p.role == "SHOPKEEPER":
        shop = await _shopper_gate(conn, p)
        now = _now()
        home = shop["home_warehouse_id"]
        q = q.where(and_(S.c.status == "ACTIVE", S.c.valid_from <= now, or_(S.c.valid_to.is_(None), S.c.valid_to > now),
                         or_(S.c.warehouse_id.is_(None), S.c.warehouse_id == home) if home else S.c.warehouse_id.is_(None)))
    else:
        if p.warehouse_ids is not None:
            q = q.where(or_(S.c.warehouse_id.is_(None), S.c.warehouse_id.in_(list(p.warehouse_ids)) if p.warehouse_ids else False))
        if f.get("statuses"):
            q = q.where(S.c.status.in_(f["statuses"]))
        if f.get("warehouseId"):
            w = parse_uuid(f["warehouseId"], "filter.warehouseId")
            if not p.can_see_warehouse(w):
                raise DomainError("NOT_FOUND")
            q = q.where(S.c.warehouse_id == w)
    if f.get("ids"):
        q = q.where(S.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if f.get("productId"):
        q = q.where(S.c.product_id == parse_uuid(f["productId"], "filter.productId"))
    term = search_term(f)
    if term:
        like = like_pattern(term)
        q = q.where(or_(func.lower(S.c.name).like(like, escape="\\"), func.lower(S.c.code).like(like, escape="\\")))
    return await paginate(conn, q, [S.c.code, S.c.id], to_gql, first=first, after=after)


# ============================================================================================================== favourites
async def set_favourite(ctx: RequestContext, *, productId: str, favourite: bool) -> bool:
    p, conn, F = ctx.principal, ctx.tx, T.favourite_products
    shop = await _shopper_gate(conn, p)
    pid = parse_uuid(productId, "productId")
    if favourite:
        status = (await conn.execute(select(P.c.status).where(P.c.id == pid))).scalar_one_or_none()
        if status != "ACTIVE":
            raise DomainError("NOT_FOUND")
        count = (await conn.execute(select(func.count()).select_from(F).where(F.c.shop_id == shop["id"]))).scalar_one()
        if count >= MAX_FAVOURITES:
            already = (await conn.execute(select(F.c.product_id).where(and_(F.c.shop_id == shop["id"], F.c.product_id == pid)))).first()
            if not already:
                raise DomainError("VALIDATION_FAILED", fields=[field_error("productId", "LIMIT", f"You can keep at most {MAX_FAVOURITES} favourites.")])
        await conn.execute(pg_insert(F).values(shop_id=shop["id"], product_id=pid).on_conflict_do_nothing())
    else:
        await conn.execute(delete(F).where(and_(F.c.shop_id == shop["id"], F.c.product_id == pid)))
    return bool(favourite)


async def list_favourites(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    shop = await _shopper_gate(conn, p)
    F = T.favourite_products
    q = select(P).where(and_(P.c.status == "ACTIVE", exists().where(and_(F.c.shop_id == shop["id"], F.c.product_id == P.c.id))))
    q = _product_filters(q, filter or {}, staff=False)
    return await paginate(conn, q, [P.c.name, P.c.id], to_gql, first=first, after=after)


# ================================================================================================================== public
def _public_row(row: Any) -> dict[str, Any]:
    rec = to_gql(row)
    if rec.get("gstRate") is not None:
        rec["gstRate"] = f"{Decimal(rec['gstRate']).normalize():f}%"
    if rec.get("mrp") is not None:
        rec["mrp"] = f"{Decimal(rec['mrp']):.2f}"
    return rec


async def public_catalogue(ctx: RequestContext, *, search: str | None, first: int | None, after: str | None) -> dict[str, Any]:
    """Public product information only: no price, no stock, no clinical advice, and only ACTIVE products (FR-PUB-02)."""
    conn = ctx.tx
    M, B, C, TR = T.manufacturers, T.brands, T.categories, T.tax_rates
    q = (select(P.c.id, P.c.name, P.c.generic_name, P.c.pack_label, P.c.hsn_code, TR.c.rate.label("gst_rate"),
                P.c.mrp, P.c.drug_schedule, P.c.requires_cold_chain,
                M.c.name.label("manufacturer_name"), B.c.name.label("brand_name"), C.c.name.label("category_name"))
         .select_from(P.join(M, M.c.id == P.c.manufacturer_id).outerjoin(B, B.c.id == P.c.brand_id)
                      .join(C, C.c.id == P.c.category_id).join(TR, TR.c.id == P.c.tax_rate_id))
         .where(and_(P.c.status == "ACTIVE", M.c.status == "ACTIVE", C.c.status == "ACTIVE")))
    term = search_term({"search": search})
    if term:
        like = like_pattern(term)
        q = q.where(or_(func.lower(P.c.name).like(like, escape="\\"), func.lower(func.coalesce(P.c.generic_name, "")).like(like, escape="\\"),
                        func.lower(M.c.name).like(like, escape="\\"), func.lower(func.coalesce(B.c.name, "")).like(like, escape="\\")))
    page = await paginate(conn, q, [P.c.name, P.c.id], _public_row, first=first, after=after)
    page.pop("totalCount", None)
    return page

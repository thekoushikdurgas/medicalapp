import re
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import Role, require_roles
from app.db.models import Category, Manufacturer, Product, TaxConfiguration
from app.services.auth_service import record_audit_event

HSN_PATTERN = re.compile(r"^[A-Za-z0-9]{4,12}$")


class CatalogError(Exception):
    """Domain error for catalogue management and search."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class BulkProductRow:
    name: str
    pack_size: str
    sku_code: str | None = None
    barcode: str | None = None
    composition: str | None = None
    manufacturer: str | None = None
    category: str | None = None
    dosage_form: str | None = None
    unit_of_measure: str | None = None
    hsn_code: str | None = None
    default_mrp: Decimal | None = None
    default_trade_rate: Decimal | None = None
    cgst_rate: Decimal | None = None
    sgst_rate: Decimal | None = None
    igst_rate: Decimal | None = None
    schedule_classification: str | None = None
    is_cold_chain: bool = False
    is_returnable: bool = True
    min_order_qty: int = 1
    order_multiple: int = 1
    low_stock_threshold: int | None = None
    display_priority: int = 100


@dataclass(frozen=True)
class BulkImportRowError:
    row_number: int
    code: str
    message: str


@dataclass(frozen=True)
class BulkImportResult:
    created_count: int
    skipped_count: int
    errors: list[BulkImportRowError]
    products: list[Product]


@dataclass(frozen=True)
class ProductPage:
    items: list[Product]
    total_count: int
    page: int
    per_page: int
    has_next_page: bool


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


def _normalize_optional(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def _validate_product_fields(
    *,
    name: str,
    pack_size: str,
    hsn_code: str | None,
    default_mrp: Decimal | None,
    default_trade_rate: Decimal | None,
    cgst_rate: Decimal | None,
    sgst_rate: Decimal | None,
    igst_rate: Decimal | None,
    min_order_qty: int,
    order_multiple: int,
    low_stock_threshold: int | None,
) -> None:
    if not name or not name.strip():
        raise CatalogError("VALIDATION_ERROR", "Product name is required")
    if not pack_size or not pack_size.strip():
        raise CatalogError("VALIDATION_ERROR", "Pack size is required")
    if min_order_qty < 1 or order_multiple < 1:
        raise CatalogError(
            "VALIDATION_ERROR", "min_order_qty and order_multiple must be positive integers"
        )
    if low_stock_threshold is not None and low_stock_threshold < 0:
        raise CatalogError("VALIDATION_ERROR", "low_stock_threshold cannot be negative")
    if hsn_code and not HSN_PATTERN.match(hsn_code.strip()):
        raise CatalogError("VALIDATION_ERROR", "Invalid HSN code format")
    for label, amount in (
        ("default_mrp", default_mrp),
        ("default_trade_rate", default_trade_rate),
    ):
        if amount is not None and amount < Decimal(0):
            raise CatalogError("VALIDATION_ERROR", f"{label} cannot be negative")
    for label, rate in (
        ("cgst_rate", cgst_rate),
        ("sgst_rate", sgst_rate),
        ("igst_rate", igst_rate),
    ):
        if rate is not None and (rate < Decimal(0) or rate > Decimal(100)):
            raise CatalogError("VALIDATION_ERROR", f"{label} must be between 0 and 100")


async def _ensure_no_duplicate_product(
    db: AsyncSession,
    *,
    name: str,
    pack_size: str,
    sku_code: str | None,
    exclude_product_id: UUID | None = None,
) -> None:
    conditions = [
        (func.lower(Product.name) == name.strip().lower())
        & (func.lower(Product.pack_size) == pack_size.strip().lower())
    ]
    if sku_code:
        conditions.append(func.lower(Product.sku_code) == sku_code.strip().lower())

    stmt = select(Product).where(Product.deleted_at.is_(None), or_(*conditions))
    if exclude_product_id is not None:
        stmt = stmt.where(Product.id != exclude_product_id)

    existing = (await db.execute(stmt)).scalar_one_or_none()
    if existing is not None:
        raise CatalogError(
            "CONFLICT",
            "A product with the same name/pack_size or SKU/barcode already exists",
        )


async def _validate_optional_refs(
    db: AsyncSession,
    *,
    manufacturer_id: UUID | None,
    category_id: UUID | None,
    tax_configuration_id: UUID | None,
) -> None:
    if manufacturer_id is not None:
        m = (
            await db.execute(
                select(Manufacturer).where(
                    Manufacturer.id == manufacturer_id, Manufacturer.deleted_at.is_(None)
                )
            )
        ).scalar_one_or_none()
        if m is None:
            raise CatalogError("NOT_FOUND", "Manufacturer not found")
    if category_id is not None:
        c = (
            await db.execute(
                select(Category).where(Category.id == category_id, Category.deleted_at.is_(None))
            )
        ).scalar_one_or_none()
        if c is None:
            raise CatalogError("NOT_FOUND", "Category not found")
    if tax_configuration_id is not None:
        t = (
            await db.execute(
                select(TaxConfiguration).where(
                    TaxConfiguration.id == tax_configuration_id,
                    TaxConfiguration.is_active.is_(True),
                )
            )
        ).scalar_one_or_none()
        if t is None:
            raise CatalogError("NOT_FOUND", "Active tax configuration not found")


async def create_product(
    db: AsyncSession,
    *,
    actor,
    name: str,
    pack_size: str,
    sku_code: str | None = None,
    barcode: str | None = None,
    composition: str | None = None,
    manufacturer: str | None = None,
    manufacturer_id: UUID | None = None,
    category: str | None = None,
    category_id: UUID | None = None,
    tax_configuration_id: UUID | None = None,
    dosage_form: str | None = None,
    unit_of_measure: str | None = None,
    hsn_code: str | None = None,
    default_mrp: Decimal | None = None,
    default_trade_rate: Decimal | None = None,
    cgst_rate: Decimal | None = None,
    sgst_rate: Decimal | None = None,
    igst_rate: Decimal | None = None,
    schedule_classification: str | None = None,
    is_cold_chain: bool = False,
    is_returnable: bool = True,
    min_order_qty: int = 1,
    order_multiple: int = 1,
    low_stock_threshold: int | None = None,
    display_priority: int = 100,
    ip_address: str | None = None,
) -> Product:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    resolved_sku = _normalize_optional(sku_code) or _normalize_optional(barcode)
    if resolved_sku:
        resolved_sku = resolved_sku.upper()
    clean_hsn = _normalize_optional(hsn_code)

    _validate_product_fields(
        name=name,
        pack_size=pack_size,
        hsn_code=clean_hsn,
        default_mrp=default_mrp,
        default_trade_rate=default_trade_rate,
        cgst_rate=cgst_rate,
        sgst_rate=sgst_rate,
        igst_rate=igst_rate,
        min_order_qty=min_order_qty,
        order_multiple=order_multiple,
        low_stock_threshold=low_stock_threshold,
    )
    await _validate_optional_refs(
        db,
        manufacturer_id=manufacturer_id,
        category_id=category_id,
        tax_configuration_id=tax_configuration_id,
    )
    await _ensure_no_duplicate_product(
        db, name=name, pack_size=pack_size, sku_code=resolved_sku
    )

    product = Product(
        sku_code=resolved_sku,
        name=name.strip(),
        pack_size=pack_size.strip(),
        composition=_normalize_optional(composition),
        manufacturer=_normalize_optional(manufacturer),
        manufacturer_id=manufacturer_id,
        category=_normalize_optional(category),
        category_id=category_id,
        tax_configuration_id=tax_configuration_id,
        dosage_form=_normalize_optional(dosage_form),
        unit_of_measure=_normalize_optional(unit_of_measure),
        hsn_code=clean_hsn,
        default_mrp=default_mrp,
        default_trade_rate=default_trade_rate,
        cgst_rate=cgst_rate,
        sgst_rate=sgst_rate,
        igst_rate=igst_rate,
        schedule_classification=_normalize_optional(schedule_classification),
        is_cold_chain=is_cold_chain,
        is_returnable=is_returnable,
        min_order_qty=min_order_qty,
        order_multiple=order_multiple,
        low_stock_threshold=low_stock_threshold,
        display_priority=display_priority,
        is_active=True,
    )
    db.add(product)
    await db.flush()
    await record_audit_event(
        db,
        action="catalog.product_created",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="product",
        entity_id=str(product.id),
        metadata={"name": product.name, "pack_size": product.pack_size, "sku_code": product.sku_code},
        ip_address=ip_address,
    )
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise CatalogError("CONFLICT", "Product with duplicate SKU or details already exists")
    return product


async def update_product(
    db: AsyncSession,
    *,
    actor,
    product_id: UUID,
    name: str | None = None,
    pack_size: str | None = None,
    sku_code: str | None = None,
    composition: str | None = None,
    manufacturer: str | None = None,
    manufacturer_id: UUID | None = None,
    category: str | None = None,
    category_id: UUID | None = None,
    tax_configuration_id: UUID | None = None,
    dosage_form: str | None = None,
    unit_of_measure: str | None = None,
    hsn_code: str | None = None,
    default_mrp: Decimal | None = None,
    default_trade_rate: Decimal | None = None,
    cgst_rate: Decimal | None = None,
    sgst_rate: Decimal | None = None,
    igst_rate: Decimal | None = None,
    schedule_classification: str | None = None,
    is_cold_chain: bool | None = None,
    is_returnable: bool | None = None,
    min_order_qty: int | None = None,
    order_multiple: int | None = None,
    low_stock_threshold: int | None = None,
    display_priority: int | None = None,
    is_active: bool | None = None,
    ip_address: str | None = None,
) -> Product:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    product = (
        await db.execute(
            select(Product).where(Product.id == product_id, Product.deleted_at.is_(None))
        )
    ).scalar_one_or_none()
    if product is None:
        raise CatalogError("NOT_FOUND", "Product not found")

    next_name = name.strip() if name is not None else product.name
    next_pack = pack_size.strip() if pack_size is not None else product.pack_size
    next_sku = (
        (sku_code.strip().upper() if sku_code.strip() else None)
        if sku_code is not None
        else product.sku_code
    )
    next_hsn = _normalize_optional(hsn_code) if hsn_code is not None else product.hsn_code
    next_mrp = default_mrp if default_mrp is not None else product.default_mrp
    next_trade = (
        default_trade_rate if default_trade_rate is not None else product.default_trade_rate
    )
    next_cgst = cgst_rate if cgst_rate is not None else product.cgst_rate
    next_sgst = sgst_rate if sgst_rate is not None else product.sgst_rate
    next_igst = igst_rate if igst_rate is not None else product.igst_rate
    next_moq = min_order_qty if min_order_qty is not None else product.min_order_qty
    next_mult = order_multiple if order_multiple is not None else product.order_multiple
    next_low = (
        low_stock_threshold if low_stock_threshold is not None else product.low_stock_threshold
    )

    _validate_product_fields(
        name=next_name,
        pack_size=next_pack,
        hsn_code=next_hsn,
        default_mrp=next_mrp,
        default_trade_rate=next_trade,
        cgst_rate=next_cgst,
        sgst_rate=next_sgst,
        igst_rate=next_igst,
        min_order_qty=next_moq,
        order_multiple=next_mult,
        low_stock_threshold=next_low,
    )
    await _validate_optional_refs(
        db,
        manufacturer_id=manufacturer_id,
        category_id=category_id,
        tax_configuration_id=tax_configuration_id,
    )
    await _ensure_no_duplicate_product(
        db,
        name=next_name,
        pack_size=next_pack,
        sku_code=next_sku,
        exclude_product_id=product.id,
    )

    product.name = next_name
    product.pack_size = next_pack
    product.sku_code = next_sku
    product.hsn_code = next_hsn
    product.default_mrp = next_mrp
    product.default_trade_rate = next_trade
    product.cgst_rate = next_cgst
    product.sgst_rate = next_sgst
    product.igst_rate = next_igst
    product.min_order_qty = next_moq
    product.order_multiple = next_mult
    product.low_stock_threshold = next_low
    if composition is not None:
        product.composition = _normalize_optional(composition)
    if manufacturer is not None:
        product.manufacturer = _normalize_optional(manufacturer)
    if manufacturer_id is not None:
        product.manufacturer_id = manufacturer_id
    if category is not None:
        product.category = _normalize_optional(category)
    if category_id is not None:
        product.category_id = category_id
    if tax_configuration_id is not None:
        product.tax_configuration_id = tax_configuration_id
    if dosage_form is not None:
        product.dosage_form = _normalize_optional(dosage_form)
    if unit_of_measure is not None:
        product.unit_of_measure = _normalize_optional(unit_of_measure)
    if schedule_classification is not None:
        product.schedule_classification = _normalize_optional(schedule_classification)
    if is_cold_chain is not None:
        product.is_cold_chain = is_cold_chain
    if is_returnable is not None:
        product.is_returnable = is_returnable
    if display_priority is not None:
        product.display_priority = display_priority
    if is_active is not None:
        product.is_active = is_active

    await record_audit_event(
        db,
        action="catalog.product_updated",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="product",
        entity_id=str(product.id),
        metadata={"name": product.name, "is_active": product.is_active},
        ip_address=ip_address,
    )
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise CatalogError("CONFLICT", "Product update violates uniqueness constraint")
    return product


async def deactivate_product(
    db: AsyncSession,
    *,
    actor,
    product_id: UUID,
    reason: str | None = None,
    ip_address: str | None = None,
) -> Product:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    product = (
        await db.execute(
            select(Product).where(Product.id == product_id, Product.deleted_at.is_(None))
        )
    ).scalar_one_or_none()
    if product is None:
        raise CatalogError("NOT_FOUND", "Product not found")

    product.is_active = False
    product.deleted_at = datetime.now(UTC)
    await record_audit_event(
        db,
        action="catalog.product_deactivated",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="product",
        entity_id=str(product.id),
        metadata={"reason": _normalize_optional(reason)},
        ip_address=ip_address,
    )
    await db.commit()
    return product


async def get_product(
    db: AsyncSession,
    *,
    actor,
    product_id: UUID,
    include_inactive: bool = False,
) -> Product:
    require_roles(
        actor,
        Role.SUPER_ADMIN,
        Role.ADMIN,
        Role.WAREHOUSE,
        Role.DELIVERY,
        Role.SHOPKEEPER,
    )
    role_val = _actor_role(actor)
    can_view_inactive = role_val in {Role.SUPER_ADMIN.value, Role.ADMIN.value, Role.WAREHOUSE.value}
    stmt = select(Product).where(Product.id == product_id, Product.deleted_at.is_(None))
    if not (include_inactive and can_view_inactive):
        stmt = stmt.where(Product.is_active.is_(True))
    product = (await db.execute(stmt)).scalar_one_or_none()
    if product is None:
        raise CatalogError("NOT_FOUND", "Product not found")
    return product


def validate_bulk_import_rows(rows: list[BulkProductRow]) -> list[BulkImportRowError]:
    errors: list[BulkImportRowError] = []
    seen_name_pack: set[tuple[str, str]] = set()
    seen_skus: set[str] = set()

    for idx, row in enumerate(rows, start=1):
        resolved_sku = _normalize_optional(row.sku_code) or _normalize_optional(row.barcode)
        try:
            _validate_product_fields(
                name=row.name,
                pack_size=row.pack_size,
                hsn_code=row.hsn_code,
                default_mrp=row.default_mrp,
                default_trade_rate=row.default_trade_rate,
                cgst_rate=row.cgst_rate,
                sgst_rate=row.sgst_rate,
                igst_rate=row.igst_rate,
                min_order_qty=row.min_order_qty,
                order_multiple=row.order_multiple,
                low_stock_threshold=row.low_stock_threshold,
            )
        except CatalogError as exc:
            errors.append(BulkImportRowError(idx, exc.code, exc.message))
            continue

        key = (row.name.strip().lower(), row.pack_size.strip().lower())
        if key in seen_name_pack:
            errors.append(
                BulkImportRowError(
                    idx,
                    "DUPLICATE_IN_BATCH",
                    f"Duplicate product '{row.name.strip()}' ({row.pack_size.strip()}) in import",
                )
            )
            continue
        seen_name_pack.add(key)

        if resolved_sku:
            sku_norm = resolved_sku.upper()
            if sku_norm in seen_skus:
                errors.append(
                    BulkImportRowError(
                        idx,
                        "DUPLICATE_IN_BATCH",
                        f"Duplicate SKU/barcode '{sku_norm}' in import",
                    )
                )
                continue
            seen_skus.add(sku_norm)

    return errors


async def bulk_import_products(
    db: AsyncSession,
    *,
    actor,
    rows: list[BulkProductRow],
    skip_existing: bool = True,
    ip_address: str | None = None,
) -> BulkImportResult:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if not rows:
        raise CatalogError("VALIDATION_ERROR", "Bulk import requires at least one product row")

    row_errors = validate_bulk_import_rows(rows)
    invalid_rows = {err.row_number for err in row_errors}
    created: list[Product] = []
    skipped = 0

    for idx, row in enumerate(rows, start=1):
        if idx in invalid_rows:
            continue
        resolved_sku = _normalize_optional(row.sku_code) or _normalize_optional(row.barcode)
        if resolved_sku:
            resolved_sku = resolved_sku.upper()
        try:
            await _ensure_no_duplicate_product(
                db, name=row.name, pack_size=row.pack_size, sku_code=resolved_sku
            )
        except CatalogError as exc:
            if skip_existing:
                skipped += 1
                row_errors.append(BulkImportRowError(idx, exc.code, exc.message))
                continue
            await db.rollback()
            raise

        product = Product(
            sku_code=resolved_sku,
            name=row.name.strip(),
            pack_size=row.pack_size.strip(),
            composition=_normalize_optional(row.composition),
            manufacturer=_normalize_optional(row.manufacturer),
            category=_normalize_optional(row.category),
            dosage_form=_normalize_optional(row.dosage_form),
            unit_of_measure=_normalize_optional(row.unit_of_measure),
            hsn_code=_normalize_optional(row.hsn_code),
            default_mrp=row.default_mrp,
            default_trade_rate=row.default_trade_rate,
            cgst_rate=row.cgst_rate,
            sgst_rate=row.sgst_rate,
            igst_rate=row.igst_rate,
            schedule_classification=_normalize_optional(row.schedule_classification),
            is_cold_chain=row.is_cold_chain,
            is_returnable=row.is_returnable,
            min_order_qty=row.min_order_qty,
            order_multiple=row.order_multiple,
            low_stock_threshold=row.low_stock_threshold,
            display_priority=row.display_priority,
            is_active=True,
        )
        db.add(product)
        created.append(product)

    await db.flush()
    await record_audit_event(
        db,
        action="catalog.bulk_imported",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="product",
        entity_id="bulk",
        metadata={
            "created_count": len(created),
            "skipped_count": skipped,
            "error_count": len(row_errors),
        },
        ip_address=ip_address,
    )
    await db.commit()
    return BulkImportResult(
        created_count=len(created),
        skipped_count=skipped,
        errors=row_errors,
        products=created,
    )


async def search_products(
    db: AsyncSession,
    *,
    actor,
    search: str | None = None,
    barcode: str | None = None,
    category: str | None = None,
    category_id: UUID | None = None,
    manufacturer: str | None = None,
    manufacturer_id: UUID | None = None,
    hsn_code: str | None = None,
    is_cold_chain: bool | None = None,
    schedule_classification: str | None = None,
    include_inactive: bool = False,
    sort_by: str = "priority",
    page: int = 1,
    per_page: int = 20,
) -> ProductPage:
    require_roles(
        actor,
        Role.SUPER_ADMIN,
        Role.ADMIN,
        Role.WAREHOUSE,
        Role.DELIVERY,
        Role.SHOPKEEPER,
    )
    if page < 1 or per_page < 1 or per_page > 100:
        raise CatalogError("VALIDATION_ERROR", "Pagination requires page >= 1 and 1 <= per_page <= 100")

    role_val = _actor_role(actor)
    can_view_inactive = role_val in {Role.SUPER_ADMIN.value, Role.ADMIN.value, Role.WAREHOUSE.value}
    filters = [Product.deleted_at.is_(None)]
    if not (include_inactive and can_view_inactive):
        filters.append(Product.is_active.is_(True))

    if search and search.strip():
        term = f"%{search.strip()}%"
        filters.append(
            or_(
                Product.name.ilike(term),
                Product.composition.ilike(term),
                Product.manufacturer.ilike(term),
                Product.category.ilike(term),
                Product.sku_code.ilike(term),
                Product.hsn_code.ilike(term),
            )
        )
    if barcode and barcode.strip():
        filters.append(func.lower(Product.sku_code) == barcode.strip().lower())
    if category and category.strip():
        filters.append(func.lower(Product.category) == category.strip().lower())
    if category_id is not None:
        filters.append(Product.category_id == category_id)
    if manufacturer and manufacturer.strip():
        filters.append(func.lower(Product.manufacturer) == manufacturer.strip().lower())
    if manufacturer_id is not None:
        filters.append(Product.manufacturer_id == manufacturer_id)
    if hsn_code and hsn_code.strip():
        filters.append(Product.hsn_code == hsn_code.strip())
    if is_cold_chain is not None:
        filters.append(Product.is_cold_chain.is_(is_cold_chain))
    if schedule_classification and schedule_classification.strip():
        filters.append(Product.schedule_classification == schedule_classification.strip())

    order_clauses = {
        "priority": (Product.display_priority.asc(), Product.name.asc()),
        "name_asc": (Product.name.asc(),),
        "name_desc": (Product.name.desc(),),
        "mrp_asc": (Product.default_mrp.asc(), Product.name.asc()),
        "mrp_desc": (Product.default_mrp.desc(), Product.name.asc()),
        "newest": (Product.created_at.desc(), Product.name.asc()),
    }.get(sort_by)
    if order_clauses is None:
        raise CatalogError("VALIDATION_ERROR", f"Unsupported sort_by option: {sort_by}")

    count_stmt = select(func.count(Product.id)).where(*filters)
    total_count = int((await db.execute(count_stmt)).scalar_one() or 0)

    items_stmt = (
        select(Product)
        .where(*filters)
        .order_by(*order_clauses)
        .offset((page - 1) * per_page)
        .limit(per_page)
    )
    items = list((await db.execute(items_stmt)).scalars().all())
    return ProductPage(
        items=items,
        total_count=total_count,
        page=page,
        per_page=per_page,
        has_next_page=(page * per_page) < total_count,
    )

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import PermissionDeniedError, Role, require_roles
from app.db.models import PriceList, Product, Scheme, SchemeType, TaxConfiguration
from app.services.auth_service import record_audit_event
from app.utils.gst import money

ZERO = Decimal("0.00")
HUNDRED = Decimal(100)


class PricingError(Exception):
    """Domain error for pricing configuration and tax math."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class TaxRateSet:
    cgst_pct: Decimal
    sgst_pct: Decimal
    igst_pct: Decimal
    cess_pct: Decimal = ZERO


@dataclass(frozen=True)
class SchemeApplication:
    scheme_id: UUID | None
    scheme_code: str | None
    free_qty: int
    extra_discount_pct: Decimal


@dataclass(frozen=True)
class LinePricingBreakdown:
    quantity: int
    free_qty: int
    wholesale_selling_price: Decimal
    chemist_visible_price: Decimal
    mrp: Decimal | None
    gross_amount: Decimal
    dis1_pct: Decimal
    dis1_amount: Decimal
    dis2_pct: Decimal
    dis2_amount: Decimal
    total_discount: Decimal
    taxable_value: Decimal
    cgst_pct: Decimal
    cgst_amount: Decimal
    sgst_pct: Decimal
    sgst_amount: Decimal
    igst_pct: Decimal
    igst_amount: Decimal
    cess_pct: Decimal
    cess_amount: Decimal
    total_tax: Decimal
    line_total: Decimal
    currency: str
    supplier_purchase_cost: Decimal | None
    internal_landed_cost: Decimal | None
    margin_amount: Decimal | None
    margin_pct: Decimal | None


@dataclass(frozen=True)
class ChemistPricingView:
    product_id: UUID
    quantity: int
    free_qty: int
    chemist_visible_price: Decimal
    mrp: Decimal | None
    gross_amount: Decimal
    dis1_pct: Decimal
    dis1_amount: Decimal
    dis2_pct: Decimal
    dis2_amount: Decimal
    total_discount: Decimal
    taxable_value: Decimal
    cgst_pct: Decimal
    cgst_amount: Decimal
    sgst_pct: Decimal
    sgst_amount: Decimal
    igst_pct: Decimal
    igst_amount: Decimal
    cess_pct: Decimal
    cess_amount: Decimal
    total_tax: Decimal
    line_total: Decimal
    currency: str


@dataclass(frozen=True)
class StaffPricingView:
    product_id: UUID
    quantity: int
    free_qty: int
    supplier_purchase_cost: Decimal | None
    internal_landed_cost: Decimal | None
    wholesale_selling_price: Decimal
    chemist_visible_price: Decimal
    mrp: Decimal | None
    gross_amount: Decimal
    dis1_pct: Decimal
    dis1_amount: Decimal
    dis2_pct: Decimal
    dis2_amount: Decimal
    total_discount: Decimal
    taxable_value: Decimal
    cgst_pct: Decimal
    cgst_amount: Decimal
    sgst_pct: Decimal
    sgst_amount: Decimal
    igst_pct: Decimal
    igst_amount: Decimal
    cess_pct: Decimal
    cess_amount: Decimal
    total_tax: Decimal
    line_total: Decimal
    margin_amount: Decimal | None
    margin_pct: Decimal | None
    currency: str


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


def _validate_percentage(label: str, value: Decimal) -> None:
    if value < ZERO or value > HUNDRED:
        raise PricingError("VALIDATION_ERROR", f"{label} must be between 0 and 100")


def _validate_non_negative(label: str, value: Decimal) -> None:
    if value < ZERO:
        raise PricingError("VALIDATION_ERROR", f"{label} cannot be negative")


def evaluate_scheme(
    *,
    quantity: int,
    scheme: Scheme | None,
    base_dis2_pct: Decimal = ZERO,
    pricing_date: date | None = None,
) -> SchemeApplication:
    if quantity <= 0:
        raise PricingError("VALIDATION_ERROR", "Quantity must be positive")
    if scheme is None or not scheme.is_active:
        return SchemeApplication(None, None, 0, ZERO)
    current_date = pricing_date or date.today()
    if not (scheme.valid_from <= current_date <= scheme.valid_to):
        return SchemeApplication(None, None, 0, ZERO)
    if quantity < scheme.min_qty:
        return SchemeApplication(None, None, 0, ZERO)

    free_qty = 0
    extra_dis = ZERO
    if scheme.scheme_type in {SchemeType.BONUS_QTY, SchemeType.COMBINED} and scheme.free_qty > 0:
        free_qty = (quantity // scheme.min_qty) * scheme.free_qty
    if (
        scheme.scheme_type in {SchemeType.PERCENT_DISCOUNT, SchemeType.COMBINED}
        and scheme.extra_discount_pct > ZERO
    ):
        if scheme.is_stackable:
            extra_dis = scheme.extra_discount_pct
        elif scheme.extra_discount_pct > base_dis2_pct:
            extra_dis = scheme.extra_discount_pct - base_dis2_pct
    return SchemeApplication(scheme.id, scheme.code, free_qty, extra_dis)


def calculate_pricing_breakdown(
    *,
    quantity: int,
    wholesale_selling_price: Decimal,
    tax_rates: TaxRateSet,
    dis1_pct: Decimal = ZERO,
    dis2_pct: Decimal = ZERO,
    scheme_free_qty: int = 0,
    mrp: Decimal | None = None,
    supplier_purchase_cost: Decimal | None = None,
    internal_landed_cost: Decimal | None = None,
    is_inter_state: bool = False,
    is_tax_inclusive: bool = False,
    currency: str = "INR",
) -> LinePricingBreakdown:
    """Compute exact Decimal pricing, sequential DIS1+DIS2 discounts, GST, and staff margin."""
    if quantity <= 0:
        raise PricingError("VALIDATION_ERROR", "Quantity must be positive")
    if scheme_free_qty < 0:
        raise PricingError("VALIDATION_ERROR", "Free quantity cannot be negative")
    _validate_non_negative("wholesale_selling_price", wholesale_selling_price)
    if mrp is not None:
        _validate_non_negative("mrp", mrp)
    if supplier_purchase_cost is not None:
        _validate_non_negative("supplier_purchase_cost", supplier_purchase_cost)
    if internal_landed_cost is not None:
        _validate_non_negative("internal_landed_cost", internal_landed_cost)

    for label, pct in (
        ("dis1_pct", dis1_pct),
        ("dis2_pct", dis2_pct),
        ("cgst_pct", tax_rates.cgst_pct),
        ("sgst_pct", tax_rates.sgst_pct),
        ("igst_pct", tax_rates.igst_pct),
        ("cess_pct", tax_rates.cess_pct),
    ):
        _validate_percentage(label, pct)

    active_cgst_pct = ZERO if is_inter_state else tax_rates.cgst_pct
    active_sgst_pct = ZERO if is_inter_state else tax_rates.sgst_pct
    active_igst_pct = tax_rates.igst_pct if is_inter_state else ZERO
    active_cess_pct = tax_rates.cess_pct

    gross = money(Decimal(quantity) * wholesale_selling_price)
    dis1_amount = money(gross * dis1_pct / HUNDRED)
    after_dis1 = money(gross - dis1_amount)
    dis2_amount = money(after_dis1 * dis2_pct / HUNDRED)
    total_discount = money(dis1_amount + dis2_amount)
    discounted_amount = money(gross - total_discount)

    total_tax_pct = active_cgst_pct + active_sgst_pct + active_igst_pct + active_cess_pct
    if is_tax_inclusive and total_tax_pct > ZERO:
        taxable_value = money(discounted_amount / (Decimal(1) + total_tax_pct / HUNDRED))
    else:
        taxable_value = discounted_amount

    cgst_amount = money(taxable_value * active_cgst_pct / HUNDRED)
    sgst_amount = money(taxable_value * active_sgst_pct / HUNDRED)
    igst_amount = money(taxable_value * active_igst_pct / HUNDRED)
    cess_amount = money(taxable_value * active_cess_pct / HUNDRED)
    total_tax = money(cgst_amount + sgst_amount + igst_amount + cess_amount)
    line_total = money(taxable_value + total_tax)
    chemist_visible_price = wholesale_selling_price

    cost_basis = (
        internal_landed_cost if internal_landed_cost is not None else supplier_purchase_cost
    )
    margin_amount: Decimal | None = None
    margin_pct: Decimal | None = None
    if cost_basis is not None:
        total_units = Decimal(quantity + scheme_free_qty)
        total_cost = money(total_units * cost_basis)
        margin_amount = money(taxable_value - total_cost)
        margin_pct = (
            money((margin_amount / taxable_value) * HUNDRED) if taxable_value > ZERO else ZERO
        )

    return LinePricingBreakdown(
        quantity=quantity,
        free_qty=scheme_free_qty,
        wholesale_selling_price=money(wholesale_selling_price),
        chemist_visible_price=money(chemist_visible_price),
        mrp=money(mrp) if mrp is not None else None,
        gross_amount=gross,
        dis1_pct=dis1_pct,
        dis1_amount=dis1_amount,
        dis2_pct=dis2_pct,
        dis2_amount=dis2_amount,
        total_discount=total_discount,
        taxable_value=taxable_value,
        cgst_pct=active_cgst_pct,
        cgst_amount=cgst_amount,
        sgst_pct=active_sgst_pct,
        sgst_amount=sgst_amount,
        igst_pct=active_igst_pct,
        igst_amount=igst_amount,
        cess_pct=active_cess_pct,
        cess_amount=cess_amount,
        total_tax=total_tax,
        line_total=line_total,
        currency=currency,
        supplier_purchase_cost=(
            money(supplier_purchase_cost) if supplier_purchase_cost is not None else None
        ),
        internal_landed_cost=(
            money(internal_landed_cost) if internal_landed_cost is not None else None
        ),
        margin_amount=margin_amount,
        margin_pct=margin_pct,
    )


def project_pricing_for_role(
    *,
    actor,
    product_id: UUID,
    breakdown: LinePricingBreakdown,
) -> ChemistPricingView | StaffPricingView:
    """Enforce role-safe projection: chemists never see cost or margin; staff see full view."""
    role_val = _actor_role(actor)
    if actor is None or role_val in {Role.DELIVERY.value, Role.SUPPLIER.value}:
        raise PermissionDeniedError("Insufficient permissions to view wholesale pricing")

    if role_val in {Role.SUPER_ADMIN.value, Role.ADMIN.value, Role.WAREHOUSE.value}:
        return StaffPricingView(
            product_id=product_id,
            quantity=breakdown.quantity,
            free_qty=breakdown.free_qty,
            supplier_purchase_cost=breakdown.supplier_purchase_cost,
            internal_landed_cost=breakdown.internal_landed_cost,
            wholesale_selling_price=breakdown.wholesale_selling_price,
            chemist_visible_price=breakdown.chemist_visible_price,
            mrp=breakdown.mrp,
            gross_amount=breakdown.gross_amount,
            dis1_pct=breakdown.dis1_pct,
            dis1_amount=breakdown.dis1_amount,
            dis2_pct=breakdown.dis2_pct,
            dis2_amount=breakdown.dis2_amount,
            total_discount=breakdown.total_discount,
            taxable_value=breakdown.taxable_value,
            cgst_pct=breakdown.cgst_pct,
            cgst_amount=breakdown.cgst_amount,
            sgst_pct=breakdown.sgst_pct,
            sgst_amount=breakdown.sgst_amount,
            igst_pct=breakdown.igst_pct,
            igst_amount=breakdown.igst_amount,
            cess_pct=breakdown.cess_pct,
            cess_amount=breakdown.cess_amount,
            total_tax=breakdown.total_tax,
            line_total=breakdown.line_total,
            margin_amount=breakdown.margin_amount,
            margin_pct=breakdown.margin_pct,
            currency=breakdown.currency,
        )

    if role_val == Role.SHOPKEEPER.value:
        return ChemistPricingView(
            product_id=product_id,
            quantity=breakdown.quantity,
            free_qty=breakdown.free_qty,
            chemist_visible_price=breakdown.chemist_visible_price,
            mrp=breakdown.mrp,
            gross_amount=breakdown.gross_amount,
            dis1_pct=breakdown.dis1_pct,
            dis1_amount=breakdown.dis1_amount,
            dis2_pct=breakdown.dis2_pct,
            dis2_amount=breakdown.dis2_amount,
            total_discount=breakdown.total_discount,
            taxable_value=breakdown.taxable_value,
            cgst_pct=breakdown.cgst_pct,
            cgst_amount=breakdown.cgst_amount,
            sgst_pct=breakdown.sgst_pct,
            sgst_amount=breakdown.sgst_amount,
            igst_pct=breakdown.igst_pct,
            igst_amount=breakdown.igst_amount,
            cess_pct=breakdown.cess_pct,
            cess_amount=breakdown.cess_amount,
            total_tax=breakdown.total_tax,
            line_total=breakdown.line_total,
            currency=breakdown.currency,
        )

    raise PermissionDeniedError("Insufficient permissions to view wholesale pricing")


def resolve_tax_rates(
    *,
    product: Product,
    tax_config: TaxConfiguration | None,
    pricing_date: date | None = None,
) -> TaxRateSet:
    current_date = pricing_date or date.today()
    if (
        tax_config is not None
        and tax_config.is_active
        and tax_config.effective_from <= current_date
        and (tax_config.effective_to is None or tax_config.effective_to >= current_date)
    ):
        return TaxRateSet(
            cgst_pct=tax_config.cgst_rate,
            sgst_pct=tax_config.sgst_rate,
            igst_pct=tax_config.igst_rate,
            cess_pct=tax_config.cess_rate,
        )

    if product.cgst_rate is not None or product.sgst_rate is not None or product.igst_rate is not None:
        cgst = product.cgst_rate if product.cgst_rate is not None else ZERO
        sgst = product.sgst_rate if product.sgst_rate is not None else ZERO
        igst = product.igst_rate if product.igst_rate is not None else (cgst + sgst)
        return TaxRateSet(cgst_pct=cgst, sgst_pct=sgst, igst_pct=igst, cess_pct=ZERO)

    raise PricingError(
        "TAX_CONFIG_MISSING",
        f"No effective TaxConfiguration or product tax rates configured for product {product.id}",
    )


async def resolve_product_pricing(
    db: AsyncSession,
    *,
    actor,
    product_id: UUID,
    quantity: int,
    shopkeeper_profile_id: UUID | None = None,
    customer_tier: str | None = None,
    supplier_purchase_cost: Decimal | None = None,
    internal_landed_cost: Decimal | None = None,
    is_inter_state: bool = False,
    pricing_date: date | None = None,
) -> ChemistPricingView | StaffPricingView:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE, Role.SHOPKEEPER)
    current_date = pricing_date or date.today()
    product = (
        await db.execute(
            select(Product).where(
                Product.id == product_id,
                Product.is_active.is_(True),
                Product.deleted_at.is_(None),
            )
        )
    ).scalar_one_or_none()
    if product is None:
        raise PricingError("NOT_FOUND", "Active product not found")

    price_stmt = (
        select(PriceList)
        .where(
            PriceList.product_id == product_id,
            PriceList.is_active.is_(True),
            PriceList.min_qty <= quantity,
            PriceList.effective_from <= current_date,
            or_(PriceList.effective_to.is_(None), PriceList.effective_to >= current_date),
        )
        .order_by(PriceList.min_qty.desc(), PriceList.effective_from.desc())
    )
    price_rows = list((await db.execute(price_stmt)).scalars().all())
    matched_price = _select_best_price_list(
        price_rows, shopkeeper_profile_id=shopkeeper_profile_id, customer_tier=customer_tier
    )

    if matched_price is not None:
        selling_rate = matched_price.trade_rate
        dis1_pct = matched_price.discount1_pct
        dis2_pct = matched_price.discount2_pct
        is_tax_inclusive = matched_price.is_tax_inclusive
        currency = matched_price.currency
    elif product.default_trade_rate is not None:
        selling_rate = product.default_trade_rate
        dis1_pct = ZERO
        dis2_pct = ZERO
        is_tax_inclusive = False
        currency = "INR"
    else:
        raise PricingError(
            "PRICE_NOT_CONFIGURED",
            f"No active PriceList or default_trade_rate configured for product {product.id}",
        )

    scheme_stmt = (
        select(Scheme)
        .where(
            Scheme.product_id == product_id,
            Scheme.is_active.is_(True),
            Scheme.min_qty <= quantity,
            Scheme.valid_from <= current_date,
            Scheme.valid_to >= current_date,
        )
        .order_by(Scheme.min_qty.desc())
    )
    scheme_rows = list((await db.execute(scheme_stmt)).scalars().all())
    matched_scheme = _select_best_scheme(
        scheme_rows, shopkeeper_profile_id=shopkeeper_profile_id
    )
    scheme_app = evaluate_scheme(
        quantity=quantity,
        scheme=matched_scheme,
        base_dis2_pct=dis2_pct,
        pricing_date=current_date,
    )
    effective_dis2 = min(HUNDRED, dis2_pct + scheme_app.extra_discount_pct)

    tax_config = None
    if product.tax_configuration_id is not None:
        tax_config = (
            await db.execute(
                select(TaxConfiguration).where(TaxConfiguration.id == product.tax_configuration_id)
            )
        ).scalar_one_or_none()
    tax_rates = resolve_tax_rates(product=product, tax_config=tax_config, pricing_date=current_date)

    breakdown = calculate_pricing_breakdown(
        quantity=quantity,
        wholesale_selling_price=selling_rate,
        tax_rates=tax_rates,
        dis1_pct=dis1_pct,
        dis2_pct=effective_dis2,
        scheme_free_qty=scheme_app.free_qty,
        mrp=product.default_mrp,
        supplier_purchase_cost=supplier_purchase_cost,
        internal_landed_cost=internal_landed_cost,
        is_inter_state=is_inter_state,
        is_tax_inclusive=is_tax_inclusive,
        currency=currency,
    )
    return project_pricing_for_role(actor=actor, product_id=product.id, breakdown=breakdown)


def _select_best_price_list(
    rows: list[PriceList],
    *,
    shopkeeper_profile_id: UUID | None,
    customer_tier: str | None,
) -> PriceList | None:
    if shopkeeper_profile_id is not None:
        for row in rows:
            if row.shopkeeper_id == shopkeeper_profile_id:
                return row
    if customer_tier:
        for row in rows:
            if row.shopkeeper_id is None and row.customer_tier == customer_tier:
                return row
    for row in rows:
        if row.shopkeeper_id is None and row.customer_tier is None:
            return row
    return None


def _select_best_scheme(
    rows: list[Scheme], *, shopkeeper_profile_id: UUID | None
) -> Scheme | None:
    if shopkeeper_profile_id is not None:
        for row in rows:
            if row.shopkeeper_id == shopkeeper_profile_id:
                return row
    for row in rows:
        if row.shopkeeper_id is None:
            return row
    return None


async def upsert_price_list(
    db: AsyncSession,
    *,
    actor,
    code: str,
    name: str,
    product_id: UUID,
    trade_rate: Decimal,
    effective_from: date,
    reason: str,
    discount1_pct: Decimal = ZERO,
    discount2_pct: Decimal = ZERO,
    min_qty: int = 1,
    shopkeeper_id: UUID | None = None,
    customer_tier: str | None = None,
    effective_to: date | None = None,
    is_tax_inclusive: bool = False,
    currency: str = "INR",
    ip_address: str | None = None,
) -> PriceList:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN)
    if not code.strip() or not name.strip() or not reason.strip():
        raise PricingError("VALIDATION_ERROR", "code, name, and reason are required")
    if min_qty < 1:
        raise PricingError("VALIDATION_ERROR", "min_qty must be positive")
    if effective_to is not None and effective_to < effective_from:
        raise PricingError("VALIDATION_ERROR", "effective_to must be on or after effective_from")
    _validate_non_negative("trade_rate", trade_rate)
    _validate_percentage("discount1_pct", discount1_pct)
    _validate_percentage("discount2_pct", discount2_pct)

    norm_code = code.strip().upper()
    existing = (
        await db.execute(select(PriceList).where(PriceList.code == norm_code))
    ).scalar_one_or_none()
    before_state = None
    if existing is None:
        price_list = PriceList(
            code=norm_code,
            name=name.strip(),
            product_id=product_id,
            shopkeeper_id=shopkeeper_id,
            customer_tier=customer_tier.strip() if customer_tier else None,
            min_qty=min_qty,
            trade_rate=money(trade_rate),
            discount1_pct=discount1_pct,
            discount2_pct=discount2_pct,
            is_tax_inclusive=is_tax_inclusive,
            currency=currency.strip().upper(),
            effective_from=effective_from,
            effective_to=effective_to,
            is_active=True,
            approved_by=actor.id,
        )
        db.add(price_list)
        await db.flush()
    else:
        before_state = {
            "trade_rate": str(existing.trade_rate),
            "discount1_pct": str(existing.discount1_pct),
            "discount2_pct": str(existing.discount2_pct),
        }
        existing.name = name.strip()
        existing.product_id = product_id
        existing.shopkeeper_id = shopkeeper_id
        existing.customer_tier = customer_tier.strip() if customer_tier else None
        existing.min_qty = min_qty
        existing.trade_rate = money(trade_rate)
        existing.discount1_pct = discount1_pct
        existing.discount2_pct = discount2_pct
        existing.is_tax_inclusive = is_tax_inclusive
        existing.currency = currency.strip().upper()
        existing.effective_from = effective_from
        existing.effective_to = effective_to
        existing.approved_by = actor.id
        price_list = existing

    await record_audit_event(
        db,
        action="pricing.price_list_upserted",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="price_list",
        entity_id=str(price_list.id),
        metadata={
            "code": price_list.code,
            "reason": reason.strip(),
            "before": before_state,
            "after": {
                "trade_rate": str(price_list.trade_rate),
                "discount1_pct": str(price_list.discount1_pct),
                "discount2_pct": str(price_list.discount2_pct),
            },
        },
        ip_address=ip_address,
    )
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise PricingError("CONFLICT", "Invalid product/shopkeeper reference or duplicate code")
    return price_list


async def upsert_scheme(
    db: AsyncSession,
    *,
    actor,
    code: str,
    name: str,
    product_id: UUID,
    scheme_type: SchemeType,
    min_qty: int,
    valid_from: date,
    valid_to: date,
    reason: str,
    free_qty: int = 0,
    extra_discount_pct: Decimal = ZERO,
    is_stackable: bool = False,
    shopkeeper_id: UUID | None = None,
    ip_address: str | None = None,
) -> Scheme:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN)
    if not code.strip() or not name.strip() or not reason.strip():
        raise PricingError("VALIDATION_ERROR", "code, name, and reason are required")
    if min_qty < 1 or free_qty < 0:
        raise PricingError("VALIDATION_ERROR", "min_qty must be >= 1 and free_qty >= 0")
    if valid_to < valid_from:
        raise PricingError("VALIDATION_ERROR", "valid_to must be on or after valid_from")
    _validate_percentage("extra_discount_pct", extra_discount_pct)

    norm_code = code.strip().upper()
    existing = (
        await db.execute(select(Scheme).where(Scheme.code == norm_code))
    ).scalar_one_or_none()
    if existing is None:
        scheme = Scheme(
            code=norm_code,
            name=name.strip(),
            product_id=product_id,
            shopkeeper_id=shopkeeper_id,
            scheme_type=scheme_type,
            min_qty=min_qty,
            free_qty=free_qty,
            extra_discount_pct=extra_discount_pct,
            is_stackable=is_stackable,
            valid_from=valid_from,
            valid_to=valid_to,
            is_active=True,
            approved_by=actor.id,
        )
        db.add(scheme)
        await db.flush()
    else:
        existing.name = name.strip()
        existing.product_id = product_id
        existing.shopkeeper_id = shopkeeper_id
        existing.scheme_type = scheme_type
        existing.min_qty = min_qty
        existing.free_qty = free_qty
        existing.extra_discount_pct = extra_discount_pct
        existing.is_stackable = is_stackable
        existing.valid_from = valid_from
        existing.valid_to = valid_to
        existing.approved_by = actor.id
        scheme = existing

    await record_audit_event(
        db,
        action="pricing.scheme_upserted",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="scheme",
        entity_id=str(scheme.id),
        metadata={"code": scheme.code, "reason": reason.strip()},
        ip_address=ip_address,
    )
    await db.commit()
    return scheme


async def create_tax_configuration(
    db: AsyncSession,
    *,
    actor,
    name: str,
    cgst_rate: Decimal,
    sgst_rate: Decimal,
    igst_rate: Decimal,
    effective_from: date,
    cess_rate: Decimal = ZERO,
    hsn_code: str | None = None,
    effective_to: date | None = None,
    ip_address: str | None = None,
) -> TaxConfiguration:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN)
    if not name.strip():
        raise PricingError("VALIDATION_ERROR", "Tax configuration name is required")
    if effective_to is not None and effective_to < effective_from:
        raise PricingError("VALIDATION_ERROR", "effective_to must be on or after effective_from")
    for label, rate in (
        ("cgst_rate", cgst_rate),
        ("sgst_rate", sgst_rate),
        ("igst_rate", igst_rate),
        ("cess_rate", cess_rate),
    ):
        _validate_percentage(label, rate)

    tax_cfg = TaxConfiguration(
        name=name.strip(),
        hsn_code=hsn_code.strip() if hsn_code else None,
        cgst_rate=cgst_rate,
        sgst_rate=sgst_rate,
        igst_rate=igst_rate,
        cess_rate=cess_rate,
        effective_from=effective_from,
        effective_to=effective_to,
        is_active=True,
        created_by=actor.id,
    )
    db.add(tax_cfg)
    await db.flush()
    await record_audit_event(
        db,
        action="pricing.tax_config_created",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="tax_configuration",
        entity_id=str(tax_cfg.id),
        metadata={"name": tax_cfg.name, "hsn_code": tax_cfg.hsn_code},
        ip_address=ip_address,
    )
    await db.commit()
    return tax_cfg

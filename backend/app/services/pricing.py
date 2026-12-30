"""Server-side pricing (FR-ORD-04, FR-ORD-10). The client never supplies a price, tax or scheme.

Per line: gross = quantity x trade price; scheme discount (percentage) or bonus quantity (free units, from stock like any other line); taxable = gross - discount;
GST = taxable x rate, rounded to the paisa half-up; line total = taxable + GST. GST is split CGST/SGST when the warehouse and the delivery address are in the same
state, IGST otherwise. The order total is rounded to the whole rupee and the difference is shown as `round_off`. Everything is Decimal.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from sqlalchemy import and_, or_, select

from app.core.errors import DomainError
from app.db import tables as T
from app.services.numbering import today_ist

CENT, RUPEE = Decimal("0.01"), Decimal("1")
P, PP, S, TR = T.products, T.product_prices, T.trade_schemes, T.tax_rates


def q2(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def fmt(value: Decimal | None) -> str | None:
    return None if value is None else format(value, "f")


@dataclass
class PricedLine:
    product_id: uuid.UUID
    sku: str
    hsn_code: str
    quantity: int
    unit_price: Decimal
    scheme_id: uuid.UUID | None
    scheme_code: str | None
    bonus_qty: int
    discount: Decimal
    taxable: Decimal
    tax_rate: Decimal
    tax: Decimal
    total: Decimal
    cgst: Decimal = Decimal("0.00")
    sgst: Decimal = Decimal("0.00")
    igst: Decimal = Decimal("0.00")

    @property
    def gross(self) -> Decimal:
        return self.unit_price * self.quantity

    def snapshot(self) -> dict[str, Any]:
        return {"productId": str(self.product_id), "sku": self.sku, "hsnCode": self.hsn_code, "unitPrice": fmt(self.unit_price), "schemeCode": self.scheme_code,
                "bonusQty": self.bonus_qty, "taxRate": fmt(self.tax_rate), "cgst": fmt(self.cgst), "sgst": fmt(self.sgst), "igst": fmt(self.igst)}


@dataclass
class Totals:
    subtotal: Decimal = Decimal("0.00")
    discount: Decimal = Decimal("0.00")
    tax: Decimal = Decimal("0.00")
    round_off: Decimal = Decimal("0.00")
    grand: Decimal = Decimal("0.00")
    cgst: Decimal = Decimal("0.00")
    sgst: Decimal = Decimal("0.00")
    igst: Decimal = Decimal("0.00")
    lines: list[PricedLine] = field(default_factory=list)


def split_tax(tax: Decimal, intra_state: bool) -> tuple[Decimal, Decimal, Decimal]:
    if not intra_state:
        return Decimal("0.00"), Decimal("0.00"), tax
    cgst = q2(tax / 2)
    return cgst, tax - cgst, Decimal("0.00")  # an odd paisa goes to SGST so the halves always add up to the tax


def scheme_effect(scheme: Any, quantity: int, gross: Decimal) -> tuple[Decimal, int]:
    """(discount, bonus units) a scheme gives for a quantity. A scheme needs at least `min_qty`; a bonus scheme gives its bonus for every full `min_qty` bought."""
    if scheme is None or quantity < scheme["min_qty"]:
        return Decimal("0.00"), 0
    if scheme["scheme_type"] == "PERCENT_DISCOUNT":
        return min(q2(gross * scheme["discount_pct"] / 100), gross), 0
    return Decimal("0.00"), (quantity // scheme["min_qty"]) * scheme["bonus_qty"]


def price_line(*, product: Any, quantity: int, unit_price: Decimal, tax_rate: Decimal, scheme: Any, intra_state: bool) -> PricedLine:
    gross = unit_price * quantity
    discount, bonus = scheme_effect(scheme, quantity, gross)
    taxable = gross - discount
    tax = q2(taxable * tax_rate / 100)
    cgst, sgst, igst = split_tax(tax, intra_state)
    return PricedLine(product_id=product["id"], sku=product["sku"], hsn_code=product["hsn_code"], quantity=quantity, unit_price=unit_price, scheme_id=scheme["id"] if scheme and (discount or bonus) else None,
                      scheme_code=scheme["code"] if scheme and (discount or bonus) else None, bonus_qty=bonus, discount=discount, taxable=taxable, tax_rate=tax_rate, tax=tax,
                      total=taxable + tax, cgst=cgst, sgst=sgst, igst=igst)


def totals_of(lines: list[PricedLine]) -> Totals:
    t = Totals(lines=lines)
    for ln in lines:
        t.subtotal += ln.gross
        t.discount += ln.discount
        t.tax += ln.tax
        t.cgst, t.sgst, t.igst = t.cgst + ln.cgst, t.sgst + ln.sgst, t.igst + ln.igst
    exact = t.subtotal - t.discount + t.tax
    t.grand = exact.quantize(RUPEE, rounding=ROUND_HALF_UP).quantize(CENT)
    t.round_off = t.grand - exact
    return t


async def price_items(conn, *, warehouse_id: uuid.UUID, intra_state: bool, items: list[tuple[uuid.UUID, int]], now: datetime) -> Totals:
    """Price a basket now. Raises PRODUCT_NOT_AVAILABLE (listing every problem product) when something cannot be sold or has no price/tax rate/scheme-free price."""
    today = today_ist()
    ids = [pid for pid, _ in items]
    products = {r["id"]: r for r in (await conn.execute(select(P).where(P.c.id.in_(ids)))).mappings().all()}
    prices = {r["product_id"]: r["trade_price"] for r in (await conn.execute(select(PP).where(and_(
        PP.c.product_id.in_(ids), PP.c.effective_from <= now, or_(PP.c.effective_to.is_(None), PP.c.effective_to > now))))).mappings().all()}
    rates = {r["id"]: r["rate"] for r in (await conn.execute(select(TR).where(and_(TR.c.effective_from <= today, or_(TR.c.effective_to.is_(None), TR.c.effective_to >= today))))).mappings().all()}
    schemes: dict[uuid.UUID, Any] = {}
    for r in (await conn.execute(select(S).where(and_(
            S.c.product_id.in_(ids), S.c.status == "ACTIVE", S.c.valid_from <= now, or_(S.c.valid_to.is_(None), S.c.valid_to > now),
            or_(S.c.warehouse_id.is_(None), S.c.warehouse_id == warehouse_id))).order_by(S.c.warehouse_id.is_(None).desc(), S.c.created_at))).mappings().all():
        schemes[r["product_id"]] = r  # a warehouse-specific scheme replaces a global one (the ordering puts it last); schemes never stack
    problems = []
    lines: list[PricedLine] = []
    for pid, qty in items:
        prod = products.get(pid)
        if prod is None or prod["status"] != "ACTIVE":
            problems.append({"productId": str(pid), "reason": "NOT_ACTIVE"})
        elif pid not in prices:
            problems.append({"productId": str(pid), "reason": "NO_PRICE"})
        elif prod["tax_rate_id"] not in rates:
            problems.append({"productId": str(pid), "reason": "NO_TAX_RATE"})
        else:
            lines.append(price_line(product=prod, quantity=qty, unit_price=prices[pid], tax_rate=rates[prod["tax_rate_id"]], scheme=schemes.get(pid), intra_state=intra_state))
    if problems:
        raise DomainError("PRODUCT_NOT_AVAILABLE", details={"products": problems})
    lines.sort(key=lambda ln: (ln.sku, str(ln.product_id)))
    return totals_of(lines)

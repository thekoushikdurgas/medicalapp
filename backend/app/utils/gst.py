from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)

@dataclass(frozen=True)
class TaxBreakdown:
    gross: Decimal
    discount: Decimal
    taxable: Decimal
    cgst: Decimal
    sgst: Decimal
    total: Decimal

def calculate_line_total(*, quantity: int, unit_rate: Decimal, discount_pct: Decimal, cgst_pct: Decimal, sgst_pct: Decimal) -> TaxBreakdown:
    """Calculate from configured product tax rates; no statutory rate is hard-coded."""
    if quantity <= 0: raise ValueError("Quantity must be positive")
    if any(rate < 0 or rate > 100 for rate in (discount_pct, cgst_pct, sgst_pct)):
        raise ValueError("Rates must be between 0 and 100")
    gross = money(Decimal(quantity) * unit_rate)
    discount = money(gross * discount_pct / Decimal("100"))
    taxable = money(gross - discount)
    cgst = money(taxable * cgst_pct / Decimal("100"))
    sgst = money(taxable * sgst_pct / Decimal("100"))
    return TaxBreakdown(gross, discount, taxable, cgst, sgst, money(taxable + cgst + sgst))

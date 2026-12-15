from decimal import Decimal
from app.utils.gst import calculate_line_total

def test_tax_math_uses_configured_rates_and_decimal_rounding():
    result = calculate_line_total(quantity=10, unit_rate=Decimal("100.00"), discount_pct=Decimal("10"), cgst_pct=Decimal("2.5"), sgst_pct=Decimal("2.5"))
    assert result.gross == Decimal("1000.00")
    assert result.discount == Decimal("100.00")
    assert result.taxable == Decimal("900.00")
    assert result.total == Decimal("945.00")

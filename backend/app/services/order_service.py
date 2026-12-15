from decimal import Decimal
from app.db.models import ShopkeeperProfile, ShopkeeperStatus

class ShopkeeperNotApprovedError(Exception): pass
class CreditLimitExceededError(Exception): pass

def validate_order_eligibility(profile: ShopkeeperProfile, order_total: Decimal) -> None:
    if profile.verification_status != ShopkeeperStatus.APPROVED:
        raise ShopkeeperNotApprovedError("Shopkeeper account must be approved before ordering")
    if order_total <= Decimal("0"):
        raise ValueError("Order total must be positive")
    if profile.outstanding_balance + order_total > profile.credit_limit:
        raise CreditLimitExceededError("Order exceeds the approved credit limit")

from decimal import Decimal
from types import SimpleNamespace
import pytest
from app.db.models import ShopkeeperStatus
from app.services.order_service import (
    CreditLimitExceededError,
    ShopkeeperNotApprovedError,
    validate_order_eligibility,
)

def test_unapproved_shopkeeper_cannot_order():
    profile = SimpleNamespace(verification_status=ShopkeeperStatus.PENDING,
                              outstanding_balance=Decimal("0"), credit_limit=Decimal("5000"))
    with pytest.raises(ShopkeeperNotApprovedError):
        validate_order_eligibility(profile, Decimal("100"))

def test_credit_limit_is_enforced():
    profile = SimpleNamespace(verification_status=ShopkeeperStatus.APPROVED,
                              outstanding_balance=Decimal("450"), credit_limit=Decimal("500"))
    with pytest.raises(CreditLimitExceededError):
        validate_order_eligibility(profile, Decimal("100"))

def test_approved_shopkeeper_within_credit_limit_can_order():
    profile = SimpleNamespace(verification_status=ShopkeeperStatus.APPROVED,
                              outstanding_balance=Decimal("100"), credit_limit=Decimal("500"))
    validate_order_eligibility(profile, Decimal("100"))

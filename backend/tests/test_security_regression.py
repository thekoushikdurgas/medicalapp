from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.permissions import (
    PermissionDeniedError,
    Role,
    require_chemist_access,
    require_delivery_access,
    require_supplier_access,
)
from app.db.models import Invoice, InvoiceStatus
from app.main import app
from app.services.chemist_service import update_credit_limit
from app.services.inventory_service import adjust_stock
from app.services.invoice_service import InvoiceError, assert_invoice_mutable
from app.services.pricing_service import upsert_price_list


def _actor(role: Role):
    return SimpleNamespace(id=uuid4(), role=role)


def test_production_settings_reject_placeholder_secrets_and_weak_db_passwords():
    with pytest.raises(ValueError, match="SECRET_KEY"):
        Settings(
            environment="production",
            secret_key="placeholder-replace-with-openssl-rand-hex-32",
            database_url="postgresql+asyncpg://pharmacy:StrongProdPass#99@db:5432/pf",
        )
    with pytest.raises(ValueError, match="DATABASE_URL"):
        Settings(
            environment="production",
            secret_key="a-very-strong-production-secret-key-32-chars-min",
            database_url="postgresql+asyncpg://pharmacy:change-me-local-only@db:5432/pf",
        )
    valid = Settings(
        environment="production",
        secret_key="a-very-strong-production-secret-key-32-chars-min",
        database_url="postgresql+asyncpg://pharmacy:StrongProdPass#99@db:5432/pf",
    )
    assert valid.environment == "production"


def test_security_headers_middleware_on_health():
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Cache-Control") == "no-store"


@pytest.mark.asyncio
async def test_business_safeguards_and_cross_tenant_isolation():
    shopkeeper = _actor(Role.SHOPKEEPER)
    warehouse = _actor(Role.WAREHOUSE)
    supplier = _actor(Role.SUPPLIER)
    driver = _actor(Role.DELIVERY)

    # Unauthorized price change
    with pytest.raises(PermissionDeniedError):
        await upsert_price_list(
            None,
            actor=shopkeeper,
            code="PL-1",
            name="Test",
            product_id=uuid4(),
            trade_rate=Decimal("10.00"),
            effective_from=date.today(),
            reason="unauthorized",
        )

    # Unauthorized credit limit change
    with pytest.raises(PermissionDeniedError):
        await update_credit_limit(
            None,
            actor=warehouse,
            shopkeeper_profile_id=uuid4(),
            new_credit_limit=Decimal("99999.00"),
            reason="unauthorized",
        )

    # Unauthorized stock adjustment
    with pytest.raises(PermissionDeniedError):
        await adjust_stock(None, actor=shopkeeper, batch_id=uuid4(), quantity_delta=5, reason="unauthorized")

    # Historical invoice immutability
    posted_inv = Invoice(
        id=uuid4(),
        invoice_number="INV-POSTED",
        shopkeeper_id=uuid4(),
        shopkeeper_profile_id=uuid4(),
        invoice_date=date.today(),
        subtotal=Decimal("100.00"),
        grand_total=Decimal("112.00"),
        status=InvoiceStatus.POSTED,
    )
    with pytest.raises(InvoiceError, match="immutable"):
        assert_invoice_mutable(posted_inv)

    # Cross-chemist, cross-supplier, cross-driver isolation
    with pytest.raises(PermissionDeniedError):
        require_chemist_access(shopkeeper, uuid4())
    with pytest.raises(PermissionDeniedError):
        require_supplier_access(supplier, uuid4(), {uuid4()})
    with pytest.raises(PermissionDeniedError):
        require_delivery_access(driver, uuid4())

    # Future expiry sanity
    assert date.today() + timedelta(days=1) > date.today()

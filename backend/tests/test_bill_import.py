"""Bill parser + import service smoke tests."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest

from app.services.bill_import_service import BillImportError, commit_purchase_draft, upsert_product
from app.services.bill_parser import match_golden_draft, parse_bill_file


class TestBillParser:
    def test_golden_a000021_by_filename(self):
        draft = match_golden_draft("MAA ESWARI 11.04.2026.pdf")
        assert draft is not None
        assert draft["doc_class"] == "PURCHASE"
        assert draft["header"]["invoice_number"] == "A000021"
        assert len(draft["lines"]) == 10

    def test_parse_unknown_leaves_review_warning(self):
        draft = parse_bill_file(
            filename="random-scan.bin",
            content_type="application/octet-stream",
            file_bytes=b"not a bill",
        )
        assert "warnings" in draft
        assert draft["doc_class"] in ("UNKNOWN", "PURCHASE", "SALE", "CLOSING_STOCK")


@pytest.mark.asyncio
async def test_commit_purchase_requires_lines():
    session = AsyncMock()
    actor = SimpleNamespace(id=uuid4(), role=SimpleNamespace(value="WAREHOUSE"))
    with pytest.raises(BillImportError):
        await commit_purchase_draft(session, actor=actor, draft={"header": {}, "lines": []})


@pytest.mark.asyncio
async def test_upsert_product_creates_when_missing():
    session = AsyncMock()
    session.execute = AsyncMock(
        return_value=SimpleNamespace(scalar_one_or_none=lambda: None)
    )
    actor = SimpleNamespace(id=uuid4(), role=SimpleNamespace(value="WAREHOUSE"))
    fake = SimpleNamespace(id=uuid4(), name="ZERODOL SP", pack_size="10")
    with patch(
        "app.services.bill_import_service.create_product",
        new=AsyncMock(return_value=fake),
    ) as create:
        product = await upsert_product(
            session,
            actor=actor,
            name="ZERODOL SP",
            pack_size="10",
            default_mrp=Decimal("120.00"),
        )
        assert product.name == "ZERODOL SP"
        create.assert_awaited()

"""Permission boundaries for directory list helpers."""
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import PermissionDeniedError, Role
from app.services import directory_service as directory


class FakeResult:
    def __init__(self, rows=None, scalar=None):
        self._rows = rows or []
        self._scalar = scalar

    def scalars(self):
        return self

    def all(self):
        return list(self._rows)

    def scalar_one_or_none(self):
        return self._scalar


class FakeDB:
    def __init__(self, result=None):
        self._result = result or FakeResult()

    async def execute(self, _stmt):
        return self._result

    async def get(self, _model, _id):
        return None


@pytest.mark.asyncio
async def test_shopkeeper_cannot_list_shopkeepers():
    actor = SimpleNamespace(id=uuid4(), role=Role.SHOPKEEPER)
    with pytest.raises(PermissionDeniedError):
        await directory.list_shopkeepers(FakeDB(), actor=actor)


@pytest.mark.asyncio
async def test_admin_cannot_list_super_admin_users_filter():
    actor = SimpleNamespace(id=uuid4(), role=Role.ADMIN)
    with pytest.raises(PermissionDeniedError):
        await directory.list_users(FakeDB(), actor=actor, role="SUPER_ADMIN")


@pytest.mark.asyncio
async def test_delivery_can_list_own_deliveries_path():
    actor = SimpleNamespace(id=uuid4(), role=Role.DELIVERY)
    db = FakeDB(FakeResult(rows=[]))
    rows = await directory.list_deliveries_for_staff(db, actor=actor)
    assert rows == []

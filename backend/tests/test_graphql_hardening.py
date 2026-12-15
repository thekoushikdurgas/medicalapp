from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.graphql.loaders import create_product_loader, create_user_loader
from app.graphql.schema import schema


class _FakeResult:
    def __init__(self, items):
        self._items = items

    def scalars(self):
        return self

    def all(self):
        return self._items


class _FakeAsyncSession:
    def __init__(self, items):
        self._items = items
        self.execute_calls = 0

    async def execute(self, stmt):
        self.execute_calls += 1
        return _FakeResult(self._items)


@pytest.mark.asyncio
async def test_query_depth_and_token_limiters():
    # Verify both limiters are registered on schema
    assert len(schema.extensions) == 2

    # >1000 tokens rejected by MaxTokensLimiter
    many_aliases = " ".join(f"h{i}: health" for i in range(1005))
    res = await schema.execute(f"query {{ {many_aliases} }}", context_value={"db": _FakeAsyncSession([]), "user": None, "request": None})
    assert res.errors is not None
    assert any("token" in str(e).lower() for e in res.errors)


@pytest.mark.asyncio
async def test_dataloaders_batch_requests():
    import asyncio

    u1_id, u2_id = uuid4(), uuid4()
    p1_id, p2_id = uuid4(), uuid4()
    u1, u2 = SimpleNamespace(id=u1_id), SimpleNamespace(id=u2_id)
    p1, p2 = SimpleNamespace(id=p1_id), SimpleNamespace(id=p2_id)

    db_users = _FakeAsyncSession([u1, u2])
    user_loader = create_user_loader(db_users)
    res_u1, res_u2 = await asyncio.gather(user_loader.load(u1_id), user_loader.load(u2_id))
    assert res_u1.id == u1_id
    assert res_u2.id == u2_id
    assert db_users.execute_calls == 1

    db_prods = _FakeAsyncSession([p1, p2])
    prod_loader = create_product_loader(db_prods)
    res_p1, res_p2 = await asyncio.gather(prod_loader.load(p1_id), prod_loader.load(p2_id))
    assert res_p1.id == p1_id
    assert res_p2.id == p2_id
    assert db_prods.execute_calls == 1

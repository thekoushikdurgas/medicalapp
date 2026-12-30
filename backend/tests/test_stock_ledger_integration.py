"""ADR-0110: the stock ledger. Real database; the invariants are checked both in code and by the constraints behind them."""
from __future__ import annotations

import asyncio

import pytest
from sqlalchemy import text, update
from sqlalchemy.exc import DBAPIError

from app.core.errors import DomainError
from app.db import tables as T
from app.services import stock
from tests.catalogue_helpers import make_product, refs
from tests.stock_helpers import assert_reconciled, balance, ledger_totals, make_batch, put_stock

pytestmark = pytest.mark.integration


async def setup(db, world, qty=10, **put):
    ref = await refs(db)
    prod = await make_product(db, ref, price=None)
    batch = await make_batch(db, prod["id"])
    await put_stock(db, world.w1, batch, prod["id"], qty, **put)
    return prod["id"], batch


async def post(db, world, pid, bid, **kw):
    async with db.transaction() as c:
        return await stock.post_movement(c, None, warehouse_id=world.w1, batch_id=bid, product_id=pid, **kw)


async def test_movements_carry_the_resulting_balances_and_reconcile(db, world):
    pid, bid = await setup(db, world, 10)
    m1 = await post(db, world, pid, bid, movement_type="RESERVE", reserved=4)
    assert (m1["on_hand_after"], m1["reserved_after"], m1["quarantined_after"]) == (10, 4, 0) and m1["reserved_delta"] == 4 and m1["qty_delta"] == 0
    m2 = await post(db, world, pid, bid, movement_type="QUARANTINE", quarantined=3)
    assert (m2["on_hand_after"], m2["reserved_after"], m2["quarantined_after"]) == (10, 4, 3)
    m3 = await post(db, world, pid, bid, movement_type="DISPATCH", on_hand=-4, reserved=-4)
    assert (m3["on_hand_after"], m3["reserved_after"]) == (6, 0)
    assert m1["created_at"] < m2["created_at"] < m3["created_at"]  # clock time, so order within a transaction is real too
    await assert_reconciled(db, world.w1, bid)
    assert (await ledger_totals(db, world.w1, bid))[3] == 4  # opening + 3


async def test_an_overdraw_is_refused_and_leaves_no_trace(db, world):
    pid, bid = await setup(db, world, 10, reserved=6, quarantined=2)  # available = 2
    before = await ledger_totals(db, world.w1, bid)
    for kw in ({"movement_type": "RESERVE", "reserved": 3}, {"movement_type": "QUARANTINE", "quarantined": 3}, {"movement_type": "ADJUSTMENT_OUT", "on_hand": -3},
               {"movement_type": "RELEASE_RESERVATION", "reserved": -7}, {"movement_type": "RELEASE_QUARANTINE", "quarantined": -3}):
        with pytest.raises(DomainError) as e:
            await post(db, world, pid, bid, **kw)
        assert e.value.code == "INSUFFICIENT_STOCK", kw
    assert await ledger_totals(db, world.w1, bid) == before
    await post(db, world, pid, bid, movement_type="ADJUSTMENT_OUT", on_hand=-2)  # exactly the available units is fine
    await assert_reconciled(db, world.w1, bid)
    with pytest.raises(ValueError):
        await post(db, world, pid, bid, movement_type="ADJUSTMENT_OUT")  # a movement that changes nothing is a bug, not a row


async def test_the_database_backs_the_invariants_and_the_ledger_is_append_only(db, world):
    pid, bid = await setup(db, world, 5)
    with pytest.raises(Exception, match="ck_stock_balances_commitment|check constraint"):  # bypassing the service still cannot over-commit
        async with db.transaction() as c:
            await c.execute(update(T.stock_balances).where(T.stock_balances.c.batch_id == bid).values(qty_reserved=6))
    for stmt in ("UPDATE stock_movements SET qty_delta = 99 WHERE batch_id = :b", "DELETE FROM stock_movements WHERE batch_id = :b"):
        with pytest.raises(DBAPIError):
            async with db.transaction() as c:
                await c.execute(text(stmt), {"b": bid})
    assert (await balance(db, world.w1, bid))["qty_on_hand"] == 5


async def test_two_concurrent_takers_of_the_last_units_cannot_both_win(db, world):
    pid, bid = await setup(db, world, 10)

    async def take(n):
        try:
            await post(db, world, pid, bid, movement_type="ADJUSTMENT_OUT", on_hand=-n)
            return "ok"
        except DomainError as exc:
            return exc.code

    results = await asyncio.gather(take(6), take(6))
    assert sorted(results) == ["INSUFFICIENT_STOCK", "ok"]
    assert (await balance(db, world.w1, bid))["qty_on_hand"] == 4
    await assert_reconciled(db, world.w1, bid)

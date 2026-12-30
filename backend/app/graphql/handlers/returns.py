"""Returns GraphQL operations: challan returns and sales returns."""
from __future__ import annotations

from sqlalchemy import select

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import many
from app.graphql.registry import field, operation
from app.services import returns


@operation("returnRequests")
async def return_requests(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await returns.list_sales_returns(ctx, filter=filter, first=first, after=after)


@operation("challanReturns")
async def challan_returns(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await returns.list_challan_returns(ctx, filter=filter, first=first, after=after)


@operation("creditNotes")
async def credit_notes(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await returns.list_credit_notes(ctx, filter=filter, first=first, after=after)


@operation("createChallanReturn")
async def create_challan_return(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await returns.create_challan_return(ctx, input=input, idempotency_key=idempotencyKey)


@operation("createSalesReturn")
async def create_sales_return(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await returns.create_sales_return(ctx, input=input, idempotency_key=idempotencyKey)


@operation("createReturnRequest")
async def create_return_request(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await returns.create_return_request(ctx, input=input, idempotency_key=idempotencyKey)


@operation("reviewSalesReturn")
async def review_sales_return(ctx: RequestContext, salesReturnId: str, decision: str, reason: str | None = None, approvedItems=None):
    return await returns.review_sales_return(ctx, sales_return_id=salesReturnId, decision=decision, reason=reason)


@operation("dispositionReturn")
async def disposition_return(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await returns.disposition_return(ctx, input=input, idempotency_key=idempotencyKey)


@operation("issueCreditNote")
async def issue_credit_note(ctx: RequestContext, salesReturnId: str, idempotencyKey: str):
    return await returns.issue_credit_note(ctx, sales_return_id=salesReturnId)


@field("ChallanReturn", "items")
async def challan_return_items(source: dict, ctx: RequestContext):
    L = T.challan_return_items
    return await many(ctx, select(L).where(L.c.challan_return_id == source["id"]).order_by(L.c.created_at, L.c.id))


@field("SalesReturn", "items")
async def sales_return_items(source: dict, ctx: RequestContext):
    L = T.sales_return_items
    return await many(ctx, select(L).where(L.c.sales_return_id == source["id"]).order_by(L.c.created_at, L.c.id))


@field("CreditNote", "lines")
async def credit_note_lines(source: dict, ctx: RequestContext):
    L = T.credit_note_lines
    return await many(ctx, select(L).where(L.c.credit_note_id == source["id"]).order_by(L.c.created_at, L.c.id))

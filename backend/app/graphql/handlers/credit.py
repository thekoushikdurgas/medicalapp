"""Credit operations (FR-CRD-01..04). Handlers are thin; rules live in app.services.credit."""
from __future__ import annotations

from app.core.context import RequestContext
from app.graphql.registry import operation
from app.services import credit


@operation("submitCreditApplication")
async def submit_credit_application(ctx: RequestContext, requestedLimit, requestedTermsDays: int, idempotencyKey: str, note: str | None = None):
    return await credit.submit_credit_application(ctx, requestedLimit=requestedLimit, requestedTermsDays=requestedTermsDays, note=note)


@operation("reviewCreditApplication")
async def review_credit_application(ctx: RequestContext, applicationId: str, decision: str, approvedLimit=None, approvedTermsDays: int | None = None, note: str | None = None):
    return await credit.review_credit_application(ctx, applicationId=applicationId, decision=decision, approvedLimit=approvedLimit, approvedTermsDays=approvedTermsDays, note=note)


@operation("updateRetailerCreditLimit")
async def update_retailer_credit_limit(ctx: RequestContext, shopId: str, creditLimit, paymentTermsDays: int, reason: str, idempotencyKey: str):
    return await credit.update_retailer_credit_limit(ctx, shopId=shopId, creditLimit=creditLimit, paymentTermsDays=paymentTermsDays, reason=reason)


@operation("placeCreditHold")
async def place_credit_hold(ctx: RequestContext, shopId: str, holdType: str, reason: str):
    return await credit.place_credit_hold(ctx, shopId=shopId, holdType=holdType, reason=reason)


@operation("releaseCreditHold")
async def release_credit_hold(ctx: RequestContext, holdId: str, reason: str):
    return await credit.release_credit_hold(ctx, holdId=holdId, reason=reason)


@operation("retailerLedger")
async def retailer_ledger(ctx: RequestContext, shopId: str | None = None, dateFrom=None, dateTo=None, first: int = 25, after: str | None = None):
    return await credit.retailer_ledger(ctx, shopId=shopId, dateFrom=dateFrom, dateTo=dateTo, first=first, after=after)


@operation("creditApplications")
async def credit_applications(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await credit.list_credit_applications(ctx, filter=filter, first=first, after=after)

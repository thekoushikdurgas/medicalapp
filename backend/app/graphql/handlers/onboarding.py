"""Onboarding and KYC operations (FR-ONB-01..07) and OTP verification (FR-IAM-02). Handlers are thin; rules live in app.services."""
from __future__ import annotations

import uuid

from sqlalchemy import and_, select

from app.core.context import RequestContext
from app.core.errors import DomainError
from app.db import tables as T
from app.graphql.registry import field, operation, to_gql
from app.services import onboarding, otp
from app.services.shops import current_credit_terms, shop_record


@operation("registerChemist")
async def register_chemist(ctx: RequestContext, input: dict):
    return await onboarding.register_chemist(ctx, input=input)


@operation("verifyOtp")
async def verify_otp(ctx: RequestContext, challengeId: str, code: str):
    try:
        cid = uuid.UUID(str(challengeId))
    except ValueError as exc:
        raise DomainError("OTP_INVALID") from exc
    return await otp.verify(ctx, challenge_id=cid, code=code)


@operation("saveOnboardingStep")
async def save_onboarding_step(ctx: RequestContext, input: dict):
    return await onboarding.save_onboarding_step(ctx, input=input)


@operation("uploadOnboardingDocument")
async def upload_onboarding_document(ctx: RequestContext, kycCaseId: str, documentType: str, contentType: str, sizeBytes: int, sha256: str, idempotencyKey: str):
    return await onboarding.upload_onboarding_document(ctx, kycCaseId=kycCaseId, documentType=documentType, contentType=contentType, sizeBytes=sizeBytes, sha256=sha256)


@operation("submitOnboarding")
async def submit_onboarding(ctx: RequestContext, kycCaseId: str):
    return await onboarding.submit_onboarding(ctx, kycCaseId=kycCaseId)


@operation("retailers")
async def retailers(ctx: RequestContext, filter=None, first=25, after=None):
    return await onboarding.list_retailers(ctx, filter=filter, first=first, after=after)


@operation("reviewRetailerKyc")
async def review_retailer_kyc(ctx: RequestContext, input: dict):
    return await onboarding.review_retailer_kyc(ctx, input=input)


@operation("tradeAccessPolicy")
async def trade_access_policy(ctx: RequestContext):
    return await onboarding.trade_access_policy(ctx)


@operation("submitRiderOnboarding")
async def submit_rider_onboarding(ctx: RequestContext, input: dict):
    return await onboarding.submit_rider_onboarding(ctx, input=input)


@operation("reviewRiderVerification")
async def review_rider_verification(ctx: RequestContext, riderProfileId: str, decision: str, reason: str | None = None):
    return await onboarding.review_rider_verification(ctx, riderProfileId=riderProfileId, decision=decision, reason=reason)


@operation("riderProfiles")
async def rider_profiles(ctx: RequestContext, filter=None, first=25, after=None):
    return await onboarding.list_rider_profiles(ctx, filter=filter, first=first, after=after)


@operation("requestShopProfileChange")
async def request_shop_profile_change(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await onboarding.request_shop_profile_change(ctx, input=input)


@operation("reviewShopProfileChange")
async def review_shop_profile_change(ctx: RequestContext, requestId: str, decision: str, reason: str | None = None):
    return await onboarding.review_shop_profile_change(ctx, requestId=requestId, decision=decision, reason=reason)


@operation("upsertDeliveryAddress")
async def upsert_delivery_address(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await onboarding.upsert_delivery_address(ctx, input=input)


# ------------------------------------------------------------------------------------------------------------ nested fields
# These load children of a record the root operation has already authorised, by that record's id. They use their own short transaction
# because the business transaction is closed by the time GraphQL resolves nested fields.
def _uid(value):
    return uuid.UUID(str(value))


async def _rows(ctx: RequestContext, query):
    async with ctx.db.transaction() as conn:
        return (await conn.execute(query)).mappings().all()


@field("Shop", "licences")
async def shop_licences(source: dict, ctx: RequestContext):
    L = T.shop_licences
    return [to_gql(r) for r in await _rows(ctx, select(L).where(L.c.shop_id == _uid(source["id"])).order_by(L.c.licence_type, L.c.licence_no))]


@field("Shop", "addresses")
async def shop_addresses(source: dict, ctx: RequestContext):
    A = T.shop_addresses
    return [to_gql(r) for r in await _rows(ctx, select(A).where(and_(A.c.shop_id == _uid(source["id"]), A.c.status != "INACTIVE")).order_by(A.c.address_type, A.c.created_at, A.c.id))]


@field("Shop", "creditAccount")
async def shop_credit_account(source: dict, ctx: RequestContext):
    rows = await _rows(ctx, select(T.credit_accounts).where(T.credit_accounts.c.shop_id == _uid(source["id"])))
    return to_gql(rows[0]) if rows else None


@field("Shop", "currentCreditTerms")
async def shop_current_terms(source: dict, ctx: RequestContext):
    async with ctx.db.transaction() as conn:
        row = await current_credit_terms(conn, _uid(source["id"]))
    return to_gql(row) if row else None


@field("Shop", "homeWarehouse")
async def shop_home_warehouse(source: dict, ctx: RequestContext):
    if not source.get("homeWarehouseId"):
        return None
    rows = await _rows(ctx, select(T.warehouses).where(T.warehouses.c.id == _uid(source["homeWarehouseId"])))
    return to_gql(rows[0]) if rows else None


async def _shop_by_id(ctx: RequestContext, shop_id):
    rows = await _rows(ctx, select(T.shops).where(T.shops.c.id == shop_id))
    return shop_record(rows[0]) if rows else None


@field("KycCase", "shop")
async def kyc_case_shop(source: dict, ctx: RequestContext):
    return await _shop_by_id(ctx, _uid(source["shopId"]))


@field("CreditApplication", "shop")
async def credit_application_shop(source: dict, ctx: RequestContext):
    return await _shop_by_id(ctx, _uid(source["shopId"]))


@field("CreditHold", "shop")
async def credit_hold_shop(source: dict, ctx: RequestContext):
    return await _shop_by_id(ctx, _uid(source["shopId"]))


@field("CreditTerms", "shop")
async def credit_terms_shop(source: dict, ctx: RequestContext):
    return await _shop_by_id(ctx, _uid(source["shopId"]))


@field("ShopProfileChangeRequest", "shop")
async def change_request_shop(source: dict, ctx: RequestContext):
    return await _shop_by_id(ctx, _uid(source["shopId"]))


@field("RiderProfile", "homeWarehouse")
async def rider_home_warehouse(source: dict, ctx: RequestContext):
    if not source.get("homeWarehouseId"):
        return None
    rows = await _rows(ctx, select(T.warehouses).where(T.warehouses.c.id == _uid(source["homeWarehouseId"])))
    return to_gql(rows[0]) if rows else None

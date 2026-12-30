"""Delivery trip operations (FR-DLV-01..03). Thin handlers; rules in services/delivery.py."""
from __future__ import annotations

from sqlalchemy import select

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import many, one
from app.graphql.registry import field, operation
from app.services import delivery, delivery_run


@operation("assignDeliveryBoy")
async def assign_delivery_boy(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await delivery.assign_trip(ctx, input=input)


@operation("deliveryTrips")
async def delivery_trips(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await delivery.list_trips(ctx, filter=filter, first=first, after=after)


@operation("riderTripsAndEarnings")
async def rider_trips_and_earnings(ctx: RequestContext, dateFrom: str | None = None, dateTo: str | None = None):
    return await delivery.rider_dashboard(ctx, dateFrom=dateFrom, dateTo=dateTo)


@operation("setRiderDuty")
async def set_rider_duty(ctx: RequestContext, onDuty: bool):
    return await delivery.set_duty(ctx, onDuty=onDuty)


@operation("respondToTripOffer")
async def respond_to_trip_offer(ctx: RequestContext, offerId: str, response: str):
    return await delivery.respond_to_offer(ctx, offerId=offerId, response=response)


@operation("confirmHandover")
async def confirm_handover(ctx: RequestContext, tripId: str, idempotencyKey: str, checklist=None, note: str | None = None):
    return await delivery.confirm_handover(ctx, tripId=tripId, checklist=checklist, note=note)


@operation("acknowledgeHandover")
async def acknowledge_handover(ctx: RequestContext, tripId: str):
    return await delivery.acknowledge_handover(ctx, tripId=tripId)


@operation("recordMilestone")
async def record_milestone(ctx: RequestContext, input: dict):
    return await delivery_run.record_milestone(ctx, input=input)


@operation("recordDeliveryVerification")
async def record_delivery_verification(ctx: RequestContext, input: dict):
    return await delivery_run.record_verification(ctx, input=input)


@operation("submitDeliveryPod")
async def submit_delivery_pod(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await delivery_run.submit_pod(ctx, input=input)


@operation("recordFailedDelivery")
async def record_failed_delivery(ctx: RequestContext, stopId: str, reason: str, clientEventId: str):
    return await delivery_run.record_failed(ctx, stopId=stopId, reason=reason, clientEventId=clientEventId)


@operation("deliveryMonitor")
async def delivery_monitor(ctx: RequestContext, warehouseId: str | None = None, dateFrom: str | None = None, dateTo: str | None = None):
    return await delivery_run.monitor(ctx, warehouseId=warehouseId, dateFrom=dateFrom, dateTo=dateTo)


@operation("syncQueue")
async def sync_queue(ctx: RequestContext, events: list):
    return await delivery_run.sync_queue(ctx, events=events)


@operation("confirmCashHandover")
async def confirm_cash_handover(ctx: RequestContext, riderUserId: str, collectionIds: list[str], receivedAmount, note: str | None = None, idempotencyKey: str = ""):
    return await delivery.confirm_cash_handover(ctx, riderUserId=riderUserId, collectionIds=collectionIds, receivedAmount=receivedAmount, note=note)


@operation("trackDeliveryPublic")
async def track_delivery_public(ctx: RequestContext, token: str):
    return await delivery.track_delivery_public(ctx, token=token)


@operation("deliveryStatusUpdated")
async def delivery_status_updated(ctx: RequestContext, orderId: str):
    return await delivery.delivery_status_updated(ctx, orderId=orderId)

# ------------------------------------------------------------------------------------------------------------------ nested fields
for _type, _fields in {
    "CashHandover": (("warehouse", "warehouseId", T.warehouses),),
    "DeliveryTrip": (("warehouse", "warehouseId", T.warehouses),),
    "DeliveryStop": (("trip", "tripId", T.delivery_trips), ("order", "orderId", T.orders), ("challan", "challanId", T.challans)),
    "DeliveryStopItem": (("stop", "stopId", T.delivery_stops), ("orderItem", "orderItemId", T.order_items), ("batch", "batchId", T.stock_batches)),
    "TripOffer": (("trip", "tripId", T.delivery_trips),),
    "DeliveryMilestone": (("trip", "tripId", T.delivery_trips), ("stop", "stopId", T.delivery_stops)),
    "DeliveryVerification": (("stop", "stopId", T.delivery_stops),),
    "ProofOfDelivery": (("stop", "stopId", T.delivery_stops), ("signatureFile", "signatureFileId", T.files), ("photoFile", "photoFileId", T.files)),
    "RiderEarning": (("trip", "tripId", T.delivery_trips),),
}.items():
    for _name, _col, _table in _fields:
        def _make(col=_col, table=_table):
            async def resolve(source: dict, ctx: RequestContext):
                return await one(ctx, table, source.get(col))
            return resolve
        field(_type, _name)(_make())


async def _user(ctx: RequestContext, source: dict, key: str):
    from app.services.users import user_record

    if source.get(key) is None:
        return None
    async with ctx.db.transaction() as conn:
        row = (await conn.execute(select(T.users).where(T.users.c.id == source[key]))).mappings().first()
        return await user_record(conn, row) if row else None


for _type, _key in (("CashHandover", "riderUserId"), ("DeliveryTrip", "riderUserId"), ("TripOffer", "riderUserId"), ("RiderEarning", "riderUserId"), ("RiderProfile", "userId")):
    def _make_user(key=_key):
        async def resolve(source: dict, ctx: RequestContext):
            return await _user(ctx, source, key)
        return resolve
    field(_type, "riderUser" if _type != "RiderProfile" else "user")(_make_user())


@field("DeliveryTrip", "stops")
async def trip_stops(source: dict, ctx: RequestContext):
    S = T.delivery_stops
    return await many(ctx, select(S).where(S.c.trip_id == source["id"]).order_by(S.c.sequence, S.c.id))


@field("DeliveryStop", "items")
async def stop_items(source: dict, ctx: RequestContext):
    I = T.delivery_stop_items  # noqa: E741
    return await many(ctx, select(I).where(I.c.stop_id == source["id"]).order_by(I.c.order_item_id, I.c.batch_id))

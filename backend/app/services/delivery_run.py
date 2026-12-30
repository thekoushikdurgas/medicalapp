"""A rider's run (FR-DLV-04..07, FR-DLV-09, FR-DLV-10): milestones, recipient and item verification, proof of delivery, failed delivery, the monitor and the offline queue.

States used here:
- Trip: HANDED_OVER -> IN_PROGRESS (first departure milestone) -> COMPLETED (every stop is resolved).
- Stop: PENDING -> ARRIVED -> DELIVERED | PARTIALLY_DELIVERED, or PENDING | ARRIVED -> FAILED.
- Order: DISPATCHED -> DELIVERED | PARTIALLY_DELIVERED | FAILED_DELIVERY.

Everything the rider's phone says is checked here. The client supplies a capture time and a client event id; the server decides what is allowed.
Cash collection, the return-to-warehouse confirmation and the trip's cash handover belong to the finance and returns slices and are not part of this module.
"""
from __future__ import annotations

import hmac
import re
import uuid
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from typing import Any

from sqlalchemy import func, insert, select, update

from app.core.context import RequestContext
from app.core.errors import DomainError
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import otp as otp_service
from app.services.audit import emit_event, write_audit, write_security_event
from app.services.auth import get_setting_int
from app.services.delivery import ACTIVE_TRIP, DS, DSI, DT, ORD, OI, _now, _trip_for
from app.services.inventory import day_range
from app.services.orders import _history
from app.services.policy import warehouse_filter
from app.services.shops import parse_uuid
from app.services.validate import Problems

DM, DV, POD, FILES, OTPC = T.delivery_milestones, T.delivery_verifications, T.proof_of_delivery, T.files, T.otp_challenges
TRIP_LEVEL = ("DEPARTED_WAREHOUSE", "TRIP_STARTED")
STOP_LEVEL = ("ARRIVED", "VERIFICATION_STARTED")
SYSTEM_RECORDED = ("DELIVERED", "FAILED", "TRIP_COMPLETED")  # written by proof of delivery, failed delivery and the end of the trip, never by a rider directly
FAILURE_REASONS = ("SHOP_CLOSED", "RECIPIENT_UNAVAILABLE", "ADDRESS_NOT_FOUND", "DELIVERY_REFUSED", "UNSAFE_LOCATION", "OTHER")
CLOCK_SKEW = timedelta(minutes=5)
SYNC_MAX_EVENTS = 100
DEFAULT_SLA_MINUTES = 480
MONITOR_LIMIT = 200
UNRESOLVED = ("PENDING", "ARRIVED")
_SHA = re.compile(r"^[0-9a-fA-F]{64}$")


# ======================================================================================================================== helpers
def _dt(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


def _when(value: Any, path: str, pr: Problems, *, required: bool = True) -> datetime | None:
    """An aware timestamp from a GraphQL variable or from a queued event's JSON payload."""
    if value is None:
        return pr.aware(None, path, required=required)
    v = _dt(value)
    if v is None:
        pr.add(path, "INVALID_DATETIME", "Give a date and time such as 2026-01-31T10:00:00+05:30.")
        return None
    return pr.aware(v, path, required=required)


def _coord(value: Any, path: str, limit: int, pr: Problems) -> Decimal | None:
    if value is None:
        return None
    try:
        d = Decimal(str(value))
    except InvalidOperation:
        pr.add(path, "NUMBER", "Not a valid coordinate.")
        return None
    if not d.is_finite() or abs(d) > limit:
        pr.add(path, "RANGE", f"Use a value between -{limit} and {limit}.")
        return None
    return d.quantize(Decimal("0.000001"))


def _location(inp: dict, pr: Problems, prefix: str = "input") -> tuple[Decimal | None, Decimal | None]:
    lat, lon = _coord(inp.get("latitude"), f"{prefix}.latitude", 90, pr), _coord(inp.get("longitude"), f"{prefix}.longitude", 180, pr)
    if (inp.get("latitude") is None) != (inp.get("longitude") is None):
        pr.add(f"{prefix}.latitude", "LOCATION_INCOMPLETE", "Give both latitude and longitude, or neither.")
    return lat, lon


def _derived(kind: str, key: uuid.UUID) -> uuid.UUID:
    """A stable id for a system-written milestone, so writing it twice is impossible."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"pharmacyfantasy:{kind}:{key}")


async def _stop_and_trip(ctx: RequestContext, raw: Any, path: str = "stopId") -> tuple[Any, Any]:
    """The stop and its trip, both locked (trip first). A rider who does not hold the trip gets TRIP_NOT_ASSIGNED."""
    sid = parse_uuid(raw, path)
    trip_id = (await ctx.tx.execute(select(DS.c.trip_id).where(DS.c.id == sid))).scalar_one_or_none()
    if trip_id is None:
        raise DomainError("NOT_FOUND")
    t = await _trip_for(ctx, str(trip_id))
    s = (await ctx.tx.execute(select(DS).where(DS.c.id == sid).with_for_update())).mappings().one()
    return s, t


def _must_be(row: Any, statuses: tuple[str, ...], target: str, what: str = "status") -> None:
    if row[what] not in statuses:
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": row[what], "to": target})


async def _finish_trip_if_done(ctx: RequestContext, trip: Any, when: datetime) -> None:
    """The trip is COMPLETED once no stop is waiting or at the door. (The workflow also wants cash handed over and failed stops returned to the warehouse;
    those steps are not built yet, see CR-P3-44.)"""
    conn = ctx.tx
    waiting = (await conn.execute(select(func.count()).select_from(DS).where(DS.c.trip_id == trip["id"], DS.c.status.in_(UNRESOLVED)))).scalar_one()
    if waiting:
        return
    await conn.execute(update(DT).where(DT.c.id == trip["id"], DT.c.status == "IN_PROGRESS").values(status="COMPLETED", completed_at=when))
    await conn.execute(insert(DM).values(trip_id=trip["id"], stop_id=None, milestone_type="TRIP_COMPLETED", occurred_at=when, client_event_id=_derived("trip-completed", trip["id"]),
                                         recorded_by=ctx.principal.user_id))
    await write_audit(conn, ctx, action="trip.complete", entity_type="delivery_trip", entity_id=trip["id"], warehouse_id=trip["warehouse_id"],
                      before={"status": "IN_PROGRESS"}, after={"status": "COMPLETED"})


# ===================================================================================================================== milestones
async def _record_milestone(ctx: RequestContext, inp: dict) -> tuple[Any, bool]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    mtype = inp.get("milestoneType")
    trip_id, cid = parse_uuid(inp.get("tripId"), "input.tripId"), parse_uuid(inp.get("clientEventId"), "input.clientEventId")
    occurred = _when(inp.get("occurredAt"), "input.occurredAt", pr)
    lat, lon = _location(inp, pr)
    if mtype in SYSTEM_RECORDED:
        pr.add("input.milestoneType", "SYSTEM_RECORDED", "This milestone is written by the system when a delivery is completed, fails, or the trip ends.")
    elif mtype in TRIP_LEVEL and inp.get("stopId"):
        pr.add("input.stopId", "NOT_ALLOWED", "This milestone belongs to the trip, not to a stop.")
    elif mtype in STOP_LEVEL and not inp.get("stopId"):
        pr.add("input.stopId", "REQUIRED", "Say which stop this is about.")
    pr.raise_if_any()
    t = await _trip_for(ctx, str(trip_id))
    stop = None
    if mtype in STOP_LEVEL:
        stop = (await conn.execute(select(DS).where(DS.c.id == parse_uuid(inp["stopId"], "input.stopId"), DS.c.trip_id == t["id"]).with_for_update())).mappings().first()
        if stop is None:
            raise DomainError("VALIDATION_FAILED", fields=[{"path": "input.stopId", "code": "STOP_NOT_ON_TRIP", "message": "That stop is not on this trip."}])
    stop_id = stop["id"] if stop else None

    prior = (await conn.execute(select(DM).where(DM.c.client_event_id == cid))).mappings().first()
    if prior is not None:
        if (prior["trip_id"], prior["stop_id"], prior["milestone_type"], prior["recorded_by"]) == (t["id"], stop_id, mtype, p.user_id):
            return prior, True  # the same event again (FR-DLV-04 AC1)
        raise DomainError("IDEMPOTENCY_KEY_REUSED", "This client event id was used for a different milestone.")
    same = (await conn.execute(select(DM).where(DM.c.trip_id == t["id"], DM.c.milestone_type == mtype,
                                                (DM.c.stop_id == stop_id) if stop_id else DM.c.stop_id.is_(None)).limit(1))).mappings().first()
    if same is not None:
        return same, True  # idempotent by (stop, milestone)

    if occurred > _now() + CLOCK_SKEW:
        pr.add("input.occurredAt", "OCCURRED_IN_FUTURE", "The time is in the future.")
    elif t["handover_confirmed_at"] and occurred < t["handover_confirmed_at"]:
        pr.add("input.occurredAt", "BEFORE_HANDOVER", "That is earlier than the warehouse handover of this trip.")
    pr.raise_if_any()

    if mtype in TRIP_LEVEL:
        _must_be(t, ("HANDED_OVER", "IN_PROGRESS"), "IN_PROGRESS")
        if mtype == "TRIP_STARTED" and (await conn.execute(select(DM.c.id).where(DM.c.trip_id == t["id"], DM.c.milestone_type == "DEPARTED_WAREHOUSE"))).first() is None:
            raise DomainError("VALIDATION_FAILED", fields=[{"path": "input.milestoneType", "code": "OUT_OF_ORDER", "message": "Record the departure from the warehouse first."}])
        if t["status"] == "HANDED_OVER":
            await conn.execute(update(DT).where(DT.c.id == t["id"]).values(status="IN_PROGRESS", started_at=occurred))
            await write_audit(conn, ctx, action="trip.start", entity_type="delivery_trip", entity_id=t["id"], warehouse_id=t["warehouse_id"],
                              before={"status": "HANDED_OVER"}, after={"status": "IN_PROGRESS"})
    else:
        _must_be(t, ("IN_PROGRESS",), mtype)
        if mtype == "ARRIVED":
            _must_be(stop, ("PENDING",), "ARRIVED")
            await conn.execute(update(DS).where(DS.c.id == stop_id).values(status="ARRIVED", arrived_at=occurred))
        else:
            _must_be(stop, ("ARRIVED",), mtype)
    row = (await conn.execute(insert(DM).values(trip_id=t["id"], stop_id=stop_id, milestone_type=mtype, latitude=lat, longitude=lon, occurred_at=occurred, client_event_id=cid,
                                                recorded_by=p.user_id).returning(*DM.c))).mappings().one()
    if stop_id:  # the contract event carries a stop; trip-level milestones are not announced (CR-P3-43)
        await emit_event(conn, ctx, aggregate_type="delivery_trip", aggregate_id=t["id"], event_type="DeliveryMilestoneRecorded",
                         data={"tripId": t["id"], "stopId": stop_id, "milestoneType": mtype, "occurredAt": occurred})
    return row, False


async def record_milestone(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    row, _ = await _record_milestone(ctx, input)
    return to_gql(row)


# =================================================================================================================== verification
async def _consume_delivery_otp(ctx: RequestContext, shop_id: uuid.UUID, challenge_id: uuid.UUID, code: str) -> None:
    """The recipient's code, sent to the shop's phone. A wrong code counts an attempt that is kept even though the caller gets an error. A right one is consumed in the
    business transaction, so it is spent only if the verification is saved."""
    conn, now = ctx.tx, _now()
    ch = (await conn.execute(select(OTPC).where(OTPC.c.id == challenge_id))).mappings().first()
    phone = (await conn.execute(select(T.shops.c.phone).where(T.shops.c.id == shop_id))).scalar_one_or_none()
    if (ch is None or ch["consumed_at"] is not None or ch["purpose"] != "DELIVERY_VERIFICATION" or not phone
            or ch["destination_hash"] != otp_service.destination_hash(ctx, phone)):
        raise DomainError("OTP_INVALID")  # unknown, used, for another purpose or for another shop all look the same
    if ch["expires_at"] <= now:
        raise DomainError("OTP_EXPIRED")
    if ch["attempts"] >= ch["max_attempts"]:
        raise DomainError("OTP_RATE_LIMITED")
    if not hmac.compare_digest(ch["code_hash"], otp_service._code_hash(ctx, challenge_id, code.strip())):
        async with ctx.db.transaction() as c:
            await c.execute(update(OTPC).where(OTPC.c.id == challenge_id).values(attempts=ch["attempts"] + 1))
            await write_security_event(c, ctx, event_type="OTP_FAILURE", user_id=ctx.principal.user_id, detail={"purpose": "DELIVERY_VERIFICATION", "attempt": ch["attempts"] + 1})
        raise DomainError("OTP_INVALID")
    spent = await conn.execute(update(OTPC).where(OTPC.c.id == challenge_id, OTPC.c.consumed_at.is_(None)).values(consumed_at=now))
    if spent.rowcount != 1:
        raise DomainError("OTP_INVALID")


async def _verify(ctx: RequestContext, inp: dict) -> tuple[Any, bool]:
    p, conn = ctx.principal, ctx.tx
    s, t = await _stop_and_trip(ctx, inp.get("stopId"), "input.stopId")
    pr = Problems()
    name = pr.text(inp.get("recipientName"), "input.recipientName", required=True, maxlen=120)
    role, verified = inp.get("recipientRole"), inp.get("itemsVerified")
    note = pr.text(inp.get("discrepancyNote"), "input.discrepancyNote", maxlen=500)
    lines = {(r["order_item_id"], r["batch_id"]): r for r in (await conn.execute(select(DSI).where(DSI.c.stop_id == s["id"]).order_by(DSI.c.id).with_for_update())).mappings().all()}
    chosen: dict[tuple[uuid.UUID, uuid.UUID], tuple[int, int, str | None]] = {}
    seen: set[tuple[uuid.UUID, uuid.UUID]] = set()
    for k, it in enumerate(inp.get("items") or []):
        path = f"input.items[{k}]"
        key = (parse_uuid(it.get("orderItemId"), f"{path}.orderItemId"), parse_uuid(it.get("batchId"), f"{path}.batchId"))
        if key not in lines:
            pr.add(path, "NOT_ON_STOP", "This line is not on the stop.")
            continue
        if key in seen:
            pr.add(path, "DUPLICATE", "Each line can appear once.")
            continue
        seen.add(key)
        delivered = pr.integer(it.get("qtyDelivered"), f"{path}.qtyDelivered", 0, 1_000_000, required=True)
        rejected = pr.integer(it.get("qtyRejected"), f"{path}.qtyRejected", 0, 1_000_000, required=True)
        why = pr.text(it.get("rejectReason"), f"{path}.rejectReason", maxlen=200)
        if delivered is None or rejected is None:
            continue
        if delivered + rejected != lines[key]["qty_dispatched"]:
            pr.add(path, "QTY_MISMATCH", f"{lines[key]['qty_dispatched']} units were dispatched; delivered plus rejected must equal that.")  # FR-DLV-05 validation
        elif rejected and not why:
            pr.add(f"{path}.rejectReason", "REQUIRED", "Say why the units were rejected.")
        else:
            chosen[key] = (delivered, rejected, why if rejected else None)
    if set(lines) - seen:
        pr.add("input.items", "ITEMS_MISSING", "Every line on the stop must be accounted for.")
    short = sum(v[1] for v in chosen.values())
    if short and not note:
        pr.add("input.discrepancyNote", "REQUIRED", "Describe the shortage.")  # FR-DLV-05 AC2
    challenge, code = inp.get("otpChallengeId"), inp.get("otpCode")
    if (challenge is None) != (code is None):
        pr.add("input.otpCode", "OTP_INCOMPLETE", "Give both the challenge and the code, or neither.")
    pr.raise_if_any()

    existing = (await conn.execute(select(DV).where(DV.c.stop_id == s["id"]).with_for_update())).mappings().first()
    if existing is not None and (existing["recipient_name"], existing["recipient_role"], existing["items_verified"], existing["discrepancy_note"]) == (name, role, verified, note) \
            and all((lines[k]["qty_delivered"], lines[k]["qty_rejected"], lines[k]["reject_reason"]) == v for k, v in chosen.items()) \
            and (challenge is None or existing["otp_verified_at"] is not None):
        return existing, True  # the same verification again, also after the delivery was completed
    _must_be(t, ("IN_PROGRESS",), "VERIFIED")
    _must_be(s, ("ARRIVED",), "VERIFIED")
    otp_at = existing["otp_verified_at"] if existing else None
    if challenge is not None:
        order_shop = (await conn.execute(select(ORD.c.shop_id).where(ORD.c.id == s["order_id"]))).scalar_one()
        await _consume_delivery_otp(ctx, order_shop, parse_uuid(challenge, "input.otpChallengeId"), str(code))
        otp_at = _now()
    values = dict(recipient_name=name, recipient_role=role, items_verified=bool(verified), discrepancy_note=note, otp_verified_at=otp_at, verified_by=p.user_id)
    if existing is None:
        row = (await conn.execute(insert(DV).values(stop_id=s["id"], **values).returning(*DV.c))).mappings().one()
    else:
        row = (await conn.execute(update(DV).where(DV.c.id == existing["id"]).values(**values).returning(*DV.c))).mappings().one()
    for key, (delivered, rejected, why) in chosen.items():
        await conn.execute(update(DSI).where(DSI.c.id == lines[key]["id"]).values(qty_delivered=delivered, qty_rejected=rejected, reject_reason=why))
    await write_audit(conn, ctx, action="delivery.verify", entity_type="delivery_stop", entity_id=s["id"], warehouse_id=t["warehouse_id"],
                      after={"recipientRole": role, "itemsVerified": bool(verified), "rejectedUnits": short, "otpVerified": otp_at is not None})
    return row, False


async def record_verification(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    row, _ = await _verify(ctx, input)
    return to_gql(row)


# ============================================================================================================================ POD
async def _clean_file(conn, file_id: Any, purpose: str, rider: uuid.UUID, path: str, taken: uuid.UUID) -> Any:
    f = (await conn.execute(select(FILES).where(FILES.c.id == parse_uuid(file_id, path)).with_for_update())).mappings().first()
    if f is None or f["uploaded_by"] != rider or f["purpose"] != purpose:
        raise DomainError("VALIDATION_FAILED", fields=[{"path": path, "code": "FILE_NOT_FOUND", "message": "Use a file you uploaded for this purpose."}])
    if f["scan_status"] != "CLEAN":
        raise DomainError("FILE_NOT_CLEAN", details={"path": path})
    used = (await conn.execute(select(POD.c.id).where(((POD.c.photo_file_id == f["id"]) | (POD.c.signature_file_id == f["id"])), POD.c.stop_id != taken).limit(1))).first()
    if used is not None:
        raise DomainError("VALIDATION_FAILED", fields=[{"path": path, "code": "FILE_ALREADY_USED", "message": "This file is already evidence for another delivery."}])
    return f


async def _submit_pod(ctx: RequestContext, inp: dict) -> tuple[Any, bool]:
    p, conn = ctx.principal, ctx.tx
    s, t = await _stop_and_trip(ctx, inp.get("stopId"), "input.stopId")
    cid = parse_uuid(inp.get("clientEventId"), "input.clientEventId")
    pr = Problems()
    delivered_at = _when(inp.get("deliveredAt"), "input.deliveredAt", pr)
    lat, lon = _location(inp, pr)
    digest = pr.pattern(inp.get("evidenceSha256"), "input.evidenceSha256", _SHA, "SHA-256 digest", required=True)
    digest = digest.lower() if digest else None
    if inp.get("collection"):
        pr.add("input.collection", "COLLECTION_NOT_AVAILABLE", "Cash collection at the door is not available until payments are built; submit the delivery without it.")
    pr.raise_if_any()

    existing = (await conn.execute(select(POD).where(POD.c.stop_id == s["id"]))).mappings().first()
    if existing is not None:
        if existing["client_event_id"] == cid:
            return existing, True  # FR-DLV-06 AC3
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": s["status"], "to": "DELIVERED"})
    if (await conn.execute(select(POD.c.id).where(POD.c.client_event_id == cid))).first() is not None:
        raise DomainError("IDEMPOTENCY_KEY_REUSED", "This client event id was used for a different delivery.")
    _must_be(t, ("IN_PROGRESS",), "DELIVERED")
    _must_be(s, ("ARRIVED",), "DELIVERED")
    ver = (await conn.execute(select(DV).where(DV.c.stop_id == s["id"]))).mappings().first()
    if ver is None or not ver["items_verified"]:
        raise DomainError("VALIDATION_FAILED", fields=[{"path": "input.stopId", "code": "VERIFICATION_REQUIRED",
                                                       "message": "Verify the recipient and the items first, with the items confirmed."}])
    otp_ok = ver["otp_verified_at"] is not None
    if inp.get("otpVerified") and not otp_ok:
        pr.add("input.otpVerified", "OTP_NOT_VERIFIED", "No code was verified for this stop.")  # the server decides, not the phone
    if inp.get("signatureFileId") is None and not otp_ok:
        raise DomainError("POD_REQUIRED", "A signature or a verified code is needed, with a photo.")
    if delivered_at:
        if delivered_at > _now() + CLOCK_SKEW:
            pr.add("input.deliveredAt", "OCCURRED_IN_FUTURE", "The time is in the future.")
        elif s["arrived_at"] and delivered_at < s["arrived_at"]:
            pr.add("input.deliveredAt", "BEFORE_ARRIVAL", "That is earlier than the arrival at the stop.")
    pr.raise_if_any()
    photo = await _clean_file(conn, inp.get("photoFileId"), "POD_PHOTO", p.user_id, "input.photoFileId", s["id"])
    if inp.get("signatureFileId") is not None:
        await _clean_file(conn, inp["signatureFileId"], "POD_SIGNATURE", p.user_id, "input.signatureFileId", s["id"])
    if digest != photo["sha256"]:
        raise DomainError("VALIDATION_FAILED", fields=[{"path": "input.evidenceSha256", "code": "EVIDENCE_HASH_MISMATCH", "message": "The digest does not match the photo."}])
    lines = (await conn.execute(select(DSI).where(DSI.c.stop_id == s["id"]).with_for_update())).mappings().all()
    delivered_units, rejected_units = sum(r["qty_delivered"] for r in lines), sum(r["qty_rejected"] for r in lines)
    if delivered_units == 0:
        raise DomainError("VALIDATION_FAILED", fields=[{"path": "input.stopId", "code": "NOTHING_DELIVERED", "message": "Nothing was accepted; record a failed delivery instead."}])

    row = (await conn.execute(insert(POD).values(
        stop_id=s["id"], signature_file_id=parse_uuid(inp["signatureFileId"], "input.signatureFileId") if inp.get("signatureFileId") else None, photo_file_id=photo["id"],
        otp_verified=otp_ok, delivered_at=delivered_at, latitude=lat, longitude=lon, evidence_sha256=digest, client_event_id=cid, submitted_by=p.user_id).returning(*POD.c))).mappings().one()
    outcome = "PARTIALLY_DELIVERED" if rejected_units else "DELIVERED"
    await conn.execute(update(DS).where(DS.c.id == s["id"]).values(status=outcome, completed_at=delivered_at))
    per_item: dict[uuid.UUID, int] = defaultdict(int)
    for r in lines:
        per_item[r["order_item_id"]] += r["qty_delivered"]
    for item_id, qty in per_item.items():
        await conn.execute(update(OI).where(OI.c.id == item_id).values(delivered_qty=OI.c.delivered_qty + qty))
    o = (await conn.execute(select(ORD).where(ORD.c.id == s["order_id"]).with_for_update())).mappings().one()
    _must_be(o, ("DISPATCHED",), outcome)
    await conn.execute(update(ORD).where(ORD.c.id == o["id"]).values(status=outcome))
    await _history(conn, o["id"], "DISPATCHED", outcome, p.user_id, f"Trip {t['trip_number']}")
    await conn.execute(insert(DM).values(trip_id=t["id"], stop_id=s["id"], milestone_type="DELIVERED", occurred_at=delivered_at, client_event_id=_derived("stop-delivered", s["id"]),
                                         recorded_by=p.user_id, latitude=lat, longitude=lon))
    await emit_event(conn, ctx, aggregate_type="delivery_stop", aggregate_id=s["id"], event_type="DeliveryCompleted",
                     data={"stopId": s["id"], "orderId": o["id"], "tripId": t["id"], "deliveredAt": delivered_at})
    await write_audit(conn, ctx, action="delivery.complete", entity_type="delivery_stop", entity_id=s["id"], warehouse_id=t["warehouse_id"], before={"status": "ARRIVED"},
                      after={"status": outcome, "orderId": o["id"], "deliveredUnits": delivered_units, "rejectedUnits": rejected_units, "evidenceSha256": digest, "otpVerified": otp_ok})
    await _finish_trip_if_done(ctx, t, delivered_at)
    return row, False


async def submit_pod(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    row, _ = await _submit_pod(ctx, input)
    return to_gql(row)


# ================================================================================================================== failed delivery
async def _fail(ctx: RequestContext, stop_id: Any, reason: Any, cid_raw: Any) -> tuple[Any, bool]:
    p, conn = ctx.principal, ctx.tx
    s, t = await _stop_and_trip(ctx, stop_id)
    cid = parse_uuid(cid_raw, "clientEventId")
    code = str(reason or "").strip().upper()
    if code not in FAILURE_REASONS:
        raise DomainError("VALIDATION_FAILED", fields=[{"path": "reason", "code": "UNKNOWN_REASON", "message": "Use one of: " + ", ".join(FAILURE_REASONS) + "."}])
    prior = (await conn.execute(select(DM).where(DM.c.client_event_id == cid))).mappings().first()
    if prior is not None:
        if (prior["stop_id"], prior["milestone_type"], prior["recorded_by"]) == (s["id"], "FAILED", p.user_id):
            return s, True
        raise DomainError("IDEMPOTENCY_KEY_REUSED", "This client event id was used for a different event.")
    _must_be(t, ("IN_PROGRESS",), "FAILED")
    _must_be(s, UNRESOLVED, "FAILED")
    now = _now()
    await conn.execute(update(DS).where(DS.c.id == s["id"]).values(status="FAILED", failure_reason=code, completed_at=now))
    await conn.execute(insert(DM).values(trip_id=t["id"], stop_id=s["id"], milestone_type="FAILED", occurred_at=now, client_event_id=cid, recorded_by=p.user_id))
    o = (await conn.execute(select(ORD).where(ORD.c.id == s["order_id"]).with_for_update())).mappings().one()
    _must_be(o, ("DISPATCHED",), "FAILED_DELIVERY")
    await conn.execute(update(ORD).where(ORD.c.id == o["id"]).values(status="FAILED_DELIVERY"))
    await _history(conn, o["id"], "DISPATCHED", "FAILED_DELIVERY", p.user_id, code)
    await emit_event(conn, ctx, aggregate_type="delivery_stop", aggregate_id=s["id"], event_type="DeliveryFailed",
                     data={"stopId": s["id"], "orderId": o["id"], "tripId": t["id"], "reason": code})
    await write_audit(conn, ctx, action="delivery.fail", entity_type="delivery_stop", entity_id=s["id"], warehouse_id=t["warehouse_id"], reason=code,
                      before={"status": s["status"]}, after={"status": "FAILED", "orderId": o["id"]})
    await _finish_trip_if_done(ctx, t, now)
    return (await conn.execute(select(DS).where(DS.c.id == s["id"]))).mappings().one(), False


async def record_failed(ctx: RequestContext, *, stopId: str, reason: str, clientEventId: str) -> dict[str, Any]:
    row, _ = await _fail(ctx, stopId, reason, clientEventId)
    return to_gql(row)


# ============================================================================================================================ monitor
async def monitor(ctx: RequestContext, *, warehouseId: str | None, dateFrom: str | None, dateTo: str | None) -> dict[str, Any]:
    """Live trips, stops past their SLA and failed stops for the warehouses the caller may see (FR-DLV-09). A stop is late when its ETA has passed, or when it is still
    waiting more than `delivery.sla_minutes` after the goods left the warehouse."""
    p, conn = ctx.principal, ctx.tx
    sla = await get_setting_int(conn, "delivery.sla_minutes", DEFAULT_SLA_MINUTES)
    where: list[Any] = []
    if (flt := warehouse_filter(p, DT.c.warehouse_id)) is not None:
        where.append(flt)
    if warehouseId:
        wid = parse_uuid(warehouseId, "warehouseId")
        if not p.can_see_warehouse(wid):
            raise DomainError("NOT_FOUND")
        where.append(DT.c.warehouse_id == wid)
    lo, hi = day_range(dateFrom, dateTo)
    if lo:
        where.append(DT.c.planned_date >= lo.date())
    if hi:
        where.append(DT.c.planned_date < hi.date())
    now = _now()
    late_cond = (DS.c.status.in_(UNRESOLVED), DT.c.status.in_(("HANDED_OVER", "IN_PROGRESS")),
                 (DS.c.eta < now) | (DT.c.handover_confirmed_at < now - timedelta(minutes=sla)))
    live = select(DT).where(DT.c.status.in_(ACTIVE_TRIP), *where).order_by(DT.c.planned_date, DT.c.id).limit(MONITOR_LIMIT)
    late = select(DS).join(DT, DT.c.id == DS.c.trip_id).where(*late_cond, *where).order_by(DT.c.planned_date, DS.c.id).limit(MONITOR_LIMIT)
    failed = select(DS).join(DT, DT.c.id == DS.c.trip_id).where(DS.c.status == "FAILED", *where).order_by(DS.c.completed_at.desc(), DS.c.id).limit(MONITOR_LIMIT)
    by_status = dict((await conn.execute(select(DT.c.status, func.count()).where(*where).group_by(DT.c.status))).all())
    n_late = (await conn.execute(select(func.count()).select_from(DS.join(DT, DT.c.id == DS.c.trip_id)).where(*late_cond, *where))).scalar_one()
    n_failed = (await conn.execute(select(func.count()).select_from(DS.join(DT, DT.c.id == DS.c.trip_id)).where(DS.c.status == "FAILED", *where))).scalar_one()
    return {"activeTrips": [to_gql(r) for r in (await conn.execute(live)).mappings().all()], "lateStops": [to_gql(r) for r in (await conn.execute(late)).mappings().all()],
            "failedStops": [to_gql(r) for r in (await conn.execute(failed)).mappings().all()],
            "counts": {"tripsByStatus": {k: int(v) for k, v in by_status.items()}, "lateStops": int(n_late), "failedStops": int(n_failed), "slaMinutes": sla, "listLimit": MONITOR_LIMIT}}


# ======================================================================================================================== offline
async def _apply_event(ctx: RequestContext, kind: str, cid: Any, occurred: Any, payload: Any) -> bool:
    """Apply one queued event with the same rules as the live operation. Returns True when it had already been applied."""
    if not isinstance(payload, dict):
        raise DomainError("VALIDATION_FAILED", fields=[{"path": "payload", "code": "INVALID", "message": "The payload must be an object."}])
    if kind == "MILESTONE":
        return (await _record_milestone(ctx, {**payload, "clientEventId": cid, "occurredAt": payload.get("occurredAt") or occurred}))[1]
    if kind == "VERIFICATION":
        return (await _verify(ctx, payload))[1]
    if kind == "POD":
        return (await _submit_pod(ctx, {**payload, "clientEventId": cid, "deliveredAt": payload.get("deliveredAt") or occurred}))[1]
    if kind == "FAILED_DELIVERY":
        return (await _fail(ctx, payload.get("stopId"), payload.get("reason"), cid))[1]
    raise DomainError("VALIDATION_FAILED", fields=[{"path": "eventType", "code": "COLLECTION_NOT_AVAILABLE", "message": "Collections cannot be synced until payments are built."}])


async def sync_queue(ctx: RequestContext, *, events: list[dict]) -> list[dict[str, Any]]:
    """Replay a rider's queued events in the order given (FR-DLV-10). Each event is applied on its own: a rejected one leaves no trace and later events still get their turn.
    A trip that was reassigned, or a stop that already moved on, rejects the event so the app can show the rider the server's state."""
    if not events or len(events) > SYNC_MAX_EVENTS:
        raise DomainError("VALIDATION_FAILED", fields=[{"path": "events", "code": "RANGE", "message": f"Send between 1 and {SYNC_MAX_EVENTS} events."}])
    results: list[dict[str, Any]] = []
    for ev in events:
        cid = ev.get("clientEventId")
        try:
            async with ctx.tx.begin_nested():
                replay = await _apply_event(ctx, ev.get("eventType"), cid, ev.get("occurredAt"), ev.get("payload"))
            results.append({"clientEventId": cid, "outcome": "DUPLICATE" if replay else "APPLIED", "errorCode": None, "message": None})
        except DomainError as exc:
            results.append({"clientEventId": cid, "outcome": "REJECTED", "errorCode": exc.code, "message": str(exc)})
    await write_audit(ctx.tx, ctx, action="delivery.sync", entity_type="rider_queue", entity_id=ctx.principal.user_id,
                      after={"events": len(events), "applied": sum(r["outcome"] == "APPLIED" for r in results), "duplicates": sum(r["outcome"] == "DUPLICATE" for r in results),
                             "rejected": sum(r["outcome"] == "REJECTED" for r in results)})
    return results


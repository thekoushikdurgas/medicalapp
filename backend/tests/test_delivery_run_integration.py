"""FR-DLV-04..07, FR-DLV-09, FR-DLV-10: a rider's run. Milestones, verification, proof of delivery, failed delivery, the monitor and the offline queue.
Real database; order, stop, trip and file state are checked in tables."""
from __future__ import annotations

import hashlib
import hmac
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import insert, select, update

from app.db import tables as T
from app.services.numbering import today_ist
from tests.conftest import code_of
from tests.order_helpers import PK, fields, key, ok
from tests.shop_helpers import query_all, query_one
from tests.test_delivery_integration import HANDOVER, ACK, assign, make_rider, packed_order, plan

pytestmark = pytest.mark.integration

STOP_FIELDS = "id tripId orderId sequence status arrivedAt completedAt failureReason version"
MILE = "mutation($i: MilestoneInput!){ recordMilestone(input:$i){ id tripId stopId milestoneType occurredAt clientEventId recordedBy trip{ id status } stop{ id status } } }"
VERIFY = ("mutation($i: DeliveryVerificationInput!){ recordDeliveryVerification(input:$i){ id stopId recipientName recipientRole itemsVerified discrepancyNote otpVerifiedAt verifiedBy "
          "stop{ id status } } }")
POD = ("mutation($i: PodInput!, $k: String!){ submitDeliveryPod(input:$i, idempotencyKey:$k){ id stopId signatureFileId photoFileId otpVerified deliveredAt evidenceSha256 "
       "clientEventId submittedBy stop{ id status } photoFile{ id scanStatus } } }")
FAIL = "mutation($s: ID!, $r: String!, $c: ID!){ recordFailedDelivery(stopId:$s, reason:$r, clientEventId:$c){ " + STOP_FIELDS + " } }"
MON = ("query($w: ID, $f: Date, $t: Date){ deliveryMonitor(warehouseId:$w, dateFrom:$f, dateTo:$t){ activeTrips{ id status } lateStops{ id status } "
       "failedStops{ id failureReason } counts } }")
SYNC = "mutation($e: [SyncEventInput!]!){ syncQueue(events:$e){ clientEventId outcome errorCode message } }"

DM, DS, DSI, DT, DV, POD_T = T.delivery_milestones, T.delivery_stops, T.delivery_stop_items, T.delivery_trips, T.delivery_verifications, T.proof_of_delivery


def now_iso(delta: timedelta = timedelta()) -> str:
    return (datetime.now(timezone.utc) + delta).isoformat()


async def make_file(db, owner: dict, *, purpose: str = "POD_PHOTO", scan: str = "CLEAN") -> dict:
    fid, sha = uuid.uuid4(), hashlib.sha256(uuid.uuid4().bytes).hexdigest()
    async with db.transaction() as c:
        await c.execute(insert(T.files).values(id=fid, storage_key=f"test/{fid}", content_type="image/jpeg", size_bytes=2048, sha256=sha, purpose=purpose, scan_status=scan, uploaded_by=owner["id"]))
    return {"id": str(fid), "sha": sha}


class Run:
    """Two stops: a (six units from two batches) and b (two units), handed over to one rider."""

    def __init__(self, api, db, world, a, b, rider, trip):
        self.api, self.db, self.world, self.a, self.b, self.rider, self.trip = api, db, world, a, b, rider, trip
        self.stops = {s["orderId"]: s for s in trip["stops"]}
        for s in self.stops.values():
            s["items"].sort(key=lambda i: -i["qtyDispatched"])  # the larger batch first, so tests can name lines by position
        self.sa, self.sb = self.stops[a["order"]["id"]], self.stops[b["order"]["id"]]
        self.tok = self.admin = self.wh1 = None

    async def mile(self, mtype, stop=None, *, at=None, cid=None, tok=None, trip=None, **extra):
        inp = {"tripId": trip or self.trip["id"], "milestoneType": mtype, "occurredAt": at or now_iso(), "clientEventId": cid or str(uuid.uuid4()), **extra}
        if stop:
            inp["stopId"] = stop["id"]
        return await self.api.call(MILE, {"i": inp}, token=tok or self.tok)

    def lines(self, stop, rejects: dict | None = None) -> list[dict]:
        """Verification lines for a stop. `rejects` maps batch id to (rejected units, reason)."""
        out = []
        for it in stop["items"]:
            n, why = (rejects or {}).get(it["batchId"], (0, None))
            out.append({"orderItemId": it["orderItemId"], "batchId": it["batchId"], "qtyDelivered": it["qtyDispatched"] - n, "qtyRejected": n, "rejectReason": why})
        return out

    async def verify(self, stop, *, rejects=None, note=None, tok=None, role="OWNER", name="Mr Shopkeeper", verified=True, **extra):
        inp = {"stopId": stop["id"], "recipientName": name, "recipientRole": role, "itemsVerified": verified, "discrepancyNote": note, "items": self.lines(stop, rejects), **extra}
        return await self.api.call(VERIFY, {"i": inp}, token=tok or self.tok)

    async def pod_input(self, stop, *, sig=True, photo=None, cid=None, otp=False, **extra) -> dict:
        photo = photo or await make_file(self.db, self.rider)
        sig_file = await make_file(self.db, self.rider, purpose="POD_SIGNATURE") if sig is True else None
        return {"stopId": stop["id"], "photoFileId": photo["id"], "signatureFileId": sig_file["id"] if sig_file else None, "otpVerified": otp, "deliveredAt": now_iso(),
                "evidenceSha256": photo["sha"], "clientEventId": cid or str(uuid.uuid4()), **extra}

    async def pod(self, stop, *, k=None, tok=None, inp=None, **kw):
        return await self.api.call(POD, {"i": inp or await self.pod_input(stop, **kw), "k": k or key()}, token=tok or self.tok)

    async def arrive(self, stop):
        return ok(await self.mile("ARRIVED", stop))

    async def deliver(self, stop, **kw):
        await self.arrive(stop)
        ok(await self.verify(stop, **{k: v for k, v in kw.items() if k in ("rejects", "note")}))
        return ok(await self.pod(stop))

    async def stop_row(self, stop):
        return await query_one(self.db, select(DS).where(DS.c.id == uuid.UUID(stop["id"])))

    def stop_ids(self) -> list[uuid.UUID]:
        return [uuid.UUID(self.sa["id"]), uuid.UUID(self.sb["id"])]

    async def pods(self) -> list:
        return await query_all(self.db, select(POD_T).where(POD_T.c.stop_id.in_(self.stop_ids())))

    async def verifications(self) -> list:
        return await query_all(self.db, select(DV).where(DV.c.stop_id.in_(self.stop_ids())))

    async def trip_row(self):
        return await query_one(self.db, select(DT).where(DT.c.id == uuid.UUID(self.trip["id"])))

    async def event_types(self, aggregate_id) -> list[str]:
        return [e["event_type"] for e in await query_all(self.db, select(T.outbox_events.c.event_type).where(T.outbox_events.c.aggregate_id == uuid.UUID(aggregate_id))
                                                         .order_by(T.outbox_events.c.created_at, T.outbox_events.c.id))]


async def running(api, db, world, *, depart: bool = True) -> Run:
    a = await packed_order(api, db, world, 6, name="run-a", stock=((4, 100), (10, 200)))
    b = await packed_order(api, db, world, 2, name="run-b")
    rider = await make_rider(db, world, name="runner")
    admin, wh1, tok = await api.token(world.users["admin_a"]), await api.token(world.users["wh1"]), await api.token(rider)
    trip = ok(await assign(api, admin, plan([a, b], rider, warehouse=world.w1)))
    cartons = [str(r["id"]) for r in await query_all(db, select(PK.c.id).where(PK.c.order_id.in_([uuid.UUID(a["order"]["id"]), uuid.UUID(b["order"]["id"])])))]
    trip = ok(await api.call(HANDOVER, {"t": trip["id"], "c": {"cartonCount": len(cartons)}, "n": None, "k": key()}, token=wh1))
    ok(await api.call(ACK, {"t": trip["id"]}, token=tok))
    run = Run(api, db, world, a, b, rider, trip)
    run.tok, run.admin, run.wh1 = tok, admin, wh1
    if depart:
        ok(await run.mile("DEPARTED_WAREHOUSE"))
    return run


def short(run: Run) -> dict:
    """Reject one unit of the first batch of stop a."""
    return {run.sa["items"][0]["batchId"]: (1, "Damaged in transit")}


# ======================================================================================================================== milestones
async def test_milestones_are_ordered_and_idempotent(api, db, world):
    run = await running(api, db, world, depart=False)
    # nothing can happen on the road before the trip has started
    r = await run.mile("ARRIVED", run.sa)
    assert code_of(r) == "INVALID_STATE_TRANSITION" and r["errors"][0]["extensions"]["details"]["from"] == "HANDED_OVER"
    r = await run.mile("TRIP_STARTED")
    assert code_of(r) == "VALIDATION_FAILED" and fields(r) == [("input.milestoneType", "OUT_OF_ORDER")]
    # refusals
    for bad, why in (("DELIVERED", "SYSTEM_RECORDED"), ("FAILED", "SYSTEM_RECORDED"), ("TRIP_COMPLETED", "SYSTEM_RECORDED")):
        assert fields(await run.mile(bad)) == [("input.milestoneType", why)]
    assert fields(await run.mile("DEPARTED_WAREHOUSE", run.sa)) == [("input.stopId", "NOT_ALLOWED")]
    assert fields(await run.mile("ARRIVED")) == [("input.stopId", "REQUIRED")]
    assert fields(await run.mile("DEPARTED_WAREHOUSE", at=now_iso(timedelta(hours=1)))) == [("input.occurredAt", "OCCURRED_IN_FUTURE")]
    assert fields(await run.mile("DEPARTED_WAREHOUSE", at=now_iso(timedelta(days=-1)))) == [("input.occurredAt", "BEFORE_HANDOVER")]
    assert fields(await run.mile("DEPARTED_WAREHOUSE", latitude="22.5")) == [("input.latitude", "LOCATION_INCOMPLETE")]
    assert fields(await run.mile("DEPARTED_WAREHOUSE", latitude="122.5", longitude="88.3")) == [("input.latitude", "RANGE")]
    other = await api.token(await make_rider(db, world, name="runner-2"))
    assert code_of(await run.mile("DEPARTED_WAREHOUSE", tok=other)) == "TRIP_NOT_ASSIGNED"  # only the assigned rider
    for who in (run.admin, run.wh1, await api.token(world.users["shop"])):
        assert code_of(await run.mile("DEPARTED_WAREHOUSE", tok=who)) == "FORBIDDEN"
    assert code_of(await run.mile("DEPARTED_WAREHOUSE", trip=str(uuid.uuid4()))) == "NOT_FOUND"
    assert (await run.trip_row())["status"] == "HANDED_OVER" and not await query_all(db, select(DM.c.id).where(DM.c.trip_id == uuid.UUID(run.trip["id"])))  # the refusals wrote nothing

    # departing starts the trip
    cid = str(uuid.uuid4())
    first = ok(await run.mile("DEPARTED_WAREHOUSE", cid=cid, latitude="22.572646", longitude="88.363895"))
    assert first["trip"]["status"] == "IN_PROGRESS" and first["stopId"] is None
    t = await run.trip_row()
    assert t["status"] == "IN_PROGRESS" and t["started_at"] is not None
    assert ok(await run.mile("DEPARTED_WAREHOUSE", cid=cid))["id"] == first["id"]  # the same event again
    assert ok(await run.mile("DEPARTED_WAREHOUSE"))["id"] == first["id"]  # the same milestone under a new event id: idempotent by (stop, milestone)
    assert code_of(await run.mile("TRIP_STARTED", cid=cid)) == "IDEMPOTENCY_KEY_REUSED"  # an event id means one thing
    started = ok(await run.mile("TRIP_STARTED"))
    assert started["milestoneType"] == "TRIP_STARTED"
    assert len(await query_all(db, select(DM.c.id).where(DM.c.trip_id == uuid.UUID(run.trip["id"])))) == 2

    # at a stop: arrive, then verification started; each once, each in order
    assert code_of(await run.mile("VERIFICATION_STARTED", run.sa)) == "INVALID_STATE_TRANSITION"  # not yet arrived
    arrived = ok(await run.mile("ARRIVED", run.sa, latitude="22.5", longitude="88.3"))
    assert arrived["stop"]["status"] == "ARRIVED" and (await run.stop_row(run.sa))["arrived_at"] is not None
    assert ok(await run.mile("ARRIVED", run.sa))["id"] == arrived["id"]
    ok(await run.mile("VERIFICATION_STARTED", run.sa))
    assert code_of(await run.mile("ARRIVED", run.sb, trip=str(uuid.uuid4()))) == "NOT_FOUND"
    stray = await run.mile("ARRIVED", {"id": str(uuid.uuid4())})
    assert code_of(stray) == "VALIDATION_FAILED" and fields(stray) == [("input.stopId", "STOP_NOT_ON_TRIP")]
    assert (await run.event_types(run.trip["id"])).count("DeliveryMilestoneRecorded") == 2  # stop-level milestones are announced
    assert await query_one(db, select(DM.c.recorded_by).where(DM.c.id == uuid.UUID(arrived["id"]))) == {"recorded_by": run.rider["id"]}
    assert (await run.stop_row(run.sb))["status"] == "PENDING"


# ============================================================================================================ verification and delivery
async def test_a_stop_is_verified_and_delivered_with_proof(api, db, world):
    run = await running(api, db, world)
    sa, sb = run.sa, run.sb
    # nothing before arrival
    r = await run.verify(sa)
    assert code_of(r) == "INVALID_STATE_TRANSITION" and r["errors"][0]["extensions"]["details"]["from"] == "PENDING"
    await run.arrive(sa)
    r = await run.pod(sa)
    assert code_of(r) == "VALIDATION_FAILED" and fields(r) == [("input.stopId", "VERIFICATION_REQUIRED")]  # FR-DLV-06 AC1

    # --- verification rules (FR-DLV-05)
    assert fields(await run.verify(sa, name=" ")) == [("input.recipientName", "REQUIRED")]
    lines = run.lines(sa)
    bad = lambda items: api.call(VERIFY, {"i": {"stopId": sa["id"], "recipientName": "Owner", "recipientRole": "OWNER", "itemsVerified": True, "items": items}}, token=run.tok)  # noqa: E731
    assert fields(await bad(lines[:1])) == [("input.items", "ITEMS_MISSING")]
    assert fields(await bad([{**lines[0], "qtyDelivered": 99}, lines[1]])) == [("input.items[0]", "QTY_MISMATCH")]  # delivered plus rejected is what was dispatched
    assert fields(await bad([{**lines[0], "qtyDelivered": 3, "qtyRejected": 1, "rejectReason": None}, lines[1]])) == [("input.items[0].rejectReason", "REQUIRED")]
    assert fields(await bad([lines[0], lines[0]])) == [("input.items[1]", "DUPLICATE"), ("input.items", "ITEMS_MISSING")]
    assert fields(await bad([lines[0], {**lines[1], "batchId": str(uuid.uuid4())}])) == [("input.items[1]", "NOT_ON_STOP"), ("input.items", "ITEMS_MISSING")]
    assert fields(await run.verify(sa, rejects=short(run))) == [("input.discrepancyNote", "REQUIRED")]  # a shortage needs a description
    assert fields(await run.verify(sa, otpCode="123456")) == [("input.otpCode", "OTP_INCOMPLETE")]
    assert code_of(await run.verify(sb)) == "INVALID_STATE_TRANSITION"  # b has not been reached
    assert code_of(await run.verify(sa, tok=await api.token(await make_rider(db, world, name="runner-3")))) == "TRIP_NOT_ASSIGNED"
    assert code_of(await run.verify(sa, tok=run.wh1)) == "FORBIDDEN"
    assert not await run.verifications()  # nothing saved by any refusal

    v = ok(await run.verify(sa, rejects=short(run), note="One strip crushed", role="STAFF", name="Counter staff"))
    assert v["recipientRole"] == "STAFF" and v["itemsVerified"] is True and v["otpVerifiedAt"] is None and v["verifiedBy"] == str(run.rider["id"])
    items = {str(i["batch_id"]): i for i in await query_all(db, select(DSI).where(DSI.c.stop_id == uuid.UUID(sa["id"])))}
    first = items[sa["items"][0]["batchId"]]
    assert (first["qty_delivered"], first["qty_rejected"], first["reject_reason"]) == (3, 1, "Damaged in transit")  # FR-DLV-05 AC1: line by line
    assert (await run.stop_row(sa))["status"] == "ARRIVED"
    assert ok(await run.verify(sa, rejects=short(run), note="One strip crushed", role="STAFF", name="Counter staff"))["id"] == v["id"]  # the same again
    v2 = ok(await run.verify(sa, rejects=short(run), note="One strip crushed and one wet", role="OWNER", name="Mr Shopkeeper"))  # a correction before proof is accepted
    assert v2["id"] == v["id"] and v2["discrepancyNote"].endswith("wet") and v2["recipientRole"] == "OWNER"
    assert len(await run.verifications()) == 1

    # --- proof of delivery (FR-DLV-06)
    photo = await make_file(db, run.rider)
    no_proof = await run.pod(sa, sig=False)
    assert code_of(no_proof) == "POD_REQUIRED"  # no signature and no verified code
    assert code_of(await run.pod(sa, sig=False, otp=True)) == "POD_REQUIRED"  # claiming a code does not make one
    assert fields(await run.pod(sa, otp=True)) == [("input.otpVerified", "OTP_NOT_VERIFIED")]  # the server decides whether a code was verified
    pending = await make_file(db, run.rider, scan="PENDING_SCAN")
    r = await run.pod(sa, photo=pending)
    assert code_of(r) == "FILE_NOT_CLEAN"
    foreign = await make_file(db, world.users["wh1"])
    assert fields(await run.pod(sa, photo=foreign)) == [("input.photoFileId", "FILE_NOT_FOUND")]  # not the rider's file
    wrong_purpose = await make_file(db, run.rider, purpose="ATTACHMENT")
    assert fields(await run.pod(sa, photo=wrong_purpose)) == [("input.photoFileId", "FILE_NOT_FOUND")]
    assert fields(await run.pod(sa, photo={**photo, "sha": "0" * 64})) == [("input.evidenceSha256", "EVIDENCE_HASH_MISMATCH")]
    assert fields(await run.pod(sa, photo={**photo, "sha": "xyz"})) == [("input.evidenceSha256", "FORMAT")]
    assert fields(await run.pod(sa, photo=photo, collection={"amount": "100.00", "method": "CASH", "clientEventId": str(uuid.uuid4())})) == [("input.collection", "COLLECTION_NOT_AVAILABLE")]
    assert fields(await run.pod(sa, photo=photo, deliveredAt=now_iso(timedelta(hours=2)))) == [("input.deliveredAt", "OCCURRED_IN_FUTURE")]
    assert fields(await run.pod(sa, photo=photo, deliveredAt=now_iso(timedelta(hours=-2)))) == [("input.deliveredAt", "BEFORE_ARRIVAL")]
    assert code_of(await run.pod(sa, tok=run.wh1)) == "FORBIDDEN"
    assert code_of(await run.pod(sa, tok=await api.token(await make_rider(db, world, name="runner-4")))) == "TRIP_NOT_ASSIGNED"
    assert not await run.pods() and (await run.stop_row(sa))["status"] == "ARRIVED"

    cid, k = str(uuid.uuid4()), key()
    inp = await run.pod_input(sa, photo=photo, cid=cid, latitude="22.5", longitude="88.3")
    done = ok(await run.pod(sa, inp=inp, k=k))
    assert done["stop"]["status"] == "PARTIALLY_DELIVERED" and done["otpVerified"] is False and done["signatureFileId"] and done["photoFile"] == {"id": photo["id"], "scanStatus": "CLEAN"}
    assert done["submittedBy"] == str(run.rider["id"]) and done["evidenceSha256"] == photo["sha"]
    stop = await run.stop_row(sa)
    assert stop["status"] == "PARTIALLY_DELIVERED" and stop["completed_at"] is not None
    assert await query_one(db, select(T.orders.c.status).where(T.orders.c.id == uuid.UUID(run.a["order"]["id"]))) == {"status": "PARTIALLY_DELIVERED"}
    delivered = {str(r["id"]): r["delivered_qty"] for r in await query_all(db, select(T.order_items.c.id, T.order_items.c.delivered_qty).where(T.order_items.c.order_id == uuid.UUID(run.a["order"]["id"])))}
    assert list(delivered.values()) == [5]  # six dispatched, one rejected
    assert [r["packed_qty"] for r in await query_all(db, select(T.order_items.c.packed_qty).where(T.order_items.c.order_id == uuid.UUID(run.a["order"]["id"])))] == [6]
    hist = await query_all(db, select(T.order_status_history.c.to_status).where(T.order_status_history.c.order_id == uuid.UUID(run.a["order"]["id"])).order_by(T.order_status_history.c.created_at))
    assert [h["to_status"] for h in hist][-2:] == ["DISPATCHED", "PARTIALLY_DELIVERED"]
    assert "DeliveryCompleted" in await run.event_types(sa["id"])
    assert await query_one(db, select(DM.c.milestone_type).where(DM.c.stop_id == uuid.UUID(sa["id"]), DM.c.milestone_type == "DELIVERED")) == {"milestone_type": "DELIVERED"}
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(sa["id"]), T.audit_logs.c.action == "delivery.complete"))
    assert audit["after_data"]["deliveredUnits"] == 5 and audit["after_data"]["rejectedUnits"] == 1 and audit["warehouse_id"] == world.w1
    # retries (FR-DLV-06 AC3)
    assert ok(await run.pod(sa, inp=inp, k=k))["id"] == done["id"]  # same key and input: the stored answer
    assert ok(await run.pod(sa, inp=inp))["id"] == done["id"]  # a new key, same client event: the same proof
    assert code_of(await run.pod(sa)) == "INVALID_STATE_TRANSITION"  # a different proof for a finished stop
    assert ok(await run.verify(sa, rejects=short(run), note="One strip crushed and one wet", role="OWNER", name="Mr Shopkeeper"))["id"] == v["id"]  # replay after delivery changes nothing
    assert code_of(await run.verify(sa, role="STAFF")) == "INVALID_STATE_TRANSITION"  # a change after delivery does not
    assert len(await run.pods()) == 1 and (await run.trip_row())["status"] == "IN_PROGRESS"  # b is still to do

    # the same files cannot prove two deliveries
    await run.arrive(sb)
    ok(await run.verify(sb))
    assert fields(await run.pod(sb, photo=photo)) == [("input.photoFileId", "FILE_ALREADY_USED")]
    assert code_of(await run.pod(sb, cid=cid)) == "IDEMPOTENCY_KEY_REUSED"  # the client event id is spoken for
    full = ok(await run.pod(sb))
    assert full["stop"]["status"] == "DELIVERED"
    assert await query_one(db, select(T.orders.c.status).where(T.orders.c.id == uuid.UUID(run.b["order"]["id"]))) == {"status": "DELIVERED"}
    # every stop is resolved: the trip is complete and the rider is free again
    t = await run.trip_row()
    assert t["status"] == "COMPLETED" and t["completed_at"] is not None
    assert await query_one(db, select(DM.c.milestone_type).where(DM.c.trip_id == t["id"], DM.c.milestone_type == "TRIP_COMPLETED")) == {"milestone_type": "TRIP_COMPLETED"}
    assert code_of(await run.mile("VERIFICATION_STARTED", sb)) == "INVALID_STATE_TRANSITION"  # nothing new can happen on a finished trip
    duty = await api.call("mutation{ setRiderDuty(onDuty:false){ isOnDuty } }", token=run.tok)
    assert ok(duty)["isOnDuty"] is False


async def test_a_delivery_with_nothing_accepted_must_be_recorded_as_failed(api, db, world):
    run = await running(api, db, world)
    await run.arrive(run.sb)
    everything = {i["batchId"]: (i["qtyDispatched"], "Refused") for i in run.sb["items"]}
    ok(await run.verify(run.sb, rejects=everything, note="Shop refused the whole order"))
    assert fields(await run.pod(run.sb)) == [("input.stopId", "NOTHING_DELIVERED")]
    # a verification where the rider did not confirm the items does not allow proof
    await run.arrive(run.sa)
    ok(await run.verify(run.sa, verified=False))
    assert fields(await run.pod(run.sa)) == [("input.stopId", "VERIFICATION_REQUIRED")]
    assert (await run.stop_row(run.sb))["status"] == "ARRIVED"


# =========================================================================================================================== OTP
async def test_a_delivery_code_counts_as_proof(api, db, world, settings):
    run = await running(api, db, world)
    phones = {}
    for name, ctx in (("a", run.a), ("b", run.b)):
        shop_id = (await query_one(db, select(T.orders.c.shop_id).where(T.orders.c.id == uuid.UUID(ctx["order"]["id"]))))["shop_id"]
        phones[name] = "+9198" + str(uuid.uuid4().int)[:8]
        async with db.transaction() as c:
            await c.execute(update(T.shops).where(T.shops.c.id == shop_id).values(phone=phones[name]))
    phone = phones["a"]

    async def challenge(code="123456", *, to=phone, purpose="DELIVERY_VERIFICATION", ttl=timedelta(minutes=5)) -> str:
        cid = uuid.uuid4()
        async with db.transaction() as c:
            await c.execute(insert(T.otp_challenges).values(
                id=cid, user_id=None, purpose=purpose, destination_hash=hmac.new(settings.derived_key("otp-destination"), to.encode(), hashlib.sha256).hexdigest(),
                code_hash=hmac.new(settings.derived_key("otp"), f"{cid}:{code}".encode(), hashlib.sha256).hexdigest(), expires_at=datetime.now(timezone.utc) + ttl))
        return str(cid)

    async def attempts(cid: str) -> tuple[int, bool]:
        row = await query_one(db, select(T.otp_challenges.c.attempts, T.otp_challenges.c.consumed_at).where(T.otp_challenges.c.id == uuid.UUID(cid)))
        return row["attempts"], row["consumed_at"] is not None

    await run.arrive(run.sa)
    good = await challenge()
    r = await run.verify(run.sa, otpChallengeId=good, otpCode="000000")
    assert code_of(r) == "OTP_INVALID" and await attempts(good) == (1, False)  # the failed attempt is kept although the request failed
    assert code_of(await run.verify(run.sa, otpChallengeId=await challenge(to="+919800000000"), otpCode="123456")) == "OTP_INVALID"  # a code sent to another phone
    assert code_of(await run.verify(run.sa, otpChallengeId=await challenge(purpose="LOGIN"), otpCode="123456")) == "OTP_INVALID"
    assert code_of(await run.verify(run.sa, otpChallengeId=await challenge(ttl=timedelta(seconds=-5)), otpCode="123456")) == "OTP_EXPIRED"
    assert code_of(await run.verify(run.sa, otpChallengeId=str(uuid.uuid4()), otpCode="123456")) == "OTP_INVALID"
    # a right code, but the verification itself is invalid: the code is not spent
    r = await run.verify(run.sa, otpChallengeId=good, otpCode="123456", rejects=short(run))
    assert code_of(r) == "VALIDATION_FAILED" and await attempts(good) == (1, False)
    v = ok(await run.verify(run.sa, otpChallengeId=good, otpCode="123456"))
    assert v["otpVerifiedAt"] is not None and await attempts(good) == (1, True)
    assert code_of(await run.verify(run.sa, otpChallengeId=good, otpCode="123456", role="STAFF")) == "OTP_INVALID"  # a code is used once
    assert ok(await run.verify(run.sa, otpChallengeId=good, otpCode="123456"))["id"] == v["id"]  # the same verification again is not a new use
    # the code stands in for the signature
    done = ok(await run.pod(run.sa, sig=False, otp=True))
    assert done["otpVerified"] is True and done["signatureFileId"] is None and done["stop"]["status"] == "DELIVERED"
    # too many wrong guesses lock the challenge
    await run.arrive(run.sb)
    locked = await challenge(to=phones["b"])
    for _ in range(5):
        assert code_of(await run.verify(run.sb, otpChallengeId=locked, otpCode="999999")) == "OTP_INVALID"
    assert code_of(await run.verify(run.sb, otpChallengeId=locked, otpCode="123456")) == "OTP_RATE_LIMITED"
    assert not any("123456" in str(r) for r in await query_all(db, select(T.audit_logs.c.after_data).where(T.audit_logs.c.action == "delivery.verify")))  # codes are never written down


# ================================================================================================================== failed delivery
async def test_a_failed_delivery_returns_the_order_and_can_complete_the_trip(api, db, world):
    run = await running(api, db, world, depart=False)
    cid = str(uuid.uuid4())
    assert code_of(await api.call(FAIL, {"s": run.sa["id"], "r": "SHOP_CLOSED", "c": cid}, token=run.tok)) == "INVALID_STATE_TRANSITION"  # the trip has not started
    ok(await run.mile("DEPARTED_WAREHOUSE"))
    r = await api.call(FAIL, {"s": run.sa["id"], "r": "WHIM", "c": cid}, token=run.tok)
    assert code_of(r) == "VALIDATION_FAILED" and fields(r) == [("reason", "UNKNOWN_REASON")]
    for who in (run.wh1, run.admin):
        assert code_of(await api.call(FAIL, {"s": run.sa["id"], "r": "SHOP_CLOSED", "c": cid}, token=who)) == "FORBIDDEN"
    assert code_of(await api.call(FAIL, {"s": run.sa["id"], "r": "SHOP_CLOSED", "c": cid}, token=await api.token(await make_rider(db, world, name="runner-5")))) == "TRIP_NOT_ASSIGNED"
    f = ok(await api.call(FAIL, {"s": run.sa["id"], "r": "shop_closed", "c": cid}, token=run.tok))
    assert f["status"] == "FAILED" and f["failureReason"] == "SHOP_CLOSED" and f["completedAt"]
    assert await query_one(db, select(T.orders.c.status).where(T.orders.c.id == uuid.UUID(run.a["order"]["id"]))) == {"status": "FAILED_DELIVERY"}
    assert "DeliveryFailed" in await run.event_types(run.sa["id"])
    assert await query_one(db, select(DM.c.client_event_id).where(DM.c.stop_id == uuid.UUID(run.sa["id"]), DM.c.milestone_type == "FAILED")) == {"client_event_id": uuid.UUID(cid)}
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(run.sa["id"]), T.audit_logs.c.action == "delivery.fail"))
    assert audit["reason"] == "SHOP_CLOSED" and audit["warehouse_id"] == world.w1
    # retries
    assert ok(await api.call(FAIL, {"s": run.sa["id"], "r": "SHOP_CLOSED", "c": cid}, token=run.tok))["id"] == run.sa["id"]
    assert code_of(await api.call(FAIL, {"s": run.sa["id"], "r": "SHOP_CLOSED", "c": str(uuid.uuid4())}, token=run.tok)) == "INVALID_STATE_TRANSITION"
    assert code_of(await api.call(FAIL, {"s": run.sb["id"], "r": "SHOP_CLOSED", "c": cid}, token=run.tok)) == "IDEMPOTENCY_KEY_REUSED"
    assert len(await query_all(db, select(DM.c.id).where(DM.c.trip_id == uuid.UUID(run.trip["id"]), DM.c.milestone_type == "FAILED"))) == 1
    # a failed stop cannot be delivered or reached
    assert code_of(await run.mile("ARRIVED", run.sa)) == "INVALID_STATE_TRANSITION"
    assert (await run.trip_row())["status"] == "IN_PROGRESS"  # b is still waiting
    await run.deliver(run.sb)
    t = await run.trip_row()
    assert t["status"] == "COMPLETED"  # one delivered, one failed: nothing left to do on the road


# ==================================================================================================================== monitor (FR-DLV-09)
async def test_the_monitor_shows_live_late_and_failed_work_within_scope(api, db, world):
    run = await running(api, db, world)
    admin_b = await api.token(world.users["admin_b"])
    everything = {"w": None, "f": None, "t": None}
    mine = lambda r, part: {s["id"] for s in r[part]}  # noqa: E731
    r = ok(await api.call(MON, everything, token=run.admin))
    assert run.trip["id"] in [t["id"] for t in r["activeTrips"]] and not mine(r, "lateStops") & {run.sa["id"], run.sb["id"]}
    assert r["counts"]["slaMinutes"] == 480 and r["counts"]["tripsByStatus"]["IN_PROGRESS"] >= 1
    # a stop is late when its ETA has passed, or the goods left long ago
    async with db.transaction() as c:
        await c.execute(update(DS).where(DS.c.id == uuid.UUID(run.sa["id"])).values(eta=datetime.now(timezone.utc) - timedelta(minutes=10)))
    late = ok(await api.call(MON, {"w": str(world.w1), "f": None, "t": None}, token=run.wh1))
    assert mine(late, "lateStops") & {run.sa["id"], run.sb["id"]} == {run.sa["id"]}
    async with db.transaction() as c:
        await c.execute(update(DS).where(DS.c.id == uuid.UUID(run.sa["id"])).values(eta=None))
        await c.execute(update(DT).where(DT.c.id == uuid.UUID(run.trip["id"])).values(handover_confirmed_at=datetime.now(timezone.utc) - timedelta(hours=9)))
    late = ok(await api.call(MON, everything, token=run.admin))
    assert mine(late, "lateStops") >= {run.sa["id"], run.sb["id"]} and late["counts"]["lateStops"] >= 2
    await run.deliver(run.sa)
    after = ok(await api.call(MON, everything, token=run.admin))
    assert mine(after, "lateStops") & {run.sa["id"], run.sb["id"]} == {run.sb["id"]}
    ok(await api.call(FAIL, {"s": run.sb["id"], "r": "ADDRESS_NOT_FOUND", "c": str(uuid.uuid4())}, token=run.tok))
    done = ok(await api.call(MON, everything, token=run.admin))
    assert [s["failureReason"] for s in done["failedStops"] if s["id"] == run.sb["id"]] == ["ADDRESS_NOT_FOUND"] and done["counts"]["failedStops"] >= 1
    assert not mine(done, "lateStops") & {run.sa["id"], run.sb["id"]} and run.trip["id"] not in [t["id"] for t in done["activeTrips"]]
    assert done["counts"]["tripsByStatus"]["COMPLETED"] >= 1
    # dates and scope
    day = today_ist().isoformat()
    assert run.sb["id"] in mine(ok(await api.call(MON, {"w": None, "f": day, "t": day}, token=run.admin)), "failedStops")
    old = ok(await api.call(MON, {"w": None, "f": "2000-01-01", "t": "2000-01-02"}, token=run.admin))
    assert old["failedStops"] == [] and old["lateStops"] == [] and old["counts"]["tripsByStatus"] == {}
    other = ok(await api.call(MON, everything, token=admin_b))
    assert run.trip["id"] not in [t["id"] for t in other["activeTrips"]] and run.sb["id"] not in mine(other, "failedStops")  # outside admin B's warehouses
    assert code_of(await api.call(MON, {"w": str(world.w3), "f": None, "t": None}, token=run.wh1)) == "NOT_FOUND"
    for who in (run.tok, await api.token(world.users["shop"])):
        assert code_of(await api.call(MON, everything, token=who)) == "FORBIDDEN"


# ===================================================================================================================== offline queue
async def test_the_offline_queue_replays_in_order_and_idempotently(api, db, world):
    run = await running(api, db, world, depart=False)
    sa = run.sa
    photo, sig = await make_file(db, run.rider), await make_file(db, run.rider, purpose="POD_SIGNATURE")
    t0 = datetime.now(timezone.utc)

    def ev(kind, payload, n):
        return {"clientEventId": str(uuid.uuid4()), "eventType": kind, "payload": payload, "occurredAt": (t0 + timedelta(seconds=n)).isoformat()}

    depart, arrive = ev("MILESTONE", {"tripId": run.trip["id"], "milestoneType": "DEPARTED_WAREHOUSE"}, 1), ev("MILESTONE", {"tripId": run.trip["id"], "stopId": sa["id"], "milestoneType": "ARRIVED"}, 2)
    verify = ev("VERIFICATION", {"stopId": sa["id"], "recipientName": "Owner", "recipientRole": "OWNER", "itemsVerified": True, "items": run.lines(sa)}, 3)
    pod = ev("POD", {"stopId": sa["id"], "photoFileId": photo["id"], "signatureFileId": sig["id"], "otpVerified": False, "evidenceSha256": photo["sha"]}, 4)
    stranger = ev("MILESTONE", {"tripId": str(uuid.uuid4()), "stopId": str(uuid.uuid4()), "milestoneType": "ARRIVED"}, 5)
    collection = ev("COLLECTION", {"amount": "100.00", "method": "CASH"}, 6)
    early_pod = ev("POD", {"stopId": run.sb["id"], "photoFileId": photo["id"], "otpVerified": False, "evidenceSha256": photo["sha"]}, 7)  # b was never reached
    batch = [depart, arrive, verify, pod, stranger, collection, early_pod]
    out = ok(await api.call(SYNC, {"e": batch}, token=run.tok))
    assert [(r["clientEventId"], r["outcome"], r["errorCode"]) for r in out] == [
        (depart["clientEventId"], "APPLIED", None), (arrive["clientEventId"], "APPLIED", None), (verify["clientEventId"], "APPLIED", None), (pod["clientEventId"], "APPLIED", None),
        (stranger["clientEventId"], "REJECTED", "NOT_FOUND"), (collection["clientEventId"], "REJECTED", "VALIDATION_FAILED"), (early_pod["clientEventId"], "REJECTED", "INVALID_STATE_TRANSITION")]
    assert all(r["message"] for r in out if r["outcome"] == "REJECTED")
    # in order: the trip started, a arrived and was delivered, with the capture times the phone gave
    st = await run.stop_row(sa)
    assert st["status"] == "DELIVERED" and (await run.trip_row())["status"] == "IN_PROGRESS" and abs((st["arrived_at"] - (t0 + timedelta(seconds=2))).total_seconds()) < 0.01
    pod_row = await query_one(db, select(POD_T).where(POD_T.c.stop_id == uuid.UUID(sa["id"])))
    assert pod_row["client_event_id"] == uuid.UUID(pod["clientEventId"]) and abs((pod_row["delivered_at"] - (t0 + timedelta(seconds=4))).total_seconds()) < 0.01
    assert not await query_all(db, select(POD_T.c.id).where(POD_T.c.stop_id == uuid.UUID(run.sb["id"])))  # a rejected event leaves no trace
    # the same batch again: what was applied is a duplicate, what was refused is refused again
    again = ok(await api.call(SYNC, {"e": batch}, token=run.tok))
    assert [r["outcome"] for r in again] == ["DUPLICATE"] * 4 + ["REJECTED"] * 3
    assert len(await run.pods()) == 1 and len(await query_all(db, select(DM.c.id).where(DM.c.trip_id == uuid.UUID(run.trip["id"])))) == 3  # departed, arrived, delivered
    # conflicts: another rider's queue cannot touch this trip
    thief = await api.token(await make_rider(db, world, name="runner-6"))
    clash = ok(await api.call(SYNC, {"e": [ev("MILESTONE", {"tripId": run.trip["id"], "stopId": run.sb["id"], "milestoneType": "ARRIVED"}, 8)]}, token=thief))
    assert [(r["outcome"], r["errorCode"]) for r in clash] == [("REJECTED", "TRIP_NOT_ASSIGNED")]  # FR-DLV-10 AC2
    # failures in the queue: an unknown kind, and sizes
    junk = ok(await api.call(SYNC, {"e": [ev("MILESTONE", "not an object", 9)]}, token=run.tok))
    assert junk[0]["outcome"] == "REJECTED" and junk[0]["errorCode"] == "VALIDATION_FAILED"
    fail = ev("FAILED_DELIVERY", {"stopId": run.sb["id"], "reason": "SHOP_CLOSED"}, 10)
    assert [r["outcome"] for r in ok(await api.call(SYNC, {"e": [fail, fail]}, token=run.tok))] == ["APPLIED", "DUPLICATE"]
    assert (await run.trip_row())["status"] == "COMPLETED"
    assert code_of(await api.call(SYNC, {"e": []}, token=run.tok)) == "VALIDATION_FAILED"
    assert code_of(await api.call(SYNC, {"e": [ev("MILESTONE", {}, n) for n in range(101)]}, token=run.tok)) == "VALIDATION_FAILED"
    for who in (run.admin, run.wh1):
        assert code_of(await api.call(SYNC, {"e": [depart]}, token=who)) == "FORBIDDEN"
    audit = await query_all(db, select(T.audit_logs.c.after_data).where(T.audit_logs.c.action == "delivery.sync", T.audit_logs.c.actor_user_id == run.rider["id"]).order_by(T.audit_logs.c.created_at))
    assert audit[0]["after_data"] == {"events": 7, "applied": 4, "duplicates": 0, "rejected": 3}

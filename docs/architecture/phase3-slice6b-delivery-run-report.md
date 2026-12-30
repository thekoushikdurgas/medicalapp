# Phase 3 – Slice 6b: A rider's run (milestones, verification, proof of delivery, failures, monitor, offline queue)

Status: **Phase 3 gate NOT PASS / IN PROGRESS.** Slice 6b is complete and verified, with two operations deliberately left out (section 6). Slice 6a is in `phase3-slice6a-delivery-report.md`.

## 1. Deliverables

6 operations, now 103 of 164 implemented (was 97). Delivery is 13 of 15.

| Operation | Roles | Behaviour |
|---|---|---|
| `recordMilestone` | DELIVERY (own trip) | `DEPARTED_WAREHOUSE` and `TRIP_STARTED` belong to the trip. `ARRIVED` and `VERIFICATION_STARTED` belong to a stop. The first departure moves the trip from HANDED_OVER to IN_PROGRESS. `DELIVERED`, `FAILED` and `TRIP_COMPLETED` are refused (`SYSTEM_RECORDED`): the system writes them when proof is accepted, a delivery fails, or the last stop is resolved. |
| `recordDeliveryVerification` | DELIVERY | Recipient name and role. Every stop line must be accounted for, and delivered plus rejected must equal dispatched. A rejection needs a reason, and any rejection needs a discrepancy note. An optional delivery code is checked here. |
| `submitDeliveryPod` | DELIVERY | The stop becomes DELIVERED or PARTIALLY_DELIVERED, the order follows, and `order_items.delivered_qty` is updated. A `DeliveryCompleted` event, a `DELIVERED` milestone and an audit row are written. |
| `recordFailedDelivery` | DELIVERY | Reason must be from a list. The stop becomes FAILED, the order FAILED_DELIVERY, with a `DeliveryFailed` event. |
| `deliveryMonitor` | SUPER_ADMIN, ADMIN, WAREHOUSE | Live trips, late stops, failed stops and counts, within the caller's warehouse scope. |
| `syncQueue` | DELIVERY | Replays queued events in the order given, one savepoint each. Results are APPLIED, DUPLICATE or REJECTED with the error code. |

Changed files:
- New: `backend/app/services/delivery_run.py`, `backend/tests/test_delivery_run_integration.py` (7 tests).
- Edited:
  - `backend/app/graphql/handlers/delivery.py` (6 handlers plus nested fields for milestones, verifications and proofs).
  - `backend/app/services/picking.py` (defect fix, see section 3).
  - `backend/tests/test_contract_edge_integration.py` (the "not implemented" probe is now `notificationDelivery`, because `deliveryMonitor` is implemented).
  - `backend/tests/test_orders_integration.py` (a listing test hid its own rows behind the default page size, see section 3).
- Regenerated: `phase3-operation-status.md` and `.csv`.

## 2. Rules enforced (all backend-side)

- **Authorisation:** only the rider who holds the trip may act (`TRIP_NOT_ASSIGNED` otherwise). A trip or stop that does not exist gives NOT_FOUND. Staff roles are refused on rider operations by role.
- **State order:**
  - Stop work needs the trip IN_PROGRESS.
  - `ARRIVED` needs the stop PENDING.
  - `VERIFICATION_STARTED` and verification need ARRIVED.
  - Proof needs a saved verification with items confirmed (`VERIFICATION_REQUIRED`).
  - `TRIP_STARTED` needs `DEPARTED_WAREHOUSE` first (`OUT_OF_ORDER`).
- **Times:**
  - The capture time is accepted but not in the future (5-minute skew), and not before the warehouse handover or the arrival.
  - Rows keep the capture time. Late sync can be seen as `created_at` after `occurred_at`.
- **Idempotency:**
  - Milestones are unique by client event id, and by (trip, stop, type).
  - A client event id reused for something different gives `IDEMPOTENCY_KEY_REUSED`.
  - Proof is unique per stop. The same client event again returns the stored proof, and a different proof for a finished stop gives `INVALID_STATE_TRANSITION`.
  - A verification repeated unchanged is a no-op, also after delivery.
- **Proof of delivery:**
  - A signature file or a code verified in this stop's verification is required, plus a photo (`POD_REQUIRED`). The phone's `otpVerified` is only a claim: the server checks it against the verification (`OTP_NOT_VERIFIED`).
  - Files must be the rider's own, with the right purpose (`POD_PHOTO` or `POD_SIGNATURE`) and scan status CLEAN (`FILE_NOT_CLEAN`). The same file cannot be evidence for two stops (`FILE_ALREADY_USED`).
  - `evidenceSha256` must equal the photo's stored digest (`EVIDENCE_HASH_MISMATCH`).
  - Nothing accepted at all gives `NOTHING_DELIVERED`: record a failed delivery instead.
  - A `collection` is refused (`COLLECTION_NOT_AVAILABLE`), see section 6.
- **Delivery code:**
  - It must be a `DELIVERY_VERIFICATION` challenge sent to the shop's phone, unused, unexpired and under its attempt limit.
  - A wrong code adds an attempt that is kept even though the request fails. A right code is spent in the business transaction, so it is spent only if the verification is saved.
  - Codes are never written to audit rows.
- **Trip completion:** the trip becomes COMPLETED, with a `TRIP_COMPLETED` milestone, when no stop is PENDING or ARRIVED. That frees the rider's capacity and allows going off duty.
- **Monitor:** a stop is late when its ETA has passed, or when it is still waiting more than `delivery.sla_minutes` (default 480) after handover. Lists are capped at 200 rows and the counts are exact.
- **Offline queue:**
  - 1 to 100 events per call, each applied with the same rules as the live operation.
  - A rejected event rolls back only itself and later events still run.
  - Another rider's events, and stops that moved on, are REJECTED (FR-DLV-10 AC2). `COLLECTION` events are REJECTED.
  - Capture times from the phone are kept.
  - One audit row summarises each call.

## 3. Commands and actual output

```
powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q tests/test_delivery_run_integration.py
7 passed, 2 warnings in 52.44s

powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q          (full suite, final)
421 passed, 2 warnings in 293.62s (0:04:53)

python -m ruff check .                         -> All checks passed!
python scripts\phase2\p2_99_validate.py        -> Phase 2 validator: 51/51 checks passed
python scripts\phase3\p3_90_status.py          -> 103 of 164 catalogue operations have handlers (delivery 13 of 15)
```

Defects found while testing:
1. **Product defect (slice 5):** packing never set `order_items.packed_qty`, which stayed 0. The database constraint `ck_order_items_stages` (`delivered_qty <= packed_qty`) rejected the first delivery with an INTERNAL_ERROR. Fixed in `picking.verify_and_pack`, which now records packed units per line. The delivery test asserts `packed_qty == 6`.
2. **Test fragility:** `test_orders_are_listed_within_scope_and_filtered` assumed all orders fit one page. The session database is shared, so it started failing as other tests added orders. It now asks for its own orders by id.
3. Test mistakes in my new tests (replaying a key with different input, a shop without a phone, an expected code that was really a state error). The product behaved correctly in each case.

## 4. Traceability

| Requirement | Operation(s) | Tables | Tests |
|---|---|---|---|
| FR-DLV-04 milestones | `recordMilestone` | `delivery_milestones`, `delivery_trips`, `delivery_stops`, `outbox_events` | `test_milestones_are_ordered_and_idempotent` |
| FR-DLV-05 verification | `recordDeliveryVerification` | `delivery_verifications`, `delivery_stop_items`, `otp_challenges` | `test_a_stop_is_verified_and_delivered_with_proof`, `test_a_delivery_code_counts_as_proof` |
| FR-DLV-06 proof and completion | `submitDeliveryPod` | `proof_of_delivery`, `files`, `delivery_stops`, `orders`, `order_items`, `order_status_history` | `test_a_stop_is_verified_and_delivered_with_proof`, `test_a_delivery_with_nothing_accepted_must_be_recorded_as_failed` |
| FR-DLV-07 failure (AC2 not met, see CRs) | `recordFailedDelivery` | `delivery_stops`, `delivery_milestones`, `orders` | `test_a_failed_delivery_returns_the_order_and_can_complete_the_trip` |
| FR-DLV-09 monitor (AC2 not met, see CRs) | `deliveryMonitor` | `delivery_trips`, `delivery_stops` | `test_the_monitor_shows_live_late_and_failed_work_within_scope` |
| FR-DLV-10 offline | `syncQueue` | all of the above | `test_the_offline_queue_replays_in_order_and_idempotently` |

## 5. Decisions I took on defaults (please confirm or change)

1. A proof requires a saved verification with items confirmed, a photo, and either a signature or a code verified for that stop (OQ-08 default).
2. `evidenceSha256` is defined as the SHA-256 of the photo file.
3. Failure reasons are the codes `SHOP_CLOSED`, `RECIPIENT_UNAVAILABLE`, `ADDRESS_NOT_FOUND`, `DELIVERY_REFUSED`, `UNSAFE_LOCATION` and `OTHER`. The contract only says `String`.
4. A delivery code is bound to the shop's `phone`. If the shop has none, a code cannot be used.
5. Delivered plus rejected must equal dispatched on every line. Every unit is either accepted or rejected.
6. A trip completes when every stop is resolved, even though the workflow spec also wants cash handed over and failed stops returned to the warehouse (CR-P3-44).
7. The default SLA is 480 minutes, from the setting `delivery.sla_minutes`.
8. Acknowledging the handover is not required before departing.

## 6. Not built, and why

- `confirmCashHandover`: depends on the finance module (payments and ledger).
- `deliveryStatusUpdated` subscription: needs the subscription gateway.
- Cash collection at the door: `PodInput.collection` is refused until payments exist. Nothing is recorded, so no money state can drift.

## 7. Contract gaps (continuing from CR-P3-38)

- CR-P3-39: no operation gives a rider an upload ticket for `POD_PHOTO` or `POD_SIGNATURE` files. Proof cannot be completed end to end through the API until one exists. The tests insert clean file rows directly. **This is the main blocker for a working rider app.**
- CR-P3-40: no operation issues a `DELIVERY_VERIFICATION` code to the shop. Verification checks one, but only a test can create it.
- CR-P3-41: `DeliveryMilestone` has no "synced late" field (FR-DLV-04 AC2). It can be derived from `createdAt` and `occurredAt`.
- CR-P3-42: no operation lets the warehouse confirm a failed stop's return, so FR-DLV-07 AC2 is not met. `RETURNED_TO_WAREHOUSE` is never set, and failed stock is not re-entered.
- CR-P3-43: the `DeliveryMilestoneRecorded` event requires a stop, so trip-level milestones are not announced.
- CR-P3-44: trip completion ignores cash handover and return confirmation until those exist.
- CR-P3-45: no operation views proof artefacts, so the audited view in FR-DLV-09 AC2 is not built. Downloads go through `/v1/files/{id}/content`, which already writes an audit row, but its access check does not cover `POD_PHOTO` for staff (it only allows the uploader or SUPER_ADMIN).
- A delivery shortage (`qty_rejected`) is stored on the stop items, but nothing opens a return or credit case yet (FR-DLV-05 AC2). That belongs to the returns slice.

## 8. Risks carried

- All risks listed in the slice 6a report still apply: no reservation or offer expiry job, equal `audit_logs` timestamps within a transaction, no Redis rate limiting, no malware engine, OTP provider OQ-03 open, `credit.dual_control_threshold` unset, single-node file storage, no performance evidence, the expiry job (FR-INV-06 AC1) not built.
- No credit exposure is converted to a receivable at dispatch or delivery (finance).
- No geofence is applied to coordinates. They are stored as given.
- The shared test database means tests must not assume a clean table. I fixed one test that did.
- Decisions in the 3a–6a reports remain unanswered. I'm proceeding on my defaults.

## 9. Gate decision

- Slice 6b: **PASS** on its own 7 tests, the full suite (421 passed), ruff and the Phase 2 validator, for the operations in scope.
- Phase 3 gate: **NOT PASS / IN PROGRESS.** 61 of 164 operations are unbuilt.
- Remaining:
  - Finance: payments, invoices, ledger and `confirmCashHandover`.
  - Returns.
  - Comms.
  - Governance.
  - Identity items.
  - The outbox publisher worker and the subscription gateway.
  - Contract-change items CR-P3-11 and CR-P3-12.
  - The upload ticket for POD files (CR-P3-39), which needs a decision on whether to add an operation or reuse the REST upload route.

Stopping here for approval.

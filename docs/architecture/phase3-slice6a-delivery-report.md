# Phase 3 – Slice 6a: Delivery trips, duty, offers, handover

Status: **Phase 3 gate NOT PASS / IN PROGRESS.** Slice 6a is complete and verified. Slice 6b and the later modules are not built.

## 1. Deliverables

7 operations, now 97 of 164 implemented (was 90).

| Operation | Roles | Behaviour |
|---|---|---|
| `assignDeliveryBoy` | warehouse / admin roles | Plans a trip from PACKED orders. With a rider and `offerExpiresInMinutes` the trip is OFFERED and a `trip_offers` row is written. With a rider only, it is ASSIGNED. With no rider it is PLANNED (the queue). |
| `deliveryTrips` | DELIVERY, staff | A rider sees own trips. Staff see their warehouse scope. Filters: warehouse, rider, statuses, ids, trip-number search, planned dates. Ordered by planned date then id, with cursor paging. |
| `riderTripsAndEarnings` | DELIVERY | Profile, live offers, current trip, earnings in a date range, accrued and paid totals. |
| `setRiderDuty` | DELIVERY | Needs a VERIFIED profile. Going off duty is refused while the rider holds a HANDED_OVER or IN_PROGRESS trip. |
| `respondToTripOffer` | DELIVERY | ACCEPT re-checks the rider and gives ASSIGNED. DECLINE returns the trip to PLANNED with the rider cleared. |
| `confirmHandover` | WAREHOUSE | Carton checklist, reservation check, DISPATCH stock movements, reservations CONSUMED, orders DISPATCHED, trip HANDED_OVER. |
| `acknowledgeHandover` | DELIVERY | Sets `rider_acknowledged_at`. |

Changed files:
- New: `backend/app/services/delivery.py`, `backend/app/graphql/handlers/delivery.py`, `backend/tests/test_delivery_integration.py` (7 tests).
- Edited: `backend/app/graphql/handlers/__init__.py`, `backend/app/services/pagination.py` (the paginator now decodes `date` cursors), `backend/tests/test_contract_edge_integration.py` (the NOT_IMPLEMENTED probe is now `deliveryMonitor`, because `deliveryTrips` is implemented).
- Regenerated: `phase3-operation-status.md` and `.csv`.

## 2. Rules enforced (all backend-side)

- **Planning:**
  - Orders must be PACKED, in the trip's warehouse, and not on another live trip (`ALREADY_ON_TRIP`).
  - Duplicate orders are rejected.
  - `plannedDate` runs from today to +30 days, with at most 50 stops.
  - Each stop keeps an address snapshot. Stop items are aggregated from `package_items` by (order item, batch).
- **Rider eligibility:**
  - Active DELIVERY user (`NOT_A_RIDER`).
  - Verified profile (`RIDER_NOT_VERIFIED`).
  - On duty (`RIDER_OFF_DUTY`).
  - Serves the warehouse (`RIDER_NOT_IN_WAREHOUSE`).
  - Under the active-trip cap (`RIDER_AT_CAPACITY`). The cap defaults to 3 and comes from the setting `delivery.max_active_trips_per_rider`.
  - The rider profile row is locked while checking.
- **Offers:**
  - Lapsed offers are marked EXPIRED, and their trips go back to PLANNED, whenever a mutation runs.
  - Another rider's offer returns NOT_FOUND.
  - Repeating the same answer is a no-op. A different answer after resolution gives `INVALID_STATE_TRANSITION`.
- **Handover:**
  - The trip must be ASSIGNED.
  - `cartonCount` is required and must match the packages (`REQUIRED`, `CARTON_COUNT_MISMATCH`). Optional `cartonIds` must match (`CARTON_MISMATCH`).
  - Active reservations must equal the manifest (`STOCK_CONFLICT`).
  - It runs in one transaction with audit (`trip.handover`) and the `TripHandedOver` outbox event.
  - Confirming again is a no-op. Replaying the same key with different input gives `IDEMPOTENCY_KEY_REUSED`.
- **Events:** `TripAssigned`, `TripOffered`, `TripOfferResponded`, `TripHandedOver`.

## 3. Commands and actual output

```
powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q tests/test_delivery_integration.py
7 passed, 2 warnings in 31.91s

powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q          (full suite, before the edge-test probe fix)
1 failed, 413 passed, 2 warnings in 302.68s (0:05:02)
FAILED tests/test_contract_edge_integration.py::test_unimplemented_operation_answers_not_implemented_after_authorisation

powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q tests/test_contract_edge_integration.py   (after the probe fix)
9 passed, 2 warnings in 4.63s

python -m ruff check .                         -> All checks passed!
python scripts\phase2\p2_99_validate.py        -> Phase 2 validator: 51/51 checks passed
python scripts\phase3\p3_90_status.py          -> 97 of 164 catalogue operations have handlers (delivery 7 of 15)
```

Full suite re-run after the probe fix:

```
414 passed, 2 warnings in 229.87s (0:03:49)
```

Defects found while testing: all were in my tests, not in the product code, except one.
- Product defect: the paginator could not decode `date` cursors. Fixed in `pagination._dec`.
- Test errors: the handover replay omitted the original note (the system correctly refused it as `IDEMPOTENCY_KEY_REUSED`). The settings row used an invalid `value_type` (`INTEGER`; the DB allows `INT`). One test sent an unparsable date, which GraphQL rejects before it reaches the handler. The listing test used `first: 2`.
- Lint: removed two unused loop variables.

## 4. Traceability

| Requirement | Operation(s) | Tables | Tests |
|---|---|---|---|
| FR-DLV-01 trip planning and rider assignment (AC2 reassignment and AC3 COD amount not met, see CRs) | `assignDeliveryBoy`, `deliveryTrips` | `delivery_trips`, `delivery_stops`, `delivery_stop_items`, `trip_offers`, `rider_profiles` | `test_trip_is_planned_handed_over_and_acknowledged`, `test_planning_rules`, `test_a_rider_holds_a_limited_number_of_active_trips`, `test_trips_are_listed_within_scope` |
| Trip offers | `respondToTripOffer` | `trip_offers`, `delivery_trips` | `test_offer_accept_decline_and_timeout_return_the_trip_to_the_queue`, `test_accepting_an_offer_assigns_the_trip` |
| Rider duty and earnings | `setRiderDuty`, `riderTripsAndEarnings` | `rider_profiles`, `rider_earnings` | `test_rider_duty_and_dashboard` |
| FR-DLV-03 handover | `confirmHandover`, `acknowledgeHandover` | `stock_movements`, `stock_reservations`, `orders`, `order_status_history` | `test_trip_is_planned_handed_over_and_acknowledged` |

## 5. Decisions I took on defaults (please confirm or change)

1. An offer is created only when `offerExpiresInMinutes` is given. Otherwise it is a direct assignment.
2. Re-planning an order that sits on a rider-less PLANNED trip removes it from that trip, and an emptied trip is CANCELLED. This is a workaround for CR-P3-35.
3. Offers expire lazily inside mutations. There is no background job.
4. The default cap is 3 active trips per rider.
5. Staff receive an empty rider dashboard.
6. Handover consumes reservations and sets DISPATCHED. No invoice or challan is created, and credit exposure is not converted to a receivable. That belongs to finance.

## 6. Contract gaps (continuing from CR-P3-33)

- CR-P3-34: there is no reassignment operation, so "keeps history and notifies both riders" (FR-DLV-01 AC2) is not met.
- CR-P3-35: there is no operation to offer or assign an existing PLANNED trip.
- CR-P3-36: `deliveryTrips` has no queue filter, and there is no `Order.trip`.
- CR-P3-37: there is no offer-expiry job.
- CR-P3-38: `riderTripsAndEarnings` takes no rider argument, so staff cannot view a rider.
- COD amount on stops (FR-DLV-01 AC3) is unavailable until payment or invoice fields exist.
- The challan is not issued at dispatch (finance).

## 7. Risks carried

- No reservation-expiry job (CR-P3-28) and no offer-expiry job (CR-P3-37).
- `audit_logs` timestamps are equal within one transaction.
- No Redis rate limiting. No malware engine. OTP provider is still OQ-03. `credit.dual_control_threshold` is unset. Storage is single-node filesystem. No performance evidence. The expiry job (FR-INV-06 AC1) is not built.
- Warehouses created outside `createWarehouse` have no policy row.
- Decisions in the slice 3a–5 reports are still unanswered, and I'm proceeding on my defaults.

## 8. Gate decision

- Slice 6a: **PASS** on its own tests, ruff, the Phase 2 validator and the status script. Full suite: 414 passed.
- Phase 3 gate: **NOT PASS / IN PROGRESS.** 67 of 164 operations are unbuilt.
- Remaining:
  - Delivery 6b: `recordMilestone`, `recordDeliveryVerification`, `submitDeliveryPod`, `recordFailedDelivery`, `confirmCashHandover`, `deliveryMonitor`, `syncQueue`, and the `deliveryStatusUpdated` subscription. The subscription needs a gateway, and cash handover depends on finance.
  - Finance, returns, comms, governance.
  - Identity items.
  - The outbox publisher worker.
  - Contract-change items CR-P3-11 and CR-P3-12.

Stopping here for approval.

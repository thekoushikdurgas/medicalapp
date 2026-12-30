# Phase 3 – Slice 5 report: pick, verify and pack

Gate status: **NOT PASS / IN PROGRESS** (Phase 3 is 90 of 164 operations). This report covers slice 5 only. Slices 3b, 3c and 4 are still awaiting your approval; I continued on the defaults in their reports because you said "continue with next".

## 1. Deliverables

### Operations implemented (3; 87 → 90 of 164, inventory 27 of 27)

| FR | Operations |
|---|---|
| FR-INV-03 FEFO allocation, FR-INV-10 pick | `allocateFefoAndPackOrder` |
| FR-INV-10 pick | `recordPick` |
| FR-INV-10 verify and pack | `verifyAndPackOrder` |

### Files

- New: `backend/app/services/picking.py` (rules), `backend/app/graphql/handlers/picking.py` (thin handlers and nested fields), `backend/tests/test_picking_integration.py` (6 tests).
- Changed:
  - `services/allocation.py`: added `release_reservation` (give back part of one reservation).
  - `services/orders.py`: `_open_exception` is now public `open_exception`; `cancel_order` accepts PICKING for ADMIN and SUPER_ADMIN.
  - `handlers/__init__.py`.
  - Test helpers: `order_helpers.py` now holds the shared flow helpers (`place`, `ok`, `exposure`, `events` and others) that were in `test_orders_integration.py`.
- No schema or migration changes. The contract was not changed.

## 2. Behaviour

### Order status flow now covered

`PLACED → CONFIRMED → PICKING → PACKED`, with `ON_HOLD` and `CANCELLED` from earlier slices. Dispatch and delivery belong to the next slice.

### `allocateFefoAndPackOrder` (WAREHOUSE in scope; idempotency REQUIRED)

- The order must be CONFIRMED. Opening it again, with the same or a new key, returns the same pick list.
- Stock was already reserved when the order was confirmed. This operation **tops up** any line that a partial confirmation left short, FEFO and under the same locking order as placing an order.
- It refuses with `INSUFFICIENT_STOCK` if nothing at all is reserved. Nothing is opened in that case.
- It creates the pick list (OPEN) with one line per active reservation, in FEFO order, and moves the order to PICKING. It records the history, the `StockAllocated` event (`reservedUnits`, `shortUnits`) and the audit row.
- If some units are still short, it opens a `SHORT_STOCK` exception unless one is already open, so a person sees it.

### `recordPick` (WAREHOUSE in scope; natural idempotency)

- Lists must be OPEN or IN_PROGRESS. It sets the list to IN_PROGRESS and records who is picking.
- Each line is a reservation on this list. A reservation that is not on the list gives `NOT_ON_PICK_LIST` (FR-INV-10 AC1). Duplicates are refused.
- Picked quantity is 0 to the reserved quantity. Fewer than reserved needs a reason (3 to 200 characters) and makes the line SHORT.
- Recording the same values again changes nothing. A later call may correct a line until the list is verified.

### `verifyAndPackOrder` (WAREHOUSE in scope; idempotency REQUIRED)

- **A different person** from the picker must verify (`SEPARATION_OF_DUTIES`).
- Every line must have been picked (`PICK_INCOMPLETE`), and something must have been picked (`NOTHING_PICKED`).
- Cartons: up to 50, each with up to 200 items, an optional barcode (3 to 40 letters, digits, dot, dash or underscore, unique across all orders) and a weight of 1 to 1,000,000 grams.
- For every order line and batch, **what is packed must equal what was picked**.
  - A batch that was not on the allocation gives `NOT_ON_PICK_LIST`.
  - Too much gives `EXCEEDS_PICKED` and too little gives `NOT_FULLY_PACKED`.
  - Any mismatch fails the whole call and nothing is saved, so the picker can correct the line (AC2).
- On success, in one transaction:
  - Each pick line is VERIFIED.
  - Units that were not picked go back to stock: a `RELEASE_RESERVATION` movement and a smaller or released reservation. On-hand is not touched.
  - Order lines get the allocated quantity from their remaining reservations. A short line is marked SHORT.
  - Cartons and their items are saved with numbers 1..n.
  - The list is PACKED, with the verifier and completion time. The order is PACKED, with history, the `OrderPacked` event and the audit row.
- Stock stays reserved until handover (delivery slice).

### Cancel after picking starts (change to `cancelOrder`)

- ADMIN and SUPER_ADMIN may cancel an order in PICKING with a reason (FR-ORD-07). Reservations and exposure are released and the open pick list becomes CANCELLED. The audit records how many units were released.
- Shopkeepers and warehouse staff still get `INVALID_STATE_TRANSITION` from PICKING. A PACKED order cannot be cancelled yet.

## 3. Verification (actual output)

```
powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q      -> 407 passed, 2 warnings in 219.76s (0:03:39)
cd backend; python -m ruff check .                                -> All checks passed!
python scripts\phase2\p2_99_validate.py                          -> Phase 2 validator: 51/51 checks passed
python scripts\phase3\p3_90_status.py                            -> 90 of 164 operations have handlers (inventory 27/27)
```
407 is the earlier 401 tests plus 6 new ones. The first run of the new tests had one failure, caused by my test: it replayed a packing request with different cartons under the same key, and the system correctly answered `IDEMPOTENCY_KEY_REUSED`. I changed the test to replay the identical request and to assert that different input is refused. Output of the last full run is in `docs/architecture/phase3-evidence/02-pytest-output.txt`.

| Risk | Test |
|---|---|
| Whole flow: FEFO list, picking checks, SoD, batch not on allocation, discrepancies, packing, stock still reserved, events, audit, replay | `test_pick_verify_and_pack_moves_an_order_from_confirmed_to_packed` |
| Short pick returns units to stock, ledger reconciles, line marked SHORT | `test_short_pick_returns_the_missing_units_to_stock` |
| Nothing picked, admin cancel in PICKING, packed order not cancellable | `test_nothing_picked_cannot_be_packed_and_an_administrator_can_cancel` |
| Carton barcodes unique across orders | `test_barcodes_are_unique_across_orders` |
| Top-up of stock after a partial confirmation, exception for what is still short | `test_opening_picking_tops_up_stock_and_flags_what_is_still_short` |
| Role, scope, state and no-stock refusals | `test_only_confirmed_orders_in_scope_can_be_opened_for_picking` |

Traceability: the 3 operations map to the manifest rows for `inventory` (`.tools/ops.py inventory`). Tables touched match the manifest: `pick_lists`, `pick_list_lines`, `packages`, `package_items`, `stock_reservations`, `stock_balances`, `stock_movements`, `order_items`, `order_exceptions`, `orders`, `order_status_history`, plus audit and outbox.

## 4. Decisions I made (please confirm or change)

1. **Second-person verification is enforced.** The person who recorded the picks cannot verify and pack. A warehouse with one person on shift cannot complete an order. If that is not what you want, I will make it a warehouse setting instead.
2. **A packing mismatch is rejected, not saved.** "Discrepancies return the line to allocation" is read as: the call fails and the line stays picked, so it can be re-picked. Nothing is partly saved.
3. **A short pick gives the units back to stock at verification**, not at the time of the pick, so the picker can still correct the line.
4. **Order totals and credit exposure are not reduced for short picks.** The order keeps its full value; the short line is marked SHORT. The invoice must bill what was packed. That belongs to the finance slice.
5. **`allocateFefoAndPackOrder` opens the pick list; it does not pack.** The name suggests both, but the contract text says packing is `verifyAndPackOrder`.
6. **The allocate step needs no reason**, as it has none in the contract. FR-INV-03 says warehouse staff may re-allocate with a reason; that needs a contract change (CR-P3-29).
7. **Barcode format:** 3 to 40 characters from letters, digits, dot, dash and underscore. This is my choice, since no format was specified.
8. **Administrators may cancel in PICKING; nobody may cancel once PACKED.**

## 5. Contract gaps and proposed change requests (the contract was NOT changed)

- **CR-P3-29:** no way to re-allocate with a reason (FR-INV-03 authorisation). Also there is no query for a warehouse's open pick lists or an order's pick list, so a picker only gets the list id from the allocate call. Add `pickLists(filter)` and `Order.pickList`.
- **CR-P3-30:** a PACKED order cannot be cancelled because the "return-to-stock task" (FR-ORD-07 AC2) has no operation or table.
- **CR-P3-31:** `Package` has no `items` field and there is no query for cartons, so cartons and their contents cannot be read through the API.
- **CR-P3-32:** pick lines carry no zone or bin, and inputs identify batches by id, not by scanned barcode (FR-INV-10 AC1 mentions scanning). The batch has no barcode column.
- **CR-P3-33:** `PicklistStatus` has VERIFIED but no operation uses it separately: verify and pack happen in one step, so a list goes from IN_PROGRESS to PACKED.

## 6. Risks

- Carried over: reservations never expire (no job, CR-P3-28); no malware engine; OTP provider (OQ-03) undecided; `credit.dual_control_threshold` unset; no Redis rate limiting; single-node filesystem storage; no performance evidence; expiry job (FR-INV-06 AC1) not built; the finance ledger will need ordered timestamps; `audit_logs` and `stock_movements` timestamps are still equal within a transaction; unresolved decisions in the 3a, 3b, 3c and 4 reports.
- New: a short-picked order stays at full value and full credit exposure until finance bills it (decision 4). A single-person warehouse is blocked by the verification rule (decision 1). Picking concurrency (two pickers on one list) is only protected by the row lock on the list; there is no test with simultaneous requests.

## 7. Phase 3 progress and what is left

| Module | Done | Total |
|---|---|---|
| identity | 14 | 22 |
| onboarding | 13 | 13 |
| credit | 7 | 7 |
| catalogue | 11 | 11 |
| inventory | 27 | 27 |
| procurement | 8 | 10 |
| orders | 10 | 10 |
| delivery | 0 | 15 |
| finance | 0 | 12 |
| returns | 0 | 10 |
| comms | 0 | 12 |
| governance | 0 | 15 |

Remaining outside those modules: procurement `importSupplierPurchases` and `addStockBatch` (need CR-P3-11/12); identity OTP password reset, role permission editing, shop team, rate limiting; the outbox publisher worker and the subscription gateway.

## 8. Gate decision

**NOT PASS / IN PROGRESS.** Slice 5 is verified. Phase 3 stays open at 90 of 164.

**STOPPED for your approval.** Please confirm slices 3b, 3c, 4 and 5, answer the decisions in the reports (or accept my defaults), and say what comes next. My suggestion is delivery (trips, handover, proof of delivery): a PACKED order now has nowhere to go, and handover is where stock finally leaves and reservations are consumed.

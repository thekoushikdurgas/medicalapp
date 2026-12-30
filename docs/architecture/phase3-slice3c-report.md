# Phase 3 – Slice 3c report: inter-warehouse transfers and physical audits

Gate status: **NOT PASS / IN PROGRESS** (Phase 3 is 77 of 164 operations). This report covers slice 3c only. Slice 3b is still awaiting your approval; I continued on the defaults in its report because you said "continue with next".

## 1. Deliverables

### Operations implemented (8; 69 → 77 of 164, inventory 24 of 27)
| FR | Operations |
|---|---|
| FR-INV-07 transfers | `stockTransfers`, `createStockTransfer`, `dispatchStockTransfer`, `receiveTransferReceipt` |
| FR-INV-08 audits | `stockAudits`, `startStockAudit`, `submitStockCount`, `approveStockAudit` |

### Files
- New: `backend/app/services/stocktake.py` (rules), `backend/app/graphql/handlers/stocktake.py` (thin handlers and nested fields), `backend/tests/test_stocktake_integration.py` (7 tests).
- Changed: `services/inventory.py` (`post_adjustment` and `active_warehouse` made public for reuse), `handlers/__init__.py`, `tests/test_contract_edge_integration.py` (the "unimplemented operation" probe now uses `deliveryTrips`).

## 2. Behaviour

### Transfers
- **Create** (ADMIN or WAREHOUSE, source warehouse in scope; idempotency REQUIRED). It makes a DRAFT with number `TRF-{source code}-{FY}/{n}`.
  - It refuses the same source and destination, inactive warehouses, duplicate batches, quantities outside 1..1,000,000 and expired batches (`BATCH_EXPIRED`).
  - It refuses quantity above the source's available stock (`INSUFFICIENT_STOCK`).
  - A draft moves no stock.
- **Dispatch** (source scope). DRAFT → DISPATCHED, posting TRANSFER_OUT per line.
  - It is atomic. If stock disappeared since creation the whole dispatch fails and the draft stays a draft.
  - Repeating a dispatch returns the same record with no extra movement (NATURAL).
  - The transfer row is locked while it runs.
- **Receive** (WAREHOUSE, destination scope; idempotency REQUIRED).
  - Every line must be confirmed exactly once.
  - Received quantity is 0..dispatched. A different quantity needs a reason.
  - Only units actually received enter the destination (TRANSFER_IN).
  - Status becomes RECEIVED or RECEIVED_WITH_DISCREPANCY.
  - The discrepancy is on the line and in the audit log, and the event carries `hasDiscrepancy`.
- **In transit:** stock that has left the source and not yet arrived. It is the dispatched quantity of transfers in DISPATCHED. It is derived, not stored, and no query exposes it (see CR-P3-21).
- **Visibility:** a transfer is visible to the source or destination warehouse. Anything else is NOT_FOUND.

### Audits
- **Start** (WAREHOUSE in scope; idempotency REQUIRED). It makes an OPEN audit `AUD-{code}-{FY}/{n}` and freezes `expected_qty` (on hand) for every batch with stock. Later movements do not change it (AC1).
  - Only one live audit (OPEN, COUNTING or SUBMITTED) per warehouse is allowed.
  - A zone must belong to the warehouse.
- **Submit count** (WAREHOUSE in scope).
  - Counts must be for batches in the audit, unique, and 0 or more.
  - A FULL audit must count every batch. A CYCLE_COUNT may count a subset.
  - Submitting moves the audit to SUBMITTED. The same counts again change nothing; different counts give `INVALID_STATE_TRANSITION`.
- **Approve or reject** (ADMIN or SUPER_ADMIN in scope).
  - Approval posts one POSTED `COUNT_CORRECTION` adjustment per variance, with `requested_by` = the user who started the audit and `approved_by` = the approver.
  - The variance (counted − expected) is applied to current stock, so stock moved since the start is not overwritten.
  - If a variance cannot be applied (for example, units are reserved), the whole approval fails with `INSUFFICIENT_STOCK` and the audit stays SUBMITTED (AC2).
  - Reject needs a reason and sets CANCELLED with no stock change.
  - Repeating the same decision returns the record.
  - The approver must differ from the starter. No role can both start and approve, so this is unreachable through the API; the code and the DB check `ck_stock_audits_approver` back it (a test proves the DB check).

## 3. Verification (actual output)
```
powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q      -> 374 passed, 2 warnings in 171.23s
cd backend; python -m ruff check .                                -> All checks passed!
python scripts\phase2\p2_99_validate.py                          -> Phase 2 validator: 51/51 checks passed
python scripts\phase3\p3_90_status.py                            -> 77 of 164 operations have handlers (inventory 24/27)
```
An earlier full run in this slice gave 1 failed, 373 passed. The failure was the "unimplemented operation" probe, which still pointed at `stockTransfers`. I changed it to `deliveryTrips` and reran. Output is in `docs/architecture/phase3-evidence/02-pytest-output.txt`.

| Risk | Test |
|---|---|
| Dispatch and receipt move stock once, ledger reconciles, discrepancy recorded, idempotent replay | `test_transfer_dispatch_and_receipt_with_discrepancy` |
| Clean receipt, and a line that never arrived (received 0) | `test_transfer_clean_receipt_and_total_loss` |
| Validation, scope, role, expired and insufficient stock, dispatch atomicity | `test_transfer_validation_scope_and_stock_checks` |
| Listing scope, filters and search | `test_transfer_listing_scope` |
| Expected frozen at start, nothing applied before approval, variance applied on approval, SoD by role, repeat decisions | `test_audit_freezes_expected_and_applies_variance_only_on_approval` |
| Full-count rule, atomic failure on approval, rejection, DB approver check | `test_audit_rejection_full_count_and_atomic_failure` |
| Audit listing scope | `test_audit_listing_scope` |

## 4. Decisions I made (please confirm or change)
1. Receiving more than was dispatched is refused. It is not absorbed as a surplus.
2. Units short at receipt are not put back at the source. They stay as a recorded discrepancy, since no operation resolves it.
3. Only available, unexpired stock can be transferred.
4. One live audit per warehouse.
5. Submitting counts is the submit step. The audit goes straight to SUBMITTED; COUNTING and CLOSED are unused.
6. After approval an audit stays APPROVED. It is not moved to CLOSED.
7. Expected quantity is on-hand, which includes reserved and quarantined units, because a physical count sees them.

## 5. Contract gaps and proposed change requests (the contract was NOT changed)
- **CR-P3-18:** transfers have no cancel for a DRAFT, and no operation to resolve a discrepancy, so the shortfall cannot be written off or recovered.
- **CR-P3-19:** `StockAudit` has no `lines` field and no query for audit lines, so a counter cannot read which batches to count or the frozen expected quantity (FR-INV-08 AC1 asks for it to be displayed).
- **CR-P3-20:** there is no explicit "start counting" or "close" step, and stock is not located by zone or bin, so `zoneId` is only validated and stored. A cycle count cannot be limited to a zone.
- **CR-P3-21:** no query shows in-transit stock. Add one, or a field on the inventory summary.
- **CR-P3-22:** ADMIN cannot start an audit and WAREHOUSE cannot approve, so the separation-of-duties rule is never exercised through the API. Confirm this is intended.

## 6. Risks
- Carried over: the expiry job (FR-INV-06 AC1) is not built; no malware engine; OTP provider (OQ-03) undecided; `credit.dual_control_threshold` unset; no Redis rate limiting; single-node filesystem storage; no performance evidence; `require_trade_access` is not yet enforced by orders; the finance ledger will need ordered timestamps like the stock ledger.
- New: a large FULL audit snapshots every stocked batch in one transaction. It is unmeasured; there is no performance evidence yet.
- Contract-gap risk: operators cannot see audit lines through the API until CR-P3-19 is accepted.

## 7. Phase 3 progress and what is left
| Module | Done | Total |
|---|---|---|
| identity | 14 | 22 |
| onboarding | 13 | 13 |
| credit | 7 | 7 |
| catalogue | 11 | 11 |
| inventory | 24 | 27 |
| procurement | 8 | 10 |
| orders, delivery, finance, returns, comms, governance | 0 | 74 |

Remaining inventory: `allocateFefoAndPackOrder`, `recordPick`, `verifyAndPackOrder` (they need orders). Remaining procurement: `importSupplierPurchases`, `addStockBatch` (need CR-P3-11/12).

## 8. Gate decision
**NOT PASS / IN PROGRESS.** Slice 3c is verified. Phase 3 stays open at 77 of 164.

**STOPPED for your approval.** Please confirm slices 3b and 3c, answer the decisions in this report and in `phase3-slice3b-report.md` (or accept my defaults), and say whether to go on with Orders next. Orders is the largest remaining module and unlocks pick/pack.

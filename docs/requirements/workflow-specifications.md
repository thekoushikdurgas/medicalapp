# Workflow specifications and state machines (Phase 1)

Status: `PROPOSED` until the Phase 1 gate is approved. Each machine lists legal transitions only; any other transition is rejected by the backend. "Audit" means an append-only audit event in the same transaction (FR-GOV-01). Requirement ids refer to `functional-requirements.md`.

Conventions: roles are SUPER_ADMIN (SA), ADMIN (OA), WAREHOUSE (WH), DELIVERY (DB), SHOPKEEPER (RS); `System` is a backend job or rule, not a role.

## 1. Chemist KYC (WF1) — FR-ONB-01..05, 07

| From | To | Actor | Guard | Side effects |
|---|---|---|---|---|
| (none) | DRAFT | Guest | OTP verified (FR-IAM-02) | shop + user created; no trade scope |
| DRAFT | SUBMITTED | RS | all mandatory items present | lock edited fields; notify reviewers |
| SUBMITTED | UNDER_REVIEW | OA, SA | reviewer in scope, not self | claim recorded |
| UNDER_REVIEW | VERIFIED | OA, SA | documents checked, licence dates valid | trade scope enabled; licence expiry dates stored |
| UNDER_REVIEW | REJECTED | OA, SA | reason >= 10 chars | notify RS with fields to fix |
| REJECTED | RESUBMITTED | RS | changes made | back to review queue |
| RESUBMITTED | UNDER_REVIEW | OA, SA | as above | - |
| VERIFIED | ON_HOLD | System, OA | primary licence expired or ADMIN hold | trade scope removed; orders in flight go to exception queue |
| ON_HOLD | VERIFIED | OA, SA | renewed licence recorded | trade scope restored |

Rules: KYC state never changes credit state (workflow 2). Every document view is audited. Deleting a document is not allowed after SUBMITTED (superseding is).

## 2. Credit (WF2) — FR-CRD-01..04

Credit application: `DRAFT -> SUBMITTED -> UNDER_REVIEW -> APPROVED | DECLINED`, `APPROVED -> SUPERSEDED` when a newer term is approved. Only VERIFIED shops can apply.
Credit account state (independent of KYC): `NONE -> ACTIVE -> HOLD (overdue or manual) -> ACTIVE`, `ACTIVE -> CLOSED`.
Credit check at order: `available = limit - outstanding - open_unbilled_orders`; place order only if `order_total <= available` and state is ACTIVE (or payment is prepaid). Computation and inputs are saved with the order. Concurrency: the exposure update and order creation are one transaction with a lock on the shop's credit row.

## 3. Procurement (WF3) — FR-PRC-01..06

Purchase order: `DRAFT -> APPROVED -> SENT -> PARTIALLY_RECEIVED -> RECEIVED -> CLOSED`; `CANCELLED` from DRAFT, APPROVED or SENT. Approver differs from creator (PROPOSED).
Goods receipt: `OPEN -> POSTED` (posting creates batches and movements atomically) `-> REVERSED` only by a reversing document. Receipt lines may carry discrepancies (short, excess, damaged) that do not net silently.

## 4. Inventory and FEFO (WF4) — FR-INV-01..11

Batch states: `AVAILABLE`, `QUARANTINED` (expired, damaged, returned-pending), `EXHAUSTED`. Eligible for allocation = AVAILABLE and not expired and remaining shelf life >= product minimum.
Stock quantities per (warehouse, batch): on_hand, reserved, quarantined; available = on_hand - reserved - quarantined >= 0 always.
Movement types (immutable rows): RECEIPT, RESERVE, RELEASE, ISSUE (dispatch), TRANSFER_OUT, TRANSFER_IN, ADJUSTMENT, RETURN_IN, QUARANTINE, DISPOSE.
Transfer: `REQUESTED -> DISPATCHED (in transit) -> RECEIVED | RECEIVED_WITH_DISCREPANCY`, `CANCELLED` only before dispatch.

FEFO allocation algorithm (specification only, no code in Phase 1):
1. Candidate batches for (product, warehouse) = eligible batches with available > 0.
2. Order by expiry date ascending, then receipt date ascending, then batch id ascending.
3. Allocate greedily until the quantity is met; if not met, the order line is short (order goes to exception queue or partial per customer rule).
4. Reserve in the same transaction as order confirmation, using row locks on the batch-stock rows in the sort order above (prevents deadlocks and oversell).

## 5. Orders (WF5) — FR-ORD-01..10

| From | To | Actor | Guard |
|---|---|---|---|
| (none) | PLACED | RS, OA (on behalf) | KYC VERIFIED, quote valid, credit ok or prepaid, stock reservable, idempotency key new |
| PLACED | CONFIRMED | System | reservation succeeded (usually same transaction) |
| PLACED / CONFIRMED | CANCELLED | RS (before PICKING), OA | releases reservations and credit exposure |
| CONFIRMED | PICKING | WH | picking list generated |
| PICKING | PACKED | WH | all lines verified (partial allowed with reason) |
| PACKED | INVOICED | WH, OA | invoice or challan issued (FR-FIN-01/02) |
| INVOICED | DISPATCHED | WH + DB | handover confirmed (FR-DLV-03) |
| DISPATCHED | DELIVERED | DB (via POD) | valid POD (FR-DLV-06) |
| DELIVERED | CLOSED | System | no open return window items or after window |
| any open | EXCEPTION | System | credit hold, shortage, licence hold; resolves back to the prior state |

Idempotent placement: key = client-generated UUID per attempt of the same intent. Request hash stored. Same key + same hash returns the original response; same key + different hash returns a conflict error.

## 6. Delivery (WF6) — FR-DLV-01..11

Trip: `PLANNED -> ASSIGNED -> ACCEPTED -> AT_WAREHOUSE (handover) -> IN_TRANSIT -> COMPLETED`, `CANCELLED` before IN_TRANSIT, `REASSIGNED` as an event not a state.
Stop: `PENDING -> ARRIVED -> VERIFIED -> DELIVERED | FAILED`, `FAILED -> RESCHEDULED | RETURNING -> RETURNED_TO_WAREHOUSE`.
`DELIVERED` requires a valid POD (recipient name, signature or OTP, photo, timestamp). A trip is COMPLETED when every stop is DELIVERED or RETURNED_TO_WAREHOUSE and cash handover is confirmed.
Offline: the app queues milestones, POD and collections with a client id; sync is idempotent by (stop, action, client id).

## 7. Returns (WF7) — FR-RET-01..05

Two separate aggregates (DEC-011):

| Aspect | Challan return (pre-invoice) | Sales return (post-invoice) |
|---|---|---|
| Reference | delivery challan | GST invoice |
| States | `REQUESTED -> RECEIVED -> DISPOSITIONED -> CLOSED` | `REQUESTED -> APPROVED (qty) | REJECTED -> RECEIVED -> INSPECTED -> DISPOSITIONED -> CREDIT_NOTE_ISSUED -> CLOSED` |
| Financial effect | none (no credit note, no ledger credit) | GST credit note + ledger credit for approved qty |
| Initiator | WH, DB | RS (request), OA (approve) |

Disposition values: RESTOCK (only if batch still eligible), QUARANTINE, DESTROY. Credit note: issued once, immutable, sequential numbering, GST split mirrors invoice.

## 8. Finance (WF8) — FR-FIN-01..10

Invoice: `DRAFT -> ISSUED -> (PARTIALLY_PAID -> PAID)`; `CANCELLED` only through a credit note. Numbers are allocated at ISSUE inside the transaction from a per-series, per-financial-year sequence.
Payment: `RECORDED -> ALLOCATED -> RECONCILED`; reversal is a new `REVERSAL` payment row. Cheque: `RECEIVED -> DEPOSITED -> CLEARED | BOUNCED`. Bounce creates a ledger debit.
Ledger: append-only; posting types INVOICE, PAYMENT, CREDIT_NOTE, ADJUSTMENT, ADVANCE, REVERSAL. Each posting is balanced and references its source document. Outstanding is derived.

## 9. Support ticket (WF10) — FR-COM-03

`OPEN -> IN_PROGRESS -> WAITING_FOR_USER -> RESOLVED -> CLOSED`; reopen from RESOLVED within 7 days (PROPOSED). Owners are ADMIN users in scope.

## 10. Cross-workflow end-to-end path (acceptance anchor for Phase 6)

Chemist registers -> KYC VERIFIED (OA) -> credit APPROVED (OA) -> catalogue and cart -> quote -> order placed (idempotent) with FEFO reservation -> picking and packing (WH) -> invoice issued -> trip assigned and handed over (WH/DB) -> delivery with POD (DB) -> payment collected or recorded -> ledger and outstanding updated -> optional sales return with credit note. Every arrow above is a required end-to-end scenario with evidence in Phase 6.

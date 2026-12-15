# Business Workflows

## 1. Chemist onboarding

1. Chemist submits account and shop information.
2. Chemist uploads required licences and business details through protected upload.
3. Account remains `PENDING_VERIFICATION`.
4. Authorized admin reviews documents and approves, rejects or requests correction.
5. Only approved accounts can submit orders.
6. Changes to approval status are audited and communicated.

Do not implement instant unrestricted activation. The source screen inventory mentions instant access in one section, but the repository's agreed baseline is approval before ordering.

## 2. Supplier onboarding and offer submission

1. Supplier is registered/invited and verified by an authorized admin.
2. Supplier receives a scoped supplier account.
3. Supplier submits an offer or price list with validity and source metadata.
4. Operations reviews and accepts/rejects the offer.
5. If stock is purchased, a purchase order/receipt workflow is created.
6. Physical goods are counted and checked at receiving.
7. Only accepted receipt lines create/update sellable batch inventory.

## 3. Purchase receiving

1. Select supplier and purchase order (or authorized direct inward entry).
2. Capture supplier invoice/reference and receiving date.
3. Record product, batch number, expiry, quantity, free quantity, MRP and purchase cost.
4. Validate product identity, pack size, expiry, batch duplication and document details.
5. Mark discrepancies, damage or temperature/quality concerns.
6. Accepted quantities are posted to inventory; rejected quantities remain blocked.
7. Persist stock movement and audit trail.

## 4. Chemist order-to-delivery

1. Chemist searches catalogue and creates cart.
2. Server calculates pricing/tax from current authoritative configuration.
3. Server verifies account approval, item availability, credit rules and serviceability.
4. Order is committed as `PLACED`; the client receives the durable order identifier.
5. Warehouse confirms the order and allocates stock using FEFO.
6. Warehouse picks and packs; short picks or substitutions require explicit policy.
7. Delivery is assigned and dispatch documents are generated.
8. Delivery staff confirms pickup, then transit.
9. Recipient signs or provides accepted POD evidence.
10. Server validates POD and closes delivery/order.
11. Invoice and ledger state are reconciled according to the approved invoice timing policy.

## 5. Order state model

Baseline order states:
`DRAFT → PLACED → CONFIRMED → PICKING → PACKED → DISPATCHED/IN_TRANSIT → DELIVERED`

`CANCELLED` is allowed only where policy permits, normally before dispatch. Cancellation must release reservations and reverse any unposted effects. Post-dispatch cancellation is not a simple status edit; use a return/reversal workflow.

Every transition must be checked by the backend against current state, actor permissions and preconditions.

## 6. Delivery state model

`ASSIGNED → PICKED_UP → IN_TRANSIT → DELIVERED`

Alternative terminal outcome: `FAILED`. A failed delivery requires a reason and a follow-up disposition (return to warehouse, retry, hold or escalation). Do not mark delivery as complete without POD.

## 7. Returns

- Before invoice finalization / during dispatch handover: use the challan-return process defined by operations.
- After invoice posting: use invoice return and credit note.
- Returned items are quarantined by default until quality/expiry/recall checks approve a disposition.
- Financial reversal and physical restocking are separate decisions.

## 8. Financial lifecycle

- Invoice posts a customer debit.
- Payment or advance posts a customer credit.
- Credit note posts a credit against the original invoice/customer ledger.
- Every posting is immutable and traceable to source documents.
- Corrections use reversal entries, not edits to historical posted rows.

## 9. Workflow failure handling

For each workflow, define:
- Which step is retryable.
- Whether an idempotency key is required.
- Whether stock/credit is reserved.
- How reservations are released.
- What is visible to the customer.
- Which audit event is recorded.
- Whether manual intervention is required.

# Phase 3 – Slice 7a: Finance documents (delivery challans and GST invoices)

Status: **Phase 3 gate NOT PASS / IN PROGRESS.** Slice 7a is complete and verified. Payments, allocation, reconciliation and the finance reports (slice 7b) are not built.

## 1. Deliverables

4 operations, now 107 of 164 implemented (was 103). Finance is 4 of 12.

| Operation | Roles | Behaviour |
| --- | --- | --- |
| `generateDeliveryChallan` | SUPER_ADMIN, ADMIN, WAREHOUSE (in scope) | The order must be PACKED. One line per order line and batch, from the packed cartons. Number `CH-<warehouse>-<FY>/<n>`. Asking again returns the challan that exists. |
| `generateGstInvoice` | SUPER_ADMIN, ADMIN, WAREHOUSE (in scope) | Bills what was packed less what the shop rejected at the door. Posts to the ledger in the same transaction (section 2). Number `INV-<warehouse>-<FY>/<n>`. One invoice per order: asking again returns the invoice that exists. |
| `invoices` | SUPER_ADMIN, ADMIN, WAREHOUSE (in scope), SHOPKEEPER (own shops) | Newest first, paged. Filters: `ids`, `search` (invoice number), `warehouseId`, `shopId`, `dateFrom`, `dateTo`. |
| `challans` | same | Newest first, paged. Same filters. |

Also added:

- Nested fields: `Invoice.lines`, `Invoice.challan`, `Challan.lines`, `DeliveryStop.invoice`, `DeliveryStop.challan`.
- **`confirmHandover` now refuses a trip when any of its orders has neither a challan nor an invoice** (`VALIDATION_FAILED`, path `tripId`, code `DOCUMENT_REQUIRED`, naming the orders). At handover the stops are linked to the documents the rider carries (FR-FIN-02: the goods travel with a document).
- `paginate` can now order descending (`descending=True`), used by both lists.

Changed files:

- New: `backend/app/services/billing.py`, `backend/app/graphql/handlers/finance.py`, `backend/tests/test_finance_documents_integration.py` (13 tests).
- Edited:
  - `backend/app/graphql/handlers/__init__.py` (imports `finance`).
  - `backend/app/services/delivery.py` (document check and stop linking in `confirm_handover`).
  - `backend/app/services/pagination.py` (descending order).
  - `backend/tests/test_delivery_integration.py` (`packed_order` now issues a challan, with `challan=False` to opt out).
- Regenerated: `phase3-operation-status.md` and `.csv`.

## 2. Rules enforced (all backend-side)

- **Authorisation:** only roles in the manifest can call. An order outside the caller's warehouses does not exist for them (NOT_FOUND). A shopkeeper sees only invoices and challans of their own shops. A shop filter for someone else's shop is NOT_FOUND.
- **Challan:** state PACKED, otherwise `INVALID_STATE_TRANSITION` with the current status. It records each batch number and expiry.
- **Invoice state:** PACKED, DISPATCHED, DELIVERED or PARTIALLY_DELIVERED. Earlier states are refused with `INVALID_STATE_TRANSITION`.
- **Parties:** the seller needs an active GST registration (`SELLER_GSTIN_MISSING`) and the shop needs a GSTIN (`BUYER_GSTIN_MISSING`). Both parties and the delivery address are copied onto the invoice and do not change later.
- **Billed units:** units in the cartons less units the shop rejected at the door (`delivery_stop_items.qty_rejected`). If nothing is left, `NOTHING_TO_INVOICE`.
- **Pricing (Decimal only):**
  - Paid units fill first, in expiry order. The rest are bonus (free) units.
  - Bonus units appear in the line quantity and as an equal discount, so every line satisfies `taxable = quantity x price - discount`.
  - The scheme's percentage discount is scaled to the paid units billed. The last batch takes the paisa remainder so parts add up.
  - Tax is taken per line at the order's captured rate, rounded half-up to the paisa. It is CGST and SGST for a delivery in the warehouse's state, IGST otherwise.
  - The total is rounded to the whole rupee. The difference is `round_off`.
- **Ledger and credit (one transaction, one lock):**
  - The shop's credit account is locked first, so two invoices for one shop post one after the other.
  - `outstanding_balance` rises by the invoice total, and one immutable ledger debit carries the new balance.
  - The order's reserved credit exposure is released, so the same money is never counted as reserved and owed.
  - An `invoice_balances` row starts at invoice total, nothing paid.
  - The due date is the invoice date plus the shop's credit terms for CREDIT orders, otherwise the invoice date.
- **Immutability:** invoices, invoice lines, challans, challan lines and ledger entries refuse UPDATE and DELETE in the database. The tests try this directly.
- **Idempotency and races:** the order row is locked first, so two simultaneous requests under different keys produce one invoice and one ledger entry. The same key with different input is `IDEMPOTENCY_KEY_REUSED`.
- **Audit and events:** `challan.issue` and `invoice.issue` audit rows; `ChallanGenerated` and `InvoiceGenerated` outbox events (validated against `events.schema.json`).
- **Failure:** a refusal rolls back everything. The tests check that a refused invoice leaves no invoice, no ledger row and the account unchanged.

## 3. Defects and surprises

- No defect in earlier code surfaced in this slice.
- The 6a/6b tests relied on handing over a trip with no document. That is no longer allowed, so `packed_order` issues a challan by default. This is a deliberate behaviour change, not a regression.

## 4. Commands and results

All run from `e:\chanchal\pharmacyfantasy` against a freshly migrated PostgreSQL 16 database (`scripts\phase3\run_tests.ps1`).

| Command | Result |
| --- | --- |
| `scripts\phase3\run_tests.ps1 tests/test_finance_documents_integration.py -q` | 13 passed |
| `scripts\phase3\run_tests.ps1 tests/test_delivery_integration.py tests/test_delivery_run_integration.py -q` | 14 passed (after the helper change) |
| `scripts\phase3\run_tests.ps1 -q` (full suite) | **434 passed** (was 421) in 350.66 s |
| `python -m ruff check app tests` | All checks passed |
| `python scripts\phase2\p2_99_validate.py` | 51/51 checks passed |
| `python scripts\phase3\p3_90_status.py` | 107 of 164 operations implemented |

Evidence files: `docs/architecture/phase3-evidence/01-alembic-upgrade-test-db.txt` and `02-pytest-output.txt` (these now hold the full-suite run).

What the 13 tests cover:

- Challan: batch lines match the cartons; refused before packing; issued once under any key or user; event and audit; role, scope and not-found cases; immutable.
- Handover: refused with no document, still refused with one of two orders covered, allowed with a challan or an invoice, stops linked to the right document.
- Invoice: full price, tax, ledger, balance, exposure, event, audit and snapshots on a two-batch order; replay posts nothing twice; immutable.
- Stacking: a second invoice for the same shop adds to the balance; a challan is linked when one exists.
- Percentage scheme across two batches and bonus units, each matching the order's own totals.
- Interstate IGST.
- Rejected units are not billed, and the stop shows both documents.
- Refusals leave nothing behind (state, buyer GSTIN, wrong stop, role, scope).
- Two requests at once give one invoice.
- Key replay and key reuse.
- Lists: scope, shop isolation, warehouse filter, search, dates, paging, page-size limit.

## 5. Traceability

| Requirement | API | Service | Tables | Tests |
| --- | --- | --- | --- | --- |
| FR-FIN-01 | `generateGstInvoice`, `invoices` | `billing.generate_invoice`, `list_invoices` | `invoices`, `invoice_lines`, `invoice_balances`, `ledger_entries`, `credit_accounts`, `orders` | `test_finance_documents_integration.py` |
| FR-FIN-02 | `generateDeliveryChallan`, `challans` | `billing.generate_challan`, `list_challans`, `delivery.confirm_handover` | `challans`, `challan_lines`, `delivery_stops` | same file, plus the 6a delivery suite |

## 6. Open decisions and contract gaps (CR-P3-46 to CR-P3-51)

These are my defaults. Tell me if any should change.

- **CR-P3-46 Invoice state.** FR-FIN-01 says "Order is PACKED". I also allow DISPATCHED, DELIVERED and PARTIALLY_DELIVERED, because the schema lets an invoice take a stop and "issued after delivery" must bill only what the shop kept. An invoice for a delivered order is the only way to bill rejected units correctly.
- **CR-P3-47 Ledger for every payment mode.** Every invoice debits the shop's ledger, including PREPAID and PAY_ON_DELIVERY orders. A payment (slice 7b) credits it. Without this, the receivable would not exist for the payment to settle.
- **CR-P3-48 Tax rounding.** Tax is rounded per batch line, as a printed invoice shows it. The order was priced per order line, so the two can differ by a paisa and, rarely, by a rupee after rounding. The invoice is the legal figure. The tests show equality for ordinary cases.
- **CR-P3-49 Buyer GSTIN always required.** FR-FIN-01 says "when required". V1 sells to retail pharmacies, so a tax invoice always needs one. A consumer invoice type would need a contract change.
- **CR-P3-50 No void or credit note yet.** An invoice for an order that later fails delivery stays posted until the returns slice adds credit notes. Failed deliveries after invoicing are not reversed in this slice.
- **CR-P3-51 No rendered document.** The operations return document data. There is no PDF, no e-invoice (IRN) and no print layout, and the contract has no operation for them.

## 7. Risks carried forward

- Seller GSTIN refusal is implemented but not tested, because the test world has one shared GST registration for every warehouse. Deactivating it would break other tests.
- The invoice date is today in India (IST). Back-dated invoices are not supported.
- No reservation, offer or expiry jobs yet.
- `audit_logs` timestamps are equal inside one transaction.
- No Redis rate limiting and no malware engine. OTP provider OQ-03 is open. `credit.dual_control_threshold` is unset. Single-node file storage and no performance evidence.
- Warehouses created outside `createWarehouse` have no policy row. No geofence on coordinates.
- Earlier open items remain: the POD upload ticket (CR-P3-39) and CR-P3-40 to CR-P3-45 from slice 6b.

## 8. Gate decision

**Slice 7a: PASS** for its 4 operations (434 tests, ruff clean, Phase 2 validator 51/51).
**Phase 3 gate: NOT PASS / IN PROGRESS.** 57 operations remain unbuilt: finance (8), returns (10), comms (12), governance (15), identity (8), procurement (2), delivery (2). The `deliveryStatusUpdated` subscription and the outbox publisher are also not built.

Next slice proposed: **7b, payments** (`recordPayment`, `confirmPayment`, `allocatePayment`, `reconcilePaymentUtr`, `payments`, `confirmCashHandover`) with ledger credits and invoice balance updates.

Stopping here for your approval.

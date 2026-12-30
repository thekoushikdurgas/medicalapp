# Phase 3 – Slice 3b report: stock ledger, inventory, procurement

Gate status: **NOT PASS / IN PROGRESS** (Phase 3 is 69 of 164 operations). This report covers slice 3b only.

## 1. Why a 3a / 3b / 3c split
The inventory module is large and everything in it depends on one component: the stock ledger. 3a delivered catalogue, suppliers and warehouse admin. 3b delivers the ledger, inventory and procurement. 3c will deliver transfers and audits, which reuse the ledger.

## 2. Deliverables

### Operations implemented (17; 52 → 69 of 164)
| Module | Operations |
|---|---|
| Procurement (6) | `purchaseOrders`, `createPurchaseOrder`, `approvePurchaseOrder`, `createSupplierPurchase`, `recordReceiptDiscrepancy`, `purchaseReport` |
| Inventory (11) | `warehouseInventorySummary`, `batchesFefo`, `stockMovements`, `createStockAdjustment`, `approveStockAdjustment`, `quarantineStock`, `releaseQuarantine`, `quarantineHolds`, `releaseReservation`, `reorderFloors`, `setReorderFloor` |

### New files
- `backend/app/services/numbering.py`: gapless document numbers per document type, warehouse and financial year (April–March, IST). A rolled-back transaction returns its number.
- `backend/app/services/stock.py`: the ledger core, `post_movement` (ADR-0110).
- `backend/app/services/inventory.py`, `backend/app/services/procurement.py`: business rules.
- `backend/app/graphql/handlers/stockops.py`, `purchasing.py`, `_common.py`: thin handlers and nested field resolvers.
- Tests: `test_stock_ledger_integration.py` (4), `test_inventory_ops_integration.py` (10), `test_procurement_integration.py` (9); helper `tests/stock_helpers.py`.

### Changed files
- `handlers/__init__.py` and `handlers/masterdata.py`: registration and the shared `one` helper.
- `services/audit.py`: `jsonable` handles `date`.
- `tests/test_contract_edge_integration.py`: the "unimplemented operation" probe now uses `stockTransfers`, because `purchaseOrders` is implemented.

### Ledger design (ADR-0110), as built
- Every stock change is a `post_movement` call. It locks the balance row, checks the invariants and raises `INSUFFICIENT_STOCK` with details. It writes an immutable movement row carrying the after-balances.
- `available = on_hand − reserved − quarantined`. The DB has CHECK constraints behind the code, and a trigger makes `stock_movements` append-only.
- Movement time uses `clock_timestamp()`, so order inside one transaction is real.

## 3. Behaviour decided in this slice
- **Adjustments:** WAREHOUSE creates. FOUND is increase only; DAMAGE/EXPIRY/THEFT are decrease only; OTHER needs a note. Value = quantity × batch MRP (product MRP as fallback). If setting `inventory.adjustment_approval_value` is set and the value is at or below it, the adjustment posts at once. Otherwise it needs ADMIN/SUPER_ADMIN approval in scope. The requester cannot approve (`SEPARATION_OF_DUTIES`). A reject needs a reason. A repeat of the same decision is idempotent.
- **Quarantine:** quantity must not exceed available. Release outcomes are RELEASE (back to available; refused for an expired batch), DESTROY and RETURN_TO_SUPPLIER (WRITE_OFF; note required).
- **Reservations:** `releaseReservation` works only on ACTIVE reservations.
- **FEFO:** order by expiry, then received date, then batch id. Expired batches, batches below the product's minimum dispatch shelf life, and batches with no available stock are excluded.
- **Purchase orders:** ADMIN creates and approves. The creator cannot approve. Supplier and product must be ACTIVE and the tax rate effective. Tax is per line, rounded HALF_EVEN. Money is Decimal throughout.
- **Goods receipt:**
  - It is posted at once and is atomic. Idempotency is REQUIRED.
  - The supplier invoice is unique per supplier.
  - Batches are get-or-create on (product, batch number). An existing batch must match on expiry and MRP, else `BATCH_CONFLICT`.
  - Rejected units go into on-hand and then straight into an INSPECTION quarantine hold, so they are never saleable.
  - Receipts against a purchase order refuse over-receipt and move the order to PARTIALLY_RECEIVED or RECEIVED.
  - Shelf life is checked against `warehouse_policies.min_receipt_shelf_life_days`.
- **Discrepancies:** recorded as OPEN and never move stock.
- **Purchase report:** POSTED receipts only, scope-filtered, grouped by supplier and product, with ex-tax amounts as decimal strings. It is capped at 1000 rows (`truncated` flag) and a 366-day span.

## 4. Verification (actual output)

Commands run from `e:\chanchal\pharmacyfantasy`:

```
powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q
  -> 367 passed, 2 warnings in 138.41s
cd backend; python -m ruff check .
  -> All checks passed!
python scripts\phase2\p2_99_validate.py
  -> Phase 2 validator: 51/51 checks passed
python scripts\phase3\p3_90_status.py
  -> 69 of 164 catalogue operations have handlers (procurement 8/10, inventory 16/27)
```
The pytest output is saved in `docs/architecture/phase3-evidence/02-pytest-output.txt`. The status tables are `phase3-operation-status.md` and `.csv`.

An earlier full run in this slice gave 1 failed, 366 passed. The one failure was the "unimplemented operation" probe, which was written against `purchaseOrders`. It was a test-data change, not a defect.

### Evidence by risk
| Risk | Test |
|---|---|
| Ledger reconciles with balances | `test_stock_ledger_integration` (movements with after-balances; `assert_reconciled`) |
| No overdraw, no partial trace | same file (refused overdraw leaves no movement) |
| DB invariants and append-only ledger | same file (constraint violation and UPDATE/DELETE of movements raise `DBAPIError`) |
| Concurrent last-units race | same file (parallel callers, one wins) |
| Scope, FEFO, approval, SoD, threshold, quarantine, reservation, floors | `test_inventory_ops_integration` |
| PO totals, numbering, idempotency, approval, scope | `test_procurement_integration` |
| Receipt stock effects, idempotent replay, PO tracking, over-receipt | same file |
| Batch identity rules, atomic failure, gapless GRN number | same file |
| Discrepancies, purchase report and scope | same file |
| Role matrix across all 69 handlers | existing authorisation-matrix test |

## 5. Traceability
FR-INV-01..05, FR-INV-07 (partly), FR-PRC-01..05 are covered by the operations above. Not yet covered: FR-INV-06 AC1 (expiry job), FR-INV-07 (transfers), the stock audit requirements, and FR-PRC import.

## 6. Deferred, with reasons
| Operation | Reason |
|---|---|
| `importSupplierPurchases` | Contract has no upload for IMPORT files, and CSV is not an allowed file type. |
| `addStockBatch` | Nothing in the contract creates a DRAFT receipt to add to. |
| `allocateFefoAndPackOrder`, `recordPick`, `verifyAndPackOrder` | Depend on orders. |
| Transfers (4), audits (4) | Slice 3c. |

## 7. Contract gaps and proposed change requests (the contract was NOT changed)
- **CR-P3-11:** add an upload path for IMPORT files (CSV) to unblock `importSupplierPurchases`.
- **CR-P3-12:** define how `addStockBatch` is reached (a DRAFT receipt, or remove the operation).
- **CR-P3-13:** the shelf-life override needs ADMIN authority, but `createSupplierPurchase` is WAREHOUSE-only, so the override is unreachable. Either let ADMIN call it, or add an approval operation. Today short-dated lines are refused outright.
- **CR-P3-14:** add an ADMIN operation to list and resolve discrepancies.
- **CR-P3-15:** purchase orders have no SENT state, no cancel after approval, and no edit. Approval from DRAFT is allowed directly.
- **CR-P3-16:** `ListFilter` has no batch or movement-type filter. `statuses` is repurposed as the movement-type filter on `stockMovements`.
- **CR-P3-17:** `StockBalance` has no id column, so its GraphQL `id` is derived (uuid5 of warehouse and batch). Confirm this is acceptable.

## 8. Risks and open decisions
Interpretations I made that you should confirm:
1. The adjustment value basis is batch MRP (OQ-06 interpretation).
2. The same supplier delivering the same batch again is refused as `DUPLICATE` (my reading of FR-PRC-03 AC4). A different supplier can top up the batch.
3. Over-receipt against a PO is refused.
4. Rejected units are quarantined automatically.
5. `inventory.adjustment_approval_value` is seeded but its value is not set, so every adjustment currently needs approval. A business value is needed.

Technical risks:
- The expiry job (FR-INV-06 AC1) is not built, so expired stock leaves "available" only through quarantine or the FEFO filter.
- The finance ledger will need the same ordering care as stock movements (distinct timestamps or a sequence).
- Carried over: no malware scanning engine; OTP provider (OQ-03) undecided; `credit.dual_control_threshold` unset; no Redis rate limiting (including `publicCatalogue`); single-node filesystem storage; no performance evidence; `require_trade_access` not yet enforced by orders; warehouses created outside `createWarehouse` have no policy row.
- Still open from 3a: warehouse role split, product activation by ADMIN/SUPER_ADMIN, no scheme stacking, CR-P3-01..10, migrations.

## 9. Gate decision
**NOT PASS / IN PROGRESS.** Slice 3b is verified (367 passed, ruff clean, Phase 2 validator 51/51), but Phase 3 is 69/164. Remaining: slice 3c (transfers, audits), orders with pick/pack, finance, delivery, returns, comms, governance, and the platform items above.

**STOPPED for your approval.** Please confirm slice 3b, answer the decisions in section 8 (or accept my defaults), and say whether the next slice is 3c or orders.

# API-00 reconciliation

Status: PROPOSED. Source: `docs/architecture/api-operation-register.csv` (54 operations in the supplied API-00 artefact; evidence of intent, not of implementation). All 54 names are kept in the v1 catalogue; some changed meaning.

v1 catalogue: 164 operations = 54 from API-00, 61 named in Phase 1 requirements, 49 added in Phase 2 to close requirement or screen gaps.

## Semantic changes to retained API-00 operations

| Operation | Change | Reason |
|---|---|---|
| `addStockBatch` | Adds a line to a DRAFT goods receipt. Stock changes only when the receipt is posted. | Stock mutations must be a single audited ledger posting (FR-PRC-03, ADR-0110). |
| `allocateFefoAndPackOrder` | Allocates FEFO and opens the pick list. Packing verification is `verifyAndPackOrder`. | Picking and packing are separate controlled steps (FR-INV-04). |
| `createReturnRequest` | Thin alias that routes to `createChallanReturn` or `createSalesReturn`. | Two return types with different rules (FR-RET-01/02). |
| `updateRetailerCreditLimit` | Wrapped in a credit application plus a new terms row; never edits a limit in place. | Credit history must be append-only and approved (FR-CRD-02). |
| `createOrder` | Takes a `quoteId`; the server re-prices and reserves stock. Idempotency key required. | Backend is authoritative for price, stock and credit (AZ-06). |
| `recordPayment` | Allocation is explicit or FIFO; UTR duplicates are rejected. | FR-FIN-03/07. |

## Role differences against API-00

Roles in the v1 catalogue are derived from the approved Phase 1 capability matrix and overridden where the matrix groups unlike functions. API-00 roles that differ:

| Operation | API-00 roles | v1 roles | Disposition |
|---|---|---|---|
| `shopTeamMembers` | SHOPKEEPER | ADMIN, SHOPKEEPER | ADMIN may read shop members for support (CAP-06 R(scope)). Accepted. |
| `retailerLedger` | ADMIN, SHOPKEEPER, SUPER_ADMIN | SUPER_ADMIN, ADMIN, WAREHOUSE, SHOPKEEPER | WAREHOUSE added: matrix CAP-43 R(scope) and the warehouse retailer-ledger screens (R-0274, R-0322). Read-only, scoped to shops the warehouse serves. |
| `upsertProduct` | ADMIN, WAREHOUSE | SUPER_ADMIN, ADMIN, WAREHOUSE | Matrix CAP-24 grants SUPER_ADMIN CRUD(all). Accepted. |
| `createSupplierPurchase` | ADMIN, WAREHOUSE | WAREHOUSE | Matrix CAP-16: ADMIN only overrides (A), WAREHOUSE posts receipts. Narrower than API-00 on purpose (separation of duties). |
| `importSupplierPurchases` | ADMIN, WAREHOUSE | WAREHOUSE | Same as `createSupplierPurchase`. |
| `warehousePolicies` | ADMIN, SUPER_ADMIN | SUPER_ADMIN, ADMIN, WAREHOUSE | WAREHOUSE reads own warehouse policy (CAP-54). Accepted. |
| `recordPayment` | ADMIN, DELIVERY, SHOPKEEPER | ADMIN, WAREHOUSE, DELIVERY, SHOPKEEPER | Matrix CAP-41 adds WAREHOUSE for offline payments and omits SUPER_ADMIN (read-only). Accepted. |
| `riderTripsAndEarnings` | DELIVERY | SUPER_ADMIN, ADMIN, DELIVERY | ADMIN and SUPER_ADMIN can view rider earnings by `riderUserId` (OQ-17 pending); riders see their own. |
| `deliveryStatusUpdated` | ADMIN, SHOPKEEPER, WAREHOUSE | SUPER_ADMIN, ADMIN, WAREHOUSE, SHOPKEEPER | SUPER_ADMIN added (R all). Accepted. |
| `organizationProfile` | ADMIN, PUBLIC, SUPER_ADMIN | PUBLIC | The public profile is unauthenticated; the full record is read through `upsertOrganization`'s result and staff tools. |

## Operations named by source screens but absent from API-00

180 distinct operation names appear on source screens. 63 match the catalogue directly. The rest are mapped in `source-operation-map.csv` (DEFERRED 2, MAPPED 103, REST 1, SAME 63, SPLIT 11). Two are deferred with a reason (catalogue CSV import, live rider GPS stream), and invoice PDF generation is a REST download.


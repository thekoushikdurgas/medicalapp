# Phase 2 assumptions, decisions and open questions

Status: PROPOSED. Items below are Phase 2 additions; the approved Phase 1 documents (`docs/requirements/open-questions.md`, `decision-log.md`) are left unchanged.

## Assumptions encoded in the schema

| ID | Assumption | Where it shows | Change cost if wrong |
|---|---|---|---|
| A1 | One organisation with branches and warehouses (OQ-11 default). | No `organization_id` on scoped tables; `organizations` holds one row. | New migration plus policy-layer change. |
| A2 | Bins are master data only; stock is tracked per warehouse and batch. | `warehouse_bins` has no stock table. | New `bin_stock` ledger and pick-path logic. |
| A3 | A pincode is served by one warehouse. | `service_area_pincodes` primary key on pincode. | Priority or rule table for overlapping coverage. |
| A4 | Quantities are whole units. Pack conversion uses `units_per_pack`. | Integer quantity columns. | Column type change and rounding rules. |
| A5 | Trade price is global (not per warehouse or per shop). Schemes can be warehouse-scoped. | `product_prices` has no warehouse or shop column. | Price-list table and quote logic. |
| A6 | Help articles are static content bundled with the apps in V1. | No help-article table or operation; 5 routes marked `no_api_reason` in `route-operation-map.csv`. | New CMS tables and operations (OQ-18). |
| A7 | INR is the only currency; GST is the only tax system. | `cur` columns CHECK = 'INR'. | Currency table and multi-currency totals. |
| A8 | Nothing is deleted (OQ-02 default). | RESTRICT foreign keys, no purge jobs except idempotency keys and expired exports. | Retention jobs and archive tables. |

## New open questions

| ID | Question | Default used | Needed by |
|---|---|---|---|
| OQ-17 | Rider earnings rules: per delivery rate, distance, slabs, incentives, deductions, payout cycle. | `rider_earnings` stores accrual rows with a `basis` JSON and an amount; no rate is computed in V1 until rules are given. | Before Phase 3 for delivery finance |
| OQ-18 | Help article source: bundled static content or an editable knowledge base. | Bundled static content (A6). | Before Phase 4 |

## Phase 2 decisions to approve (proposed)

| ID | Decision | Reason |
|---|---|---|
| DEC-023 | Canonical schema of 118 tables (organisation 9, identity 11, platform 6, onboarding 10, credit 4, catalogue 8, inventory 10, procurement 5, orders 13, finance 10, delivery 11, returns 6, comms 11, governance 4); all 110 source names are mapped (`source-table-mapping.csv`). `api_keys`, `feature_flags`, `refunds` and `supplier_quotations` are dropped or deferred with reasons. | A source table without a requirement is not built. |
| DEC-024 | Operation catalogue of 164 operations; all 54 API-00 names kept, some with changed semantics (`api-reconciliation.md`). | Requirement coverage 91/91 and every route has an operation or a recorded reason. |
| DEC-025 | Roles per operation come from the Phase 1 matrix with explicit overrides; where the matrix is wider than API-00 the narrower set was kept unless the matrix and screens require it. | Least privilege. |
| DEC-026 | Source operations `importProductCsv` (no requirement) and `onDriverLocationUpdated` (live GPS, OQ-14) are deferred. `generateInvoicePdf` becomes a REST download. | No approved requirement. |
| DEC-027 | `confirmHandover` is the warehouse release (stock leaves); `acknowledgeHandover` is the rider's receipt (new column `rider_acknowledged_at`). | The source has separate pickup-confirmation screens for the two parties. |

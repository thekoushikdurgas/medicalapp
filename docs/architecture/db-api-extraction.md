# Database and API extraction from the source (Phase 0, Step 5)

Reproduce: `python scripts/phase0/p0_05_dbapi_extract.py` then `p0_05b_dbapi_facts.py`.
Companions: `api-operation-register.csv`, `db-table-register.csv`, `screen-data-api-db-matrix.csv`, `_db-api-extraction.json`, `_db-api-facts2.json`.
Everything below is **documented-in-HTML-prototype only** (`DOCUMENTED_ONLY`). The archive ships no SQL, no GraphQL SDL, no OpenAPI, no Alembic file and no test result. Nothing here is a verified contract.

## 1. Source files used

| Source | What it holds | Parsed as |
|---|---|---|
| `api_00_api_graphql_architecture_hub` | `OPS` catalogue built with `op(domain, name, type, status, auth, roles, desc, inputs, outputs, tablesRead, tablesWrite, routes, screens, errors)` | 54 `op()` calls |
| `db_00_database_erd_traceability_hub` | `DB_TABLES`, `ERD_DIAGRAMS`, `TRACE_ROWS`, `ROUTE_GROUPS`, `SCENARIOS` A–L | 30 tables, 18 ERD entities, 10 trace rows, 12 scenarios |
| `bulk_data_table_preview` | `TABLE_SPECS` sample-data registry with volume tiers | 70 tables |
| `complete_database_api_screen_graph` | 6-layer node/edge graph | 10 table nodes, 9 API nodes, 7 screen nodes |
| 9 domain suites (`bil_`, `cat_`, `del_`, `iam_`, `inv_`, `ord_`, `org_`, `proc_`, `ret_`) | `SCREENS` arrays with `tables` + `apis` per screen | 99 screen→tables→APIs rows |
| All 961 HTML files | `data-gql-operation="…"` attributes | 906 files, 95 distinct operation names |

## 2. API findings

### 2.1 What API-00 actually contains

- **54 operations** (parsed), not 41 + 10 + 1 + 5 = 57 as the hub's own coverage panel states, and not "95".
- By status: DOCUMENTED 39, PROPOSED 13, FUTURE 1, MISSING 1 (hub panel says 41 / 10 / 1 / 5).
- By type: Query 25, Mutation 28, Subscription 1 (hub panel says 22 / 33 / 1). Sidebar badge says 54 (matches the parse).
- 28 declared domains; 54 ops cover them. Roles seen: `SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER` and `PUBLIC` (5 public ops).
- Transport: `POST /graphql` + `WS /graphql` for the one subscription (`deliveryStatusUpdated`, status `FUTURE`).
- The hub is **explicit that some operations are not implemented**: `bulkSeedImport` is `MISSING`; 13 are `PROPOSED`. They cannot be treated as existing.

### 2.2 The "95 GraphQL operations" claim

- `data-gql-operation` attributes carry **comma-joined lists**. Split, they yield **95 distinct names** in 906 files. The number 95 is therefore reproducible as a *screen-declared name count*.
- But only **21 of the 54** API-00 operations appear on any screen attribute and **74 of the 95 screen-declared names are absent from API-00** (`me`, `usersList`, `saDashboard`, `publicCatalogue`, `riderTripHistory`, `retailerKycStatus`, …). 33 API-00 operations are never referenced by a screen (`loginWithCredentials`, `generateGstInvoice`, `issueCreditNote`, `recordPayment`, …).
- Consequence: **there is no single authoritative operation list.** Screen-declared names and the API-00 catalogue overlap on 21 operations. Phase 1 must produce one reconciled contract list; the "95/95 wired end-to-end" statement on the gaps board is not supportable from this archive (there is no client, no schema and no resolver file).
- `data-gql-operation="orders"` appears on 383 screens (generic placeholder usage), so per-screen API mapping from this attribute is weak evidence.

### 2.3 Contract quality problems (violate project governance rules)

| Issue | Evidence | Rule |
|---|---|---|
| Money typed as `Float` | `updateRetailerCreditLimit`, `createOrder`, `issueCreditNote`, `retailerLedger`, `gstSummaryReport`, `paymentCollectionReports` use `…Inr: Float!` | "Use Decimal for money; never floating-point" |
| Idempotency key only on one mutation | `recordPayment` is the only op with `idempotencyKey`; 18 other state-changing mutations have none, incl. `createOrder`, `submitDeliveryPod`, `createStockTransfer`, `createSupplierPurchase`, `generateGstInvoice`, `issueCreditNote`, `reconcilePaymentUtr` | "idempotent where retried" |
| Mutations without an audit write | `verifyOtp`, `refreshAccessToken` (auth; may be acceptable but must be decided) | "auditable" |
| Returns not separated | `createReturnRequest` takes "original GST invoice **or** challan" in one op | workflow 7: pre-invoice challan return ≠ post-invoice sales return |
| Credit application/approval absent | only `updateRetailerCreditLimit`; IAM suite lists `listCreditReviews`/`approveCreditReview` (PROPOSED) | workflow 2: independent application → review → approval |
| Credit-note and UTR ops are PROPOSED but P0 | `issueCreditNote`, `reconcilePaymentUtr` | GST credit notes must be auditable |
| Unauthenticated read of legal data | `organizationProfile` is callable by `PUBLIC` and returns legal entity, registered GSTIN, drug licence | backend authorisation: needs field-level review |
| Ops-hub roles mix | `rolesWithPermissions` says "5 system roles" while the gaps board speaks of 7 sub-roles and the bulk registry has 7 role names | see §4 |

### 2.4 Mutation → table write pattern (as documented)

`createOrder` reads `retailers, credit_limits, products, batches, cart_items` and writes `orders, order_items, cart_items, audit_logs`; `allocateFefoAndPackOrder` writes `batch_allocations, packing_cartons, batch_stock_movements`; `generateGstInvoice` writes `gst_invoices, gst_invoice_lines, ledger_entries`; `submitDeliveryPod` writes `pod_records, deliveries, orders`. These match the intended workflows (KYC gate, credit check, FEFO, immutable GST invoice, POD gating) in intent only; no transaction or lock semantics are specified.

## 3. Database findings

### 3.1 The "62 tables" claim

| Source | Headline | Actual rows parsed |
|---|---|---|
| `db_00` hub badge | "62 Tables · 15 Domains · 12 ERDs" | `DB_TABLES` = **30**; ERD entities = 18; 15 domains reproduced |
| `bulk_data_table_preview` | "COMPLETE 62-TABLE REGISTRY", "62 Tables" | `TABLE_SPECS` = **70** unique names (9 DOCUMENTED, 61 PROPOSED) |
| `complete_database_api_screen_graph` | – | 10 table nodes |
| API-00 `tblRead`/`tblWrite` | – | 52 distinct table names |
| 9 domain suites | titles say 5/6/12/8/5/5/7/5/7 tables | 58 distinct table names |
| Union across all sources | – | **110 distinct names** |

Table names by number of sources that mention them: 1 source → 32; 2 → 33; 3 → 16; 4 → 10; 5 → 6; 6 → 9; 7 → 3; 8 → 1. Only 78 of 110 appear in two or more sources.

Only 9 tables are `DOCUMENTED` in the bulk registry (`products`, `orders`, `stock_batches`, `supplier_invoices`, `delivery_challans`, `challan_returns`, `invoice_returns`, `advance_payments`, `delivery_assignments`); the other 61 are `PROPOSED`. Neither 62 nor 52 is supported by a parseable table list in the archive. (The prior `docs/1` model has 52 `__tablename__` entries; see `prior-claims-verification.md`.)

### 3.2 Same concept, different table names (examples)

| Concept | Names seen |
|---|---|
| Chemist profile | `shopkeeper_profiles` (DB-00, IAM suite), `retailers` (API-00, graph), `retailer_profiles` (bulk) |
| Stock batch | `stock_batches` (DB-00, bulk, graph), `batches` (API-00) |
| Invoice | `invoices` (DB-00, bulk, graph), `gst_invoices` + `gst_invoice_lines` (API-00) |
| Session | `user_sessions` (DB-00, IAM), `refresh_sessions` (API-00) |
| POD | `delivery_pods` (DB-00), `pod_records` (API-00), `proof_of_deliveries` (bulk), `proof_of_delivery` (graph) |
| Delivery trip | `deliveries` (DB-00), `delivery_runs` (API-00), `delivery_trips`/`delivery_assignments` (bulk) |
| Warehouse staff | `warehouse_users` (DB-00, IAM), `warehouse_staff_assignments` (API-00), `warehouse_staff` (bulk) |
| Goods receipt | `goods_receipts` (DB-00, bulk), `grn_receipts` (API-00) |
| Return | `invoice_returns` (DB-00, bulk), `return_requests`+`return_items` (API-00), `challan_returns` (bulk) |
| Transfer | `stock_transfers` (DB-00, bulk), `warehouse_transfers` (graph) |
| Tax slab | `tax_slabs` (API-00), `gst_tax_slabs` (bulk) |
| OTP | `otp_verifications` (API-00), `otp_tokens` (DB-00 ERD) |
| KYC docs | `retailer_kyc_documents` (API-00), `shopkeeper_documents` (IAM), `document_files` (bulk) |

### 3.3 Tenancy and scope fields

- `warehouse_id` scoping appears throughout; `district_id` appears in 35 files and in gaps-board text ("ScopeContext(district_id, warehouse_id, retailer_id, driver_id)"), and `docs/architecture/initial-architecture.md` lists "tenant, district, branch and warehouse scopes", but **no table in any source registry has a `district_id` column** and no source screen defines a district entity. Treat as a contradiction to resolve (DEC-004).
- Ledger/payment tables list `shopkeeper_id` or `retailer_id` inconsistently (`shopkeeper_id` in DB-00, `retailer_id` in bulk/API-00).

### 3.4 Geography, currency and payment-rail contamination

| Token | Files | Meaning |
|---|---|---|
| `Kolkata` / `Siliguri` / `West Bengal` | 450 / 228 / 157 | the design system's declared market (West Bengal) |
| `₹` / `INR` / `GSTIN` / `UPI` / `UTR` / `NEFT` | 599 / 145 / 411 / 230 / 71 / 97 | India GST rail |
| **`Dhaka` / `Rajshahi` / `BDT`/`৳` / `BEFTN` / `bKash`/`Nagad`** | **16 / 6 / 13 / 2 / 2** | **Bangladesh** residue; e.g. DB-00 scenario L "Dhaka Central Hub to Rajshahi Cold Store", scenario I "UPI/BEFTN UTR" |
| `Decimal` / `NUMERIC(p,s)` | 907 (word present, not proof of typed columns) | |

Bangladesh tokens must not reach seed data, validation, or copy (DEC-005).

## 4. Roles

API-00 and the DB hubs use five roles plus `PUBLIC`. The bulk registry's role constant lists **seven different names**: `SUPER_ADMIN, OPS_ADMIN, WAREHOUSE_MANAGER, PICKER, BILLING_CLERK, DELIVERY_PARTNER, RETAILER_ADMIN`. The gaps board mentions "5-role + 7-sub-role ABAC". The README fixes five roles. Sub-roles are `PROPOSED` and must not become additional roles (DEC-003).

## 5. Screen → data → API → DB matrix

`screen-data-api-db-matrix.csv` has 199 rows: 99 from the nine domain suites (screen → tables → APIs, with `DOCUMENTED`/`PROPOSED` per API) and 100 from the API-00 reverse index (op → screens). Coverage against the manifest (`p0_05c_coverage.py`, `_matrix-coverage.json`): of the **487 canonical screen entities**, only **103** have any documented table/API mapping (82 through API-00 `screens[]`, 21 through the suites; the two sets do not overlap). **384 entities have no table/API mapping in the source.** 78 suite screen codes (e.g. `BIL-01`, `IAM-07`) are not catalogue screens at all (they exist only inside the suite boards), and API-00 references 4 screen codes that do not exist in the catalogue (`PUB-NEW-03`, `PUB-NEW-12`, `PUB-NEW-13`, `PUB-NEW-15`). `data-gql-operation` attributes give a weak second signal (see §2.2). Coverage is an extraction result, not a completeness claim.

## 6. Tables without APIs / APIs without screens (computed)

- Tables in the bulk registry never referenced by any API-00 read/write list: **45 of 70** (e.g. `invoices`, `stock_batches`, `stock_movements`, `goods_receipts`, `order_item_batches`, `product_prices`).
- API-00 tables not in the bulk registry: **27** (e.g. `batches`, `retailers`, `gst_invoices`, `refresh_sessions`).
- Graph table nodes not in the bulk registry: 4 (`retailers`, `proof_of_delivery`, `warehouse_transfers`, `support_enquiries`); the graph flags `support_enquiries` as an **orphan** with no mutation or screen.

## 7. Gaps handed to Phase 1 / Phase 2 (not solved here)

1. One reconciled operation list (54 API-00 + 74 screen-only names + REST `/api/v1/*` paths that appear in 4 boards).
2. One canonical table dictionary (110 names → decide ~one per concept); no table is accepted yet.
3. Missing domains: credit application workflow, challan-return vs sales-return split, district scope decision, idempotency contract, Decimal money contract.
4. API style decision: GraphQL-only (API-00, 909 files) vs REST `/api/v1/*` (86 paths in the QA/flow boards) vs the existing FastAPI REST scaffold; Strawberry GraphQL appears as text in only 7 files.

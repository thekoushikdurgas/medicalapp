# Phase 3 – Slice 3a report: catalogue, suppliers, warehouse administration

**Gate decision for the slice: PASS for the 17 operations below. Phase 3 gate: NOT PASS / IN PROGRESS** (52 of 164 operations implemented; Slice 3b onward not started).

## 1. Split of Slice 3
Slice 3 (catalogue, procurement, inventory) is large, so it is split. This split is mine and needs your confirmation.
- **3a (this report):** 17 operations – catalogue (11), suppliers (2), warehouse administration (4).
- **3b (not started):** the remaining procurement operations (purchase orders, goods receipt, imports, purchase report) and inventory/FEFO (stock, batches, reservations, adjustments, quarantine, transfers, audits, reorder floors, pick/pack).

## 2. Deliverables
New: `backend/app/services/{validate,catalogue,suppliers,warehouses}.py`, `backend/app/graphql/handlers/masterdata.py` (17 operations, 12 nested field resolvers), `backend/tests/catalogue_helpers.py`, tests `test_catalogue_integration.py` (10), `test_schemes_suppliers_integration.py` (5), `test_warehouse_admin_integration.py` (5).
Changed: `handlers/__init__.py`, `tests/test_contract_edge_integration.py` (the "unimplemented operation" probe moved from `suppliers`, now implemented, to `purchaseOrders`), `runtime.py` and `.env.example` (Slice 2 finalisation).

| Module | Operations |
|---|---|
| Catalogue | products, categoriesAndManufacturers, favouriteMedicines, schemes, publicCatalogue, upsertProduct, setProductPrice, upsertCategory, upsertManufacturer, setFavouriteProduct, upsertScheme |
| Suppliers | suppliers, upsertSupplier |
| Warehouse admin | createWarehouse, updateWarehouse, warehousePolicies, updateWarehousePolicy |

## 3. Commands and actual output
| Command | Result |
|---|---|
| `powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q` (fresh DB, alembic, full suite) | `344 passed, 2 warnings in 151.40s` (0 failed, 0 skipped). Raw output: `docs/architecture/phase3-evidence/02-pytest-output.txt` |
| `python -m ruff check .` (backend) | `All checks passed!` |
| `python scripts\phase2\p2_99_validate.py` | `Phase 2 validator: 51/51 checks passed` |
| `python scripts\phase3\p3_90_status.py` | 52 of 164 operations implemented (catalogue 11/11, credit 7/7, onboarding 13/13, identity 14/22, inventory 5/27, procurement 2/10) |

The first full run found one failure: the edge test used `suppliers` as an unimplemented example. It was a test premise, not a defect, and was fixed as noted above. Test count went from 324 (Slice 2) to 344.

## 4. Behaviour implemented (decisions in bold need your confirmation)
- **Products:** created as DRAFT, SKU uppercase and immutable, unique barcode, foreign keys must be ACTIVE, brand must belong to the manufacturer, tax rate effective today (IST). WAREHOUSE staff can draft and edit but cannot change status, and cannot change MRP, tax rate or HSN once a product is not DRAFT. **ADMIN/SUPER_ADMIN activate** (the manifest only says WAREHOUSE may edit). Activation needs a price in force; the MRP cannot drop below any open or future trade price.
- **Prices:** `setProductPrice` is idempotent (required key), locks the product row, price ≤ MRP, start within −5 min/+366 days, and rejects overlap with a later-dated price. Rows are closed by `effective_to` and never edited; audited as `product.price_set`. Money is Decimal throughout.
- **Categories/manufacturers/brands:** natural-key upserts (slug / lower-cased name), cycle check, depth ≤ 6, deactivation blocked while ACTIVE products or children exist.
- **Chemist browsing:** requires trade access (KYC verified, no trade hold, licence valid); chemists see ACTIVE products only and the `statuses` filter is ignored for them. Search terms are escaped and limited to 100 chars. Favourites: ACTIVE products only, maximum 500.
- **Schemes:** percent or bonus shape; global schemes SUPER_ADMIN only, otherwise the warehouse must be in scope; DRAFT→ACTIVE|ENDED, ACTIVE→ENDED, ENDED immutable; terms locked while ACTIVE; **no stacking** – overlapping ACTIVE schemes for the same product and warehouse are refused (`SCHEME_OVERLAP`).
- **Public catalogue:** unauthenticated, ACTIVE products with ACTIVE manufacturer and category, six display fields only, no total count.
- **Suppliers:** GSTIN required with check-digit validation, unique among ACTIVE suppliers (advisory lock, also checked on reactivation), PAN must match GSTIN, versioned updates, WAREHOUSE reads ACTIVE only.
- **Warehouses:** SUPER_ADMIN creates (code unique and immutable, default policy row, zones, service pincodes with one serving warehouse per pincode). ADMIN edits descriptive details and zones inside their scope; status, branch/GST/state and pincodes are SUPER_ADMIN only. INACTIVE/CLOSED is blocked while stock on hand or open orders exist; CLOSED is final. **Role split for warehouse changes is my decision.**
- Policies: versioned updates; ranges timeout 1–1440 min, near-expiry 0–730 days, minimum receipt shelf life 0–1095 days.

## 5. Requirement coverage (this slice)
FR-CAT (product master, price history, schemes, favourites, browse, public catalogue), FR-SUP supplier master, FR-INV-01 warehouse master/zones/pincodes/policy: operations implemented with integration tests on real PostgreSQL covering permission, validation, scope, version conflict, idempotency and audit. FR-ORD-02 "orderable from the serving warehouse" is **not** covered; it depends on inventory (3b).

## 6. Contract gaps (contract NOT changed; proposed change requests)
- CR-P3-06: `Product` exposes no trade price or availability, so a chemist sees master data only. Propose `currentPrice` / `availableQty` fields once inventory exists.
- CR-P3-07: no operation to manage tax rates (products depend on them; seed data only).
- CR-P3-08: no operation to remove or deactivate zones (add/rename only).
- CR-P3-09: no source / verified-by fields on products; "verified" is modelled as ACTIVE.
- CR-P3-10: no public-visibility flag for the public catalogue; all ACTIVE products are shown.
- `ListFilter` is shared across all lists, so filters beyond search/status/ids are not typed per list.

## 7. Unresolved defects and risks
New: public catalogue has no rate limiting (Redis limiter not built); warehouse policy rows for fixture warehouses are created by tests, production warehouses get one at creation (warehouses created by other means have no policy and return NOT_FOUND).
Carried over: no malware scanner; OTP provider OQ-03; `credit.dual_control_threshold` unset; ledger ordering depends on `created_at` (needs a sequence column migration before the finance slice); slice-1 `users.version` bump; FR-IAM-01 AC4 pending; local filesystem storage is single-node; no performance evidence; `require_trade_access` not yet enforced by orders.

## 8. Decisions requested
1. Approve the 3a/3b split and let me start Slice 3b.
2. Confirm: ADMIN/SUPER_ADMIN activate products; no scheme stacking; warehouse role split above.
3. Accept CR-P3-01..05 (Slice 2) and CR-P3-06..10 (above).
4. Still open from Slice 2: business value for `credit.dual_control_threshold`, OTP provider (OQ-03), migrations for the `ledger_entries` sequence and `users.version`.

I have stopped here and will not start Slice 3b until you approve. Where you have not answered, I have kept the defaults above.

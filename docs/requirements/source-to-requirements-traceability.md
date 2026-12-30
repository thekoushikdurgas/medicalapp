# Source-to-requirements traceability (Phase 0, Step 7)

Trace: **requirement (workflow) → source screens (entities) → API-00 operations → tables → repo state → open decision.**
Status labels follow the Phase 0 rule: nothing is `VERIFIED`. `DOCUMENTED_ONLY` = described in source/docs only; `IMPLEMENTED_NOT_VERIFIED` = code exists, no test evidence; `MISSING` = no source or code evidence.
Inputs: `canonical-route-manifest.csv` (487 screen entities incl. 7 workspace hubs), `api-operation-register.csv` (54 ops), `db-table-register.csv`, `screen-data-api-db-matrix.csv`, `v1-domain-workflows.md`.
Reproduce: `python scripts/phase0/p0_07_trace_tables.py` (writes `_workflow-tables.md`).

## 1. Requirement baseline

The only approved requirement text in the repo is `v1-domain-workflows.md` (eight workflows) plus README/architecture, `.cursor/rules/*`, and `docs/waterfall/phase-gates.md`. The source archive adds four proposed groups: **WF0** identity/account, **WF9** public/marketing, **WF10** communications/support/system, **WF11** governance/reporting/settings. These four are `PROPOSED` by Phase 0 and need your approval (they are not in `v1-domain-workflows.md`).

## 2. Repo implementation baseline (verified by directory listing, not by running)

| Area | Files present | Status |
|---|---|---|
| Backend | `app/main.py`, `app/api/health.py`, `app/db/session.py`, `alembic/env.py`, `tests/test_health.py` | `IMPLEMENTED_NOT_VERIFIED` (health only; no domain, auth, GraphQL, models, migrations) |
| Web | `layout.tsx`, `page.tsx`, `health/page.tsx`, `globals.css` | `IMPLEMENTED_NOT_VERIFIED` (landing + health; 0 business screens, 0 components) |
| Mobile | `app/_layout.tsx`, `app/index.tsx` | `IMPLEMENTED_NOT_VERIFIED` (placeholder) |
| Contracts | `packages/contracts/src/index.ts` | `IMPLEMENTED_NOT_VERIFIED` (not inspected in depth) |
| Everything else in `git status` as deleted (Android app, CI, most backend modules/tests, docs) | working-tree deletions already present before Phase 0 | `DEC-021`, not touched |

So every business requirement below is currently `DOCUMENTED_ONLY` or `MISSING` in code.

## 3. Workflow coverage matrix (generated)

Entities counted here include the 7 workspace hubs (so totals are 487; the screen-only counts quoted elsewhere are 480). "Mapped" = the entity code appears in `screen-data-api-db-matrix.csv` (API-00 operation or domain-suite table link). API-00 operations are assigned to a workflow by domain; the two Shopkeeper ops are counted in both WF1 and WF2, so the column sums to 56 for 54 ops.

| Workflow tag | Screen entities | of which with any API/table mapping | Roles (entities) | API-00 ops (documented / proposed / future / missing) |
|---|---|---|---|---|
| WF0 | 49 | 15 | SUPER_ADMIN 20, SHARED_ACCOUNT 10, GUEST_AUTH 8, SHOPKEEPER 7, ADMIN 3, DELIVERY 1 | 10 (7/3/0/0) |
| WF1 | 44 | 11 | SHOPKEEPER 15, DELIVERY 10, ADMIN 8, GUEST_AUTH 7, SUPER_ADMIN 3, WAREHOUSE 1 | 3 (3/0/0/0) |
| WF2 | 5 | 1 | SHOPKEEPER 4, ADMIN 1 | 2 (2/0/0/0) |
| WF3 | 29 | 10 | ADMIN 11, SUPER_ADMIN 9, WAREHOUSE 9 | 4 (3/1/0/0) |
| WF4 | 72 | 13 | WAREHOUSE 40, SUPER_ADMIN 18, ADMIN 13, SHOPKEEPER 1 | 10 (8/2/0/0) |
| WF5 | 73 | 16 | SHOPKEEPER 39, WAREHOUSE 10, PUBLIC_GUEST 9, ADMIN 7, SUPER_ADMIN 7, SHARED_COMMS 1 | 6 (5/1/0/0) |
| WF6 | 69 | 14 | DELIVERY 38, WAREHOUSE 10, ADMIN 8, SHOPKEEPER 8, SUPER_ADMIN 5 | 4 (2/1/1/0) |
| WF7 | 15 | 1 | WAREHOUSE 7, SHOPKEEPER 3, SUPER_ADMIN 3, ADMIN 1, DELIVERY 1 | 3 (2/1/0/0) |
| WF8 | 55 | 12 | SHOPKEEPER 18, WAREHOUSE 15, ADMIN 9, SUPER_ADMIN 7, DELIVERY 6 | 5 (4/1/0/0) |
| WF9 | 12 | 1 | PUBLIC_GUEST 11, DELIVERY 1 | 0 |
| WF10 | 41 | 6 | SHOPKEEPER 8, PUBLIC_GUEST 7, SHARED_COMMS 6, SUPPORT 6, SUPER_ADMIN 4, ADMIN 3, SYSTEM 3, SHARED_ACCOUNT 2, SHARED_LEGAL 2 | 1 (1/0/0/0) |
| WF11 | 23 | 3 | SUPER_ADMIN 15, ADMIN 5, SHOPKEEPER 2, SHARED_ACCOUNT 1 | 8 (4/3/0/1) |
| **Total** | **487** | **103** | | **54 distinct** |

Only **103 of 487** entities (21%) have any API or table link in the source; **384 are unmapped** (Phase 2 must define their data needs).

## 4. Requirement-level trace

Operation names are exactly those in API-00 (`D` documented, `P` proposed, `F` future, `M` missing). "No op" statements mean no operation of that purpose exists in API-00; the screens may declare other names (74 declared names are outside API-00).

| Req | Requirement (from `v1-domain-workflows.md`) | Source evidence | API-00 coverage | Gaps found in source | Repo status | Decisions |
|---|---|---|---|---|---|---|
| WF1 | Chemist onboarding: registration → documents → review → verification → catalogue access | 44 entities (SHOPKEEPER 15, DELIVERY 10, ADMIN 8, GUEST_AUTH 7 …); onboarding sits under auth/guest and admin KYC queues | `reviewRetailerKyc` D, `retailers` D | no op for registration, document upload, resubmission or catalogue-access gating; DELIVERY onboarding screens (10) have no operation | `DOCUMENTED_ONLY` | DEC-005, DEC-012 |
| WF2 | Credit: independent application → review → approved limit/terms → ledger controls | only 5 entities; table `shopkeeper_credit_reviews` proposed in an IAM suite | `updateRetailerCreditLimit` D | no application or review op; limit is a direct write (violates "independent application → review") | `DOCUMENTED_ONLY` | DEC-012, DEC-010 |
| WF3 | Procurement: supplier records → PO → GRN → batch capture → stock posting | 29 entities (ADMIN 11, SUPER_ADMIN 9, WAREHOUSE 9) | `suppliers` D, `purchaseOrders` D, `createSupplierPurchase` D, `importSupplierPurchases` P | no explicit PO-create/approve or GRN op (only `createSupplierPurchase`); `addStockBatch` is in the Inventory domain | `DOCUMENTED_ONLY` | DEC-007, DEC-010 |
| WF4 | Inventory: warehouse stock → batch/expiry → FEFO → reservation → pick/pack/dispatch | 72 entities (WAREHOUSE 40, SUPER_ADMIN 18, ADMIN 13) | `warehouseInventorySummary` D, `batchesFefo` D, `addStockBatch` D, `stockTransfers` D, `createStockTransfer` D, `allocateFefoAndPackOrder` D, `receiveTransferReceipt` P, `warehouses` D, `createWarehouse` D, `warehousePolicies` P | no op for reservation release, adjustments/write-offs, expiry quarantine or dispatch hand-off; Float/no idempotency on transfers | `DOCUMENTED_ONLY` | DEC-004, DEC-007, DEC-010 |
| WF5 | Orders: cart → server price/availability → credit/payment validation → idempotent placement | 73 entities (SHOPKEEPER 39, WAREHOUSE 10, PUBLIC_GUEST 9) | `orders` D, `createOrder` D, `products` D, `categoriesAndManufacturers` D, `upsertProduct` D, `favouriteMedicines` P | no cart ops, no price-quote op, no cancel/amend op; `createOrder` lacks an idempotency key | `DOCUMENTED_ONLY` | DEC-009, DEC-010 |
| WF6 | Delivery: trip → pickup → milestones → recipient verification → POD → completion | 69 entities (DELIVERY 38) | `assignDeliveryBoy` D, `submitDeliveryPod` D, `riderTripsAndEarnings` P, `deliveryStatusUpdated` F (subscription) | no op for pickup, milestone updates, failed delivery or recipient verification; POD lacks an idempotency key | `DOCUMENTED_ONLY` | DEC-002, DEC-010 |
| WF7 | Returns: pre-invoice challan return differs from post-invoice sales return; GST credit note; auditable | 15 entities | `createReturnRequest` D, `returnRequests` D, `issueCreditNote` P | one op covers both return kinds; no disposition (restock/quarantine/destroy) op | `DOCUMENTED_ONLY` | DEC-011 |
| WF8 | Finance: invoices, payments, allocations, outstanding, credit limits, immutable ledger audit | 55 entities | `generateGstInvoice` D, `generateDeliveryChallan` D, `recordPayment` D, `reconcilePaymentUtr` P, `retailerLedger` D | no allocation, adjustment or reversal op; `recordPayment` is the only op with an idempotency key | `DOCUMENTED_ONLY` | DEC-005, DEC-009, DEC-010 |
| WF0 | Identity/account (PROPOSED) | 49 entities | `loginWithCredentials`, `verifyOtp`, `refreshAccessToken` D; `users`, `createUser`, `rolesWithPermissions`, `updateRolePermissions` D; `activeSessions`, `revokeSession`, `shopTeamMembers` P | no password reset, MFA or session ops beyond P ones | `DOCUMENTED_ONLY` | DEC-003 |
| WF9 | Public/marketing (PROPOSED) | 12 entities | none (`submitPartnerEnquiry` P under Organizations) | public flows have no operations | `DOCUMENTED_ONLY` | DEC-005 |
| WF10 | Comms/support/system (PROPOSED) | 41 entities | `notificationsInbox` D, `helpAndSupportTickets` P | no templates, delivery-channel or preference ops | `DOCUMENTED_ONLY` | – |
| WF11 | Governance/reporting/settings (PROPOSED) | 23 entities | `auditLogs` D, `gstSummaryReport` D, `paymentCollectionReports` P, `updateTaxAndSystemSettings` D, `organizationProfile` D, `bulkSeedImport` M | `bulkSeedImport` is declared MISSING; no compliance ops although screens exist | `DOCUMENTED_ONLY` | DEC-005 |

## 5. Cross-cutting requirements (from governance rules and architecture)

| Requirement | Source of requirement | Source evidence | Finding | Repo status |
|---|---|---|---|---|
| Backend authoritative for scope/pricing/stock/credit | `00-project-governance.mdc`, `initial-architecture.md` | API-00 lists roles per op (`auth_required`, `roles` columns) | API-00 carries a `roles` list per op (22 distinct role-list combinations, e.g. `SUPER_ADMIN|ADMIN` ×6, `PUBLIC` ×4) but no warehouse/branch/district scope rule; `district_id` has no table | `MISSING` (DEC-004) |
| Decimal money | governance | API-00 | 6 ops use `Float` | rejected (DEC-009) |
| Idempotency for retried mutations | governance | API-00 | 1 of 19 state-changing ops carries a key | `MISSING` (DEC-010) |
| Audit on every stock/ledger/payment mutation | governance | API-00 `writes_audit_logs` column; `audit_logs` op | 26 of 54 ops declare an audit-log write, 28 do not (`writes_audit_logs` column); see `db-api-extraction.md` for the mutation list | `DOCUMENTED_ONLY` |
| Timezone-aware timestamps, explicit currency/tax metadata | governance | source mixes INR and BDT tokens | Bangladesh residue in 16 / 6 / 13 / 2 / 2 files | `MISSING` (DEC-005) |
| Loading/empty/error/success states per feature | governance | `pf-state-*` markers in 907–911 files | present in source markup; 0 in repo | `DOCUMENTED_ONLY` |
| Semantic CSS, no Tailwind | ADR / rules | 598 inline Tailwind configs | source must be re-styled, not copied | `DOCUMENTED_ONLY` (DEC-013) |
| Accessibility | design system | focus-visible/reduced-motion in 958 files; skip link in 400 | repo has none | `MISSING` |
| No secrets in source control | governance | `git ls-files` lists `frontend/.env.online` as a **tracked** path (history of the pre-existing tree; contents not read). `contact360app.pem` (repo root) is **untracked and not matched by any `.gitignore` rule** (`git status`: `??`). `docs/1/.env*` files are ignored by `docs/1/.gitignore` | **Risk, needs your action before any commit** (see gate report): add an ignore rule for `*.pem`, rotate anything that was ever committed. Phase 0 did not read, move or modify these files | `OPEN` (DEC-022) |

## 6. Source artefact → purpose map

| Source artefact | Count | Feeds requirement area | Phase that consumes it |
|---|---|---|---|
| 833 route-bearing screens (480 canonical entities + variants) | 833 rows / 487 entities | WF0–WF11 screen requirements | Phase 1 acceptance criteria |
| 49 design-kit boards, 7 theme boards, 8 responsive boards, 9 shell boards | 73 | component library, theming, layouts | Phase 3 |
| 10 domain-suite boards + 5 data prototypes | 15 | DB / API candidates | Phase 2 (inputs only) |
| 16 architecture/QA boards, 11 headers, 7 workspace hubs, 19 composite route boards | 53 | requirements and navigation context | Phase 1 |
| `pharmacy_fantasy_design_system.md` | 1 | tokens, role navigation, flows A–F | Phase 3 |
| 6 Bengali variants | 6 | localisation (`bn`) requirement | Phase 3 |

## 7. Orphans and conflicts to carry into Phase 1

1. 8 catalogue frames with no HTML (DEC-016).
2. 78 suite codes that are not catalogue screens, and API-00 citations (`PUB-NEW-03/12/13/15`) to codes that do not exist.
3. 94 duplicate rows (73 same title, 21 code collisions) in RET and DEL (DEC-015).
4. 8 route collisions in the proposed manifest (DEC-001; `route-reconciliation-report.md` §7).
5. 37 desktop/mobile title mismatches (AUTH-02 vs AUTH-11 are genuinely different screens).
6. 11 section/role mismatches and 31 cross-code same-title groups.
7. Supplier portal: `v1-domain-workflows.md` WF3 uses internal supplier records and the five-role set has no supplier role; no catalogue title in the manifest contains "supplier portal". The `docs/1` decision to add `/supplier/*` is **not** adopted (`DR-TEC-02` in `docs/1/docs/DECISION_REGISTER.md`).

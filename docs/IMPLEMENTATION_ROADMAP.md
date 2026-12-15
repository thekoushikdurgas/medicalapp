# Pharmacy Fantasy — Dependency-Ordered Implementation Roadmap

> **Source Basis:** Synthesized from the Phase 0 read-only repository audits (Backend/Database, Frontend, Android/Infra/DevOps/Security, and Documentation), [Implementation Plan](IMPLEMENTATION_PLAN.md), [Decisions and Open Questions](DECISIONS_AND_OPEN_QUESTIONS.md), and the sibling Phase 0 deliverables ([Decision Register](DECISION_REGISTER.md), [Implementation Audit](IMPLEMENTATION_AUDIT.md), [Feature Traceability Matrix](FEATURE_TRACEABILITY_MATRIX.md)).
>
> **Status:** Post-Phase 0 Baseline | **Architecture:** V1 Modular Monolith ([ADR 0001](adr/0001-modular-monolith.md), [ADR 0002](adr/0002-postgresql-as-primary-database.md), [ADR 0003](adr/0003-fefo-batch-allocation.md))

---

## 1. Priority Legend & Cross-Phase Governance

| Priority | Meaning | Release Gate Rule |
|---|---|---|
| **`P0`** | Launch-critical / Core invariant / Broken baseline blocker | Must be implemented, tested, and verified before V1 launch |
| **`P1`** | Operational completeness / High-value V1 or fast-follow capability | Required for complete multi-channel / monitored production operation |
| **`P2`** | Post-V1 expansion, hardware/government integrations, scale optimization | Deferred behind V1 stability or formal product-owner ADR |

### Global Engineering Gates (Every Phase)
1. **No silent policy assumptions:** Resolve blocking items in [Decision Register](DECISION_REGISTER.md) (and [Decisions and Open Questions](DECISIONS_AND_OPEN_QUESTIONS.md)) with the authorized approver before hardcoding behavior.
2. **Non-negotiable invariants (`AGENTS.md`):** Approved-chemist ordering gate; supplier offers != physical stock; accepted-receipt-only sellable stock; expired/damaged/recalled/quarantined batches excluded; transactional row-locked FEFO; staff-only cost/margin/exact stock; server-side RBAC + tenant/object scoping; `Decimal`/`NUMERIC` money/tax; immutable posted invoices/ledgers with reversal/credit notes; POD-gated delivery completion; audited sensitive mutations; idempotency keys on retryable stock/financial writes.
3. **Verification before "Done":** Schema migration (up/down), positive + negative + RBAC + concurrency tests, lint/typecheck/build, and doc/changelog/status sync (`docs/IMPLEMENTATION_STATUS.md`, `CHANGELOG.md`).

---

## 2. Phase Sequence & Dependency Map

```mermaid
flowchart TD
  P0["Phase 0: Read-Only Audit (Complete)"] --> P1["Phase 1: DB, Auth, RBAC & Baseline Fixes (Prompts 02-04)"]
  P1 --> P2["Phase 2: Supplier & Procurement (Prompt 05)"]
  P1 --> P3["Phase 3: Catalogue, Pricing, Inventory & FEFO (Prompts 06-07)"]
  P2 --> P3
  P3 --> P4["Phase 4: Chemist Ordering & Warehouse Ops (Prompts 08-09)"]
  P4 --> P5["Phase 5: Finance, GST Invoices, Ledgers & Returns (Prompt 10)"]
  P4 --> P6["Phase 6: Delivery & POD (Prompt 11)"]
  P5 --> P6
  P5 --> P7["Phase 7: GraphQL API & Next.js Frontend (Prompt 12)"]
  P6 --> P7
  P1 --> P8["Phase 8: Android Chemist App (Prompt 13)"]
  P7 --> P8
  P4 --> P9["Phase 9: Realtime & Notifications (Prompt 14)"]
  P6 --> P9
  P7 --> P10["Phase 10: Security & Compliance Audit (Prompt 15)"]
  P8 --> P10
  P9 --> P10
  P5 --> P11["Phase 11: Reports & Analytics (Prompt 16)"]
  P6 --> P11
  P10 --> P12["Phase 12: Advanced Operational Features (Prompt 17)"]
  P11 --> P12
  P11 --> P13["Phase 13: Performance & Scale (Prompt 18)"]
  P10 --> P14["Phase 14: CI/CD & Production Deployment (Prompt 19)"]
  P13 --> P14
  P12 --> P15["Final Phase: E2E QA & Release Audit (Prompts 20-21)"]
  P14 --> P15
```

---

## 3. Detailed Phase Roadmap

### Phase 0: Repository, Code, Docs & Infra Audit — `COMPLETE`
- **V1 Priority:** `P0`
- **Dependencies:** None.
- **Completed Outputs:**
  - Read-only audits across `backend/`, `frontend/`, `apps/chemist-android/`, `infra/`, `.github/workflows/`, `scripts/`, root configs, and `docs/`.
  - Baseline evidence established: `backend` passes 10/10 isolated unit tests (`pytest`) while `app.graphql.schema` and `app.main` fail to import (`MissingArgumentsAnnotationsError` on unannotated `info`), `ruff` reports 41 fixable errors, `structlog` is missing locally, `mypy` stalled >100s on Windows Python 3.13; `frontend/node_modules` and lockfiles are missing (so `lint`/`typecheck`/`build` cannot run), and 20 `page.tsx` stubs sit in literal single-quoted directories; `apps/chemist-android/` has 1 static `MainActivity.kt` screen and no Gradle wrapper; `infra/` (Nginx, Prometheus, Terraform) and `scripts/` are 0-byte stubs; `docker compose config` fails because `.env` does not exist.
  - Phase 0 deliverables: [Decision Register](DECISION_REGISTER.md), [Implementation Audit](IMPLEMENTATION_AUDIT.md), [Feature Traceability Matrix](FEATURE_TRACEABILITY_MATRIX.md), and `docs/IMPLEMENTATION_ROADMAP.md`.

---

### Phase 1: DB, Auth, RBAC & Backend Foundation (Prompts 02–04)
- **V1 Priority:** `P0`
- **Dependencies:** Phase 0 complete.
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-TEC-04`, `DR-TEC-05`: Auth token TTL, refresh rotation/revocation, web token transport (`HttpOnly` cookies vs Bearer), login lockout, and privileged admin MFA.
  - `DR-CMP-05`, `DR-TEC-06`: Self-registration vs invite-only policy per role (`SHOPKEEPER` pending vs internal staff & external `SUPPLIER` tenant separation) and canonical role codes (`ADMIN`, `SHOPKEEPER`).
  - `DR-CMP-01`, `DR-CMP-02`, `DR-TEC-07`: Required chemist/supplier KYC licence documents (`Form 20B/21B`, GSTIN), retention policy, and private object storage target.
  - `DR-FIN-08`, `DR-TEC-10`: Warehouse/location scope on batches and secret validation / CI rollout rules.
  - `DR-TEC-01`: CSS architecture confirmation (Pure Semantic CSS `globals.css` per [Design System](DESIGN_SYSTEM.md) vs Tailwind ADR) before rebuilding broken Next.js directories.
- **Concrete Implementation Tasks:**
  1. **Fix Broken Phase 0 Baseline Defects (First Slice):**
     - **GraphQL & FastAPI import crash:** Annotate `info: strawberry.Info` in `backend/app/graphql/schema.py` (`Query.me`, `Query.products`, `Mutation.login`, `Mutation.register_shopkeeper`), remove shadowed `User` import (`F811`) and unused imports (`F401` in `schema.py`, `context.py`, `main.py`), replace raw FastAPI `HTTPException` with typed GraphQL errors/extensions, and gate `graphiql=settings.environment != "production"`.
     - **Alembic initial migration fix:** Replace `Base.metadata.create_all`/`drop_all` in `backend/alembic/versions/0001_initial_schema.py` with frozen, explicit `op.create_table` / `op.drop_table` DDL so subsequent migrations evolve safely; clean hardcoded password placeholder in `backend/alembic.ini`.
     - **`.env.example` & secret validation fix:** Strengthen `Settings.validate_production_secrets` in `backend/app/core/config.py` to reject known placeholders (`replace-with-openssl-rand-hex-32`, `change-me*`, weak entropy), align `.env.example` `POSTGRES_PASSWORD` and `DATABASE_URL` credentials, remove or wire unused `BOOTSTRAP_ADMIN_*` env vars, and install/configure `structlog` (`backend/app/core/logger.py`).
     - **Broken Next.js App Router quoted directories:** Remove the 20 malformed literal single-quoted directories under `frontend/src/app/` (`'(auth)'`, `'(public)'`, `'(workspace)'`, `'[deliveryId]'`, `'[invoiceId]'`, `'[orderId]'`) containing 0-byte `page.tsx` files, reconcile with valid unquoted Next.js route groups `(auth)`, `(public)`, `(workspace)` and dynamic segments (`[deliveryId]`, `[invoiceId]`, `[orderId]`), generate `frontend/package-lock.json`, and establish dependency-locked builds.
  2. **Foundation Database Models & Migrations (`backend/app/db/models.py` + Alembic):**
     - Add core identity/governance/foundation tables: `sessions`/`refresh_tokens` (hashed token, `jti`, family ID, revocation metadata), `audit_events` (actor, role, action, entity, before/after JSON, reason, timestamp, request ID), `idempotency_keys` (key, actor, operation, request hash, response snapshot, expiry), `tax_configurations` (HSN/slab, effective dates, SGST/CGST/IGST), `warehouses`, and `storage_locations`.
     - Harden existing 9 tables: add `users` (`email IS NOT NULL OR phone IS NOT NULL`) check constraint, `shopkeeper_profiles` KYC document object keys/approval metadata/non-negative `credit_limit` check/GSTIN index, and review `orders.shopkeeper_id` FK consistency (`users.id` vs `shopkeeper_profiles.id`).
  3. **Authentication, Session Lifecycle, RBAC & Middleware:**
     - Implement refresh-token issuance, rotation with reuse detection, and revocation in `backend/app/core/security.py` + Redis/PostgreSQL store; run `hash_password`/`verify_password` off the event loop (`asyncio.to_thread`); enforce password validation (`>=12` chars) cleanly via validation errors before hashing.
     - Wire `require_roles`, `can_manage_role`, `can_modify_user` (`backend/app/core/permissions.py`) and object/tenant scoping helpers (`backend/app/core/dependencies/`) across resolvers and services; enforce `ADMIN` cannot create/modify/assign `SUPER_ADMIN`.
     - Implement `createUser`, `assignUserRole`, `approveShopkeeper` / `rejectShopkeeper`, password reset flow, Redis-backed login rate limiting/lockout, and optional Admin/SuperAdmin MFA hook.
     - Implement `backend/app/core/middleware/request_id.py` and `security_headers.py`, wire into `backend/app/main.py`, upgrade `/health` to verify PostgreSQL/Redis readiness (without leaking secrets), and harden `backend/app/scripts/create_superadmin.py` error handling.
     - Align `frontend/src/lib/apollo-client.ts` auth transport (`Authorization: Bearer` link or agreed `HttpOnly` cookie session) with `backend/app/graphql/context.py`.
     - Fix all 41 Ruff errors in `backend/` and add `[tool.mypy]` configuration.
- **Required Tests / Verification Gates:**
  - `python -B -m compileall -q app alembic tests`, `ruff check app tests`, `mypy`, `alembic upgrade head` & `alembic downgrade` test on PostgreSQL.
  - Unit & integration tests: `app.main`/`app.graphql.schema` import & `/health` + `/graphql` smoke tests; `ADMIN` vs `SUPER_ADMIN` escalation denial (`403`); refresh-token rotation/revocation & reuse invalidation; chemist `PENDING` vs `APPROVED` status enforcement; idempotency & audit-event persistence tests; `Settings.validate_production_secrets` negative tests against `.env.example` placeholders.
  - Frontend `npm run typecheck`, `npm run lint`, `npm run build` pass after removing 0-byte quoted routes.
- **Acceptance Criteria:**
  - `backend` starts cleanly with zero import crashes, passes lint/typecheck/tests, and applies migrations cleanly on PostgreSQL.
  - Production startup rejects placeholder secrets.
  - All 5 internal roles authenticate and enforce server-side RBAC (`ADMIN` blocked from `SUPER_ADMIN`); unapproved chemists cannot access ordering operations; audit logs persist for role and KYC status transitions.

---

### Phase 2: Supplier & Procurement (Prompt 05)
- **V1 Priority:** `P0`
- **Dependencies:** Phase 1 (DB/Auth/RBAC/Audit/Private Storage foundation).
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-COM-01`, `DR-COM-02`: Central-warehouse-only physical receipt vs supplier-direct drop-ship (`DIRECT_DROP_SHIP = false` V1 safe default) and merchant-of-record ownership.
  - `DR-CMP-01`, `DR-CMP-04`: Supplier onboarding/re-verification & expired-licence blocking policy.
  - `DR-COM-03`: Supplier settlements, payables tracking, and purchase-return dispute policy.
  - `DR-TEC-07`, `DR-TEC-02`: Private object storage backend (S3/MinIO), upload validation, and external Supplier Portal scope.
- **Concrete Implementation Tasks:**
  - **Storage Integration (`backend/app/integrations/storage/`):** Implement private S3-compatible/MinIO upload & short-lived presigned download URLs with MIME, extension, size, and content verification for KYC licences and supplier invoices.
  - **ORM & Migrations:** Add `suppliers`, `supplier_users` (isolated external tenant link), `supplier_documents`, `supplier_offers` / `supplier_offer_items` (quoted price, pack size, MOQ, declared availability, validity window, lead time, review status), `purchase_orders`, `purchase_order_items`, `goods_receipts`, and `goods_receipt_lines`.
  - **Domain & Services (`app/domain/suppliers`, `app/domain/procurement`, `app/services/suppliers`, `app/services/procurement`):**
    - Supplier onboarding & admin KYC verification/approval workflow with licence expiry tracking.
    - Supplier-tenant-scoped offer/price-list upload & operations review (`APPROVED`/`REJECTED`) — strictly commercial, **never** incrementing sellable inventory.
    - Purchase Order state machine (`DRAFT -> SUBMITTED -> APPROVED -> SENT_TO_SUPPLIER -> ACKNOWLEDGED -> PARTIALLY_RECEIVED/RECEIVED -> CLOSED`) with supplier acknowledgement/confirmations.
    - Goods Receipt (GRN) & inspection reconciling PO + supplier invoice + physical count: accepted lines atomically create/update `StockBatch` (recording `purchase_rate`, `mrp`, `batch_number`, `expiry_date`, `free_quantity`, `warehouse_id`, `location_id`, `goods_receipt_line_id`) + `StockMovement`; rejected/damaged lines stay blocked with reasons and audit events.
- **Required Tests / Verification Gates:**
  - Tenant isolation tests: Supplier A cannot read/edit Supplier B's offers, POs, or documents, nor access internal costs or chemist ledgers.
  - Invariant tests: creating/approving `SupplierOffer` leaves `StockBatch.quantity_available` unchanged; only accepted `GoodsReceiptLine` creates sellable stock; rejected receipt quantities remain unallocatable.
- **Acceptance Criteria:**
  - Authorized staff can onboard/verify suppliers, review offers, issue POs, and post verified physical receipts into traceable batches while preserving strict supplier tenant isolation and offer-vs-inventory separation.

---

### Phase 3: Catalogue, Pricing, Inventory & FEFO (Prompts 06–07)
- **V1 Priority:** `P0`
- **Dependencies:** Phase 1 (tax config, warehouses, audit) and Phase 2 (accepted `GoodsReceiptLine` -> `StockBatch`).
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-FIN-01`, `DR-FIN-06`: Discount/scheme combination (`DIS1%`, `DIS2%`, free goods), override approval rules, and effective-dated GST/rounding configuration.
  - `DR-FIN-07`: SKU/customer-tier pricing vs batch-level pricing (`CATALOGUE_AND_PRICING.md`).
  - `DR-OPS-03`: Near-expiry cutoff (`MIN_ALLOCATABLE_SHELF_LIFE_DAYS`), recall handling, Schedule H/H1 regulatory metadata.
  - `DR-OPS-05`, `DR-FIN-08`: Stock availability threshold projection (`IN_STOCK`/`LOW_STOCK`/`OUT_OF_STOCK`), free-goods batch pooling, and warehouse/location uniqueness.
  - `DR-OPS-06`: Stock adjustment approval threshold (`WAREHOUSE` vs `ADMIN`/`SUPER_ADMIN`).
- **Concrete Implementation Tasks:**
  - **Catalogue & Pricing (`app/domain/products`, `app/domain/pricing`, `app/services/catalog`, `app/services/pricing`):**
    - Full SKU CRUD (name, brand, composition, dosage form, pack size, category, HSN, effective-dated `tax_config_id`, regulatory/schedule flags, active flag, `display_priority`), `pg_trgm` GIN search indexes, and inactive/recalled SKU guards.
    - Multi-layer pricing tables (`price_lists`, `price_list_items`, `promotional_schemes`, chemist tier/discount overrides) strictly separated from `StockBatch.purchase_rate` and warehouse margin.
    - Customer-safe catalogue projection returning availability enum (`IN_STOCK` / `LOW_STOCK` / `OUT_OF_STOCK`) without internal counts, purchase rates, or margins.
  - **Inventory & Concurrency-Safe FEFO (`app/domain/inventory`, `app/services/inventory_service.py`, `app/services/warehouse`):**
    - Extend `StockBatch` with `warehouse_id`, `location_id`, `goods_receipt_line_id`, `quantity_reserved`, `is_damaged`, `is_recalled`, quality/receipt status, and PostgreSQL `CheckConstraint`s (`quantity_available >= 0`, `quantity_reserved >= 0`, `quantity_reserved <= quantity_available`, `purchase_rate >= 0`, `mrp >= 0`).
    - Implement `stock_reservations` (linked to `order_items` and `stock_batches`) and enforce append-only `stock_movements` for every receipt, reservation, release, pick, dispatch, adjustment, write-off, and recall block.
    - Refactor `allocate_fefo` in `backend/app/services/inventory_service.py`: lock multi-item orders in deterministic sorted `product_id` order (`SELECT ... FOR UPDATE`), filter `Product.is_active`, `expiry_date > business_date + min_shelf_life`, `quantity_available - quantity_reserved > 0`, accepted receipt, not quarantined/damaged/recalled; allocate into `StockReservation` + `OrderAllocation` + `StockMovement`; implement reservation release on cancellation/short-pick.
    - Implement controlled stock adjustments, physical inventory count reconciliation, batch quarantine/recall freeze + affected-order traceability, and 30/60/90-day expiry warning bands.
- **Required Tests / Verification Gates:**
  - Unit & PostgreSQL integration tests: FEFO selects earliest non-expired/non-blocked lot across partial multi-batch splits; rejects expired, quarantined, damaged, recalled, or inactive-product stock; conservation check (`quantity_reserved <= quantity_available`).
  - **Concurrency race test:** Parallel asyncio tasks competing for the last remaining units of a batch verify exact atomic allocation with zero overselling and zero deadlocks on multi-line orders.
  - Permission/projection tests: chemist queries never return `purchase_rate`, margin, or exact `quantity_available`.
- **Acceptance Criteria:**
  - SKU search, pricing rules, controlled adjustments, recall freezes, and transactional FEFO reservations operate atomically with complete `StockMovement` traceability.

---

### Phase 4: Chemist Ordering & Warehouse Ops (Prompts 08–09)
- **V1 Priority:** `P0`
- **Dependencies:** Phases 1–3 complete.
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-COM-01`, `DR-COM-04`: Central fulfilment vs drop-ship and partial shipment / backorder / substitution policy (`ALLOW_PARTIAL_SHIPMENTS = false` V1 default).
  - `DR-COM-05`, `DR-COM-06`, `DR-COM-07`: Minimum order value (MOV), delivery fee policy, service zones, warehouse operating hours, delivery cut-off times, and 24×7 after-hours order handling/reservation timing.
  - `DR-FIN-01`, `DR-FIN-02`, `DR-FIN-03`, `DR-FIN-05`: Scheme overrides, credit limit calculation formula & override authority (`outstanding + open_orders + new_order <= credit_limit`), and invoice/challan trigger stage.
- **Concrete Implementation Tasks:**
  - **Chemist Ordering (`app/domain/orders`, `app/services/order_service.py`, `app/services/orders`):**
    - Server-side cart/order placement validating: `ShopkeeperStatus.APPROVED` & `User.is_active`, service zone/cut-off calendar, active SKUs & pack multiples, MOV, authoritative server-calculated `OrderItem` price/discount/scheme/tax/rounding snapshots, availability/sourcing, idempotency key (`idempotency_keys`), and transactional credit check (`SELECT ... FOR UPDATE` on `ShopkeeperProfile` using `Decimal`).
    - Persist `PLACED` order with received UTC timestamp and expected warehouse processing window notice for 24×7 submissions.
  - **Warehouse Order Lifecycle & Dispatch Documents (`app/domain/warehouse`, `app/services/warehouse`):**
    - Implement full state machine (`DRAFT -> PLACED -> CONFIRMED -> PICKING -> PACKED -> DISPATCHED -> DELIVERED`, pre-dispatch `CANCELLED` releasing FEFO reservations) with `order_status_history` and `Order.delivered_at`.
    - `confirmOrder` triggers atomic FEFO reservation (`Phase 3`); picking slip generation (product, batch, expiry, bin location, qty); packing confirmation (carton counts, short-pick policy enforcement).
    - Implement `DeliveryChallan` & `ChallanItem` (`DC-YYYYMMDD-XXXX`) and pre-invoice `ChallanReturn` & `ChallanReturnItem` (adjusting dispatch qty & restoring stock movements with audit trail).
- **Required Tests / Verification Gates:**
  - Integration & concurrency tests: concurrent orders racing against `credit_limit` (`FOR UPDATE` prevents credit breach); unapproved/inactive chemist order denial; duplicate `Idempotency-Key` returns original order without double-reserving stock; invalid state transition rejection (`PLACED -> DELIVERED` blocked); cancellation releases reservations & logs `StockMovement`.
- **Acceptance Criteria:**
  - Approved chemists can submit idempotent 24×7 orders with locked price snapshots; warehouse staff can confirm (FEFO), pick, pack, issue challans, handle challan returns, or cancel pre-dispatch without stock/credit race bugs.

---

### Phase 5: Finance, GST Invoices, Ledgers & Returns (Prompt 10)
- **V1 Priority:** `P0`
- **Dependencies:** Phases 1, 3, 4 complete.
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-FIN-05`, `DR-COM-02`, `DR-COM-03`, `DR-COM-04`: Invoice posting point (`PACKED` vs `DISPATCHED` vs `DELIVERED`), legal seller entity config, 1:1 vs split invoicing, and supplier payables/settlements.
  - `DR-FIN-06`, `DR-CMP-03`: GST rounding (line vs invoice, Rupee vs paise), free-goods tax treatment, IGST applicability, and e-Invoice / E-Way Bill launch thresholds.
  - `DR-FIN-04`: Accepted payment modes, payment evidence validation, and invoice-to-payment allocation policy.
  - `DR-OPS-01`, `DR-OPS-02`: Return window days, cold-chain/opened-pack eligibility, and secondary QA restock approval authority.
- **Concrete Implementation Tasks:**
  - **GST & Financial Math (`backend/app/utils/gst.py` + `tax_configurations`):**
    - Extend `Decimal` (`ROUND_HALF_UP`) tax engine for effective-dated CGST/SGST/IGST slabs, sequential `DIS1%` + `DIS2%`, free goods, and invoice-level rounding without hardcoded 2.5% rates or `float`.
  - **Immutable Invoicing (`app/domain/invoicing`, `app/services/invoices`):**
    - Add `invoices` (`INV-YYYYMMDD-XXXX`) and `invoice_lines` persisting immutable seller/buyer statutory snapshots (GSTIN, Drug Licence 20B/21B), order-line price/discount/tax snapshots, HSN summaries, and printable HTML/PDF templates. Block edits/deletes on posted invoices.
  - **Payments, Advances & Append-Only Ledger (`app/domain/payments`, `app/domain/ledger`, `app/services/payments`):**
    - Add `advance_payments` (`ADV-YYYYMMDD-XXXX`), `payments`, `payment_allocations`, and append-only `ledger_entries` (debit/credit, currency, source document type/ID, timestamp, actor, reversal ref).
    - Post customer debits on invoice posting and credits on payments, advances, and credit notes inside the same DB transaction; reconcile `ShopkeeperProfile.outstanding_balance` from ledger postings (never silent mutation); enforce idempotency keys on payment/advance creation.
  - **Post-Invoice Sales Returns & Credit Notes (`app/domain/returns`, `app/services/returns`):**
    - Add `invoice_returns` / `credit_notes` (`CRN-YYYYMMDD-XXXX`) and `invoice_return_items`.
    - Validate return window, product eligibility, and cumulative returned qty `<=` original invoiced qty; compute tax/value reversal strictly from original `invoice_lines` snapshot (never trust client-supplied rates); post `CreditNote` + `LedgerEntry` credit atomically.
    - Enforce **mandatory `QUARANTINED` default** for all returned stock; implement separate QA/admin disposition approval workflow (`RESTOCK` vs `DAMAGED_WRITEOFF` vs `SUPPLIER_RETURN`) logged in `StockMovement` + `audit_events`.
- **Required Tests / Verification Gates:**
  - Unit & integration tests: GST math (`CGST+SGST` vs `IGST`, `DIS1+DIS2`, rounding); invoice immutability; ledger sum reconciliation (`debits - credits == outstanding`); duplicate payment idempotency; over-return qty denial; returned stock quarantined by default and excluded from FEFO until explicit QA restock approval.
- **Acceptance Criteria:**
  - All financial documents (invoices, advances, payments, credit notes) are immutable, snapshot-backed, `Decimal`-accurate, idempotent, and reconciled through an append-only ledger with quarantine-first returns.

---

### Phase 6: Delivery & POD (Prompt 11)
- **V1 Priority:** `P0`
- **Dependencies:** Phases 1, 4, 5 (and Phase 2 private storage integration).
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-OPS-04`, `DR-TEC-07`: Accepted POD evidence types (digital signature PNG, counter-stamp photo, recipient name, OTP, GPS) and private object storage / signed URL policy.
  - `DR-FIN-04`, `DR-COM-06`: Courier on-spot Cash/UPI collection enabled vs disabled (`DELIVERY_COLLECTS_PAYMENT = false` V1 safe default) and delivery cut-off/SLA windows.
- **Concrete Implementation Tasks:**
  - **ORM & Migrations:** Add `delivery_assignments` (order, challan, courier `user_id`, assigned by, planned sequence/run, timestamps) and `pod_records` (delivery assignment, evidence type, protected object key, MIME/size/hash, recipient name, captured timestamp, validation metadata).
  - **Delivery & POD Services (`app/domain/delivery`, `app/services/delivery`):**
    - Operations/Warehouse assignment mutation validating order readiness (`PACKED`/challaned) and active `DELIVERY` courier.
    - Strict object-level courier scoping (`myDeliveries` returns **only** `delivery_boy_id == current_user.id` derived from JWT context, hiding chemist ledger balances and internal warehouse purchase costs).
    - Validated state machine: `ASSIGNED -> PICKED_UP -> IN_TRANSIT -> DELIVERED` or `FAILED` (mandatory failure reason code, timestamp, attempt history, and disposition workflow to return/retry/hold).
    - **POD Gate:** Upload POD to private object storage (MIME/size/content validation, protected object key — never public URLs or Base64 strings stored blindly in DB); server blocks transition to `DELIVERED` without a validated `PODRecord` and atomically advances `Order.status -> DELIVERED` + `Order.delivered_at`; enforce idempotency keys.
- **Required Tests / Verification Gates:**
  - Security & state-machine tests: Courier A denied access to Courier B's delivery (`403`); chemist/delivery responses exclude internal costs; transitioning to `DELIVERED` without validated POD fails; `FAILED` without reason fails; POD file access requires authorized role/ownership and short-lived signed URL.
- **Acceptance Criteria:**
  - Only assigned couriers can view/progress their deliveries, delivery completion is impossible without server-validated private POD, and failed deliveries cleanly record reasons and trigger reconciliation.

---

### Phase 7: GraphQL API & Next.js Frontend (Prompt 12)
- **V1 Priority:** `P0` (Core role flows & Supplier Portal minimum slice) / `P1` (Full 116-route `docs/pages_stich/` parity).
- **Dependencies:** Phases 1–6 backend domain services; Phase 1 cleanup of quoted Next.js route stubs.
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-TEC-01`: Pure Semantic CSS (`globals.css`) vs Tailwind ADR (`DESIGN_SYSTEM.md` vs `docs/pages_stich/`).
  - `DR-TEC-02`: V1 web screen scope (`reference/pages.md` 13 routes vs `pages_stich` 116 routes + Supplier Portal).
  - `DR-TEC-04`, `DR-TEC-05`, `DR-TEC-06`: Web session storage, demo quick-login removal, and canonical role codes/API contract.
- **Concrete Implementation Tasks:**
  1. **Complete Strawberry GraphQL API (`backend/app/graphql/`):**
     - Split `schema.py` into modular `queries/`, `mutations/`, `types/`, `inputs/`, and `loaders/` (`ProductBatchLoader`, `ShopkeeperProfileLoader`, `OrderItemLoader`, `InvoiceItemLoader` to eliminate N+1 queries).
     - Replace `Float` inputs/outputs in `docs/reference/API.md` with `Decimal`/string scalars; remove IDOR arguments (`shopkeeperId`, `deliveryBoyId`, `assignedBy`) by resolving caller identity from `info.context["user"]`.
     - Expose paginated queries & mutations for Auth, Users/Roles, Chemists/KYC, Suppliers/Offers/POs/GRNs, Catalogue/Pricing/Batches/Adjustments, Orders/Picking/Packing/Challans, Invoices/Payments/Advances/Ledger/Returns, Deliveries/POD, and Dashboard stats; update `docs/reference/API.md` to match the live schema.
  2. **Frontend Design System & Core Components (`frontend/src/`):**
     - Update `globals.css` to WCAG 2.1 AA Emerald/Slate tokens (`#047857` light primary, `#10B981` dark primary, `#0B1120` dark canvas, `tabular-nums`, `[data-theme="dark"]`, responsive `.table-scroll-container` + sticky headers, print styles, `44x44px` mobile targets, skip-to-content link) without introducing Tailwind unless an ADR approves it.
     - Build reusable primitives under `src/components/{ui,forms,data-display,feedback,layout,navigation}/`: `AuthGuard` (UX guard only; backend authoritative), `Sidebar`, `Navbar`, `ThemeToggle`, `SideDrawer` (focus-trapped, Esc-dismissible), `DataTable`, `Modal`/`ConfirmDialog`, `Toast`, `Badge` (icon+text, not color-only), `Pagination`, `EmptyState`/`Skeleton`/`ErrorRetry`, `SignaturePad` (HTML5 `<canvas>`), and private upload input; replace all structural emojis with Lucide SVG icons (`ui_ux_audit.md`).
  3. **Feature Modules & App Router Pages (`frontend/src/features/*`, `frontend/src/app/`):**
     - **Auth & Public (`P0`):** `/` landing, `/login` (real `login` mutation, no demo/prefilled prod credentials), `/register` (`registerShopkeeper` KYC upload + pending state), `/forgot-password`, `/reset-password`, `/about`.
     - **Internal Role Workspaces (`P0`):**
       - `SUPER_ADMIN` & `ADMIN`: users & role assignment (hiding `SUPER_ADMIN` option for `ADMIN`), chemist KYC verification queue & credit limits, supplier verification & offers/PO management, catalogue/pricing/tax config, order & delivery oversight, audit logs.
       - `WAREHOUSE`: SKU master, inward purchase receipt (GRN), stock batches & expiry/quarantine/recall/adjustments, live order queue, FEFO confirmation, picking/packing, delivery challans & returns, GST invoices, credit notes & advance receipts.
       - `DELIVERY`: assigned trips view, pickup/transit actions, HTML5 signature pad + counter photo POD upload, failed delivery reason capture.
       - `SHOPKEEPER` (Web fallback/parity): browse catalogue, cart, order placement & tracking, invoices & ledger.
     - **External Supplier Portal (`P0` — missing in both `pages.md` and `pages_stich/`):** isolated supplier routes for onboarding/KYC, offer & price-list upload, PO response/confirmation, and receipt status tracking.
     - **Extended `pages_stich/` Routes (`P1`):** Expand remaining specialized routes (`/dashboard/system/*`, `/dashboard/compliance/*`, per-stage queues, detailed sub-views) per product-owner V1 scope decision (`DR-TEC-02`).
- **Required Tests / Verification Gates:**
  - GraphQL schema contract tests, DataLoader query-count/N+1 assertions, authorization negative tests per resolver.
  - Frontend `npm run typecheck`, `npm run lint`, `npm run build`, component/form unit tests (`frontend/tests/`), Playwright E2E smoke tests (`frontend/e2e/`), and `axe`/keyboard-only/responsive (`375px`, `768px`, `1280px`) checks (`docs/ACCESSIBILITY.md`).
- **Acceptance Criteria:**
  - Zero static placeholder pages or dead handlers remain in active V1 routes; every GraphQL query/mutation enforces server RBAC and object ownership; frontend compiles cleanly with full loading/empty/error/retry/confirmation states and Supplier Portal coverage.

---

### Phase 8: Android Chemist App (Prompt 13)
- **V1 Priority:** `P1` *(or `P0` if Android is confirmed for V1 launch — resolve contradiction between `docs/ARCHITECTURE.md` L38 deferring native Android vs `README.md`/`docs/ANDROID_APP.md`/`docs/IMPLEMENTATION_PLAN.md` Step 1).*
- **Dependencies:** Phase 1 (Auth/Refresh) and Phase 7 (stabilized GraphQL schema & `API.md` alignment).
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-TEC-03`: Confirm V1 Android launch inclusion vs post-web sequencing via formal ADR.
  - `DR-TEC-04`, `DR-TEC-06`: Bearer + refresh rotation flow and GraphQL schema alignment (`docs/reference/API.md` vs `backend/app/graphql/schema.py`).
  - Read-only offline catalogue caching vs online-only pricing/availability (`ANDROID_APP.md`).
- **Concrete Implementation Tasks:**
  - **Gradle & Build Hygiene (`apps/chemist-android/`):**
    - Add Gradle Wrapper (`gradlew`, `gradlew.bat`, `gradle/wrapper/gradle-wrapper.{jar,properties}`), populate `gradle/libs.versions.toml`, configure `buildTypes` (`debug`/`staging`/`release`) with `minifyEnabled`, ProGuard/R8 rules (`proguard-rules.pro`), and environment-specific HTTPS `GRAPHQL_ENDPOINT` (removing `api.example.invalid`, blocking cleartext HTTP in `res/xml/network_security_config.xml`), plus launcher icons and `strings.xml`.
    - Add required dependencies: Apollo Kotlin + OkHttp, `navigation-compose`, DI (Hilt/Koin), `androidx.security:security-crypto` / DataStore, Room (if read-only cache enabled), Coil, JUnit/MockK/Coroutines-test/Compose UI test deps.
  - **Clean Architecture Implementation (`apps/chemist-android/app/src/main/java/in/pharmacyfantasy/chemist/`):**
    - `data/remote` & `data/repository`: Apollo GraphQL client with `Authorization: Bearer` + refresh-token interceptor, `Idempotency-Key` generation for `placeOrder`, strict chemist-safe DTO mapping (`availability` indicator only).
    - `data/local`: Encrypted token storage (`EncryptedSharedPreferences` + Android Keystore), complete local session/cache wipe on logout or token revocation, clear UI distinction between read-only cached catalogue / local draft and server-confirmed orders (`ANDROID_APP.md`).
    - `domain/{model,repository,usecase}` & `ui/`: `NavHost` (`ui/navigation/`), reusable Compose components & theme (`ui/components/`, `ui/theme/`), ViewModels (`StateFlow` + loading/empty/error/retry states), and screens under `ui/screens/`:
      - `auth/`: Sign-in, shopkeeper registration (`registerShopkeeper`), `PENDING_VERIFICATION` / `REJECTED` status banner.
      - `catalog/`: Search by brand/composition/category, product detail, trade rate/discounts/schemes, availability indicator, verified-purchase ratings.
      - `cart/`: Cart management, tax/credit preview, server-confirmed `placeOrder` submission.
      - `orders/`: Order history, 24×7 received timestamp/processing window notice, status timeline.
      - `invoices/` & `ledger/`: Invoice list/download, advance/payment history, outstanding balance & ledger entries.
      - `profile/`: Shop details, licence expiry status, support, secure logout.
- **Required Tests / Verification Gates:**
  - JVM unit tests (`app/src/test/`) for repositories, use cases, token refresh/logout wipe, and offline/draft state handling.
  - Compose UI / instrumentation tests (`app/src/androidTest/`) for login, catalogue search, cart -> order confirmation, and error/retry flows; release build verification on SDK 26–35.
- **Acceptance Criteria:**
  - Android app builds via `./gradlew` cleanly without placeholder endpoints, stores tokens securely, clears state on logout, connects end-to-end to the authenticated GraphQL API, never computes authoritative pricing/credit/stock locally, and passes unit/UI tests.

---

### Phase 9: Realtime & Notifications (Prompt 14)
- **V1 Priority:** `P1`
- **Dependencies:** Phases 1, 4, 5, 6 (Redis, business state transitions, private storage/outbox).
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-TEC-08`: Warehouse live queue mechanism (15–30s polling in V1 vs GraphQL WebSocket subscriptions) and external SMS/Email/WhatsApp provider selection + user consent/opt-in rules (`NOTIFICATIONS.md`).
- **Concrete Implementation Tasks:**
  - **Transactional Outbox & In-App Feed:** Add `notification_outbox` and `notifications` tables; emit outbox events inside the same DB transaction as order placement/status changes, KYC decisions, delivery assignments/failures, invoices/credit notes/receipts, and supplier PO/GRN events with idempotency keys.
  - **Background Workers (`backend/app/workers/`):** Implement `notification_worker.py` (Redis-backed async worker such as ARQ/Celery with exponential backoff retries and dead-letter tracking) and `expiry_alert_worker.py` (scheduled scan for 30/60/90-day batch expiry, low stock, and expiring chemist/supplier drug licences). Add `worker` service to `docker-compose.yml`.
  - **Channel Integrations (`backend/app/integrations/{email,sms}/`):** Implement provider adapters, PII-redacted templates/logs, and user notification/language preferences (`en`/`bn`).
  - **Realtime Updates:** Wire V1 warehouse order-queue polling (`15–30s`) + in-app notification center (`/dashboard/notifications`); add optional `@strawberry.subscription` over Redis Pub/Sub (`orderPlaced`) and warehouse audio alert if enabled post-V1.
- **Required Tests / Verification Gates:**
  - Outbox transaction atomicity tests (rolled-back order emits zero notifications), worker retry & idempotency deduplication tests, expiry/licence alert threshold unit tests, and notification PII-redaction checks.
- **Acceptance Criteria:**
  - Domain events reliably enqueue and dispatch notifications without blocking HTTP/GraphQL transactions or becoming the source of truth for business state, and expiry/licence workers run cleanly.

---

### Phase 10: Security & Compliance Audit (Prompt 15)
- **V1 Priority:** `P0` (Launch Gate)
- **Dependencies:** Phases 1–9 implemented.
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-CMP-01`, `DR-CMP-02`, `DR-CMP-03`, `DR-CMP-04`, `DR-OPS-03`: Indian pharmaceutical compliance sign-off (KYC licences, Schedule H/H1/Narcotic capture & register controls, statutory retention periods, GST/e-Invoice/e-Way Bill applicability, periodic supplier re-verification).
  - `DR-TEC-05`, `DR-TEC-11`: Privileged MFA enforcement policy, malware-scanning integration for uploads, and backup/retention audit controls.
- **Concrete Implementation Tasks:**
  - **Application & Edge Security Hardening:** Verify `security_headers.py` & `request_id.py` middleware, production `graphiql=False` & introspection policy, GraphQL query depth/complexity caps, Redis-backed API rate limiting & brute-force lockout, upload magic-byte/MIME/size checks + malware scan hook, short-lived presigned URLs for private KYC/POD documents, and log redaction for tokens, credentials, and sensitive docs.
  - **Compliance Controls (`app/domain/compliance`):** Implement product schedule/controlled-substance classifications (configurable, never inferred from text), Schedule H1/batch-recall traceability reports (from receipt -> batch -> customer order/invoice), licence expiry warnings & optional order/PO suspension, and complete `audit_events` coverage across role changes, KYC approvals, price/discount overrides, credit overrides, stock adjustments, and financial postings.
  - **Abuse-Case Security Testing (`docs/security/THREAT_MODEL.md`):** Build automated test suite covering all documented abuse cases (cross-chemist invoice/order IDOR, cross-supplier offer/PO IDOR, cross-courier delivery IDOR, `ADMIN -> SUPER_ADMIN` escalation, concurrent final-unit FEFO race, duplicate payment idempotency, forged client `DELIVERED` without POD, expired/quarantined batch allocation, over-return quantity).
- **Required Tests / Verification Gates:**
  - Full automated security & IDOR negative test suite passing; dependency vulnerability audit (`pip-audit`, `npm audit`), secret scan, and SAST clean; compliance checklist reviewed against `docs/domains/COMPLIANCE_CONSIDERATIONS.md`.
- **Acceptance Criteria:**
  - Zero known P0/high security vulnerabilities or unverified authorization boundaries remain; compliance controls and immutable audit trails are verified end-to-end.

---

### Phase 11: Reports & Analytics (Prompt 16)
- **V1 Priority:** `P1`
- **Dependencies:** Phases 2–6 (orders, batches, movements, invoices, credit notes, payments, ledger, deliveries).
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-FIN-06`, `DR-CMP-03`: Statutory GST/GSTR-1 export formats, HSN summary conventions, and read-replica routing needs.
- **Concrete Implementation Tasks:**
  - **Backend Reporting Service (`app/domain/reports`, `app/services/reports`):**
    - Real `dashboardStats` resolver (`totalOrders`, `pendingOrders`, `todaySales`, `lowStockCount`, `expiringBatchesCount`, `outstandingPayments`) computed with `Decimal` aggregates.
    - Operational & Financial Reports: GST Sales & Credit Note Register (GSTR-1 summary/HSN-wise breakup), Stock Valuation & Gross Margin Report (strictly `SUPER_ADMIN`/`ADMIN`), Batch Expiry (30/60/90d) & Stock Movement Audit Report, Chemist Receivables Aging & Ledger Reconciliation, Supplier Payables & Receipt Variance Report, and Delivery SLA / Failed-POD Report.
  - **Frontend Reports UI (`/dashboard/reports/*` under the reconciled `(workspace)` route group):** Role-gated report views with server-side pagination, date/warehouse/category filters, and CSV/PDF export.
- **Required Tests / Verification Gates:**
  - Reporting accuracy tests reconciling report totals directly against posted `invoices`, `credit_notes`, `payments`, and `ledger_entries`; RBAC tests blocking `SHOPKEEPER`/`DELIVERY`/`SUPPLIER` from internal margin/stock reports.
- **Acceptance Criteria:**
  - Authorized internal roles can inspect accurate, paginated, `Decimal`-consistent operational, inventory, GST, and financial reports with zero data leakage across external roles.

---

### Phase 12: Advanced Operational Features (Prompt 17)
- **V1 Priority:** `P1` / `P2`
- **Dependencies:** Phases 3–11 + explicit product-owner / legal sign-off on deferred policies.
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - Bilingual English/Bengali glossary approval (`docs/LOCALIZATION.md`).
  - `DR-TEC-09`: Verified-purchase product ratings eligibility & moderation (`PRODUCT_REQUIREMENTS.md`).
  - `DR-COM-04`, `DR-CMP-03`: Policy sign-off on partial shipments/backorders, automated replenishment, e-Way Bill/e-Invoice, Tally export, offline courier PWA, barcode scanning, and thermal printing.
- **Concrete Implementation Tasks:**
  - **Bilingual Localization (`P1`):** Populate `frontend/src/i18n/{en,bn}/` translation bundles, `Noto Sans Bengali` rendering, locale-aware INR/date formatting (`LOCALIZATION.md`), and Android `values-bn/strings.xml`.
  - **Verified-Purchase Ratings (`P1`):** Implement `product_ratings` (`app/domain/ratings`) enforcing verified `DELIVERED` purchase check, single rating per order item, and moderation controls.
  - **Approved Post-V1 / Conditional Operational Extensions (`P2` — gated by ADR/Decision sign-off):**
    - Partial shipments / backorders & split invoicing (if approved).
    - NIC E-Way Bill / e-Invoice integration (`> Rs. 50,000` flag or GSP API) and Tally XML/JSON export (`/api/export/tally`).
    - Automated reorder velocity suggestions, Schedule H1 automated register workflows, camera barcode/QR scanning, Web Bluetooth thermal printing, and offline-capable courier PWA.
- **Required Tests / Verification Gates:**
  - Localization layout overflow tests across English & Bengali at `375px` and `1280px`; rating eligibility negative tests (unpurchased/undelivered order rejected); feature-flag isolation tests for `P2` capabilities.
- **Acceptance Criteria:**
  - English/Bengali localization and verified-purchase ratings work cleanly without breaking core layout or invariants; optional `P2` workflows ship only after documented business approval.

---

### Phase 13: Performance & Scale (Prompt 18)
- **V1 Priority:** `P1` / `P2`
- **Dependencies:** Phases 1–11 stable with realistic synthetic dataset.
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-CMP-02`: Target concurrency/throughput SLA and archival/partitioning policy aligned with statutory retention.
- **Concrete Implementation Tasks:**
  - **Database & ORM Tuning:** Audit SQL query plans (`EXPLAIN ANALYZE`) for catalogue search (`pg_trgm`), FEFO batch locking, orders list, and reports; verify zero N+1 queries via DataLoader instrumentation; tune SQLAlchemy `QueuePool` (`pool_size`, `max_overflow`, `pool_recycle`) or PgBouncer compatibility; evaluate read-only replica routing for heavy analytical reports.
  - **Caching & Concurrency Optimization:** Add Redis read-through caching (explicitly non-authoritative, invalidated on SKU/price/batch updates) for catalogue search; evaluate Strawberry Automatic Persisted Queries (APQ) for Android mobile payloads; tune multi-worker Uvicorn/Gunicorn process config.
  - **High-Volume Scale (`P2`):** Evaluate declarative partitioning for `orders`/`invoices`/`stock_movements`/`audit_events` and distributed Redis lock augmentation if hot-SKU contention requires it.
- **Required Tests / Verification Gates:**
  - Load/stress benchmark script simulating concurrent catalogue browsing, cart checks, and multi-item FEFO order bursts; assert zero deadlocks, zero oversells, and target p95 latency.
- **Acceptance Criteria:**
  - Measured p95 query latency and concurrency stress tests meet target operational load without database lock contention or N+1 regressions.

---

### Phase 14: CI/CD & Production Deployment (Prompt 19)
- **V1 Priority:** `P0` (Launch Gate for Production Hosting)
- **Dependencies:** Phases 1–10 complete; infrastructure/backup decisions signed off.
- **Blocking Decisions ([Decision Register](DECISION_REGISTER.md)):**
  - `DR-TEC-11`: Backup RPO/RTO, encryption key management, and off-site retention period (`DATABASE_BACKUP_RESTORE.md`).
  - `DR-TEC-10`: Production ingress, secret manager, and deployment strategy (`DEPLOYMENT.md` overhaul).
- **Concrete Implementation Tasks:**
  1. **Containers & Compose (`docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile`):**
     - Harden `backend/Dockerfile` & `frontend/Dockerfile`: add non-root `USER`, container `HEALTHCHECK`, Next.js `standalone` output, and deterministic dependency lockfiles (`requirements.lock`/`uv.lock` & `frontend/package-lock.json` using `npm ci`); tighten `.dockerignore` files.
     - Fix `docker-compose.yml`: pass `NEXT_PUBLIC_GRAPHQL_ENDPOINT` via `build.args` (not runtime-only), add `condition: service_healthy` on `frontend -> backend`, add `worker`, `nginx`, and dev/staging `minio` services, add Redis password/memory policy, and provide clean local bootstrap (`scripts/dev/`) so `.env` absence is caught with clear diagnostics.
  2. **Nginx, TLS & IaC (`infra/`):**
     - Implement `infra/nginx/pharmacy-fantasy.conf`: TLS 1.2+/1.3 + Certbot renewal, HSTS, CSP, `X-Frame-Options`, `X-Content-Type-Options`, gzip/brotli, `client_max_body_size` upload cap, edge rate limiting, and reverse proxy to internal `backend:8000` / `frontend:3000` (stop exposing backend/frontend/DB/Redis ports on public host interfaces in production).
     - Populate `infra/terraform/modules/{network,compute,database,storage}/main.tf` and `environments/{dev,staging,production}/main.tf` (or archive unused stubs via ADR if single-host Compose is selected for V1).
  3. **Monitoring, Logging & Backups (`infra/monitoring/`, `scripts/`):**
     - Expose authenticated/internal Prometheus `/metrics` endpoint on backend, configure `infra/monitoring/prometheus.yml` + alert rules (`MONITORING_AND_ALERTS.md`: API error/latency, DB connections/locks, Redis queue depth/DLQ, stuck orders, reservation conflicts, failed deliveries), and centralize structured JSON logging with correlation IDs.
     - Implement `scripts/db/` encrypted `pg_dump` backup + off-site upload + isolated restore-verification script (`DATABASE_BACKUP_RESTORE.md`), plus `scripts/{dev,quality,release}/`, `Makefile`, `.editorconfig`, `.gitattributes`, `.pre-commit-config.yaml`, `.devcontainer/devcontainer.json` (or remove unused stubs), and clean `.gitignore` (deduplicate `.next/`, add Android ignores) and empty `pharmacy-fantasy-codebase/`.
     - Overhaul `docs/reference/DEPLOYMENT.md` to match `postgres:16`, `create_superadmin.py`, non-root Nginx ingress, immutable CI image deployments (replacing `git reset --hard` EC2 pulls), and zero example secrets in docs.
  4. **CI/CD Pipeline (`.github/workflows/ci.yml` + deploy workflow):**
     - Add PostgreSQL 16 + Redis 7 CI service containers, `alembic upgrade head`, integration/security tests, `mypy`, frontend `npm ci` + unit + Playwright E2E, Android Gradle build/lint/test (using generated wrapper), Docker image builds, Trivy/SAST/secret scanning (`SECURITY.md`), and gated staging/production deployment workflow.
- **Required Tests / Verification Gates:**
  - `docker compose build` & full stack health verification (`postgres`, `redis`, `backend`, `worker`, `frontend`, `nginx`, `minio`).
  - Nginx config test (`nginx -t`) & security header verification; `terraform validate` (if retained); full CI green run; documented automated backup + restore drill to isolated DB with ledger/stock integrity verification.
- **Acceptance Criteria:**
  - Zero empty infrastructure/CI stubs remain in active deployment paths; TLS, security headers, private DB/Redis/object storage, monitoring alerts, and tested encrypted backups are operational and CI-verified.

---

### Final Phase: End-to-End QA & Release Audit (Prompts 20–21)
- **V1 Priority:** `P0` (Go-Live Gate)
- **Dependencies:** Phases 1–14 complete; all `P0` items in [Decision Register](DECISION_REGISTER.md) approved.
- **Concrete Implementation Tasks:**
  - Execute complete synthetic-data E2E suite ([Test Strategy](testing/TEST_STRATEGY.md)):
    1. Chemist registration -> KYC verification/approval -> login -> token refresh -> logout.
    2. Supplier onboarding -> offer upload -> PO -> physical receipt -> accepted `StockBatch`.
    3. Chemist catalogue search (web & Android) -> cart -> credit check -> 24×7 order -> concurrent FEFO allocation -> pick/pack -> challan -> courier pickup -> POD upload -> `DELIVERED`.
    4. Immutable GST invoice posting -> advance/payment allocation -> append-only ledger reconciliation.
    5. Post-invoice return -> credit note -> ledger credit -> quarantined stock -> separate QA restock approval.
  - Execute full negative/abuse matrix (unapproved chemist, `ADMIN`->`SUPER_ADMIN` escalation, cross-tenant IDOR for chemist/supplier/delivery, expired/quarantined/recalled batch exclusion, over-credit order, duplicate idempotency retry, invalid transitions, missing/invalid POD, over-return quantity).
  - Run non-functional verification: WCAG 2.1 AA accessibility & responsive (`375px`, `768px`, `1280px`) review, staging load test, SEV-1/SEV-2 incident & rollback tabletop drill (`docs/runbooks/INCIDENT_RESPONSE.md`), and full backup/restore drill.
  - Reconcile all documentation (`docs/IMPLEMENTATION_STATUS.md`, `docs/reference/API.md`, `CHANGELOG.md`, user guides under `docs/user-guides/`, `docs/MARKDOWN_MANIFEST.md`, `docs/CODEBASE_SCAFFOLD_MANIFEST.txt`) and remove stray lines (`README.md` L123–128).
- **Required Tests / Verification Gates:**
  - All backend unit/integration/security tests, frontend lint/typecheck/build/E2E tests, Android unit/UI/release build tests, and CI security scans pass on the release commit with zero skipped critical assertions.
  - Complete every item on [Release Checklist](RELEASE_CHECKLIST.md) with recorded commit SHA, timestamp, environment, and approver sign-off.
- **Acceptance Criteria:**
  - Every V1 invariant, functional workflow, security boundary, operational runbook, and documentation artifact is verified against the running staging/production build, and `SUPER_ADMIN` / Product Owner sign off go-live.

# Pharmacy Fantasy — Phase 0 Implementation & Gap Audit

> **Audit Date:** 2026-12-15 | **Audit Scope:** Strictly read-only repository baseline audit across Backend, Database, GraphQL/REST APIs, Next.js Frontend, Android Client, Real-Time/Notifications, Infra/CI/Security, and Documentation.
> **Authoritative Sources:** Observed workspace files, non-destructive verification checks, [AGENTS.md](file:///e:/chanchal/pharmacyfantasy/AGENTS.md), and Phase 0 swarm audit reports (`#6` Frontend, `#7` Android & Infra, `#8` Documentation, `#11` Backend & Database).

---

## 1. Executive Summary & Status Taxonomy

### 1.1 Repository Baseline Summary

Pharmacy Fantasy is an **early starter repository scaffold**, not a runnable or feature-complete application. While documentation (`docs/`) is extensive, the executable implementation across every tier has major structural gaps and immediate startup blockers:

- **Backend (`backend/`):** 99 files total — **25 non-empty**, **74 zero-byte stubs**. Only 9 of ~23+ documented database tables are modeled (`app/db/models.py`). The single Alembic migration (`0001_initial_schema.py`) uses `Base.metadata.create_all()` instead of explicit DDL. Most critically, **`app.graphql.schema` and `app.main` fail at import time** with `MissingArgumentsAnnotationsError` because `info` parameters in `schema.py` lack Strawberry `Info` type annotations. Although `pytest` passes 10/10 isolated unit tests, none test the ASGI app, GraphQL schema, database, or FEFO allocation.
- **Next.js Frontend (`frontend/`):** 13 non-empty source/config files; **`node_modules` and lockfiles are absent**, causing `lint`, `typecheck`, and `build` to fail immediately. Of the App Router pages, 9 are static/placeholder screens (`/login` triggers `alert()`, `/dashboard/*` renders one-line "scheduled for Step X" notices) and **20 `page.tsx` files are 0-byte stubs inside literal single-quoted directory names** (`'(auth)'`, `'(public)'`, `'(workspace)'`, `'[deliveryId]'`, `'[invoiceId]'`, `'[orderId]'`). Zero GraphQL queries/mutations, components, hooks, i18n bundles, or tests exist, and `apollo-client.ts` (`credentials: "include"`) does not match the backend's `Authorization: Bearer` header requirement.
- **Android Client (`apps/chemist-android/`):** Contains only a single static Compose screen (`MainActivity.kt` -> `ChemistHome()` with a no-op button). Zero ViewModels, zero GraphQL/HTTP networking, zero encrypted token storage, zero offline cache, zero tests, and **no Gradle wrapper** (`gradlew`, `gradlew.bat`, `gradle-wrapper.jar`).
- **Infra, Security & Tooling:** `docker-compose.yml` defines 4 services (`postgres`, `redis`, `backend`, `frontend`) but fails without `.env` and lacks worker, Nginx, object-storage (MinIO/S3), and monitoring containers. `infra/nginx/pharmacy-fantasy.conf`, `infra/monitoring/prometheus.yml`, all 7 Terraform `main.tf` files, `scripts/*`, `Makefile`, `.pre-commit-config.yaml`, and `.devcontainer/devcontainer.json` are **0-byte stubs**. Production secret validation in `app/core/config.py` can be bypassed by `.env.example`'s 32-character placeholder `SECRET_KEY`.

### 1.2 Status & Priority Vocabulary

| Classification | Meaning |
|---|---|
| `COMPLETE` | Implemented in code, connected to runtime paths, aligned with documented invariants, and verified by tests/checks. |
| `PARTIAL` | Real code or configuration exists, but required business logic, persistence, authorization, error handling, tests, or wiring is incomplete. |
| `MISSING` | Directory, 0-byte placeholder, or documented requirement exists, but no implementation exists. |
| `BROKEN` | Existing code or configuration fails at import, build, startup, lint, or runtime execution. |
| `BLOCKED` | Cannot be finalized or verified until an external dependency, environment prerequisite, or unresolved product/compliance decision (`docs/DECISIONS_AND_OPEN_QUESTIONS.md`) is resolved. |

| Priority | Meaning |
|---|---|
| `P0` | Launch-critical / Core `AGENTS.md` invariant / Broken baseline blocker — must be implemented, tested, and verified before V1 launch across backend, database, GraphQL, core web role portals, and CI gates. |
| `P1` | Operational completeness / High-value V1 or fast-follow capability — reporting, extended `docs/pages_stich/` route parity, Android chemist app, monitoring/alerts, backups, and operational hardening. |
| `P2` | Post-V1 expansion, hardware/government integrations, scale optimization, and deferred capabilities (`ARCHITECTURE.md` / `PRODUCT_REQUIREMENTS.md` §8). |

### 1.3 Observed Baseline Checks (Verbatim Results)

All checks below were executed strictly read-only against the current repository checkout on Windows (`2026-12-15`).

#### Backend Checks (`backend/`)
- **Python / Virtualenv / Tooling Discovery:**
  - `Test-Path .venv` -> `False`; `backend/.venv` is absent.
  - `python --version` -> `Python 3.13.14` (`C:\Users\durga\AppData\Local\Microsoft\WindowsApps\python.exe`)
  - `uv --version` -> `uv 0.11.26 (396ef7ce4 2026-06-30 x86_64-pc-windows-msvc)` (`uv python list` shows CPython `3.13.14` and `3.12.13` available).
- **Unit Test Suite:**
  - Command: `Set-Location backend; $env:PYTHONDONTWRITEBYTECODE="1"; python -B -m pytest -p no:cacheprovider -v`
  - Verbatim Summary (exit `0`):
    ```text
    collected 10 items
    tests/test_gst.py::test_tax_math_uses_configured_rates_and_decimal_rounding PASSED [ 10%]
    tests/test_order_policy.py::test_unapproved_shopkeeper_cannot_order PASSED [ 20%]
    tests/test_order_policy.py::test_credit_limit_is_enforced PASSED         [ 30%]
    tests/test_order_policy.py::test_approved_shopkeeper_within_credit_limit_can_order PASSED [ 40%]
    tests/test_permissions.py::test_admin_cannot_create_super_admin PASSED   [ 50%]
    tests/test_permissions.py::test_super_admin_can_create_all_roles PASSED  [ 60%]
    tests/test_permissions.py::test_admin_cannot_modify_super_admin PASSED   [ 70%]
    tests/test_permissions.py::test_warehouse_cannot_manage_users PASSED     [ 80%]
    tests/test_security.py::test_password_hash_round_trip PASSED             [ 90%]
    tests/test_security.py::test_short_password_rejected PASSED              [100%]
    ======================== 10 passed, 1 warning in 4.92s ========================
    ```
    *(Also emits `PytestDeprecationWarning` for unset `asyncio_default_fixture_loop_scope` and `PendingDeprecationWarning` from `starlette/formparsers.py`.)*
- **AST Syntax, Module Imports, ORM Metadata & Declared Packages (`python -B -` in `backend/`):**
  - `AST_OK: 90 python files`
  - `IMPORT_OK`: `app.core.config`, `app.core.permissions`, `app.core.security`, `app.db.base`, `app.db.session`, `app.db.models`, `app.graphql.context`, `app.services.inventory_service`, `app.services.order_service`, `app.utils.gst`, `app.scripts.create_superadmin`
  - `IMPORT_ERR`:
    ```text
    IMPORT_ERR: app.graphql.schema -> MissingArgumentsAnnotationsError: Missing annotation for argument "info" in field "me", did you forget to add it?
    IMPORT_ERR: app.main -> MissingArgumentsAnnotationsError: Missing annotation for argument "info" in field "me", did you forget to add it?
    ```
  - `ORM_TABLES: 9 ['users', 'shopkeeper_profiles', 'delivery_profiles', 'products', 'stock_batches', 'orders', 'order_items', 'order_allocations', 'stock_movements']`
  - Packages present: `fastapi 0.115.2`, `uvicorn 0.54.0`, `strawberry`, `sqlalchemy 2.0.41`, `asyncpg 0.31.0`, `alembic 1.14.1`, `pydantic_settings 2.6.1`, `jwt 2.10.1`, `redis 5.2.1`, `email_validator 2.2.0`, `pytest 8.3.3`, `pytest_asyncio 0.24.0`, `httpx 0.28.1`, `ruff`, `mypy`.
  - Missing declared package: `PKG_ERR: structlog -> ModuleNotFoundError: No module named 'structlog'` (declared in `pyproject.toml` and `requirements.txt`).
- **Alembic Offline Checks (`backend/`):**
  - `python -B -m alembic heads` -> `0001_initial (head)`
  - `python -B -m alembic history` -> `<base> -> 0001_initial (head), Initial identity, catalogue, stock and order schema.`
  - `python -B -m alembic upgrade head --sql` -> `ALEMBIC_SQL_EXIT=0` (generates PostgreSQL DDL for 3 enums, 9 tables, `alembic_version`; live `upgrade head` not run because no PostgreSQL instance is running).
- **Ruff Lint (`backend/`):**
  - Command: `python -B -m ruff check --no-cache --output-format=concise app tests`
  - Verbatim Summary (`RUFF_EXIT=1`): `Found 41 errors. [*] 41 fixable with --fix.` (`I001` unsorted imports across all 14 non-empty modules/tests, `UP017` `datetime.UTC` in `security.py`/`models.py`, `F401` unused imports `AsyncSession` in `context.py`, `User` & `require_roles` in `schema.py`, `Base` in `main.py`, `F811` `User` redefinition in `schema.py`, `FURB157` `Decimal` string literals in `order_service.py`/`gst.py`/`tests/`).
- **Mypy Typecheck (`backend/`):**
  - Command: `python -B -m mypy ... app tests` -> **TIMED OUT / BLOCKED**: stalled `>100s` without output in this Windows Python 3.13 environment across both `--follow-imports=silent` and `--ignore-missing-imports` invocations (tasks cancelled).

#### Frontend Checks (`frontend/`)
- `node -v` -> `v24.15.0`
- `cmd /c "npm -v"` -> `11.14.1` (direct PowerShell `npm` blocked by execution policy on `npm.ps1`)
- `frontend/node_modules`: **MISSING**; no `package-lock.json`, `yarn.lock`, or `pnpm-lock.yaml`; no global `next`, `tsc`, `eslint`, `vitest`, `jest`, or `playwright`.
- Verbatim script results in `E:\chanchal\pharmacyfantasy\frontend`:
  - `cmd /c "npm run lint"` -> exit `1`: `'next' is not recognized as an internal or external command, operable program or batch file.`
  - `cmd /c "npm run typecheck"` -> exit `1`: `'tsc' is not recognized as an internal or external command, operable program or batch file.`
  - `cmd /c "npm run build"` -> exit `1`: `'next' is not recognized as an internal or external command, operable program or batch file.`
  - Tests: Not runnable (`package.json` has no `"test"` script, 0 test dependencies, 0 test files).

#### Docker, Infra & Android Tooling Checks
- `docker --version` -> `Docker version 29.5.3, build d1c06ef`
- `docker compose version` / `docker-compose --version` -> `Docker Compose version v5.1.4`
- `docker info --format '{{.ServerVersion}}'` -> `29.5.3` (daemon running; no `pharmacyfantasy` containers/images running; `postgres:16-alpine` & `redis:7-alpine` cached locally)
- `docker compose config` & `docker compose --env-file .env.example config` -> exit `1`: `env file E:\chanchal\pharmacyfantasy\.env not found: GetFileAttributesEx E:\chanchal\pharmacyfantasy\.env: The system cannot find the file specified.`
- `where.exe java` / `where.exe gradle` -> `NOT IN PATH`; `javac`, `sdkmanager`, `terraform`, `nginx`, `pre-commit`, `make` -> `NOT FOUND`; `JAVA_HOME` empty.
- `apps/chemist-android/gradlew`, `gradlew.bat`, `gradle/wrapper/gradle-wrapper.jar` -> `False` (missing).
- Android SDK & local tools outside `PATH`: `ANDROID_HOME` / `ANDROID_SDK_ROOT` = `D:\Android\Sdk` (`platforms\android-33..36.1`, `build-tools\34.0.0..37.0.0`); `adb version` (`C:\Users\durga\AppData\Local\Android\Sdk\platform-tools\adb.exe`) -> `1.0.41 / Version 37.0.0-14910828`; Android Studio JBR (`java 25.0.4`), cached JDK `17.0.21`, cached Gradle dists (`8.11.1`, `8.14.5`, `9.1.0`).

---

## 2. Comprehensive Subsystem & Domain Audit

### 2.1 Foundation, Configuration, Authentication & RBAC

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| App Config & Secrets Validation | `PARTIAL` | `P0` | `backend/app/core/config.py`, `.env.example` |
| Password Hashing & JWT Primitives | `PARTIAL` | `P0` | `backend/app/core/security.py`, `backend/tests/test_security.py` |
| RBAC Policy Helpers | `PARTIAL` | `P0` | `backend/app/core/permissions.py`, `backend/tests/test_permissions.py` |
| GraphQL Request Auth Context | `PARTIAL` | `P0` | `backend/app/graphql/context.py` |
| Auth & User Management Mutations/Queries | `BROKEN` | `P0` | `backend/app/graphql/schema.py` (crashes on import), `backend/app/domain/{auth,users}/__init__.py` (0B), `backend/app/services/auth/__init__.py` (0B — `createUser`/`assignUserRole` missing) |
| Middleware (`request_id`, `security_headers`) & Dependencies | `MISSING` | `P0` | `backend/app/core/middleware/{__init__.py,request_id.py,security_headers.py}` (0B), `backend/app/core/dependencies/__init__.py` (0B) |
| Structured Logging | `MISSING` | `P1` | `backend/pyproject.toml` (`structlog` missing locally) |
| Super Admin Bootstrap Script | `PARTIAL` | `P1` | `backend/app/scripts/create_superadmin.py` |

- **Current Implementation:**
  - `config.py` defines Pydantic `Settings` (`app_name`, `environment`, `debug`, `secret_key`, `access_token_expire_minutes=30`, `refresh_token_expire_days=7`, `database_url`, `redis_url`, `allowed_origins`) and `validate_production_secrets`.
  - `security.py` implements `scrypt` (`hash_password` enforcing `len >= 12`, `verify_password` using `hmac.compare_digest`), HS256 `create_access_token(user_id, role)`, and `decode_access_token`.
  - `permissions.py` implements `Role` (`SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER`), `require_roles`, `can_manage_role`, and `can_modify_user` (`ADMIN` blocked from creating/modifying `SUPER_ADMIN`).
  - `context.py` resolves `Authorization: Bearer <token>` and queries `User` (`is_active == True`), passing `{"request", "db", "user"}`.
  - `create_superadmin.py` interactively creates a single `SUPER_ADMIN` user if none exists.
- **Missing Functionality:**
  - Refresh token issuance, rotation, and revocation storage (DB/Redis) — `refresh_token_expire_days` is unused.
  - Token `jti` blocklist / instant session invalidation on password reset, deactivation, or role change.
  - Login rate limiting, brute-force account lockout, password reset flow, and optional 2FA/TOTP for `SUPER_ADMIN`/`ADMIN`.
  - `createUser`, `assignUserRole`, `deactivateUser`, `approveShopkeeper`, `users`, `refreshToken`, `logout` GraphQL/service operations.
  - Object-level authorization helpers (chemist, delivery courier, and external `SUPPLIER` tenant isolation) and `SUPPLIER` auth scope.
  - `request_id` and `security_headers` middlewares, structured logging (`structlog` not installed), and non-blocking async password hashing (`asyncio.to_thread`).
- **Dependencies:** Decision on web auth transport (Bearer token vs `HttpOnly` cookies, `DR-TEC-04`), refresh-token revocation policy (`DR-TEC-04`), `DELIVERY` self-registration vs invite-only (`DR-CMP-05`), `SUPPLIER` tenant auth design (`DR-CMP-04`/`DR-TEC-02`), and Admin MFA (`DR-TEC-05`, `SECURITY.md`).
- **Security Risks:**
  - **Production secret validation bypass:** `config.py` only rejects `secret_key.startswith("dev-only") or len < 32`, so `.env.example`'s 32-char `"replace-with-openssl-rand-hex-32"` passes `ENVIRONMENT=production` startup (`DR-TEC-10`)!
  - `schema.py` never calls `require_roles`, `can_manage_role`, or `can_modify_user`, and enables `graphiql=True` unconditionally.
  - `register_shopkeeper` runs synchronous `hash_password` on the event loop (CPU DoS), raises unhandled `ValueError` (HTTP 500) for passwords `<12` chars, lacks email/GSTIN/DL format checks and spam/rate limits, and matches `(email or "").strip().lower()` against `func.lower(User.email)`.
  - `context.py` silently turns invalid/expired tokens into `user=None` and never checks token `iat` vs role/password change timestamps.
- **DB Changes Required:** Add `sessions` / `refresh_tokens` table (`id`, `user_id`, `token_hash`, `jti`, `expires_at`, `revoked_at`, `ip`, `user_agent`), `audit_events` / `role_audit_logs`, login attempt / lockout tracking, `User` `CheckConstraint` requiring `email IS NOT NULL OR phone IS NOT NULL`, and `supplier_users` (or scoped supplier identity).
- **Tests Required:** Integration tests for `login` (email/phone, inactive user, wrong password, rate limit), `register_shopkeeper` (validation, duplicate email/phone, `PENDING` state, no token issuance), `createUser` / `assignUserRole` RBAC ceiling (`ADMIN` vs `SUPER_ADMIN` -> 403), token expiry/revocation, and `request_id` / security headers.
- **Acceptance Criteria:** Server-enforced auth & RBAC on every resolver; `ADMIN` blocked from `SUPER_ADMIN` actions; refresh rotation/revocation persisted; production boot rejects all known placeholder secrets; GraphiQL disabled in production.

---

### 2.2 Database Schema & Migrations

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Declarative Base & Async Session | `PARTIAL` | `P0` | `backend/app/db/base.py` (`COMPLETE`), `backend/app/db/session.py` (`PARTIAL`) |
| Core Identity, Product, Batch & Order ORM Models | `PARTIAL` | `P0` | `backend/app/db/models.py` (9 tables) |
| Procurement, Fulfilment, Finance, Returns & Governance Models | `MISSING` | `P0` | `backend/app/db/models.py`, `backend/app/db/repositories/__init__.py` (0B), `backend/app/repositories/__init__.py` (0B) |
| Initial Alembic Migration & Env | `PARTIAL` | `P0` | `backend/alembic.ini`, `backend/alembic/env.py`, `backend/alembic/script.py.mako`, `backend/alembic/versions/0001_initial_schema.py` (`create_all` anti-pattern) |
| Seed Data Scripts | `MISSING` | `P2` | `backend/app/db/seeds/{__init__.py,seed_products.py}` (0B) |

- **Current Implementation:**
  - `models.py` registers 9 tables (`users`, `shopkeeper_profiles`, `delivery_profiles`, `products`, `stock_batches`, `orders`, `order_items`, `order_allocations`, `stock_movements`) and 3 PostgreSQL enums (`user_role`, `shopkeeper_status`, `order_status`), using UUID PKs, `Numeric` money/tax columns, and timezone-aware `DateTime`.
  - `0001_initial_schema.py` calls `Base.metadata.create_all(bind=op.get_bind())` and `drop_all(...)`.
- **Missing Functionality / DB Changes Required:**
  - **Replace `0001_initial_schema.py` `create_all` anti-pattern** with explicit `op.create_table(...)` / `op.create_index(...)` migrations so future schema diffs do not corrupt fresh vs upgraded databases.
  - **Missing FKs & Columns on existing 9 tables:**
    - `users`: add check `(email IS NOT NULL OR phone IS NOT NULL)`, password-changed / lockout timestamps.
    - `shopkeeper_profiles`: add `idx_shopkeeper_gstin`, `CheckConstraint("credit_limit >= 0")`, KYC fields (`verified_by`, `verified_at`, `rejection_reason`, licence document object keys, DL expiry).
    - `products`: add `igst_rate` / link to effective-dated `tax_configurations`, regulatory/schedule classification flags, dosage form, trade rate / min order multiple, low-stock threshold, `pg_trgm` GIN indexes (`DATABASE.md` Phase D.2.1).
    - `stock_batches`: add `warehouse_id` / `location_id` FKs (`DATABASE_GUIDE.md`), `goods_receipt_line_id` FK, `quantity_reserved`, `is_recalled`, `is_damaged`, `quality_status`, `free_quantity`, checks (`quantity_sold >= 0`, `purchase_rate >= 0`, `mrp >= 0`, `quantity_reserved >= 0`, `quantity_available + quantity_reserved <= quantity_received`), review `uq_product_batch` scope (`warehouse_id`, `product_id`, `batch_number`).
    - `orders`: add `delivered_at`, `idempotency_key` (unique), `expected_processing_window`, composite indexes `(shopkeeper_id, status)` and `(status, placed_at)`, non-negative amount check constraints; clarify `shopkeeper_id` FK (`users.id` in `DATABASE.md` vs `shopkeeper_profiles.id` in `ERD.md`).
    - `order_items`: add `cgst_rate`, `sgst_rate`, `igst_rate`, `discount2_pct`, `free_quantity`, `taxable_value`, `tax_amount`, `line_total` snapshot fields, plus checks (`quantity > 0`, `unit_rate >= 0`, `0 <= discount_pct <= 100`).
    - `order_allocations`: add `status` (`RESERVED`/`PICKED`/`RELEASED`), `released_at`, `CheckConstraint("quantity > 0")`.
    - `stock_movements`: add `warehouse_id`, `before_qty`/`after_qty`, index `(reference_type, reference_id)` and `(created_at)`.
  - **Missing Tables (~20+):** `sessions`/`refresh_tokens`, `audit_events`, `idempotency_keys`, `notification_outbox`, `notifications`, `warehouses`, `storage_locations`, `suppliers`, `supplier_users`, `supplier_offers`, `purchase_orders`, `purchase_order_lines`, `goods_receipts`, `goods_receipt_lines`, `order_status_history`, `delivery_challans`, `challan_items`, `challan_returns`, `challan_return_items`, `delivery_assignments`, `pod_records`, `invoices`, `invoice_lines`, `invoice_returns`, `invoice_return_items`, `advance_payments`, `payments`, `payment_allocations`, `ledger_entries`, `product_ratings`, `tax_configurations`, `price_lists`.
- **Dependencies:** Running PostgreSQL 16 instance to test `alembic upgrade head` / `downgrade`; resolution of `ERD.md` vs `DATABASE.md` table/FK discrepancies.
- **Security Risks:** Unconstrained polymorphic `stock_movements.reference_id`; missing immutable audit log & financial ledger tables; hardcoded `city="Durgapur"` and `vehicle_type="Two-Wheeler"` defaults.
- **Tests Required:** PostgreSQL migration upgrade/downgrade round-trip tests; constraint violation tests (negative stock, duplicate batch, zero/negative order qty, invalid FK).
- **Acceptance Criteria:** Explicit Alembic migrations run cleanly up and down on PostgreSQL 16; all constraints, indexes, FKs, and snapshots enforce documented invariants.

---

### 2.3 Supplier & Procurement

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Supplier Master, Onboarding & Tenant Isolation | `MISSING` | `P0` | `backend/app/domain/suppliers/__init__.py` (0B), `backend/app/services/suppliers/__init__.py` (0B) |
| Supplier Offers / Price Lists (Non-Inventory) | `MISSING` | `P0` | `backend/app/domain/procurement/__init__.py` (0B), `backend/app/services/procurement/__init__.py` (0B) |
| Purchase Orders & Inward Goods Receipt (GRN) | `MISSING` | `P0` | `backend/app/domain/procurement/__init__.py` (0B), `backend/app/services/procurement/__init__.py` (0B) |

- **Current Implementation:** Only 0-byte package `__init__.py` stubs exist in `domain/{suppliers,procurement}` and `services/{suppliers,procurement}`.
- **Missing Functionality:**
  - External supplier registration/onboarding, licence verification (GSTIN, Drug Licence, expiry monitoring), and scoped `supplier_users` tenant boundary.
  - Supplier offer / price list upload & review workflow (`SUPPLIERS_AND_PROCUREMENT.md`), strictly isolated from sellable `StockBatch` quantities.
  - Purchase order lifecycle (`DRAFT -> SUBMITTED -> APPROVED -> SENT_TO_SUPPLIER -> ACKNOWLEDGED -> PARTIALLY_RECEIVED/RECEIVED -> CLOSED`) and physical goods receipt (`GRN`) inspection posting accepted units to `StockBatch` + `StockMovement` while blocking rejected/damaged lots.
- **Dependencies:** Unresolved business decisions on supplier-direct fulfilment vs central-warehouse-only, invoicing ownership, supplier settlements/commissions, purchase returns, and re-verification policy (`docs/DECISIONS_AND_OPEN_QUESTIONS.md` #1–#3, #20; `DR-COM-01`..`DR-COM-03`, `DR-CMP-04`).
- **Security Risks:** Cross-supplier data exposure (IDOR on quotes/POs), leakage of internal warehouse margins/chemist ledgers to supplier actors, or unverified offers inflating sellable inventory.
- **DB Changes Required:** Tables `suppliers`, `supplier_users`, `supplier_licences`, `supplier_offers`, `purchase_orders`, `purchase_order_lines`, `goods_receipts`, `goods_receipt_lines`.
- **Tests Required:** Tenant-isolation authorization tests (Supplier A cannot read/mutate Supplier B or chemist data), invariant test proving accepted `SupplierOffer` never alters `StockBatch.quantity_available`, and transactional GRN-to-batch receipt tests.
- **Acceptance Criteria:** Verified suppliers can manage only own offers/POs; only inspected & accepted `GoodsReceiptLine` entries create/increment sellable batches with traceable `StockMovement`.

---

### 2.4 Catalogue & Pricing

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Product Master ORM & Basic Read Query | `BROKEN` | `P0` | `backend/app/db/models.py` (`Product`), `backend/app/graphql/schema.py` (`products`, `ProductType` — broken at import) |
| Product CRUD, Categories, Manufacturers & Search | `MISSING` | `P0` | `backend/app/domain/products/__init__.py` (0B), `backend/app/domain/pricing/__init__.py` (0B), `backend/app/services/catalog/__init__.py` (0B), `backend/app/services/pricing/__init__.py` (0B) |
| Price Lists, Schemes, Free Goods & Tax Rules | `MISSING` | `P0` | `backend/app/domain/pricing/__init__.py` (0B), `backend/app/services/pricing/__init__.py` (0B) |
| Verified-Purchase Product Ratings | `MISSING` | `P2` | `backend/app/domain/ratings/__init__.py` (0B) |

- **Current Implementation:** `Product` ORM model covers basic SKU fields (`name`, `composition`, `manufacturer`, `pack_size`, `hsn_code`, `category`, `default_mrp`, `sgst_rate`, `cgst_rate`, `display_priority`, `is_active`). `schema.py` `products` query filters active products with `ilike` search and projects coarse `availability="IN_STOCK"|"OUT_OF_STOCK"` via `EXISTS(StockBatch...)` (currently unreachable due to import crash).
- **Missing Functionality:** Product create/update/deactivate mutations; manufacturer/dosage/regulatory schedule metadata; customer-specific trade pricing, tiered discounts (`DIS1%`/`DIS2%`), bonus/free-goods schemes; effective-dated tax configuration (supporting `CGST`/`SGST`/`IGST` without hardcoded rates); low-stock threshold availability indicator (`LOW_STOCK`); `pg_trgm` fuzzy search; verified-purchase product ratings.
- **Dependencies:** Decisions on discount/scheme stacking (`DR-FIN-01`, #8), batch vs SKU pricing source (`DR-FIN-07`), and low-stock availability thresholds (`DR-OPS-05`).
- **Security Risks:** Exposing `purchase_rate`, internal margin, or exact warehouse stock quantities to chemists (note `docs/reference/API.md` specifies `availableStock` which conflicts with `AGENTS.md`); unauthorized catalogue/price tampering without audit log.
- **DB Changes Required:** `tax_configurations`, `price_lists`, `price_list_items`, `promotional_schemes`, `product_ratings`, `pg_trgm` GIN indexes, regulatory flags on `products`.
- **Tests Required:** Unit tests for scheme/discount/tax-slab selection; authorization tests ensuring chemists see only approved pricing & coarse availability, never cost/margin/exact stock; verified-purchase rating check (`DELIVERED` order required).
- **Acceptance Criteria:** Staff can manage SKUs and effective-dated pricing/tax rules with audit trails; chemists search fast and see accurate trade rates + availability indicator only.

---

### 2.5 Inventory & FEFO Allocation

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Batch ORM & Stock Movement ORM | `PARTIAL` | `P0` | `backend/app/db/models.py` (`StockBatch`, `StockMovement`, `OrderAllocation`) |
| FEFO Batch Allocation Algorithm | `PARTIAL` | `P0` | `backend/app/services/inventory_service.py` (`allocate_fefo`) |
| Stock Dimensions, Adjustments, Expiry Alerts, Recall & Quarantine | `MISSING` | `P0` | `backend/app/domain/inventory/__init__.py` (0B), `backend/app/domain/warehouse/__init__.py` (0B), `backend/app/services/warehouse/__init__.py` (0B), `backend/app/workers/expiry_alert_worker.py` (0B) |

- **Current Implementation:** `allocate_fefo(db, product_id, requested_quantity, *, today=None)` queries non-quarantined batches with `expiry_date > current_date` and `quantity_available > 0` ordered by `(expiry_date ASC, received_at ASC)` using `.with_for_update()`, checks `available_total`, and decrements `batch.quantity_available`.
- **Missing Functionality:**
  - `allocate_fefo` is **unwired** (0 callers), does not write `OrderAllocation` or `StockMovement` rows, does not distinguish `quantity_reserved` vs `quantity_available` vs `quantity_sold`, and provides no reservation release on cancellation/short-pick.
  - Missing eligibility guards: `Product.is_active`, accepted GRN state, recall/damage/block flags, configurable minimum shelf-life cutoff.
  - Missing stock adjustment workflows (damage, expiry write-off, physical count reconciliation with mandatory reason + approval), batch quarantine/recall trace (identifying impacted customers/orders), and 30/60/90-day expiry alert generation.
- **Dependencies:** PostgreSQL transactional row-locking verification; decisions on shelf-life cutoff (`DR-OPS-03`, #15), free-goods batch tracking (`DR-OPS-05`), multi-warehouse batch uniqueness (`DR-FIN-08`), and adjustment approval thresholds (`DR-OPS-06`).
- **Security & Concurrency Risks:**
  - **Multi-SKU deadlock risk:** `allocate_fefo` locks a single `product_id` per call; concurrent multi-line orders locking `[P1, P2]` vs `[P2, P1]` can deadlock unless product IDs are locked in deterministic sorted order.
  - Silent stock mutation without `StockMovement` audit records breaks inventory traceability.
- **DB Changes Required:** `warehouses`, `storage_locations`; add `warehouse_id`, `location_id`, `quantity_reserved`, `is_recalled`, `is_damaged`, `quality_status`, `goods_receipt_line_id` to `stock_batches`; add `status`/`released_at` to `order_allocations`; add `before_qty`/`after_qty` and reference indexes to `stock_movements`.
- **Tests Required:** Concurrent PostgreSQL race tests (two transactions competing for final units; multi-SKU lock ordering), negative tests for expired/quarantined/recalled/inactive batches, reservation-release tests, and movement ledger conservation tests.
- **Acceptance Criteria:** Concurrent FEFO reservations are atomic, deadlock-free, and reject expired/quarantined/recalled stock; every stock change writes an immutable `StockMovement`.

---

### 2.6 Orders & Warehouse Operations

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Order & OrderItem ORM Models | `PARTIAL` | `P0` | `backend/app/db/models.py` (`Order`, `OrderItem`, `OrderStatus`) |
| Order Eligibility & Credit Policy Helper | `PARTIAL` | `P0` | `backend/app/services/order_service.py` (`validate_order_eligibility`), `backend/tests/test_order_policy.py` |
| Cart, Order Submission, State Machine, Picking & Packing | `MISSING` | `P0` | `backend/app/domain/orders/__init__.py` (0B), `backend/app/services/orders/__init__.py` (0B), `backend/app/domain/chemists/__init__.py` (0B), `backend/app/services/chemists/__init__.py` (0B) |

- **Current Implementation:** `validate_order_eligibility(profile, order_total)` verifies `ShopkeeperStatus.APPROVED`, `order_total > 0`, and `outstanding_balance + order_total <= credit_limit`.
- **Missing Functionality:**
  - `validate_order_eligibility` is **unwired** (0 callers).
  - Entire end-to-end wholesale order lifecycle: chemist cart & server-authoritative pricing/tax snapshot, serviceability/operating-window metadata (24×7 ordering vs dispatch hours), idempotent `placeOrder`, warehouse `PLACED` queue, `confirmOrder` (atomic FEFO allocation), picking list generation, `PICKING -> PACKED` transitions, carton tracking, pre-dispatch `CANCELLED` (releasing reservations), and `order_status_history`.
- **Dependencies:** Decisions on partial shipments/backorders (`DR-COM-04`, #4), MOV/delivery fee (`DR-COM-05`, #5), service zones & cut-off hours (`DR-COM-06`, `DR-COM-07`, #6–#7), exact credit formula & override authority (`DR-FIN-02`, `DR-FIN-03`, #9–#10).
- **Security & Concurrency Risks:**
  - **Credit check TOCTOU race:** `validate_order_eligibility` does not lock `ShopkeeperProfile` (`SELECT ... FOR UPDATE`) or reserve credit against pending un-invoiced orders, allowing concurrent submissions to exceed `credit_limit`.
  - Missing `User.is_active` check in `validate_order_eligibility`; missing idempotency key (`Idempotency-Key`) allowing duplicate orders on retry; IDOR risk if `placeOrder` accepts client `shopkeeperId` (`reference/API.md`).
- **DB Changes Required:** `order_status_history`, `picking_tasks` / `packages`, `Order.delivered_at`, `Order.idempotency_key` (unique), `Order.expected_processing_window`, `OrderItem` tax/discount/total snapshot columns, composite indexes `(shopkeeper_id, status)` and `(status, placed_at)`.
- **Tests Required:** Unapproved/inactive chemist denial, concurrent over-credit race test, idempotent duplicate `placeOrder` retry test, cross-shopkeeper IDOR denial, invalid state-transition matrix tests, and cancellation reservation-release tests.
- **Acceptance Criteria:** Only active, approved chemists place orders within locked credit checks and idempotency guarantees; every state transition is server-validated and audited.

---

### 2.7 Delivery & Proof of Delivery (POD)

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Delivery Profile ORM | `PARTIAL` | `P0` | `backend/app/db/models.py` (`DeliveryProfile`) |
| Delivery Assignment, Dispatch Challan & POD Backend | `MISSING` | `P0` | `backend/app/domain/delivery/__init__.py` (0B), `backend/app/services/delivery/__init__.py` (0B), `backend/app/integrations/maps/__init__.py` (0B), `backend/app/integrations/storage/__init__.py` (0B) |

- **Current Implementation:** Only `DeliveryProfile` (`vehicle_type`, `vehicle_number`, `assigned_area`, `is_available`) exists in `models.py`.
- **Missing Functionality:**
  - Delivery assignment (`ASSIGNED -> PICKED_UP -> IN_TRANSIT -> DELIVERED | FAILED`) and Delivery Challan generation (`DC-YYYYMMDD-XXXX`).
  - Private object-storage upload pipeline for POD (MIME/size/content validation, protected object keys, short-lived signed URLs, metadata in `pod_records`).
  - Strict POD completion gate (block `DELIVERED` without server-validated POD), failed delivery reason/disposition workflow, courier-scoped `myDeliveries` query hiding customer financials and internal purchase costs.
- **Dependencies:** Decisions on accepted POD types (`DR-OPS-04`, #16: signature, stamp photo, OTP, GPS), courier cash/UPI collection permission (`DR-FIN-04`), and private object storage infrastructure (`DR-TEC-07`, `S3`/`MinIO`).
- **Security Risks:** Courier IDOR (`myDeliveries(deliveryBoyId)` in `API.md`), forged client-side `DELIVERED` flag, malicious file uploads, public/Base64 POD leaks exposing customer counter/signature PII.
- **DB Changes Required:** `delivery_challans`, `challan_items`, `delivery_assignments`, `pod_records` (metadata + protected object key + SHA/integrity metadata).
- **Tests Required:** Courier scoping IDOR tests, state-transition enforcement (`DELIVERED` rejected without validated POD), invalid/oversized/malicious upload rejection tests, failed-delivery disposition tests.
- **Acceptance Criteria:** Couriers access only assigned runs (minimum delivery fields); `DELIVERED` requires server-validated private POD; failed deliveries record reason and follow-up disposition.

---

### 2.8 Finance, GST Invoicing, Payments, Ledger & Returns

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Statutory GST & Line Rounding Utility | `PARTIAL` | `P0` | `backend/app/utils/gst.py`, `backend/tests/test_gst.py` |
| GST Tax Invoices & PDF Generation | `MISSING` | `P0` | `backend/app/domain/invoicing/__init__.py` (0B), `backend/app/services/invoices/__init__.py` (0B) |
| Payments, Advance Receipts & Immutable Ledger | `MISSING` | `P0` | `backend/app/domain/payments/__init__.py` (0B), `backend/app/domain/ledger/__init__.py` (0B), `backend/app/services/payments/__init__.py` (0B), `backend/app/integrations/payment_gateways/__init__.py` (0B) |
| Challan Returns & Invoice Returns (Credit Notes) | `MISSING` | `P0` | `backend/app/domain/returns/__init__.py` (0B), `backend/app/services/returns/__init__.py` (0B) |
| Compliance & Statutory Registers | `MISSING` | `P2` | `backend/app/domain/compliance/__init__.py` (0B) |

- **Current Implementation:** `utils/gst.py` provides `money()` (`ROUND_HALF_UP` to `0.01`) and `calculate_line_total()` using explicit `Decimal` inputs (no hardcoded GST rates), verified by 1 unit test.
- **Missing Functionality:**
  - `calculate_line_total` is **unwired** and lacks `DIS2%` secondary discount, `IGST`, free-goods tax behavior, and invoice-level rounding/total aggregation.
  - Immutable GST `invoices` & `invoice_lines` generation from order-line snapshots + private PDF rendering/storage.
  - `advance_payments`, `payments`, `payment_allocations`, and append-only `ledger_entries` (every posting linked to immutable source documents; reversals instead of mutating `outstanding_balance`).
  - Pre-invoice `challan_returns` and post-invoice `invoice_returns` (credit notes) with mandatory **quarantine-by-default** for returned stock and separate QA restocking approval.
- **Dependencies:** Decisions on invoice posting point (`DR-FIN-05`, #12), GST rounding/tax-slab/free-goods rules (`DR-FIN-06`, `DATABASE_GUIDE.md` L51-57), return window (`DR-OPS-01`, #13), restocking QA approval (`DR-OPS-02`, #14), and statutory e-invoice/e-way bill/Schedule H1 scope (`DR-CMP-02`, `DR-CMP-03`, #18–#19).
- **Security & Financial Risks:** Mutable `ShopkeeperProfile.outstanding_balance` without ledger journal; duplicate payment/credit-note creation without idempotency keys; client-supplied return `rate`/`discountPct` (`API.md`) enabling fraudulent credit inflation; auto-restocking damaged/expired returns; `float` arithmetic risks in docs.
- **DB Changes Required:** `invoices`, `invoice_lines`, `invoice_returns`, `invoice_return_items`, `challan_returns`, `challan_return_items`, `advance_payments`, `payments`, `payment_allocations`, `ledger_entries`, `tax_configurations`.
- **Tests Required:** Multi-slab CGST/SGST/IGST & rounding boundary tests, idempotent payment/advance tests, immutable invoice/ledger enforcement tests, return max-quantity guard tests, default-quarantine on return tests, cross-chemist invoice/ledger IDOR tests.
- **Acceptance Criteria:** All money/tax uses `Decimal`/`NUMERIC`; invoices & ledger entries are append-only; returns default to quarantine and credit notes reconcile against original invoice snapshots.

---

### 2.9 GraphQL & REST API Layer

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| FastAPI App & `/health` Endpoint | `BROKEN` | `P0` | `backend/app/main.py` |
| Strawberry GraphQL Schema (`Query`, `Mutation`) | `BROKEN` | `P0` | `backend/app/graphql/schema.py` |
| GraphQL Modular Types, Inputs, Queries, Mutations, Loaders & Resolvers | `MISSING` | `P0` | `backend/app/graphql/{inputs,loaders,mutations,queries,types}/__init__.py` (0B), `backend/app/graphql/resolvers/.gitkeep` |
| REST API v1 Endpoints (Health Readiness, File Uploads, Exports) | `MISSING` | `P1` | `backend/app/api/__init__.py` (0B), `backend/app/api/v1/__init__.py` (0B) |

- **Current Implementation:**
  - `schema.py` declares `UserType`, `ProductType`, `AuthPayload`, `Query.{health,me,products}`, `Mutation.{login,register_shopkeeper}` and mounts `GraphQLRouter(schema, context_getter=get_context, graphiql=True)` at `/graphql`.
  - **Startup crash:** `strawberry.Schema(...)` raises `MissingArgumentsAnnotationsError: Missing annotation for argument "info" in field "me"` on import (same missing `info: strawberry.Info` annotation on lines 39, 46, 77, 90).
- **Missing Functionality:**
  - Fixing `info: strawberry.Info` annotations, removing duplicate/unused imports (`F401`/`F811`), splitting monolithic `schema.py` into `graphql/{types,inputs,queries,mutations,loaders}`.
  - ~25+ documented queries/mutations (users, KYC approval, catalogue CRUD, batches, purchase receipt, orders/FEFO, picking/packing, challans, invoices, credit notes, payments/ledger, deliveries/POD, supplier portal, dashboard stats).
  - Strawberry DataLoaders (`loaders/__init__.py` is 0B) to prevent N+1 queries across nested relationships.
  - Typed GraphQL error union / exception masking (replacing raw FastAPI `HTTPException` in resolvers), pagination connection types, and query depth/complexity limits.
  - REST endpoints for DB/Redis readiness (`/health/ready`), private document/POD upload/signed-download, and Prometheus `/metrics`.
- **Dependencies:** `config.py` / `security.py` / service layer; `schema.py` contract alignment across Web and Android clients.
- **Security Risks:** Unconditional `graphiql=True` exposes introspection in production; zero rate limiting or query complexity limits; missing server-side RBAC enforcement in `schema.py`.
- **DB Changes Required:** None directly in API layer (depends on domain/DB layers).
- **Tests Required:** Contract tests importing `app.main:app`, `/health` smoke test, GraphQL schema SDL snapshot/contract tests, auth/RBAC/IDOR negative tests for every query and mutation, DataLoader query-count N+1 tests.
- **Acceptance Criteria:** `app.main:app` imports and boots cleanly; all operations enforce RBAC & object scope, return typed allow-listed DTOs, prevent N+1 via DataLoaders, and disable GraphiQL outside dev.

---

### 2.10 Next.js Frontend (`frontend/`)

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Project Config, Tooling & Dependencies | `BROKEN` | `P0` | `frontend/package.json`, `tsconfig.json`, `next.config.mjs`, `.eslintrc.json`, `next-env.d.ts` (`node_modules` & lockfile missing) |
| Root Layout, Apollo Client & Design System CSS | `PARTIAL` | `P0` | `frontend/src/app/{layout.tsx,providers.tsx,globals.css}`, `frontend/src/lib/apollo-client.ts`, `frontend/src/styles/.gitkeep` |
| Landing (`/`), Login (`/login`), Register (`/register`) | `BROKEN` | `P0` | `frontend/src/app/{page.tsx,login/page.tsx,register/page.tsx}` (`login` dead `alert()`, `/` & `/register` static stubs) |
| Starter Dashboard & 5 Subpages (`/dashboard/*`) | `PARTIAL` | `P0` | `frontend/src/app/dashboard/{page.tsx,products/page.tsx,inventory/page.tsx,orders/page.tsx,deliveries/page.tsx,invoices/page.tsx}` (static stubs; core role workspace routes are `P0`, extended `pages_stich` parity is `P1`) |
| Quoted Route Stubs (`'(auth)'`, `'(public)'`, `'(workspace)'`, `'[deliveryId]'`, `'[invoiceId]'`, `'[orderId]'`) | `BROKEN` | `P0` | 20 0-byte `page.tsx` files in literal single-quoted paths + 20 duplicate unquoted `.gitkeep` dirs |
| Feature Modules, Reusable UI Components, Hooks, Types, i18n, Tests | `MISSING` | `P0` | `frontend/src/features/*/index.ts` (18 0B files), `components/*/.gitkeep`, `hooks/.gitkeep`, `types/.gitkeep`, `lib/*/.gitkeep`, `i18n/{bn,en}/.gitkeep` (`P1` i18n), `mocks/.gitkeep`, `{tests,e2e,src/test}/.gitkeep` |
| External Supplier Portal UI | `MISSING` | `P0` | Absent from `frontend/src/`, `docs/reference/pages.md`, and `docs/pages_stich/` (minimum V1 slice `P0`; extended parity `P1`) |

- **Current Implementation:**
  - Only 13 non-empty files exist in `frontend/` (`package.json` with Next `14.2.21`, React `18.3.1`, `@apollo/client` `3.13.0`, `graphql` `16.10.0`, TypeScript `5.7.2`).
  - `login/page.tsx` invokes `alert("Authentication UI scaffold only...")` on submit; `/` and `/dashboard` render static card arrays; `/register` and `/dashboard/{products,inventory,orders,deliveries,invoices}` render static one-line placeholders.
  - **20 0-byte `page.tsx` files** sit inside malformed literal-quoted directories (`'(auth)'`, `'(public)'`, `'(workspace)'`, `'[deliveryId]'`, `'[invoiceId]'`, `'[orderId]'`) alongside 20 duplicate unquoted `.gitkeep` directories.
- **Missing Functionality:**
  - Installing dependencies and committing a lockfile (`package-lock.json`); configuring Vitest/RTL and Playwright (`"test"` script missing from `package.json`).
  - Removing malformed quoted directories; implementing `AuthGuard`, role-scoped sidebar/mobile navigation, `Authorization: Bearer` Apollo link + token refresh/logout flow, and all role flows (`SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER`, plus `SUPPLIER` Portal).
  - Aligning `globals.css` with `DESIGN_SYSTEM.md` / `ACCESSIBILITY.md` / `LOCALIZATION.md` (Emerald/Slate WCAG AA tokens, `[data-theme="dark"]`, `Inter` + `Noto Sans Bengali` + `Source Code Pro`, Lucide icons, skip-to-content link, `44×44px` touch targets, dual-axis responsive tables/cards, loading/empty/error/retry states, pagination, confirmation dialogs).
- **Dependencies:** Backend GraphQL schema & auth contract (`DR-TEC-04`, `DR-TEC-06`); CSS architecture decision (Pure Semantic CSS vs Tailwind ADR, `DR-TEC-01`); V1 web route prioritization (`13` vs `116` routes + Supplier Portal, `DR-TEC-02`).
- **Security Risks:** `apollo-client.ts` sends `credentials: "include"` with no `Authorization` header (incompatible with `context.py`); zero route guards or role enforcement; missing duplicate-submit locks and session-expiry handling.
- **DB Changes Required:** None directly in frontend.
- **Tests Required:** ESLint, `tsc --noEmit`, `next build`, unit/component tests (forms, accessibility labels, role navigation, loading/empty/error states), and Playwright E2E flows across critical paths (`TEST_STRATEGY.md`).
- **Acceptance Criteria:** `npm run lint`, `typecheck`, `build`, component tests, and E2E critical paths pass cleanly; zero 0-byte or quoted routes; all role screens connected to live GraphQL operations.

---

### 2.11 Chemist Android App (`apps/chemist-android/`)

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Gradle Build & SDK Configuration | `BROKEN` | `P1` | `apps/chemist-android/{build.gradle.kts,settings.gradle.kts,gradle.properties,app/build.gradle.kts}`, `gradle/libs.versions.toml` (0B), `proguard-rules.pro` (0B), Gradle wrapper missing |
| Manifest, Theme & Static Landing Screen | `PARTIAL` | `P1` | `app/src/main/AndroidManifest.xml`, `app/src/main/res/values/styles.xml`, `app/src/main/java/in/pharmacyfantasy/chemist/MainActivity.kt` |
| Network/GraphQL, Encrypted Token Storage, Offline Cache & Domain/UI Screens | `MISSING` | `P1` | `domain/{model,repository,usecase}/.gitkeep`, `data/{local,remote,repository}/.gitkeep`, `ui/{components,navigation,theme,screens/*}/.gitkeep`, `src/{test,androidTest}/.../.gitkeep` (all 0B) |

- **Current Implementation:**
  - Kotlin `2.0.21`, AGP `8.7.3`, Compose BOM `2024.12.01`, `compileSdk = 35`, `minSdk = 26`, `targetSdk = 35`, `BuildConfig.GRAPHQL_ENDPOINT = "https://api.example.invalid/graphql"` (unused).
  - `MainActivity.kt` (92 lines) renders static `ChemistHome()` with a no-op button (`/* Connect sign-in and catalogue navigation in Identity phase. */`) and 4 static cards.
- **Missing Functionality:**
  - Gradle wrapper (`gradlew`, `gradlew.bat`, `gradle-wrapper.jar`, `gradle-wrapper.properties`).
  - Dependencies for GraphQL/HTTP (`Apollo Kotlin` / `OkHttp` / `Ktor`), Navigation Compose, DI (`Hilt`/`Koin`), encrypted storage (`EncryptedSharedPreferences`/Keystore), local cache (`Room`/`DataStore`), image loading, and tests.
  - All chemist workflows (`auth`, `catalog`, `cart`, `orders`, `invoices`, `ledger`, `profile`, verification status gate, ratings).
  - Release ProGuard/R8 rules (`proguard-rules.pro` is 0B) and `network_security_config`.
- **Dependencies:** Backend GraphQL schema & auth contract stabilization (`DR-TEC-06`); resolution of `ARCHITECTURE.md` L38 ("native Android client" deferred) vs `ANDROID_APP.md` / `IMPLEMENTATION_PLAN.md` Step 1 (`DR-TEC-03`).
- **Security Risks:** No encrypted token storage or logout wipe yet; placeholder `api.example.invalid` endpoint; empty ProGuard rules.
- **DB Changes Required:** Local Android Room/DataStore schema only (plus backend GraphQL alignment).
- **Tests Required:** Kotlin unit tests (use cases, repositories, cart/credit validation, session expiry), Compose UI/accessibility tests, integration against staging GraphQL schema.
- **Acceptance Criteria:** Gradle wrapper builds cleanly; chemist can register/login, see verification state, search catalogue (availability indicator only), place orders, and view own invoices/ledger with encrypted token storage.

---

### 2.12 Real-Time & Notifications

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Domain Events & Transactional Outbox | `MISSING` | `P1` | `backend/app/events/__init__.py` (0B), `backend/app/domain/notifications/__init__.py` (0B) |
| Background Workers (`expiry_alert`, `notification`) | `MISSING` | `P1` | `backend/app/workers/{__init__.py,expiry_alert_worker.py,notification_worker.py}` (0B), `backend/app/services/notifications/__init__.py` (0B) |
| Email & SMS Gateway Integrations | `MISSING` | `P2` | `backend/app/integrations/{email,sms}/__init__.py` (0B) |
| GraphQL Subscriptions / Warehouse Live Sync | `MISSING` | `P2` | `backend/app/graphql/schema.py` (deferred in `ARCHITECTURE.md`) |

- **Current Implementation:** All event, worker, notification service, and email/SMS integration files are 0 bytes. `docker-compose.yml` has no worker container.
- **Missing Functionality:**
  - Transactional outbox table (`notification_outbox`) + domain event emitter written atomically inside business transactions (`NOTIFICATIONS.md`).
  - In-app notifications query/mark-read API + polling fallback for warehouse order queue (`IMPLEMENTATION_PLAN.md` Step 4).
  - Async worker process (`expiry_alert_worker.py`, `notification_worker.py`) with retry/backoff, idempotency keys, and EN/BN template support.
  - GraphQL subscriptions (explicitly deferred post-V1 per `ARCHITECTURE.md` L38).
- **Dependencies:** Redis/worker process orchestration; notification provider & consent policy decision.
- **Security Risks:** Exposing PII, prescription details, or private URLs in notification payloads/logs (`NOTIFICATIONS.md`, `AGENTS.md` L41).
- **DB Changes Required:** `notification_outbox`, `notifications`, `notification_preferences`.
- **Tests Required:** Outbox atomicity tests (rolled-back order does not emit notification), idempotent dispatch retry tests, expiry alert band query tests (30/60/90d), PII redaction tests.
- **Acceptance Criteria:** Order/verification/expiry events persist atomically in outbox and deliver in-app/async alerts reliably without leaking restricted data.

---

### 2.13 Infrastructure, CI/CD, Security Controls & Backups

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Local Container Stack (`docker-compose.yml`, Dockerfiles) | `PARTIAL` | `P0` | `docker-compose.yml`, `backend/Dockerfile`, `backend/.dockerignore`, `frontend/Dockerfile`, `frontend/.dockerignore` |
| Reverse Proxy, TLS & Security Headers (`nginx`) | `MISSING` | `P0` | `infra/nginx/pharmacy-fantasy.conf` (0B), `backend/app/core/middleware/security_headers.py` (0B) |
| CI/CD Workflows | `PARTIAL` | `P0` | `.github/workflows/ci.yml` |
| IaC (`terraform`), Monitoring (`prometheus`) & Ops Scripts | `MISSING` | `P1` | `infra/terraform/*/*/main.tf` (7× 0B, `P2` infra), `infra/monitoring/prometheus.yml` (0B), `infra/docker/.gitkeep`, `scripts/{db,dev,quality,release}/.gitkeep` |
| Root Tooling & Repo Hygiene | `PARTIAL` | `P1` | `.gitignore`, `.editorconfig` (0B), `.gitattributes` (0B), `.pre-commit-config.yaml` (0B), `Makefile` (0B), `.devcontainer/devcontainer.json` (0B), `pharmacy-fantasy-codebase/` (empty dir) |
| Backup/Restore Scripts & Monitoring Alerts | `MISSING` | `P1` | `docs/runbooks/{DATABASE_BACKUP_RESTORE,MONITORING_AND_ALERTS,INCIDENT_RESPONSE}.md` (docs only; 0 scripts) |

- **Current Implementation:**
  - `docker-compose.yml` wires `postgres:16-alpine`, `redis:7-alpine`, `backend`, `frontend`; requires `.env` (absent in repo, fails `docker compose config`).
  - `.github/workflows/ci.yml` runs backend (`compileall`, `pytest -q`, `ruff check app tests`) and frontend (`npm install`, `typecheck`, `lint`, `build`).
- **Missing Functionality & Gaps:**
  - `docker-compose.yml`: no `worker`, `nginx`, `minio`/object storage, or `prometheus` services; `frontend` receives `NEXT_PUBLIC_GRAPHQL_ENDPOINT` at runtime rather than Docker `build.args`; `backend` does not run migrations or non-root user and lacks `HEALTHCHECK`; `redis` lacks password/ACL.
  - `.env.example` conflicts (`POSTGRES_PASSWORD=change-me-local-only` vs `DATABASE_URL=...:change-me@postgres:5432/...`), has `DEBUG=true`, unused `BOOTSTRAP_ADMIN_*`, and `SECRET_KEY=replace-with-openssl-rand-hex-32` which bypasses `validate_production_secrets`.
  - CI misses Postgres/Redis service containers, Alembic migration check, `mypy`, frontend tests/E2E, Android build/tests, Docker build check, `npm audit`/pip-audit, SAST, and secret scanning (`SECURITY.md` L14).
  - Zero backup/restore scripts, zero Prometheus `/metrics` endpoint or scrape config, zero Nginx TLS/CSP/HSTS/rate-limit rules, and empty Terraform/script/root config files.
- **Dependencies:** Private object storage (`DR-TEC-07`) & production host/cloud topology decisions (`DR-TEC-10`, `DR-TEC-11`); resolving `.env.example` & `config.py` secret checks.
- **Security Risks:** Exposed backend/frontend ports without Nginx rate limiting/TLS; root containers; unencrypted/untested backup posture; `.gitignore` missing Android keystore/build patterns (`*.jks`, `*.keystore`, `local.properties`, `.gradle/`, `build/`).
- **DB Changes Required:** None directly (operational Postgres backup/WAL & monitoring).
- **Tests Required:** `docker compose config` & full stack smoke boot test, CI migration + pytest + lint + typecheck + build pipeline, backup-and-restore drill verification (`RELEASE_CHECKLIST.md`).
- **Acceptance Criteria:** Stack boots cleanly from `.env.example` -> `.env`; Nginx enforces TLS & security headers; CI runs backend, frontend, migration, and security scans; encrypted backup + restore drill verified.

---

### 2.14 Documentation, Contracts & Repository Manifests

| Item | Status | Priority | Relevant Files |
|---|---|---|---|
| Core Normalized Docs (`docs/*.md`, `adr/*`, `domains/*`, `security/*`, `runbooks/*`) | `PARTIAL` | `P1` | `README.md`, `AGENTS.md`, `SECURITY.md`, `docs/*.md`, `docs/adr/*`, `docs/domains/*`, `docs/security/*`, `docs/runbooks/*` |
| Reference Specifications (`docs/reference/*`) | `PARTIAL` | `P1` | `docs/reference/{API,DATABASE,DEPLOYMENT,INDEX,PROJECT,ROLES,TODO,backend,frontend,pages,ui_ux_audit}.md` (contains conflicts) |
| Stitch Prototypes & Specs (`docs/pages_stich/`) | `PARTIAL` | `P1` | `docs/pages_stich/` (318 `code.html` dirs + 3 root `.md` specs; `173` logical IDs / `116` routes; Tailwind CDN / static) |
| Repository Manifests & Zip Archives | `PARTIAL` | `P2` | `docs/MARKDOWN_MANIFEST.md` (stale count), `docs/CODEBASE_SCAFFOLD_MANIFEST.txt`, `docs/pharmacy-fantasy-codebase.zip` (`190,616` B), `docs/stitch_pharma_b2b_distribution_platform.zip` (`1,280,412` B) |
| User Guides | `PARTIAL` | `P2` | `docs/user-guides/{admin,chemist,delivery,supplier,warehouse}/*.md` |

- **Current Implementation:** Rich normalized architecture/domain/security specs coexist with unnormalized `docs/reference/*` specifications and `docs/pages_stich/` HTML prototypes.
- **Missing Functionality / Gaps:**
  - Unresolved business/compliance/technical decisions (`docs/DECISIONS_AND_OPEN_QUESTIONS.md` #1–#20 plus technical/frontend/ops decisions) need a tracked `DECISION_REGISTER.md` (being created in Phase 0).
  - External **Supplier Portal** screens are absent from both `docs/reference/pages.md` and `docs/pages_stich/`.
  - `docs/IMPLEMENTATION_STATUS.md` still records historical archive checks (`10 passed`) without noting the `schema.py` import crash or missing `node_modules`.
  - `docs/MARKDOWN_MANIFEST.md` (counts `63` MD files, omits 3 MD specs in `pages_stich/`), `docs/CODEBASE_SCAFFOLD_MANIFEST.txt` (predates newer normalized docs and captures malformed `'(auth)'` quoted paths), and `README.md` lines 123–128 (stray `git init`/`git push` block) need cleanup.
- **Dependencies:** Product-owner & compliance sign-off on open questions; Phase 0 synthesis docs (`DECISION_REGISTER.md`, `IMPLEMENTATION_AUDIT.md`, `FEATURE_TRACEABILITY_MATRIX.md`, `IMPLEMENTATION_ROADMAP.md`).
- **Security Risks:** Implementing `docs/reference/API.md`, `ROLES.md`, `backend.md`, or `DEPLOYMENT.md` literally without following normalized invariants introduces IDORs, `float` money bugs, instant unverified chemist activation, hardcoded 5% GST, and insecure credential handling.
- **Tests Required:** Doc-link/manifest consistency checks during phase handoffs.
- **Acceptance Criteria:** Zero undocumented code-doc contradictions; all open decisions assigned owners/defaults; `IMPLEMENTATION_STATUS.md` accurately reflects verified runtime behavior.

---

## 3. Code-vs-Documentation & Spec-vs-Spec Discrepancies

### 3.1 Code vs Documentation Discrepancies

| Area | Observed Code (`backend/`, `frontend/`, `apps/`, Infra) | Documentation Claim (`docs/`, `.env.example`) | Exact Locations |
|---|---|---|---|
| **Backend App Boot & GraphQL** | `app.graphql.schema` & `app.main` crash at import (`MissingArgumentsAnnotationsError` on unannotated `info`). | `README.md` & `DEPLOYMENT.md` expect `uvicorn app.main:app` and `/health` + `/graphql` to run. | `backend/app/graphql/schema.py` L39/46/77/90, `backend/app/main.py` vs `README.md` L65–67 |
| **Backend Module Layout & Scripts** | Uses `app/domain/*`, `app/graphql/{inputs,loaders,mutations,queries,types}/`, and `app/scripts/create_superadmin.py`. | `backend.md` & `DEPLOYMENT.md` reference `app/graphql/resolvers/*`, `app/graphql/types.py`, `app/core/logger.py`, `app/services/invoice_service.py`, `app/scripts/seed_superadmin.py`, `seed_demo_data.py`. | `backend/app/` vs `docs/reference/backend.md` L51–89, `docs/reference/DEPLOYMENT.md` L127 |
| **`structlog` Dependency** | Declared in `pyproject.toml` & `requirements.txt`, unused in code, missing (`ModuleNotFoundError`) in local Python env. | Listed as core logging dependency in `pyproject.toml`. | `backend/pyproject.toml` L16, `backend/requirements.txt` L10 |
| **ORM Tables vs Schema Docs** | 9 tables in `models.py`; `0001_initial_schema.py` uses `Base.metadata.create_all`. | `DATABASE.md` specifies 16+ tables (`delivery_challans`, `challan_items`, `challan_returns`, `invoices`, `invoice_returns`, `advance_payments`, `delivery_assignments`, etc.); `ERD.md` adds `SUPPLIER*`, `PURCHASE_ORDER`, `GOODS_RECEIPT*`, `LEDGER_ENTRY`, `POD_RECORD`, `PAYMENT`. | `backend/app/db/models.py`, `0001_initial_schema.py` vs `docs/reference/DATABASE.md`, `docs/database/ERD.md` |
| **GraphQL API Contract** | `login(identifier, password)` returns `{ accessToken, tokenType, user }` (no `refreshToken`); `registerShopkeeper` returns `String` (`PENDING`); `products` returns flat `[ProductType!]!` with `mrp` and `availability`. | `API.md` specifies `login(email, password)` returning `refreshToken`, `register(input)` returning tokens immediately, `products` returning `{ items, totalCount, hasNextPage }` with `availableStock`, plus 20+ missing queries/mutations. | `backend/app/graphql/schema.py` vs `docs/reference/API.md` |
| **FEFO & Order Service Wiring** | `allocate_fefo` uses `.with_for_update()` and filters `is_quarantined.is_(False)`, but has 0 callers and lacks `OrderAllocation`/`StockMovement` writes. `order_service` uses `Decimal` but has 0 callers. | `backend.md` queries without `.with_for_update()` and casts `float(...)` in `order_service.py`. | `backend/app/services/{inventory_service,order_service}.py` vs `docs/reference/backend.md` L99–138 |
| **Frontend Auth Transport & Routes** | `apollo-client.ts` sends `credentials: "include"` with no `Authorization` header; 20 quoted 0-byte `'(workspace)'` pages; `frontend/src/lib/auth.ts` & `components/sidebar.tsx` do not exist. | `context.py` only reads `Authorization: Bearer`; `frontend.md` & `TODO.md` reference `lib/auth.ts`, `components/sidebar.tsx`, `side-drawer.tsx`; `pages.md` lists 13 routes vs `pages_stich` 116 routes. | `frontend/src/lib/apollo-client.ts` vs `backend/app/graphql/context.py`; `frontend/src/app/` vs `docs/reference/{frontend,pages,TODO}.md` |
| **Frontend CSS Tokens** | `globals.css` uses `DM Sans`/`Manrope`, `#087f5b`/`#f5f7f6`, no dark mode. | `DESIGN_SYSTEM.md` & `pages_stich` require `Inter` + `Noto Sans Bengali` + `Source Code Pro`, Emerald/Slate (`#047857`/`#059669`), dark mode tokens. | `frontend/src/app/globals.css` vs `docs/DESIGN_SYSTEM.md`, `docs/pages_stich/pharmacy_fantasy_design_system.md` |
| **`.env.example` & `docker-compose.yml`** | `.env.example` sets `POSTGRES_PASSWORD=change-me-local-only` vs `DATABASE_URL=...:change-me@postgres:5432/...`, `SECRET_KEY=replace-with-openssl-rand-hex-32` (passes `config.py` production check!), `DEBUG=true`, dead `BOOTSTRAP_ADMIN_*`. `docker-compose.yml` uses `postgres:16-alpine` and fails when `.env` is absent. | `DEPLOYMENT.md` specifies `postgres:15-alpine`, `ACCESS_TOKEN_EXPIRE_MINUTES=60` (`.env.example` uses `30`), and exposes `:8000`/`:3000` directly. | `.env.example`, `docker-compose.yml`, `backend/app/core/config.py` vs `docs/reference/DEPLOYMENT.md` |
| **Android Scope & Config** | Single static `ChemistHome()` composable, no Gradle wrapper, unused `api.example.invalid` endpoint. | `ARCHITECTURE.md` L38 defers "native Android client", whereas `README.md`, `ANDROID_APP.md`, and `IMPLEMENTATION_PLAN.md` include it in V1/Step 1. | `apps/chemist-android/` vs `docs/ARCHITECTURE.md` L38, `docs/ANDROID_APP.md` |

### 3.2 Key Specification Conflicts Between `docs/reference/*` (`pages_stich/`) and Normalized `docs/*`

1. **Chemist Onboarding:** `reference/{pages,ROLES,API}.md` describe instant self-service activation & token issuance vs `AGENTS.md` / `BUSINESS_WORKFLOWS.md` strict admin verification before ordering (`PENDING_VERIFICATION`).
2. **Tax Rates & IGST:** `reference/{PROJECT,DATABASE,backend}.md` hardcode `2.50%` SGST + `2.50%` CGST (`5%` total) and omit `IGST` vs `AGENTS.md` / `FINANCE_AND_LEDGER.md` / `COMPLIANCE_CONSIDERATIONS.md` forbidding hardcoded rates and requiring effective-dated multi-slab/IGST tax config.
3. **Money Types:** `reference/API.md` uses GraphQL `Float` and `reference/backend.md` L131 casts `float(...)` vs `AGENTS.md` / `DATABASE_GUIDE.md` strict `Decimal`/`NUMERIC`.
4. **Client-Supplied Actor IDs & Data Leaks (`reference/API.md`):** `placeOrder(shopkeeperId)`, `myDeliveries(deliveryBoyId)`, `assignDelivery(assignedBy)`, `products.availableStock`, `stockBatches.purchaseRate`, `createInvoiceReturn` client `rate`/`discountPct`, and Base64 PODs violate `GRAPHQL_CONVENTIONS.md`, `AGENTS.md`, and `DELIVERY_AND_POD.md`.
5. **Returns Restocking & Courier Cash Collection:** `reference/API.md` allows `restock: Boolean!` auto-restocking vs `RETURNS_AND_CREDIT_NOTES.md` mandatory quarantine-by-default; `reference/ROLES.md` allows `DELIVERY` cash/UPI collection and `DELIVERY` self-registration, omitted in `DELIVERY_AND_POD.md` and `PRODUCT_REQUIREMENTS.md`.
6. **Role Naming & Supplier Portal:** `pages_stich/complete_pages_specification` renames `ADMIN`/`SHOPKEEPER` to `OPS_ADMIN`/`RETAILER` (canonical: `ADMIN`/`SHOPKEEPER`), and **neither `pages.md` nor `pages_stich/` covers the external Supplier Portal** required by `PRODUCT_REQUIREMENTS.md`.
7. **Tailwind CDN vs Pure Semantic CSS:** All `318` `docs/pages_stich/*/code.html` prototypes use Tailwind CDN vs `DESIGN_SYSTEM.md` / `CONTRIBUTING.md` / `reference/frontend.md` Zero-Tailwind Pure Semantic CSS (`globals.css`).

---

## 4. Immediate Critical Blockers to Resolve First in Phase 1 (`P0`)

Resolve these baseline defects before building new vertical slices:

1. **Fix Backend GraphQL Import Crash (`backend/app/graphql/schema.py`):** Annotate `info: strawberry.Info` on `Query.me`, `Query.products`, `Mutation.login`, and `Mutation.register_shopkeeper`; remove unused/redefined imports (`F401`/`F811` in `schema.py`, `context.py`, `main.py`); add startup/GraphQL smoke tests importing `app.main:app`.
2. **Fix Production Secret Validation & `.env.example` (`backend/app/core/config.py`, `.env.example`):** Reject known placeholder strings (`replace-with-`, `change-me`) in `validate_production_secrets`; reconcile `POSTGRES_PASSWORD` vs `DATABASE_URL` in `.env.example`; disable `graphiql=True` outside development (`graphiql=settings.debug and settings.environment != "production"`).
3. **Replace `0001_initial_schema.py` `create_all` Pattern (`backend/alembic/versions/0001_initial_schema.py`):** Convert initial migration to explicit `op.create_table` / `op.create_index` / `op.create_check_constraint` statements and verify `alembic upgrade head` + `downgrade` against PostgreSQL 16.
4. **Harden Auth, Session Lifecycle & Middleware (`backend/app/core/`):** Implement refresh tokens (`sessions`/`refresh_tokens` DB table with rotation & revocation), `register_shopkeeper` non-blocking password hashing + `422` validation before `hash_password`, wire `require_roles` / object-ownership checks in GraphQL resolvers using typed GraphQL error responses, and implement `request_id` + `security_headers` middleware.
5. **Fix Frontend Broken Route Directories & Tooling (`frontend/`):** Delete the 20 malformed single-quoted 0-byte `page.tsx` directories (`'(auth)'`, `'(public)'`, `'(workspace)'`, `'[deliveryId]'`, `'[invoiceId]'`, `'[orderId]'`), install dependencies + commit lockfile so `lint`/`typecheck`/`build` run, and align `apollo-client.ts` auth transport (`Authorization: Bearer`) with backend `context.py`.
6. **Wire FEFO & Credit Checks Transactionally (`backend/app/services/`):** Add deterministic sorted `product_id` locking, `quantity_reserved` / `OrderAllocation` / `StockMovement` persistence, active/accepted-receipt/non-recalled checks in `inventory_service.py`, and `ShopkeeperProfile` `SELECT ... FOR UPDATE` + idempotency key checks in `order_service.py`.
7. **Resolve Missing Runtime Dependency & CI Gates (`backend/pyproject.toml`, `.github/workflows/ci.yml`):** Install/verify `structlog` (or align logger dependency), fix Ruff issues (`I001`, `UP017`, `F401`, `F811`), diagnose `mypy` Python 3.13 hang, and add Postgres/Redis + migration + import/contract tests to CI.

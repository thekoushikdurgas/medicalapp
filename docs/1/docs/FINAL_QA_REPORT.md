# Final QA Report — Pharmacy Fantasy

> **Status:** Engineering implementation complete across backend, frontend, Android, and infra; **not production-ready** until runtime dependency installs, live DB/Redis integration tests, and business/compliance sign-offs are completed.

---

## 1. Implemented and Unit-Tested (`backend/`)

- **Core, Auth & RBAC:** `scrypt` password hashing, JWT access/refresh tokens, `RequestIDMiddleware`, `SecurityHeadersMiddleware`, `Settings.validate_production_secrets()`, `Role` enum (`SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER`, `SUPPLIER`), `can_manage_role()`, `can_modify_user()`, and object-level isolation (`require_chemist_access`, `require_supplier_access`, `require_delivery_access`).
- **Domain Services & GraphQL:** `auth_service`, `supplier_service`, `procurement_service`, `catalog_service`, `pricing_service`, `inventory_service` (row-locked `allocate_fefo` excluding quarantined/recalled/expired batches), `order_service` (idempotent `place_order`), `warehouse_service`, `delivery_service` (POD-gated `DELIVERED`), `invoice_service` (immutable posted invoices), `ledger_service` (append-only `LedgerEntry`, idempotent payments/advances), `returns_service` (quarantine-first returns & credit notes), `notification_service` + workers (`notification_worker`, `expiry_alert_worker`), `reporting_service`, and `backend/app/graphql/schema.py` (with `graphql_ide=None` in production).
- **Verified Backend Checks (Phase 11 baseline `#133`):**
  - `python -B -c "import app.main; import app.graphql.schema; print('IMPORT_OK')"` → `IMPORT_OK` (Exit `0`)
  - `python -B -m pytest -p no:cacheprovider -v` → `77 passed, 1 warning` (Exit `0`)
  - `python -B -m ruff check --no-cache --output-format=concise app tests` → `All checks passed!` (Exit `0`)

---

## 2. Implemented but Not Runtime-Verified in This Environment

- **`frontend/` (Next.js + TypeScript + Apollo Client):**
  - `node_modules` and lockfile are not installed in this environment; `npm run lint`, `npm run typecheck`, and `npm run build` have not been executed against installed packages.
- **`apps/chemist-android/` (Kotlin + Jetpack Compose):**
  - `EncryptedTokenStore` (`TokenStore.kt`) and UI/data scaffolds exist, but Gradle wrapper (`gradlew`/`gradlew.bat`) is absent and Android Studio / Gradle build + Compose UI tests have not been run.
- **Live PostgreSQL, Redis, S3/MinIO & Nginx:**
  - `alembic upgrade head --sql` verified offline, but live PostgreSQL migrations, concurrent `SELECT ... FOR UPDATE` race tests against PostgreSQL, Redis Pub/Sub, and Nginx TLS termination require a running Docker stack.

---

## 3. Blocked by Business Decisions & Legal Compliance Sign-Off

- **Business & Technical Decisions (`docs/DECISION_REGISTER.md`):** 37 `DR-*` items remain `OPEN` / `ADR_REQUIRED` (e.g. partial shipments, credit formula, invoice posting point, courier cash collection, Zero-Tailwind vs Stitch Tailwind ADR, Android V1 launch scope ADR).
- **Indian Statutory Compliance (`docs/COMPLIANCE_CHECKLIST.md`):** Requires qualified Indian GST/tax and pharmaceutical compliance sign-off on GST slabs/IGST, invoice rounding, free-goods tax, E-Invoicing, E-Way Bills (> ₹50,000), Form 20B/21B Drug Licence enforcement, and Schedule H/H1 registers before commercial launch.

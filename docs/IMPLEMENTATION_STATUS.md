# Implementation Status

> **Last Updated:** Phase 14 / Final QA (`docs/FINAL_QA_REPORT.md`).

---

## Status Vocabulary

- **Implemented & Unit-Tested:** Code exists and passes isolated unit/service tests (`pytest`).
- **Implemented (Unverified Runtime):** Code exists, but runtime build/test requires missing local dependencies (`node_modules`, `gradlew`) or live services (PostgreSQL/Redis/S3).
- **Blocked:** Cannot be finalized for commercial launch until business/compliance sign-off (`docs/DECISION_REGISTER.md`, `docs/COMPLIANCE_CHECKLIST.md`).

---

## Component Status

| Area | Status | Notes |
|---|---|---|
| Backend Core, Auth, RBAC & Middleware | Implemented & Unit-Tested | `security.py`, `permissions.py`, `config.py`, `RequestIDMiddleware`, `SecurityHeadersMiddleware` |
| Backend Domain Services & FEFO | Implemented & Unit-Tested | `inventory_service.py` (`allocate_fefo`), `order_service.py`, `warehouse_service.py`, `delivery_service.py` |
| Backend Finance, Ledger & Returns | Implemented & Unit-Tested | `invoice_service.py`, `ledger_service.py`, `returns_service.py`, `gst.py` |
| Backend Suppliers, Procurement & Reporting | Implemented & Unit-Tested | `supplier_service.py`, `procurement_service.py`, `reporting_service.py` |
| Backend GraphQL API & Subscriptions | Implemented & Unit-Tested | `schema.py` (queries, mutations, `warehouse_alerts`/`order_events` subscriptions) |
| Live PostgreSQL / Redis Integration | Implemented (Unverified Runtime) | Offline `alembic upgrade head --sql` verified; live DB concurrency & Redis tests require Docker |
| Next.js Staff/Chemist/Supplier Web (`frontend/`) | Implemented (Unverified Runtime) | `node_modules` absent in this environment; `lint`/`typecheck`/`build` not run |
| Chemist Android App (`apps/chemist-android/`) | Implemented (Unverified Runtime) | `TokenStore.kt` & Compose scaffolds present; `gradlew` absent, not built in Android Studio |
| Infra, Nginx, Prometheus, Backups & CI | Implemented (Unverified Runtime) | `docker-compose.yml`, `pharmacy-fantasy.conf`, `prometheus.yml`, `scripts/db/*`, `ci.yml` |
| Business Policies & Indian Compliance | Blocked | Pending sign-off in `docs/DECISION_REGISTER.md` & `docs/COMPLIANCE_CHECKLIST.md` |

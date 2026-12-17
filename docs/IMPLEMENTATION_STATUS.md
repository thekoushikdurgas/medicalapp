# Implementation Status

> **Last Updated:** Staging online env URLs (2026-12-17). Live AWS staging API and Amplify URLs are recorded in the online env files.

---

## Status Vocabulary

- **Implemented & Unit-Tested:** Code exists and passes isolated unit/service tests (`pytest`).
- **Implemented (Unverified Runtime):** Code exists; full Docker/e2e Browser QA may still be environment-dependent.
- **Blocked:** Needs business/compliance/API readiness (`docs/DECISION_REGISTER.md`).

---

## Component Status

| Area | Status | Notes |
| --- | --- | --- |
| Stitch matrix (173 IDs) | Implemented | `docs/STITCH_SCREEN_MATRIX.md`, `DR-TEC-02` DECIDED full stitch |
| Backend Core, Auth, RBAC | Implemented & Unit-Tested | Existing + directory list permissions tests |
| Backend list/read GraphQL | Implemented & Unit-Tested | Prior lists + WH: `categories`, `manufacturers`, `stockMovements`, `deliveryChallans`, `challanReturns`, `invoiceReturns`, `creditNotes`, `advancePayments`, `invoice`, `purchaseOrder`, `stockBatch` |
| FEFO / orders / invoices / deliveries mutations | Implemented & Unit-Tested | Prior domain services + `updateProduct`; invoices list kwargs fixed |
| Next.js App Router screens | Implemented (Browser QA waves) | Shared 29 / SA 27 / OA 25 / WH 40 / **DB 21** Playwright results under `docs/*_BROWSER_RESULTS.json` |
| Shared UI kit | Implemented | EmptyState, ErrorPanel, LoadingSkeleton, DataTable, SideDrawer, StatusBadge, SignaturePad, StatCard, BillImportPanel, PasswordStrength |
| Hybrid dashboard shell | Implemented | Left nav + center workbench + optional staff Quick Actions rail; SideDrawer remains for row detail. Browser QA: ops admin, warehouse, chemist, delivery; mobile 375px |
| DEMO-overlap screens (13) | Implemented (Unverified Runtime) | Landing/auth/dashboard/products/inventory/orders/deliveries POD/invoices/retailers/users/reports hub — live GraphQL only; no client DEMO_* fallbacks |
| Bill import | Implemented & Unit-Tested | `bill_documents` + `/api/bills/upload` + `confirmBillImport` → goods receipt; `tests/test_bill_import.py` |
| Advances / staff reset | Implemented (Unverified Runtime) | `recordAdvancePayment`, `triggerUserPasswordReset` GraphQL mutations |
| Supplier portal | Implemented (Unverified Runtime) | `/supplier`, `/supplier/offers` |
| Phase 9–10 advanced | Blocked UI | Honest EmptyState (`BLOCKED`) for scanner/fleet/backups/integrations — deferred outside DEMO-overlap pass |
| Chemist Android App | Implemented (Unverified Runtime) | Unchanged this wave |
| Infra / Docker | Implemented (Unverified Runtime) | Compose present; Windows `start.bat` rewrites local host URLs (`15432`/`6379`/GraphQL `:8000`); seed script `backend/app/scripts/seed_demo_data.py`. Local/online env templates live in `backend/` and `frontend/` |
| AWS staging (EC2 + Amplify) | Implemented | `docker-compose.staging.yml`, staging Nginx, Amplify build spec, SHA-based deploy script + `deploy-staging-backend` workflow that waits for the single `CI` workflow, then prints a final URL summary, runbook `docs/runbooks/STAGING_AWS.md`. Live API `https://13-202-125-195.sslip.io`; Amplify `https://staging.d35tldblw1992n.amplifyapp.com`. Online env files use those URLs; secrets stay off git |

---

## Local verification commands

```bash
# Backend
cd backend
python -B -m pytest -p no:cacheprovider tests/test_directory_service_permissions.py -q
python -c "from app.graphql.schema import schema; print('ok')"

# Seed (requires live DATABASE_URL)
python -m app.scripts.seed_demo_data

# Frontend
cd frontend
npm install
npm run dev
```

Open `/screens` for stitch gallery and role dashboards after login with seeded users.

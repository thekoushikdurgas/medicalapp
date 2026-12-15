# Implementation plan

## Step 0 — Repository foundation (this delivery)
- [x] Monorepo structure, environment template and Docker Compose.
- [x] FastAPI application, health endpoint, settings and async DB session.
- [x] SQLAlchemy identity/catalogue/inventory/order foundation models.
- [x] JWT/password primitives and role policy helpers.
- [x] Strawberry GraphQL entry point and authenticated `me` query.
- [x] Next.js operations portal shell and Apollo client foundation.
- [x] Kotlin + Jetpack Compose chemist app UI shell.
- [x] Tests and contributor documentation.

## Step 1 — Identity and onboarding
- [ ] Wire Android login, GraphQL client and encrypted token storage.
- [ ] Wire web login and role-aware route guards.
- [ ] Refresh-token rotation and revocation storage.
- [ ] Shopkeeper profile KYC documents, approval/rejection workflow and audit trail.
- [ ] Admin user management and role assignment UI.
- [ ] Rate limiting, login lockout, password reset and optional admin MFA.

## Step 2 — Product catalogue and pricing
- [ ] Product/manufacturer/brand/category CRUD.
- [ ] Admin-controlled catalogue display priority.
- [ ] Price lists, quantity slabs, manually controlled discounts and schemes.
- [ ] Customer-safe availability projection and verified-purchase rating.

## Step 3 — Procurement and warehouse inventory
- [ ] Supplier master and purchase entry.
- [ ] Supplier offer vs received stock separation.
- [ ] Receiving inspection, batch traceability and stock movement ledger.
- [ ] FEFO allocation with concurrency tests, quarantine and recall handling.

## Step 4 — Wholesale order lifecycle
- [ ] Cart, price snapshot, credit check and idempotent order placement.
- [ ] Confirm, allocate, pick, pack, cancel and partial fulfilment policies.
- [ ] Warehouse live queue (polling initially; subscriptions later).

## Step 5 — Dispatch, invoicing and finance
- [ ] Delivery challans, delivery assignments and POD.
- [ ] Tax invoice, credit note, advance receipts, payments and customer ledger.
- [ ] Tax configuration reviewed by qualified Indian tax professional.

## Step 6 — Operations and release readiness
- [ ] Reports, audit log viewer, backup/restore drill and observability.
- [ ] Security testing, load testing, accessibility and responsive QA.
- [ ] Staging deployment, UAT and production rollout checklist.

## Release gates
- Every mutation has role and object-level authorization tests.
- Every stock/ledger mutation is transactional and auditable.
- No production secrets or default admin passwords in source control.
- Migration up/down strategy and tested backup restore.
- Legal/tax/drug-licence workflows reviewed before live commercial use.

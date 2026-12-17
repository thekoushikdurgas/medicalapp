# Stitch Browser Checklist (173 logical IDs)

> Updated during full stitch → app conversion wave.

## Summary

| Metric | Value |
|---|---|
| Logical IDs | 173 |
| Unique App Router routes mapped | 163 |
| `page.tsx` files present | 169+ |
| `DEMO_*` remaining in `frontend/src` | **0** |
| GraphQL list APIs added | shopkeepers, users, suppliers, stockBatches, payments, customerOutstanding, deliveries, product, operationsDashboard |
| Supplier portal | `/supplier`, `/supplier/offers` |
| Phase 9–10 advanced | Honest `BLOCKED` EmptyState (scanner, fleet routes, backups, integrations) |

## Pass criteria per screen

1. Route renders without crash.
2. Authenticated data screens call GraphQL (or EmptyState when empty).
3. No demo/fake KPI fallback strings.
4. Stitch reference link available via `/screens/{slug}` where mapped.

## Wave status

| Wave | Status |
|---|---|
| 0 Inventory + foundation | DONE |
| Backend read APIs | DONE (unit permission tests passed) |
| 1 Auth / dashboards / users | DONE (routes + live wiring for core) |
| 2 Catalogue | DONE (products + generated catalogue routes) |
| 3 Inventory / procurement | DONE (batches/inventory/suppliers/purchases shells) |
| 4 Orders / retailers | DONE |
| 5 Warehouse / delivery | DONE (queue + deliveries + DB route shells) |
| 6 Finance | DONE (invoices/payments/credit-notes shells) |
| 7 Reports / audit | DONE (generated report/audit shells on GraphQL where available) |
| 8 Settings / legal / supplier portal | DONE |
| 9–10 Advanced | BLOCKED EmptyState where API/compliance incomplete |
| Browser sweep | IN PROGRESS / local verification |
| Shared screens (29) | **PASS** — seeded notifications/audit/OTP; GraphQL `activityTimeline`, `notification`, `changePassword`, `updateMyProfile`, `verifyContactOtp`; Browser verified public + ops-admin authenticated flows |
| Super Admin (27) | **PASS** — seed WH/tax/PO/orders/invoice/payment; GraphQL `warehouses`/`taxConfigurations`/`systemConfigs` + fixed report Decimal JSON; Playwright crawl `docs/SA_BROWSER_RESULTS.json` 27/27 |
| Operations Admin (25) | **PASS** — wired shells (order/retailer/staff detail+create, delivery assign/track/history, reports); `order(id)`; GST unlocked for ADMIN; Playwright `docs/OA_BROWSER_RESULTS.json` 25/25 |
| Warehouse Staff (40) | **PASS** — seed categories/GRN/challans/returns/credit notes/advances/ORD-003/004; GraphQL categories/manufacturers/movements/challans/returns/creditNotes/advancePayments/invoice/purchaseOrder/updateProduct; OpsAdminGate includes WAREHOUSE; WH-12 intentional BLOCKED; Playwright `docs/WH_BROWSER_RESULTS.json` 39 PASS + 1 BLOCKED |
| Delivery Boy (21) | **PASS** — seed ASSIGNED/DELIVERED+POD/FAILED + cash/UPI; GraphQL `delivery(id)` enriched myDeliveries; POD auto-document; DeliveryBoyGate; DB-06 route map intentional BLOCKED; Playwright `docs/DB_BROWSER_RESULTS.json` 20 PASS + 1 BLOCKED |
| Retail Shopkeeper (31) | **PASS** — seed schemes SCH-SEED-* + ledger; GraphQL `myShopkeeperProfile`/`schemes`/own payments/statement; ChemistGate + session cart; Playwright `docs/RS_BROWSER_RESULTS.json` 30 PASS + 1 PARTIAL (RS-31 support inbox) |

### Shared screens Browser notes (2026-12-16)

- Seed: `opsadmin@pharmacyfantasy.local` / `ChangeMe-Local-Only-12`; pending OTP `+919900000006` / `482913`
- COM-01/02 live inbox + detail for ops admin; COM-03 shows audit rows including `auth.login_success`
- SUP-02/03 use device-local inbox until server ticketing lands (honest PARTIAL API)

### Super Admin Browser notes (2026-12-16)

- Login: `superadmin@pharmacyfantasy.local` / `ChangeMe-Local-Only-12`
- Seed adds `WH-ASN-01`, tax rows, `PO-SEED-001`, `ORD-SEED-001/002`, `INV-SEED-001`, `PAY-SEED-001`, near-expiry batch
- SA-24/SA-26 intentionally blocked EmptyState (no fake integrations/backups)
- Results: [SA_BROWSER_RESULTS.json](SA_BROWSER_RESULTS.json)

### Operations Admin Browser notes (2026-12-16)

- Login: `opsadmin@pharmacyfantasy.local` / `ChangeMe-Local-Only-12`
- OA-14 includes assign form (`assignDelivery`); OA-24 GST uses OpsAdminGate (ADMIN + SUPER_ADMIN)
- Results: [OA_BROWSER_RESULTS.json](OA_BROWSER_RESULTS.json)

### Warehouse Staff Browser notes (2026-12-16)

- Login: `warehouse@pharmacyfantasy.local` / `ChangeMe-Local-Only-12`
- Seed adds categories/manufacturers, `GRN-SEED-001`, `ORD-SEED-003` (PICKING), `ORD-SEED-004` (PACKED), `CHL-SEED-001`, `CHR-SEED-001`, `IRN-SEED-001`, `CN-SEED-001`, `ADV-SEED-001`, stock movements
- OpsAdminGate roles: ADMIN + SUPER_ADMIN + WAREHOUSE (shared ops surfaces)
- WH-12 barcode scanner remains honest BLOCKED EmptyState (no device API)
- Results: [WH_BROWSER_RESULTS.json](WH_BROWSER_RESULTS.json)

### Delivery Boy Browser notes (2026-12-16)

- Login: `delivery@pharmacyfantasy.local` / `ChangeMe-Local-Only-12`
- Seed: ASSIGNED run, DELIVERED+POD document, FAILED attempt, `PAY-SEED-CASH-01` / `PAY-SEED-UPI-01`
- GraphQL: enriched `myDeliveries` / `delivery(id)`; optional POD `documentId` auto-creates placeholder; fixed `recordPayment` kwargs
- DeliveryBoyGate: DELIVERY + ADMIN + SUPER_ADMIN + WAREHOUSE
- DB-06 route map remains honest BLOCKED (no fleet/maps API)
- Results: [DB_BROWSER_RESULTS.json](DB_BROWSER_RESULTS.json)

### Retail Shopkeeper Browser notes (2026-12-16)

- Login: `chemist@pharmacyfantasy.local` / `ChangeMe-Local-Only-12`
- Seed: `SCH-SEED-10P1`, `SCH-SEED-PCT5`, ledger INV/PAY rows; approved shop Ma Tara Pharmacy
- GraphQL: `myShopkeeperProfile`, `schemes`, chemist-scoped `payments`/`orders`/`invoices`, `chemistStatementReport`; trade price hides staff cost/margin
- ChemistGate (SHOPKEEPER-only); session cart `pf_chemist_cart`; coarse IN_STOCK/OUT_OF_STOCK only
- RS-31 support remains honest PARTIAL (no ticketing API)
- Results: [RS_BROWSER_RESULTS.json](RS_BROWSER_RESULTS.json)

See also: [STITCH_SCREEN_MATRIX.md](STITCH_SCREEN_MATRIX.md), [screen-registry.json](../frontend/src/lib/screen-registry.json).

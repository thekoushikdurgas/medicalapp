# Pharmacy Fantasy — UI/UX Cookbook, Canvas Index & Online API Reference

> **Stitch Project:** **`10804518956669211489`** (*"Pharmacy Fantasy"*, `DESIGN_V2`, `849` screens)  
> **Stitch Design System Kit:** `assets/canvas_node_node_16168625505022489497` (*"Pharmacy Fantasy — Design System kit"*)  
> **Design System Reference:** [`docs/Pharmacy Fantasy/pharmacy_fantasy_design_system_kit.md`](Pharmacy%20Fantasy/pharmacy_fantasy_design_system_kit.md)  
> **Live Frontend (AWS Amplify):** `https://main.d35tldblw1992n.amplifyapp.com`  
> **Live Backend API (AWS EC2 HTTPS):** `https://43.205.107.61.sslip.io`

---

## 1. Mandatory Stitch-First Workflow (For Future Chats)

Every future UI/UX or feature change follows this workflow:
1. **Design / Update in Stitch (`10804518956669211489`):** Generate or edit the target screen(s) in Stitch using Design System `assets/canvas_node_node_16168625505022489497` (Desktop `1440px` + Mobile `430px`, `light` & `dark` themes).
2. **Port to Project (`apps/web` / `apps/mobile`):** Port layout, spacing, typography, and `.pf-*` components pixel-accurately (zero Tailwind, zero `pf-tw-compat.css`, zero `unpkg.com/lucide`, zero `bg-gradient-*`, zero `backdrop-blur`, zero emoji in nav/badges).
3. **Wire to Online Backend APIs:** Connect directly to `NEXT_PUBLIC_API_URL` (`https://43.205.107.61.sslip.io/graphql` and `/v1/files`) and verify all 6 states (`Loading`, `Empty`, `Error`, `Success`, `Offline/Queued`, `AUTH-10 Forbidden`) in `/browser`.
4. **Record in Cookbook:** Log every screen/API change in Section 5 below.

---

## 2. Stitch Canvas Index & Design UI/UX Kit Details

### 2.1 Stitch Canvas Boards & Core Kits (`10804518956669211489`)
- **Design System Kit:** `assets/canvas_node_node_16168625505022489497`
- **Complete Design System Board:** `node_1015238348697239497` (*Pharmacy Fantasy — Complete Design System Board kit*)
- **Component Library Board:** `node_17536855844516408972` (*Pharmacy Fantasy — Component Library Board kit*)
- **Total Indexed Screens (`849`):** `SA` (`186`), `WH` (`186`), `OA` (`140`), `KITS` (`74`), `RET` (`69`), `PUB` (`57`), `DEL` (`32`), `AUTH` (`28`), `ACC` (`16`), `COM` (`14`), `SUP` (`12`), `SHR` (`10`), `BN` (`6`), `SYS` (`6`), `LEG` (`4`), `SH` (`4`), `MOB` (`2`), `RS` (`2`), `DR` (`1`).

### 2.2 Visual Tokens & `.pf-*` Component Rules
- **Palette (`data-theme="light|dark"`):**
  - **Primary Emerald:** `#059669` (`#047857` hover, `#ECFDF5` soft; `#10B981` dark primary)
  - **Light Mode:** Canvas `#F8FAFC`, Card `#FFFFFF`, Ink `#0F172A` / `#475569` / `#64748B`, Border `#E2E8F0` / `#CBD5E1`
  - **Dark Mode:** Canvas `#0B1120`, Card `#1E293B`, Ink `#F8FAFC`, Border `#334155`
  - **Status:** `success` `#15803D`/`#DCFCE7`, `warning` `#B45309`/`#FEF3C7`, `danger` `#B91C1C`/`#FEE2E2`, `info` `#1D4ED8`/`#DBEAFE`
- **Typography:** `Inter` + `Noto Sans Bengali` + `Source Code Pro` (`.pf-font-mono` for batch/HSN/GSTIN/SKU; `tabular-nums` on `₹`, quantities, invoices, dates).
- **Layout & Spacing (`4px` scale):**
  - `AppShell`: sticky `256px` left sidebar (`64px` collapsed), single-line `64px` desktop / `56px` mobile topbar, `.pf-shell__content` `24px` desktop / `16px` mobile horizontal padding, `20px` post-header gap, `24px` section rhythm.
  - Controls: `40px` desktop / `44px` mobile (`.pf-input`, `.pf-select`, `.pf-btn`), `32px` desktop `--sm` controls, `8px` `.pf-tabs--pills` gap with `flex-wrap: wrap`, 2-column `.pf-form-grid` on `>=768px`.

---

## 3. Online Backend API List (`https://43.205.107.61.sslip.io`)

- **Base URL:** `https://43.205.107.61.sslip.io` (Local dev: `http://localhost:8000`)
- **REST Endpoints:**
  - `GET /health` & `GET /ready` — Liveness & readiness probes
  - `POST /graphql` — Primary GraphQL endpoint (Bearer JWT in `Authorization` header)
  - `PUT /v1/uploads/{fileId}` & `GET /v1/files/{fileId}/content` — Signed file upload & download
  - `GET /v1/invoices/{invoiceId}/document`, `GET /v1/challans/{challanId}/document`, `GET /v1/exports/{exportJobId}/download`
- **Online GraphQL Operations by Domain (`164` implemented):**
  - **Public & Legal:** `publicCatalogue`, `trackDeliveryPublic`, `submitPartnerEnquiry`, `legalDocuments`
  - **Auth & Identity:** `loginWithCredentials`, `registerChemist`, `requestOtp`, `verifyOtp`, `refreshSession`, `logout`, `requestPasswordReset`, `completePasswordReset`, `me`, `updateMyPreferences`, `changeMyPassword`, `usersList`, `createUser`, `deactivateUser`, `rolesWithPermissions`, `updateRolePermissions`
  - **Super Admin & Governance:** `organizationProfile`, `upsertOrganization`, `branchesList`, `upsertBranch`, `updateTaxAndSystemSettings`, `gstSummaryReport`, `auditLogs`, `systemHealth`
  - **Operations Admin:** `oaOrders`, `deliveryMonitor`, `assignDeliveryBoy`, `creditApplicationsList`, `reviewCreditApplication`, `retailersList`, `updateRetailerCreditLimit`, `riderProfilesList`, `reviewRiderVerification`, `dashboardMetrics`, `paymentCollectionReports`
  - **Warehouse & Finance:** `warehousesList`, `warehouseInventorySummary`, `batchesFefo`, `suppliersList`, `addStockBatch`, `importSupplierPurchases`, `stockAuditsList`, `startStockAudit`, `approveStockAudit`, `recentOrders`, `confirmOrder`, `allocateFefoAndPackOrder`, `invoicesList`, `challansList`, `generateDeliveryChallan`, `generateGstInvoice`, `paymentsList`, `recordPayment`, `confirmPayment`, `creditNotesList`, `reconcilePaymentUtr`, `allocatePayment`, `salesReturnsList`, `challanReturnsList`, `reviewSalesReturn`, `issueCreditNote`
  - **Chemist (`SHOPKEEPER`):** `chemistProducts`, `chemistCart`, `setCartItem`, `quoteOrder`, `createOrder`, `chemistOrders`, `chemistLedgerAndInvoices`, `chemistReturnRequests`, `createSalesReturn`, `shopTeamMembers`, `inviteShopMember`, `removeShopMember`
  - **Delivery (`DELIVERY`):** `riderDashboard`, `respondToTripOffer`, `setRiderDuty`, `recordMilestone`, `recordFailedDelivery`, `recordDeliveryVerification`, `submitDeliveryPod`, `confirmCashHandover`
  - **Comms & Support:** `notificationsInbox`, `markNotificationsRead`, `helpAndSupportTickets`, `createSupportTicket`

---

## 4. All Screens & Routes Index (`apps/web` + `apps/mobile` <-> Stitch `10804518956669211489`)

| Domain | App Route | Stitch Screen ID / Name | Online GraphQL APIs Used |
| --- | --- | --- | --- |
| Public | `/` | `PUB-01` Landing Page | `publicCatalogue` |
| Public | `/about`, `/how-it-works`, `/for-retailers`, `/for-distributors`, `/guest-hub` | `PUB-02`, `PUB-03`, `PUB-04`, `PUB-05`, `PUB-GUEST` | Static editorial |
| Public | `/catalogue`, `/catalogue/product`, `/categories`, `/brands`, `/manufacturers`, `/knowledge-center` | `PUB-06`–`PUB-10`, `PUB-KC` | `publicCatalogue` |
| Public | `/track`, `/partner-enquiry`, `/faq`, `/privacy`, `/terms`, `/refund-policy`, `/shipping-policy` | `PUB-11`, `PUB-12`, `PUB-14`–`PUB-18`, `LEG-01`–`02` | `trackDeliveryPublic`, `submitPartnerEnquiry`, `legalDocuments` |
| Auth | `/login`, `/register`, `/verify-otp`, `/forgot-password`, `/reset-password`, `/verification-status`, `/access-denied` | `AUTH-03` (`node_6596197421884392596`), `AUTH-04` (`node_12331025421956786397`), `AUTH-05`, `AUTH-06` (`node_397323470697170589`), `AUTH-07`, `AUTH-13`, `AUTH-10` (`node_15524854287796729102`) | `loginWithCredentials`, `registerChemist`, `verifyOtp`, `requestPasswordReset`, `completePasswordReset` |
| Shared | `/settings`, `/notifications`, `/support` | `ACC-04` (`node_13489008715020278085`), `COM-01` (`node_11798447481599020920`), `SUP-01` (`node_13680135320979619911`) | `updateMyPreferences`, `changeMyPassword`, `notificationsInbox`, `markNotificationsRead`, `helpAndSupportTickets`, `createSupportTicket` |
| Super Admin | `/sa`, `/sa/staff`, `/sa/roles`, `/sa/settings`, `/sa/gst`, `/sa/audit`, `/sa/health` | `SA-01` (`node_17519478790359223436`), `SA-11` (`node_2259683103362162954`), `SA-14`/`15`, `SA-20` (`node_15397487661404706406`), `SA-18` (`node_15638396283408877620`), `SA-19` (`node_14977294792671896145`), `SA-25` (`node_12465453969172139147`) | `usersList`, `createUser`, `deactivateUser`, `rolesWithPermissions`, `updateRolePermissions`, `organizationProfile`, `upsertOrganization`, `branchesList`, `upsertBranch`, `updateTaxAndSystemSettings`, `gstSummaryReport`, `auditLogs`, `systemHealth` |
| Ops Admin | `/oa`, `/oa/orders`, `/oa/credit`, `/oa/riders`, `/oa/reports` | `OA-01` (`node_17333357131308870800`), `OA-02` (`node_17072844272577456642`), `OA-09`, `OA-11`, `OA-20` | `oaOrders`, `deliveryMonitor`, `assignDeliveryBoy`, `creditApplicationsList`, `reviewCreditApplication`, `retailersList`, `updateRetailerCreditLimit`, `riderProfilesList`, `reviewRiderVerification`, `dashboardMetrics`, `paymentCollectionReports` |
| Warehouse | `/wh`, `/wh/batches`, `/wh/procurement`, `/wh/audit`, `/wh/orders`, `/wh/invoices`, `/wh/payments`, `/wh/reconcile`, `/wh/returns` | `WH-01`, `WH-08`/`09`, `WH-14`, `WH-18`, `WH-22`, `WH-30`/`33`, `WH-39`, `WH-60`, `WH-32`/`36`/`37` | `warehousesList`, `warehouseInventorySummary`, `batchesFefo`, `suppliersList`, `addStockBatch`, `importSupplierPurchases`, `stockAuditsList`, `startStockAudit`, `approveStockAudit`, `recentOrders`, `confirmOrder`, `allocateFefoAndPackOrder`, `invoicesList`, `challansList`, `generateDeliveryChallan`, `generateGstInvoice`, `paymentsList`, `recordPayment`, `confirmPayment`, `creditNotesList`, `reconcilePaymentUtr`, `allocatePayment`, `salesReturnsList`, `challanReturnsList`, `reviewSalesReturn`, `issueCreditNote` |
| Chemist | `/chemist`, `/chemist/cart`, `/chemist/orders`, `/chemist/ledger`, `/chemist/returns`, `/chemist/team` (`web` + `mobile`) | `SH-00` (`node_12453253586268302738`), `BN-RS-01`, `BN-RS-09`, `OA-28` (`node_18154945864144957746`), `RET-FIN-07`, `SA-42` | `chemistProducts`, `chemistCart`, `setCartItem`, `quoteOrder`, `createOrder`, `chemistOrders`, `chemistLedgerAndInvoices`, `chemistReturnRequests`, `createSalesReturn`, `shopTeamMembers`, `inviteShopMember`, `removeShopMember` |
| Delivery | `/delivery`, `/delivery/trip`, `/delivery/pod`, `/delivery/handover` (`web` + `mobile`) | `DR-00` (`node_3827078772592320097`), `BN-DB-01` (`node_12205180196233993109`), `OA-49`, `SA-61`, `WH-52` | `riderDashboard`, `respondToTripOffer`, `setRiderDuty`, `recordMilestone`, `recordFailedDelivery`, `recordDeliveryVerification`, `submitDeliveryPod`, `confirmCashHandover` |

---

## 5. Cookbook Changelog

| Date | Scope / Screen | Stitch `10804518956669211489` | Online API & Frontend Notes |
| --- | --- | --- | --- |
| `2026-12-30` | Cookbook Cleanup + Live AWS API Index (`https://43.205.107.61.sslip.io`) + Stitch `StitchMCP` Sync | Saved `COOKBOOK.md` into Stitch `10804518956669211489` via `stitch_StitchMCP` (`file_save`) and queued Stitch agent turn (`17126250507808462265`) to update core screens & generate missing Chemist/Delivery Desktop + `RS-06` Mobile screens | Removed DB table/backend architecture internals from cookbook; retained Stitch canvas index, Design UI/UX kit details, all `60` web + `12` mobile screen mappings, and live online API list (`https://main.d35tldblw1992n.amplifyapp.com` <-> `https://43.205.107.61.sslip.io/graphql`) |

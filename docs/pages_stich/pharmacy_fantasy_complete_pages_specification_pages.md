# Pharmacy Fantasy — Complete Pages & Screen Specification (`pages.md`)

**Document:** `pages.md`  
**Product:** Pharmacy Fantasy — B2B Pharmaceutical Wholesale Distribution & Supply Chain Management System  
**Tech Stack:** Next.js (App Router), TypeScript, Apollo Client, Semantic CSS Design Tokens (Emerald/Slate), FastAPI + Strawberry GraphQL + PostgreSQL  
**Design System Reference:** `UI_UX_DESIGN_KIT.md`  
**Total Routes:** 116 Routes across 15 Functional Categories · 5 User Roles · 10 Implementation Phases  

---

## 0. Architectural Conventions & Shared Standards

### 0.1 Hybrid Routing & SideDrawer Strategy
While all **116 routes** exist in the Next.js App Router sitemap for deep-linking, bookmarking, and role-guarded navigation, high-frequency operational workflows should also mount inside reusable **`SideDrawer`** components from parent list/detail views to prevent context loss during warehouse, order, and billing operations.

### 0.2 Five User Roles & Server-Enforced RBAC
| Code | Role | Scope & Hard Restrictions |
|---|---|---|
| `SUPER_ADMIN` | Super Admin | Full system authority across all branches, finance, RBAC, audit logs, and system configuration. |
| `OPS_ADMIN` | Operations Admin | Daily operations, orders, retailers, credit limits, staff, deliveries, payments, reports. **Cannot** create/assign `SUPER_ADMIN` or access system-level backups/security. |
| `WAREHOUSE` | Warehouse Staff | Products, inventory, batches, FEFO allocation, picking, packing, inward stock, challans, GST invoices, returns, collections. |
| `DELIVERY` | Delivery Boy | Mobile-first courier & POD workspace. Sees **only** deliveries assigned to self (`assignedTo === currentUser.id`). |
| `RETAILER` | Retail Shopkeeper (Chemist) | Trade catalogue, schemes, cart, own orders, own invoices, own ledger/credit. **Never** sees warehouse purchase costs, internal batch margins, or other retailers' data. |

> **Security Rule:** Client-side route guards and hidden UI controls are UX conveniences only. Every GraphQL query and mutation enforces role and record-level ownership on the FastAPI/Strawberry server.

### 0.3 Standard UI States (Required on Every Route)
Unless overridden in a specific route spec, every data-driven route implements:
1. **Loading:** Layout-matched `LoadingSkeleton` (page, table, card, or detail variant).
2. **Empty:** `EmptyState` explaining why no records exist, with a role-permitted primary CTA.
3. **No Search/Filter Results:** Clear explanation + one-click `Reset Filters` action.
4. **Error:** `ErrorPanel` with human-readable message, `Retry` button (refetches Apollo query), and diagnostic reference ID. Never expose stack traces or SQL/GraphQL internals.
5. **Permission Denied (`AUTH-10`):** Graceful forbidden state explaining missing role/permission with a safe `Return to Dashboard` CTA.
6. **Offline / Sync Pending:** Banner showing offline status and last sync timestamp; disables server-authoritative mutations (credit checks, FEFO allocation, invoice finalization) while allowing queued POD capture for `DELIVERY`.
7. **Duplicate-Submit Guard:** All mutation triggers enter `loading` + `disabled` state immediately on click until server confirmation or error.

### 0.4 Responsive & Localization Rules
- **Breakpoints:** `320px` (Small Mobile), `375px` (Mobile), `768px` (Tablet), `1024px` (Desktop), `1440px` (Wide), `1920px+` (Large Display). Zero horizontal page overflow at `320px`.
- **Tables:** Desktop uses `DataTable` with sticky header and right-aligned tabular numerals (`tabular-nums`); Mobile (`<768px`) switches to stacked `RecordCard` items.
- **Bilingual:** All labels, status badges, and validation messages support English and Bengali (`Noto Sans Bengali`) text expansion without truncation.
- **Accessibility:** WCAG 2.1 AA, keyboard navigation, `:focus-visible` rings, `44×44px` minimum touch targets on mobile, and status text paired with semantic color (never color alone).

---

## 1. Public Pages (Routes #1–#4)

### #1 `/` — Landing Page
- **Status:** Existing Core · **Phase:** 1
- **Roles:** Public (unauthenticated & authenticated)
- **Layout & Spec:** Public marketing/portal entry page (`PUB-01`). Hero with brand value proposition, B2B distribution workflow overview (Catalogue → Credit Check → FEFO → Dispatch → POD → GST), role-specific benefit cards, portal entry CTAs, and footer with contact/legal links.
- **UI Components:** `PublicHeader` (mobile drawer menu), `HeroSection`, `WorkflowStepper`, `RoleBenefitCards`, `Button` (Login / Register / Portal Selector), `PublicFooter`.
- **GraphQL Operations:** None required (static/SSG); optional `Query: publicPlatformStats` (cached).
- **Loading / Error States:** Static render; mobile menu toggle state; graceful fallback if optional stats fail.
- **Acceptance Criteria:**
  - Renders with zero horizontal overflow at `320px–1920px`.
  - Authenticated users see a direct `Go to Dashboard` CTA in the header.
  - Supports English/Bengali language toggle and light/dark theme.

### #2 `/about` — About Us
- **Status:** Proposed Addition · **Phase:** 8
- **Roles:** Public
- **Layout & Spec:** Company background, pharmaceutical wholesale licensing overview, cold-chain/warehouse standards, and distribution coverage.
- **UI Components:** `PublicHeader`, `PageHeader`, `StatCard` (coverage/SKUs), `Timeline` (company milestones), `PublicFooter`.
- **GraphQL Operations:** None (static CMS/markdown content).
- **Loading / Error States:** Static render; standard 404/fallback boundary.
- **Acceptance Criteria:**
  - Clear typography hierarchy (`Display` / `Page title` / `Body`) and accessible landmark structure.
  - Links cleanly to `/contact` and `/portals`.

### #3 `/contact` — Contact Us
- **Status:** Proposed Addition · **Phase:** 8
- **Roles:** Public
- **Layout & Spec:** Two-column layout (desktop) / stacked (mobile): wholesale office address, support phone/email, business hours, and an enquiry submission form.
- **UI Components:** `PublicHeader`, `TextField` (name, shop/company, phone, email), `Select` (enquiry type: Retailer Onboarding, Order Support, Partnership), `TextArea`, `Button` (Submit with duplicate-submit guard), `InlineAlert`.
- **GraphQL Operations:** `Mutation: submitContactEnquiry(input: ContactEnquiryInput!)`
- **Loading / Error States:** Inline field validation on blur; preserves form inputs on network failure; confirmation banner with ticket reference on success.
- **Acceptance Criteria:**
  - Phone/email format validated before submission.
  - Submission button locks during mutation and displays server-confirmed ticket reference.

### #4 `/portals` — Portal Selector
- **Status:** Proposed Addition · **Phase:** 1
- **Roles:** Public
- **Layout & Spec:** Role-oriented entry hub (`AUTH-02` context) helping Retail Shopkeepers, Delivery Personnel, Warehouse Staff, and Admins jump to `/login` with role context or `/register` for onboarding.
- **UI Components:** `PublicHeader`, `PortalCard` (5 role cards with concise descriptions and primary CTA), `PublicFooter`.
- **GraphQL Operations:** None.
- **Loading / Error States:** Static render; if already authenticated, offers one-click redirect to `/dashboard`.
- **Acceptance Criteria:**
  - Each card clearly distinguishes self-registration roles (Retailer / Delivery) from admin-provisioned roles (Warehouse / Ops Admin / Super Admin).

---

## 2. Authentication Pages (Routes #5–#9)

### #5 `/login` — Universal Login
- **Status:** Existing Core · **Phase:** 1
- **Roles:** Public (redirects to `/dashboard` if authenticated)
- **Layout & Spec:** Centered auth card (`AUTH-03`) on clean slate background. Supports email or phone identifier, password with visibility toggle, remember session checkbox, forgot password link, and registration link.
- **UI Components:** `AuthCard`, `TextField` (identifier), `PasswordField` (show/hide toggle), `Checkbox` (Remember me), `Button` (Sign In), `InlineAlert` (invalid credentials / locked account / session expired notice).
- **GraphQL Operations:** `Mutation: login(identifier: String!, password: String!, rememberMe: Boolean)`
- **Loading / Error States:** Loading spinner on button; inline error for invalid credentials or account locked; preserves identifier on error; handles `AUTH-09` session-expired redirect banner.
- **Acceptance Criteria:**
  - Keyboard-navigable (`Enter` submits); password field masked by default with accessible toggle label.
  - Redirects to role-appropriate `/dashboard` upon server token issuance.
  - Never exposes whether an email/phone exists in internal error details beyond safe auth messaging.

### #6 `/register` — Registration
- **Status:** Existing Core · **Phase:** 1
- **Roles:** Public
- **Layout & Spec:** Multi-section onboarding form (`AUTH-04`) for **Retail Shopkeeper** (Shop name, owner name, phone, email, address, delivery area, GSTIN, Drug Licence number) or **Delivery Boy** (Full name, phone, email, vehicle/ID details). Privileged roles (`SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`) are **never** selectable here.
- **UI Components:** `AuthCard`, `RadioGroup` / `Tabs` (Retailer vs Delivery Boy), `TextField`, `FileUpload` (optional KYC/licence document), `Button` (Submit Registration), `InlineAlert`.
- **GraphQL Operations:** `Mutation: registerAccount(input: RegisterAccountInput!)`
- **Loading / Error States:** Validation on blur (phone, GSTIN format, password strength); preserves form data on server error; shows `Pending Review / Verification` confirmation state (`AUTH-08`) after submit.
- **Acceptance Criteria:**
  - Server enforces that self-registration can only create `RETAILER` or `DELIVERY` pending accounts.
  - Clearly communicates that KYC/admin approval is required before full operational access.

### #7 `/forgot-password` — Forgot Password
- **Status:** Existing Core · **Phase:** 1
- **Roles:** Public
- **Layout & Spec:** Single-step recovery request (`AUTH-06`) accepting registered email or phone number to dispatch OTP/reset link.
- **UI Components:** `AuthCard`, `TextField` (email/phone), `Button` (Send Recovery Code), `InlineAlert`.
- **GraphQL Operations:** `Mutation: requestPasswordReset(identifier: String!)`
- **Loading / Error States:** Button loading state; generic confirmation message ("If an account matches, recovery instructions were sent") to prevent account enumeration; rate-limit warning if throttled.
- **Acceptance Criteria:**
  - Validates non-empty email/phone format before calling mutation.
  - Provides direct link back to `/login` and forward to `/reset-password` when using OTP flow.

### #8 `/reset-password` — Reset Password
- **Status:** Proposed Addition · **Phase:** 1
- **Roles:** Public (with valid reset token or verified OTP)
- **Layout & Spec:** Set new password (`AUTH-07`) with real-time password strength guidance and confirmation match check.
- **UI Components:** `AuthCard`, `PasswordField` (New Password + Confirm Password), `PasswordStrengthMeter`, `Button` (Update Password), `InlineAlert`.
- **GraphQL Operations:** `Mutation: resetPassword(token: String!, newPassword: String!)`
- **Loading / Error States:** Handles expired/invalid token with direct link to `/forgot-password`; inline mismatch error; success state with `Sign In` CTA.
- **Acceptance Criteria:**
  - Enforces minimum password policy before enabling submit.
  - Invalidates old sessions on server upon successful reset.

### #9 `/verify-account` — Account Verification
- **Status:** Proposed Addition · **Phase:** 1
- **Roles:** Public / Pending Authenticated Users
- **Layout & Spec:** 6-digit OTP input (`AUTH-05`) or email/token activation status (`AUTH-08`) with resend countdown timer and option to correct phone/email.
- **UI Components:** `AuthCard`, `OtpInput` (6-digit), `CountdownTimer`, `Button` (Verify / Resend Code), `InlineAlert`.
- **GraphQL Operations:** `Mutation: verifyAccountOtp(identifier: String!, otp: String!)`, `Mutation: resendVerificationOtp(identifier: String!)`
- **Loading / Error States:** Invalid OTP inline error, expired OTP prompt to resend, verified success state redirecting to `/login` or `/dashboard`.
- **Acceptance Criteria:**
  - Resend button disabled until cooldown timer reaches zero.
  - Accessible OTP inputs supporting paste and keyboard arrow navigation.

---

## 3. Dashboard & Workspace Pages (Routes #10–#14)

### #10 `/dashboard` — Overview Dashboard (Role-Polymorphic)
- **Status:** Existing Core · **Phase:** 1
- **Roles:** All 5 authenticated roles (renders role-specific workspace view)
- **Layout & Spec:** Uses `DashboardTemplate`: Top bar (search, notifications, language, theme, user menu), Role-specific left sidebar (desktop) / bottom nav (mobile), Page header with date range, 3–4 primary `StatCard` KPIs, 1 primary `ChartCard` (where applicable), Exception/Alert panel (prioritized over decorative widgets), Operational queue/table, and Quick Actions.
  - **Super Admin (`SA-01`):** Total business revenue, total orders & sales, total pharmacies & staff, warehouse inventory valuation, outstanding retailer payments, business performance analytics chart, system health & audit activity panel.
  - **Operations Admin (`OA-01`):** Today's sales & revenue, pending orders queue, retailer account/KYC alerts, credit limit exceptions, unassigned deliveries, expiring/low-stock medicines, quick links to financial/operational reports.
  - **Warehouse Staff (`WH-01`):** New incoming orders, pending picking queue, packing queue, today's inward stock, near-expiry batches, dispatch-ready cartons, stock alerts.
  - **Delivery Boy (`DB-01`):** Mobile-first layout: assigned deliveries count, today's delivery route summary, pending pickups, in-transit orders, completed deliveries, failed delivery attempts, cash/UPI collection summary.
  - **Retail Shopkeeper (`RS-01`):** Medicine search bar, quick category/offer shortcuts, medicine availability highlights, new wholesale order CTA, recent orders with live status, order delivery tracking, available credit limit meter, outstanding balance, recent invoices & payments.
- **UI Components:** `AppShell`, `StatCard`, `ChartCard`, `InlineAlert` / `ExceptionPanel`, `DataTable` / `RecordCard`, `CreditLimitMeter` (Retailer/Ops), `OrderStatusStepper`, `Button` (Quick Actions).
- **GraphQL Operations:**
  - `Query: superAdminDashboard(dateRange: DateRangeInput)`
  - `Query: operationsDashboard(dateRange: DateRangeInput)`
  - `Query: warehouseDashboard`
  - `Query: deliveryDashboard`
  - `Query: retailerDashboard`
- **Loading / Error States:** Role-matched `LoadingSkeleton`; partial widget error isolation (one failed widget shows retry without crashing the whole dashboard); last-updated timestamp + manual refresh button.
- **Acceptance Criteria:**
  - Each role sees strictly its own KPIs and navigation items.
  - Exception panels (expiring batches, overdue balances, pending orders, failed deliveries) appear above secondary widgets.
  - Zero horizontal overflow at `320px`; Delivery Boy and Retailer dashboards are thumb-friendly on mobile.

### #11 `/dashboard/activity` — Activity Timeline
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (scoped to own shopkeeper activity). *(Excluded for `DELIVERY`, who uses `/dashboard/deliveries/my-runs` and history.)*
- **Layout & Spec:** Chronological audit/activity stream (`COM-03`) with filters for module (Orders, Inventory, Payments, KYC), actor, and date range.
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Module, Actor), `DateRangePicker`, `Timeline`, `StatusBadge`, `Pagination`.
- **GraphQL Operations:** `Query: activityTimeline(filter: ActivityFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Timeline skeleton; empty state when no activity matches filters; deep links to affected records (`/dashboard/orders/[id]`, etc.).
- **Acceptance Criteria:**
  - Every entry displays actor, action verb, record reference link, and localized timestamp.
  - `RETAILER` only receives events belonging to their own shopkeeper account.

### #12 `/dashboard/notifications` — Notifications
- **Status:** Existing Core · **Phase:** 8
- **Roles:** All 5 roles (scoped to role & user)
- **Layout & Spec:** Notification inbox (`COM-01` / `COM-02`) with Unread / All tabs, category filter (Order, Stock/Expiry, Delivery, Payment, Credit, System), bulk mark-as-read, and clickable items routing to the target record.
- **UI Components:** `PageHeader`, `Tabs` (All / Unread), `Select` (Category), `NotificationList`, `StatusBadge`, `Button` (Mark All Read), `EmptyState`.
- **GraphQL Operations:** `Query: notifications(filter: NotificationFilterInput, pagination: PaginationInput)`, `Mutation: markNotificationRead(id: ID!)`, `Mutation: markAllNotificationsRead`
- **Loading / Error States:** List skeleton; empty inbox state; optimistic UI rollback if `markNotificationRead` fails.
- **Acceptance Criteria:**
  - Unread badge in `TopAppBar` updates immediately upon marking read.
  - Clicking a notification marks it read and navigates to the linked record.

### #13 `/dashboard/profile` — My Profile
- **Status:** Existing Core · **Phase:** 1
- **Roles:** All 5 roles
- **Layout & Spec:** View and edit personal account details (`ACC-01`, `ACC-02`): name, phone, email, assigned role badge (read-only), branch/area, and for `RETAILER`, shop/GSTIN/Drug Licence summary (`RS-28`, `RS-29`, `RS-30` links).
- **UI Components:** `PageHeader`, `Avatar`, `RoleBadge`, `TextField`, `Button` (Save Changes), `InlineAlert`.
- **GraphQL Operations:** `Query: myProfile`, `Mutation: updateMyProfile(input: UpdateProfileInput!)`
- **Loading / Error States:** Form skeleton; inline validation; preserves unsaved edits on error; toast on save.
- **Acceptance Criteria:**
  - Role and verification status are strictly read-only.
  - Phone/email changes trigger verification workflow if required by policy.

### #14 `/dashboard/settings` — Account Settings
- **Status:** Existing Core · **Phase:** 8
- **Roles:** All 5 roles
- **Layout & Spec:** Personal preferences (`ACC-03`–`ACC-06`): Theme (Light / Dark / System), Language (English / বাংলা), Notification channel preferences, Change Password form, and Device Permissions status (Camera/Location for `WAREHOUSE` & `DELIVERY`).
- **UI Components:** `PageHeader`, `Tabs` (Preferences, Security, Permissions), `Switch`, `Select` (Language/Theme), `PasswordField`, `Button` (Update Password).
- **GraphQL Operations:** `Query: mySettings`, `Mutation: updateAccountPreferences(input: PreferencesInput!)`, `Mutation: changePassword(currentPassword: String!, newPassword: String!)`
- **Loading / Error States:** Immediate theme/language preview; inline error if current password is incorrect; duplicate-submit guard on password change.
- **Acceptance Criteria:**
  - Switching language to বাংলা (`bn`) updates UI strings and validates layout without overflow.
  - Theme toggle persists across sessions and maintains WCAG AA contrast in both light and dark modes.

---

## 4. Product Catalogue Pages (Routes #15–#21)

> **Critical Security & Pricing Rule:** `RETAILER` sees permitted trade price, MRP, GST %, active trade schemes, and availability status (`In Stock` / `Low Stock` / `Out of Stock`). `RETAILER` **must never** see warehouse purchase cost, batch-level margins, or internal rack/bin stock quantities.

### #15 `/dashboard/products` — Medicine Catalogue
- **Status:** Existing Core · **Phase:** 2
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER`
- **Layout & Spec:** Uses `ListTemplate`. Search by brand name, generic composition, HSN, or SKU; filter by category, manufacturer, availability, and active scheme. `WAREHOUSE`/`ADMIN` see `DataTable` with SKU, MRP, trade rate, stock summary, and `Add New Medicine` CTA (or `Add Product Drawer`); `RETAILER` sees `ProductCard` grid/list (`RS-02`) with trade price, pack size, scheme badge, and `Quick Add to Cart`.
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Category, Manufacturer), `FilterChips`, `DataTable` / `ProductCard`, `StockLevelIndicator`, `QuantityStepper` (Retailer), `ProductDetailsDrawer`, `AddProductDrawer`, `Pagination`.
- **GraphQL Operations:** `Query: products(filter: ProductFilterInput, pagination: PaginationInput)`, `Mutation: addToCart(productId: ID!, quantity: Int!)` (Retailer).
- **Loading / Error States:** Table/card `LoadingSkeleton`; no-results state with `Reset Filters`; error panel with retry.
- **Acceptance Criteria:**
  - Server-side field projection omits `purchaseRate` and internal stock counts for `RETAILER`.
  - MRP is visually distinct from Trade Price so chemists never confuse the two.
  - Mobile renders `ProductCard` / `RecordCard` with zero horizontal overflow.

### #16 `/dashboard/products/[id]` — Product Details
- **Status:** Proposed Addition (also accessible via `Product Details Drawer`) · **Phase:** 2
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER`
- **Layout & Spec:** Uses `DetailTemplate` (`WH-03` / `RS-05`). Displays brand name, generic composition, manufacturer, therapeutic category, pack size, HSN code, GST %, MRP, trade price, active trade schemes, and availability. `WAREHOUSE`/`ADMIN` also see batch stock summary and `Edit Medicine` CTA. `RETAILER` sees `Trade Price Breakdown` (`RS-06`) and `Add to Cart` action.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `StatusBadge`, `PriceBreakdown`, `CurrencyDisplay`, `QuantityStepper`, `Button` (Edit / Add to Cart), `DataTable` (Batches for Warehouse/Admin).
- **GraphQL Operations:** `Query: product(id: ID!)`
- **Loading / Error States:** Detail skeleton; 404/not-found state if SKU ID is invalid; permission guard if inactive SKU is restricted.
- **Acceptance Criteria:**
  - Displays complete statutory metadata (HSN, GST slab, pack size, composition).
  - Tabular numerals used for MRP, Trade Rate, and GST %.

### #17 `/dashboard/products/create` — Add New Medicine
- **Status:** Proposed Addition (also `Add Product Drawer`) · **Phase:** 2
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `FormTemplate` (`WH-04`). Grouped sections: Basic Identity (Brand, Composition, SKU/Barcode), Classification (Category, Manufacturer, Schedule e.g. H/H1), Packaging & Tax (Pack size, Unit, HSN code, GST %), and Pricing (MRP, Default Trade Rate, Min Reorder Threshold). Includes real-time duplicate SKU/brand warning.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `TextField`, `Combobox` (Category, Manufacturer), `Select` (GST %, Schedule), `InlineAlert` (duplicate detection), `Button` (Create Medicine).
- **GraphQL Operations:** `Query: categories`, `Query: manufacturers`, `Mutation: createProduct(input: CreateProductInput!)`
- **Loading / Error States:** Inline validation on blur; preserves form inputs on server error; duplicate-submit guard.
- **Acceptance Criteria:**
  - Cannot submit without required HSN, pack size, MRP, and category.
  - Redirects to `/dashboard/products/[id]` or closes drawer and refreshes catalogue on success.

### #18 `/dashboard/products/[id]/edit` — Edit Medicine
- **Status:** Proposed Addition · **Phase:** 2
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `FormTemplate` (`WH-05`). Pre-populated SKU master form with change-summary confirmation dialog if pricing, GST %, or active status changes.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `TextField`, `Combobox`, `Switch` (Active/Inactive), `ConfirmationDialog`, `Button` (Save Changes).
- **GraphQL Operations:** `Query: product(id: ID!)`, `Mutation: updateProduct(id: ID!, input: UpdateProductInput!)`
- **Loading / Error States:** Form skeleton; conflict warning if record was modified concurrently; preserves edits on error.
- **Acceptance Criteria:**
  - Changing HSN or GST % triggers explicit confirmation noting impact on future invoices.

### #19 `/dashboard/categories` — Medicine Categories
- **Status:** Proposed Addition · **Phase:** 2
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (read-only/browse for `RETAILER` via catalogue)
- **Layout & Spec:** Uses `ListTemplate` (`WH-06`). Manage therapeutic categories (e.g., Antibiotics, Cardiac, Diabetic, OTC), SKU counts per category, and inline create/edit modal or drawer.
- **UI Components:** `PageHeader`, `SearchInput`, `DataTable` / `RecordCard`, `SideDrawer` (Create/Edit Category), `StatusBadge`, `Button`.
- **GraphQL Operations:** `Query: categories(search: String)`, `Mutation: createCategory(input: CategoryInput!)`, `Mutation: updateCategory(id: ID!, input: CategoryInput!)`
- **Loading / Error States:** Table skeleton; prevents deleting/archiving a category with active SKUs without reassignment warning.
- **Acceptance Criteria:**
  - Category list updates immediately after create/edit.

### #20 `/dashboard/manufacturers` — Manufacturers
- **Status:** Proposed Addition · **Phase:** 2
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` (`WH-07`). Manage pharmaceutical manufacturers/companies, short codes, active SKU count, and status.
- **UI Components:** `PageHeader`, `SearchInput`, `DataTable` / `RecordCard`, `SideDrawer` (Add/Edit Manufacturer), `Button`.
- **GraphQL Operations:** `Query: manufacturers(search: String)`, `Mutation: upsertManufacturer(input: ManufacturerInput!)`
- **Loading / Error States:** Table skeleton; empty state with `Add Manufacturer` CTA; duplicate name validation.
- **Acceptance Criteria:**
  - Manufacturers created here appear immediately in product creation comboboxes.

### #21 `/dashboard/schemes` — Trade Schemes
- **Status:** Proposed Addition · **Phase:** 2
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (Manage); `RETAILER` (View eligible offers `RS-07`)
- **Layout & Spec:** Uses `ListTemplate`. Displays promotional offers (e.g., `Buy 10 + 1 Free`, `% Trade Discount`), validity dates, eligible SKUs, and minimum order quantity. Admins/Warehouse can create/deactivate schemes; Retailers see active schemes with `Add Eligible Qty to Cart` shortcut.
- **UI Components:** `PageHeader`, `Tabs` (Active / Upcoming / Expired), `DataTable` / `RecordCard`, `StatusBadge`, `SideDrawer` (Create Scheme for Admin/Warehouse).
- **GraphQL Operations:** `Query: tradeSchemes(status: SchemeStatus)`, `Mutation: createTradeScheme(input: TradeSchemeInput!)`, `Mutation: toggleTradeScheme(id: ID!, active: Boolean!)`
- **Loading / Error States:** Card/table skeleton; expired schemes clearly marked and excluded from Retailer active offers.
- **Acceptance Criteria:**
  - Free-quantity and discount rules are clearly stated with start/end dates.

---

## 5. Inventory & Warehouse Management Pages (Routes #22–#30)

> **Critical Warehouse Rules:** Strict **FEFO** (First Expiry First Out), batch-level traceability, expired batches never allocatable, and explicit confirmation + reason for all stock adjustments.

### #22 `/dashboard/inventory` — Inventory Overview
- **Status:** Existing Core · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `DashboardTemplate` (`WH-08` / `SA-05`). KPIs: Total SKUs, Available Stock Units, Reserved/Allocated Units, Quarantined/Damaged Units, Low Stock Count, Near-Expiry (30/60/90d) Count, and Stock Valuation (`SUPER_ADMIN` / `OPS_ADMIN`). Quick links to Batches, Inward Stock, Expiry, Low Stock, and Adjustments.
- **UI Components:** `PageHeader`, `StatCard`, `StockLevelIndicator`, `ExpiryRiskBadge`, `DataTable` / `RecordCard` (SKU stock summary), `InwardPurchaseDrawer`, `StockAdjustmentDrawer`.
- **GraphQL Operations:** `Query: inventoryOverview(branchId: ID)`, `Query: inventorySummary(filter: InventoryFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** KPI + table skeletons; manual refresh with last-synced timestamp.
- **Acceptance Criteria:**
  - Available vs. Reserved vs. Damaged quantities are clearly separated.
  - Clicking Low Stock or Near-Expiry KPIs filters or navigates directly to `#29` or `#28`.

### #23 `/dashboard/inventory/batches` — Stock Batches
- **Status:** Existing Core · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` (`WH-09`). Filterable by product, batch number, expiry bucket (`Expired`, `<30d`, `<60d`, `<90d`, `Healthy`), rack/bin location, and status. Includes `Add Batch` / `Barcode Scanner` trigger (`WH-11`, `WH-12`) and `Batch Details Drawer`.
- **UI Components:** `PageHeader`, `SearchInput` (SKU/Batch/Barcode), `Select` (Expiry Bucket, Status), `DataTable` / `RecordCard`, `ExpiryRiskBadge`, `BatchDetailsDrawer`, `Button` (Scan Barcode / Add Batch).
- **GraphQL Operations:** `Query: stockBatches(filter: BatchFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; expired batches highlighted with `Danger` badge + "Expired — Excluded from FEFO" label.
- **Acceptance Criteria:**
  - Default sort orders active batches by earliest expiry date (FEFO visibility).
  - Supports barcode/QR scan input with manual fallback.

### #24 `/dashboard/inventory/batches/[id]` — Batch Details
- **Status:** Proposed Addition (also `Batch Details Drawer`) · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `DetailTemplate` (`WH-10`). Batch metadata (Product, Batch No., Mfg Date, Expiry Date, Rack/Location, Purchase Rate [Admin/WH], MRP, Initial Qty, Available Qty, Reserved Qty, Damaged Qty, Source Supplier Invoice) + full `Stock Movement` timeline for this batch.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `StatusBadge`, `ExpiryRiskBadge`, `StatCard` (Qty breakdown), `Timeline` (batch history), `Button` (Adjust / Quarantine).
- **GraphQL Operations:** `Query: stockBatch(id: ID!)`, `Query: batchMovements(batchId: ID!)`
- **Loading / Error States:** Detail skeleton; 404 state if batch ID not found.
- **Acceptance Criteria:**
  - Traces batch back to its inward supplier purchase invoice and forward to allocated orders/challans.

### #25 `/dashboard/inventory/inward` — Inward Stock
- **Status:** Existing Core (also `Inward Purchase Drawer`) · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `FormTemplate` (`WH-13`). Receive distributor/supplier purchase invoices into warehouse stock: select supplier, enter invoice number & date, add line items (SKU, batch number, expiry date, quantity, free quantity, purchase rate, MRP, GST %, rack location). Validates expiry is not silently normalized and batch number is present.
- **UI Components:** `PageHeader`, `Combobox` (Supplier, Medicine SKU), `DatePicker`, `DataTable` (editable line items), `CurrencyDisplay`, `ConfirmationDialog`, `Button` (Record Inward Stock).
- **GraphQL Operations:** `Query: suppliers`, `Query: products`, `Mutation: recordPurchaseEntry(input: PurchaseEntryInput!)`
- **Loading / Error States:** Preserves entered line items on network error; duplicate-submit guard; server recalculates tax & totals authoritatively.
- **Acceptance Criteria:**
  - Free quantities are recorded separately from billed quantities and added to batch stock.
  - Upon confirmation, new batches become immediately visible in `/dashboard/inventory/batches`.

### #26 `/dashboard/inventory/adjustments` — Stock Adjustments
- **Status:** Proposed Addition (also `Stock Adjustment Drawer`) · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` + `FormTemplate` (`WH-17`). View past adjustments and create new adjustment (Damaged, Expired Quarantine, Breakage, Data Correction) with mandatory reason code, notes, optional photo evidence, and explicit `ConfirmationDialog`.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `SideDrawer` (`StockAdjustmentDrawer`), `Select` (Reason Code), `FileUpload`, `ConfirmationDialog`.
- **GraphQL Operations:** `Query: stockAdjustments(filter: AdjustmentFilterInput, pagination: PaginationInput)`, `Mutation: createStockAdjustment(input: StockAdjustmentInput!)`
- **Loading / Error States:** Cannot adjust available quantity below zero or below reserved quantity; inline error + confirmation modal showing before/after stock impact.
- **Acceptance Criteria:**
  - Every adjustment creates an immutable audit/movement record with actor, timestamp, and reason.

### #27 `/dashboard/inventory/stock-audit` — Physical Stock Audit
- **Status:** Proposed Addition · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` / `FormTemplate` (`WH-18`). Select rack/category/batch scope, display system expected quantity vs. physical counted quantity input (with barcode scan support), highlight variance, and submit reconciliation after confirmation.
- **UI Components:** `PageHeader`, `Select` (Audit Scope), `DataTable` (Expected vs Counted vs Variance), `StatusBadge` (Matched / Short / Excess), `ConfirmationDialog`, `Button` (Finalize Audit).
- **GraphQL Operations:** `Query: stockAuditSheet(scope: AuditScopeInput)`, `Mutation: submitStockAudit(input: StockAuditInput!)`
- **Loading / Error States:** Draft auto-save/local preservation during counting; confirmation dialog lists all non-zero variances before committing.
- **Acceptance Criteria:**
  - Variances require a reason note before finalization.
  - Finalizing audit updates batch quantities and logs `AUDIT_RECONCILIATION` movements.

### #28 `/dashboard/inventory/expiry` — Expiry Management
- **Status:** Existing Core · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` (`WH-19` / `SA-06` / `OA-19`). Tabbed view by expiry horizon: `Expired (Action Required)`, `0–30 Days`, `31–60 Days`, `61–90 Days`. Allows quarantining expired/near-expiry batches or initiating supplier return.
- **UI Components:** `PageHeader`, `Tabs` (Expired / 30d / 60d / 90d), `ExpiryRiskBadge`, `DataTable` / `RecordCard`, `Button` (Quarantine Batch / Return to Supplier), `ConfirmationDialog`.
- **GraphQL Operations:** `Query: expiringBatches(bucket: ExpiryBucket!, pagination: PaginationInput)`, `Mutation: quarantineBatch(batchId: ID!, reason: String!)`
- **Loading / Error States:** Tab skeletons; empty state ("No batches expiring in this window").
- **Acceptance Criteria:**
  - Expired batches are automatically blocked from FEFO order allocation on the server.
  - Quarantined batches move out of available stock immediately.

### #29 `/dashboard/inventory/low-stock` — Low Stock Alerts
- **Status:** Existing Core · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` (`WH-20`). Lists SKUs where `availableQty <= reorderThreshold`, sorted by severity (Out of Stock first), with days-of-cover estimate and quick `Create Purchase Entry` shortcut.
- **UI Components:** `PageHeader`, `StockLevelIndicator`, `StatusBadge` (Out of Stock / Critical / Low), `DataTable` / `RecordCard`, `Button` (Reorder / Inward).
- **GraphQL Operations:** `Query: lowStockProducts(filter: LowStockFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state ("All SKUs are above reorder thresholds").
- **Acceptance Criteria:**
  - Clearly distinguishes `0` stock (`Danger`) from below-threshold (`Warning`).

### #30 `/dashboard/inventory/movements` — Stock Movement History
- **Status:** Proposed Addition · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` (`WH-21`). Immutable ledger of all inventory movements (`INWARD`, `ALLOCATED`, `RELEASED`, `DISPATCHED`, `CHALLAN_RETURN`, `INVOICE_RETURN`, `ADJUSTMENT`, `AUDIT`) filterable by SKU, batch, movement type, and date range.
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Movement Type), `DateRangePicker`, `DataTable` / `RecordCard`, `StatusBadge`, `Pagination`.
- **GraphQL Operations:** `Query: stockMovements(filter: MovementFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state; deep-links to source Order, Purchase, or Adjustment record.
- **Acceptance Criteria:**
  - Every movement shows signed quantity delta (`+50` / `-10`), resulting balance, reference ID, actor, and timestamp.

---

## 6. Supplier & Purchase Management Pages (Routes #31–#37)

### #31 `/dashboard/suppliers` — Supplier Directory
- **Status:** Proposed Addition · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` (`WH-15`). Directory of pharmaceutical distributors and C&F agencies with GSTIN, drug licence, contact info, total purchases, and payable balance. Includes `Add Supplier` drawer.
- **UI Components:** `PageHeader`, `SearchInput`, `DataTable` / `RecordCard`, `SideDrawer` (Add/Edit Supplier), `CurrencyDisplay`, `Button`.
- **GraphQL Operations:** `Query: suppliers(filter: SupplierFilterInput, pagination: PaginationInput)`, `Mutation: upsertSupplier(input: SupplierInput!)`
- **Loading / Error States:** Table skeleton; empty state with `Add Supplier` CTA.
- **Acceptance Criteria:**
  - Validates GSTIN format when creating/editing a supplier.

### #32 `/dashboard/suppliers/[id]` — Supplier Details
- **Status:** Proposed Addition · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `DetailTemplate`. Supplier profile, GSTIN/licence details, purchase invoice history, return history, and payable summary.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `StatCard`, `Tabs` (Overview, Purchases, Returns, Payables), `DataTable`, `Button` (New Purchase Entry).
- **GraphQL Operations:** `Query: supplier(id: ID!)`, `Query: supplierPurchases(supplierId: ID!, pagination: PaginationInput)`
- **Loading / Error States:** Detail skeleton; 404 state.
- **Acceptance Criteria:**
  - Direct shortcut to create a purchase entry pre-filled with this supplier.

### #33 `/dashboard/purchases` — Purchase Management
- **Status:** Proposed Addition · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate`. All supplier purchase invoices with supplier name, invoice number, invoice date, item/batch count, taxable value, GST, grand total, and payment status.
- **UI Components:** `PageHeader`, `SearchInput`, `DateRangePicker`, `Select` (Supplier, Status), `DataTable` / `RecordCard`, `CurrencyDisplay`, `Button` (Create Purchase Entry).
- **GraphQL Operations:** `Query: purchases(filter: PurchaseFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state with `Create Purchase Entry` CTA.
- **Acceptance Criteria:**
  - Never accessible to `RETAILER` or `DELIVERY`.

### #34 `/dashboard/purchases/create` — Create Purchase Entry
- **Status:** Proposed Addition (wraps `recordPurchaseEntry` / `WH-14`) · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `FormTemplate`. Full-page supplier invoice entry supporting multi-line batch ingestion, free quantities, trade discounts, SGST/CGST/IGST calculation, and optional payment/payable recording.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `Combobox` (Supplier, SKU), `TextField`, `DatePicker`, `DataTable` (Line Items), `PriceBreakdown`, `ConfirmationDialog`, `Button`.
- **GraphQL Operations:** `Mutation: recordPurchaseEntry(input: PurchaseEntryInput!)`
- **Loading / Error States:** Preserves all line items on error; server-authoritative tax/total calculation before final confirmation.
- **Acceptance Criteria:**
  - Creating a purchase entry atomically creates/updates batches and logs `INWARD` stock movements.

### #35 `/dashboard/purchases/[id]` — Purchase Details
- **Status:** Proposed Addition · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `DetailTemplate` (`WH-16`). Supplier invoice header, line items mapped to created batch IDs, tax breakdown, and return actions.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `PriceBreakdown`, `DataTable` (Line Items & Batch links), `Button` (Initiate Purchase Return).
- **GraphQL Operations:** `Query: purchase(id: ID!)`
- **Loading / Error States:** Detail skeleton; 404 state.
- **Acceptance Criteria:**
  - Each line item links directly to `/dashboard/inventory/batches/[id]`.

### #36 `/dashboard/purchases/returns` — Purchase Returns
- **Status:** Proposed Addition · **Phase:** 3
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` + `SideDrawer`. Record and track goods returned to suppliers (e.g., near-expiry, damaged inward, recall) with batch selection, quantity, debit note reference, and stock deduction.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `SideDrawer` (Create Purchase Return), `ReturnReasonSelector`, `ConfirmationDialog`.
- **GraphQL Operations:** `Query: purchaseReturns(filter: PurchaseReturnFilterInput, pagination: PaginationInput)`, `Mutation: createPurchaseReturn(input: PurchaseReturnInput!)`
- **Loading / Error States:** Validates return quantity does not exceed available unallocated batch quantity; confirmation modal required.
- **Acceptance Criteria:**
  - Deducts returned quantity from the exact batch and logs `PURCHASE_RETURN` movement.

### #37 `/dashboard/purchases/reports` — Purchase Reports
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Uses `DashboardTemplate` (`SA-04` / `OA-22`). Supplier-wise purchase volume, GST input credit summary, category spend, and CSV/PDF export.
- **UI Components:** `PageHeader`, `DateRangePicker`, `StatCard`, `ChartCard`, `DataTable`, `Button` (Export).
- **GraphQL Operations:** `Query: purchaseReport(dateRange: DateRangeInput!, groupBy: PurchaseGroupBy)`
- **Loading / Error States:** Chart/table skeletons; empty state for date range with no purchases.
- **Acceptance Criteria:**
  - Totals match underlying purchase invoices for the selected date range.

---

## 7. Wholesale Order Management Pages (Routes #38–#47)

> **Order Lifecycle:** `DRAFT → PLACED → CONFIRMED → PICKING → PACKED → DISPATCHED / IN_TRANSIT → DELIVERED` (Pre-dispatch: `→ CANCELLED`, releasing any reserved FEFO stock).

### #38 `/dashboard/orders` — All Orders
- **Status:** Existing Core · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own orders only — `RS-15`)
- **Layout & Spec:** Uses `ListTemplate` (`SA-07` / `OA-02`). Search by order number or shopkeeper; filter by lifecycle status, date range, and payment/credit status. Quick tab strip for lifecycle stages and `New Order` CTA (`New Order Drawer` or `/dashboard/orders/new`).
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Status), `DateRangePicker`, `FilterChips`, `DataTable` / `RecordCard`, `StatusBadge`, `OrderDetailsDrawer`, `NewOrderDrawer`.
- **GraphQL Operations:** `Query: orders(filter: OrderFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table/card skeleton; empty state with `Create Order` CTA; `RETAILER` query strictly scoped to authenticated `shopkeeperId`.
- **Acceptance Criteria:**
  - Status badges pair semantic color with text label (never color alone).
  - Preserves active filters when returning from `/dashboard/orders/[id]`.

### #39 `/dashboard/orders/new` — Create Order
- **Status:** Proposed Addition (also `New Order Drawer`) · **Phase:** 4
- **Roles:** `RETAILER`, `OPS_ADMIN`, `SUPER_ADMIN`, `WAREHOUSE` (on behalf of retailer)
- **Layout & Spec:** Uses `FormTemplate` (`RS-09`–`RS-14`). Admin/Warehouse selects target Retailer first; Retailer is pre-bound. Displays `CreditLimitMeter` (Limit, Outstanding, Available Headroom, Order Impact). Add medicine SKUs with `QuantityStepper`, view trade rate, active free-quantity schemes, GST breakdown, and submit order.
- **UI Components:** `PageHeader`, `Combobox` (Retailer, Medicine SKU), `CreditLimitMeter`, `OrderItemTable`, `QuantityStepper`, `PriceBreakdown`, `ConfirmationDialog`, `Button` (Save Draft / Place Order).
- **GraphQL Operations:** `Query: shopkeeperCreditStatus(shopkeeperId: ID!)`, `Query: calculateOrderPreview(input: OrderPreviewInput!)`, `Mutation: createWholesaleOrder(input: CreateOrderInput!)`
- **Loading / Error States:** Real-time credit headroom warning if order exceeds available credit (server remains authoritative); preserves cart items on error; duplicate-submit guard.
- **Acceptance Criteria:**
  - Grand total and tax are recalculated by the server before final order placement.
  - Order confirmation screen/state (`RS-14`) displays order reference and next expected step.

### #40 `/dashboard/orders/[id]` — Order Details
- **Status:** Existing Core (also `Order Details Drawer`) · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own order only)
- **Layout & Spec:** Uses `DetailTemplate` (`OA-03` / `WH-23` / `RS-16`). Order reference, `OrderStatusStepper` with timestamps, retailer summary & credit check status, `OrderItemTable` (with batch allocations for Warehouse/Admin), linked Delivery Challan & GST Invoice references, and role-permitted lifecycle actions (Confirm/FEFO Allocate, Pick, Pack, Cancel).
- **UI Components:** `Breadcrumbs`, `PageHeader`, `OrderStatusStepper`, `StatusBadge`, `CreditLimitMeter`, `OrderItemTable`, `FEFOAllocationPreview`, `Timeline`, `ConfirmationDialog` (Cancel Order).
- **GraphQL Operations:** `Query: order(id: ID!)`, `Mutation: cancelOrder(id: ID!, reason: String!)`
- **Loading / Error States:** Detail skeleton; 404/forbidden if `RETAILER` requests another shop's order; cancellation confirmation explicitly states reserved stock will be released.
- **Acceptance Criteria:**
  - `RETAILER` sees live tracking timeline (`RS-17`) and invoice/challan links, but not internal warehouse rack/purchase cost details.
  - Pre-dispatch cancellation is disabled once order reaches `DISPATCHED`.

### #41 `/dashboard/orders/pending` — New Orders Queue
- **Status:** Proposed Addition · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` (`OA-04` / `WH-22`). Prioritized queue of `PLACED` orders sorted by age/urgency, showing credit check badge (`Passed` / `Credit Review`) and direct `Run FEFO & Confirm` action.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `StatusBadge`, `FEFOAllocationPanel`, `Button` (Confirm & Allocate).
- **GraphQL Operations:** `Query: orders(filter: { status: PLACED })`, `Query: previewFefoAllocation(orderId: ID!)`, `Mutation: confirmOrderWithFefo(orderId: ID!, allocations: [BatchAllocationInput!]!)`
- **Loading / Error States:** Queue skeleton; auto-refresh indicator with manual refresh; FEFO panel highlights excluded/expired batches and short-stock warnings.
- **Acceptance Criteria:**
  - Expired batches never appear as allocatable stock.
  - Allocation preview shows batch number, expiry, allocated qty, and remaining batch qty before confirmation.

### #42 `/dashboard/orders/confirmed` — Confirmed Orders
- **Status:** Proposed Addition · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate`. Orders in `CONFIRMED` state with FEFO batch allocations locked, ready to be moved into warehouse picking (`Start Picking` / `Generate Picking Slip`).
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `PickingSlipDrawer`, `Button` (Start Picking).
- **GraphQL Operations:** `Query: orders(filter: { status: CONFIRMED })`, `Mutation: startOrderPicking(orderId: ID!)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Transitioning to `PICKING` generates a rack/bay-grouped picking list.

### #43 `/dashboard/orders/picking` — Picking Queue
- **Status:** Proposed Addition · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` + `PickingSlipDrawer` (`WH-25`, `WH-26`). Orders in `PICKING` state. Opening an order shows `PickingChecklist` grouped by rack/bay with barcode scan or manual verification for product, batch, and quantity.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `PickingChecklist`, `InlineAlert` (product/batch/qty mismatch), `Button` (Complete Picking).
- **GraphQL Operations:** `Query: orders(filter: { status: PICKING })`, `Mutation: verifyPickingItem(orderId: ID!, itemId: ID!, batchId: ID!, qty: Int!)`, `Mutation: completePicking(orderId: ID!)`
- **Loading / Error States:** Distinguishes product mismatch, batch mismatch, and quantity mismatch inline; prevents completing picking until all items are verified.
- **Acceptance Criteria:**
  - Only verified batch quantities can advance to `PACKED` queue.

### #44 `/dashboard/orders/packing` — Packing Queue
- **Status:** Proposed Addition · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` + `PackingConfirmationDrawer` (`WH-27`, `WH-28`). Orders ready for carton packing: enter carton count, weight/cold-chain flag, seal confirmation, and transition to `PACKED` (with shortcut to `Create Delivery Challan` / `Assign Delivery`).
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `PackingSummary`, `TextField` (Carton Count), `ConfirmationDialog`, `Button` (Confirm Packed).
- **GraphQL Operations:** `Query: orders(filter: { status: PICKED_OR_PACKING })`, `Mutation: packOrder(orderId: ID!, cartonCount: Int!, notes: String)`
- **Loading / Error States:** Table skeleton; duplicate-submit guard on pack confirmation.
- **Acceptance Criteria:**
  - `PACKED` orders appear immediately in `/dashboard/deliveries/assignments` and `/dashboard/challans/create`.

### #45 `/dashboard/orders/dispatched` — Dispatched Orders
- **Status:** Proposed Addition · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own)
- **Layout & Spec:** Uses `ListTemplate`. Orders currently `DISPATCHED` or `IN_TRANSIT`, showing assigned delivery staff, challan/invoice reference, and dispatch timestamp.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `StatusBadge`, `Button` (Track Delivery).
- **GraphQL Operations:** `Query: orders(filter: { status: [DISPATCHED, IN_TRANSIT] })`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Links directly to `/dashboard/deliveries/[id]` or `/dashboard/challans/[id]`.

### #46 `/dashboard/orders/completed` — Delivered Orders
- **Status:** Proposed Addition · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own)
- **Layout & Spec:** Uses `ListTemplate`. Historical `DELIVERED` orders with POD status, invoice payment status, and quick `Reorder` button for `RETAILER`.
- **UI Components:** `PageHeader`, `DateRangePicker`, `DataTable` / `RecordCard`, `StatusBadge`, `Button` (View Invoice / Reorder).
- **GraphQL Operations:** `Query: orders(filter: { status: DELIVERED })`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - `RETAILER` can one-click `Reorder` to populate cart with available SKUs from a past order.

### #47 `/dashboard/orders/cancelled` — Cancelled Orders
- **Status:** Proposed Addition · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own)
- **Layout & Spec:** Uses `ListTemplate`. Cancelled orders with cancellation reason, actor, timestamp, and confirmation that reserved stock was released.
- **UI Components:** `PageHeader`, `DateRangePicker`, `DataTable` / `RecordCard`, `StatusBadge`.
- **GraphQL Operations:** `Query: orders(filter: { status: CANCELLED })`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Clearly displays who cancelled the order and the recorded reason.

---

## 8. Delivery & Logistics Pages (Routes #48–#56)

> **Delivery Lifecycle:** `ASSIGNED → PICKED_UP → IN_TRANSIT → DELIVERED` (or `→ FAILED` with mandatory reason; retries preserve failed attempt history).

### #48 `/dashboard/deliveries` — Delivery Overview
- **Status:** Existing Core · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (and redirects/scopes `DELIVERY` to `/dashboard/deliveries/my-runs`)
- **Layout & Spec:** Uses `DashboardTemplate` / `ListTemplate` (`SA-08` / `OA-15`). KPIs: Ready for Assignment, Picked Up, In Transit, Delivered Today, Failed Attempts. Table of active delivery runs with `Assign Delivery` CTA.
- **UI Components:** `PageHeader`, `StatCard`, `DataTable` / `RecordCard`, `StatusBadge`, `AssignDeliveryDrawer`.
- **GraphQL Operations:** `Query: deliveryOverview(date: Date)`, `Query: deliveries(filter: DeliveryFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** KPI + table skeletons; empty state.
- **Acceptance Criteria:**
  - Highlights `FAILED` and unassigned `PACKED` orders in exception panel.

### #49 `/dashboard/deliveries/assignments` — Assign Delivery
- **Status:** Proposed Addition (also `Assign Delivery Drawer`) · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` + `FormTemplate` (`OA-14` / `WH-29`). Two-panel assignment: select one or more `PACKED` orders (with delivery area & carton count), select available `DELIVERY` staff, group into a delivery run/route, and confirm assignment.
- **UI Components:** `PageHeader`, `DataTable` (Packed Orders with multi-select), `Select` (Delivery Boy, Route), `ConfirmationDialog`, `Button` (Assign Run).
- **GraphQL Operations:** `Query: packedUnassignedOrders`, `Query: deliveryStaffList`, `Mutation: assignDeliveryRun(input: AssignDeliveryInput!)`
- **Loading / Error States:** Prevents assigning without selecting at least one order and a delivery staff member; duplicate-submit guard.
- **Acceptance Criteria:**
  - Assigned orders immediately appear in the selected Delivery Boy's `/dashboard/deliveries/my-runs`.

### #50 `/dashboard/deliveries/my-runs` — My Deliveries
- **Status:** Existing Core · **Phase:** 5
- **Roles:** `DELIVERY` (Primary mobile workspace — `DB-02`, `DB-04`, `DB-07`)
- **Layout & Spec:** Mobile-first `RecordCard` list grouped by status tabs: `Pending Pickup`, `In Transit`, `Completed`, `Failed`. Each card shows Shop Name, Delivery Area, Carton Count, Challan/Order Ref, and primary action (`Confirm Pickup` / `Start Transit` / `Open Stop`).
- **UI Components:** `PageHeader`, `Tabs`, `DeliveryRunCard`, `DeliveryStopCard`, `StatusBadge`, `Button` (Call Shop / Navigate / Update Status).
- **GraphQL Operations:** `Query: myDeliveryRuns(status: DeliveryStatus)`, `Mutation: confirmDeliveryPickup(deliveryId: ID!)`, `Mutation: startDeliveryTransit(deliveryId: ID!)`
- **Loading / Error States:** Card skeleton; offline banner showing cached runs + `Pending Sync` badge for offline updates.
- **Acceptance Criteria:**
  - Touch targets ≥ `44×44px`; zero horizontal overflow at `320px`.
  - Pickup confirmation (`DB-04`, `DB-05`) requires verifying carton count & challan reference.

### #51 `/dashboard/deliveries/[id]` — Delivery Details
- **Status:** Existing Core · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `DELIVERY` (assigned only), `RETAILER` (own order only — `RS-18`)
- **Layout & Spec:** Uses `DetailTemplate` (`DB-03`, `DB-08`–`DB-11`). Shop name, address, contact phone (tap-to-call), carton count, challan/invoice refs, delivery status stepper, and POD / Collection / Failed Delivery actions for `DELIVERY`.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `StatusBadge`, `Timeline`, `DeliveryStopCard`, `Button` (Confirm Arrival / Capture POD / Record Collection / Mark Failed).
- **GraphQL Operations:** `Query: delivery(id: ID!)`, `Mutation: markDeliveryArrived(deliveryId: ID!)`
- **Loading / Error States:** Detail skeleton; manual address fallback if GPS/maps unavailable; 403 if `DELIVERY` accesses unassigned run.
- **Acceptance Criteria:**
  - Cannot mark `DELIVERED` until required POD evidence is captured.

### #52 `/dashboard/deliveries/routes` — Route Management
- **Status:** Proposed Addition · **Phase:** 10
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `DELIVERY` (read-only own routes — `DB-06`)
- **Layout & Spec:** Define delivery zones/routes, stop sequence, and assigned areas; `DELIVERY` views ordered stop list with external navigation launcher (Google Maps) and manual address fallback.
- **UI Components:** `PageHeader`, `DataTable` / `DeliveryStopCard`, `Button` (Open in Maps / Reorder Stops).
- **GraphQL Operations:** `Query: deliveryRoutes`, `Mutation: upsertDeliveryRoute(input: RouteInput!)`
- **Loading / Error States:** List skeleton; never fabricates ETA when routing data is unavailable.
- **Acceptance Criteria:**
  - Location permission requested only in context with graceful manual fallback.

### #53 `/dashboard/deliveries/tracking` — Live Fleet Tracking
- **Status:** Proposed Addition · **Phase:** 10
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Map + live run list showing active `IN_TRANSIT` delivery staff, last known checkpoint/timestamp, completed vs. remaining stops, and delayed/exception alerts.
- **UI Components:** `PageHeader`, `FleetMapPanel`, `DeliveryRunCard`, `StatusBadge`, `InlineAlert` (Last synced timestamp).
- **GraphQL Operations:** `Query: activeFleetRuns` (polled or subscribed).
- **Loading / Error States:** Shows explicit "Last location update: X min ago"; degrades cleanly to stop-list view if map tiles fail.
- **Acceptance Criteria:**
  - Never claims real-time GPS unless backend location stream is active.

### #54 `/dashboard/deliveries/pod` — Proof of Delivery
- **Status:** Existing Core (also `Signature Capture Drawer` & `Camera Capture Drawer`) · **Phase:** 5
- **Roles:** `DELIVERY` (Capture — `DB-12`–`DB-14`), `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (Review)
- **Layout & Spec:** Mobile-first capture flow: verify delivered cartons against challan, capture shopkeeper digital signature (`SignaturePad` with clear/reset), capture shop stamp/delivery photo (`FileUpload`/Camera), enter receiver name, review all evidence, and submit `Confirm Delivery`.
- **UI Components:** `PageHeader`, `SignaturePad`, `ProofOfDeliveryCapture`, `TextField` (Receiver Name), `StatusBadge` (Pending Sync / Confirmed), `Button` (Confirm Delivery).
- **GraphQL Operations:** `Query: deliveryPod(deliveryId: ID!)`, `Mutation: submitProofOfDelivery(input: PodInput!)`
- **Loading / Error States:** Asks camera permission only when camera action starts; queues locally with explicit `Pending Sync` badge if offline; duplicate-submit guard.
- **Acceptance Criteria:**
  - `Confirm Delivery` remains disabled until signature (and required photo) are captured.
  - Updates order status to `DELIVERED` only after server confirmation.

### #55 `/dashboard/deliveries/failed` — Failed Deliveries
- **Status:** Proposed Addition · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `DELIVERY` (own)
- **Layout & Spec:** Uses `ListTemplate` (`DB-15`, `OA-16`). Log and review failed delivery attempts (Shop Closed, Refused by Chemist, Address Issue, Damaged in Transit) with mandatory reason, notes, photo evidence, and `Reschedule / Retry` or `Initiate Return` action.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `SideDrawer` (Record Failed Delivery), `Select` (Failure Reason), `Button` (Schedule Retry).
- **GraphQL Operations:** `Query: failedDeliveries(filter: DeliveryFilterInput, pagination: PaginationInput)`, `Mutation: markDeliveryFailed(input: FailedDeliveryInput!)`, `Mutation: retryDelivery(deliveryId: ID!)`
- **Loading / Error States:** Reason is mandatory; retry creates a new attempt without erasing original failed attempt history.
- **Acceptance Criteria:**
  - Preserves full attempt audit trail.

### #56 `/dashboard/deliveries/collections` — Delivery Collections
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `DELIVERY` (`DB-16`–`DB-19`), `OPS_ADMIN`, `SUPER_ADMIN`, `WAREHOUSE` (Reconciliation)
- **Layout & Spec:** Record Cash/UPI collections during delivery runs (with UPI reference ID & amount) and view daily `Handover Summary` for warehouse/accounts settlement.
- **UI Components:** `PageHeader`, `StatCard` (Cash Total, UPI Total, Pending Handover), `DataTable` / `RecordCard`, `SideDrawer` (Record Collection), `PaymentMethodSelector`, `CurrencyDisplay`, `Button` (Confirm Handover).
- **GraphQL Operations:** `Query: deliveryCollections(date: Date, staffId: ID)`, `Mutation: recordDeliveryCollection(input: DeliveryCollectionInput!)`, `Mutation: reconcileDriverHandover(staffId: ID!, date: Date!)`
- **Loading / Error States:** Amount and method must be visible in confirmation dialog; duplicate-submit guard.
- **Acceptance Criteria:**
  - Cash and UPI totals are separated and reconciled against delivery references.

---

## 9. Invoice, Challan & GST Pages (Routes #57–#66)

> **Statutory & Returns Rule:** Invoice totals, taxable values, SGST/CGST/IGST are server-authoritative. **Challan Returns** (pre-invoice) and **Credit Notes** (post-invoice) are visually and operationally distinct workflows.

### #57 `/dashboard/invoices` — Invoice Management
- **Status:** Existing Core · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own invoices only — `RS-20`)
- **Layout & Spec:** Uses `ListTemplate`. Search by invoice number or retailer; filter by payment state (`Unpaid`, `Partial`, `Paid`, `Overdue`) and date range. Includes `Generate Invoice` CTA and `Invoice Preview Drawer`.
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Payment Status), `DateRangePicker`, `DataTable` / `RecordCard`, `CurrencyDisplay`, `StatusBadge`, `InvoicePreviewDrawer`.
- **GraphQL Operations:** `Query: invoices(filter: InvoiceFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table/card skeleton; empty state.
- **Acceptance Criteria:**
  - `RETAILER` sees only their own finalized invoices.

### #58 `/dashboard/invoices/create` — Generate Invoice
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `FormTemplate` (`WH-33`). Select `PACKED`/`DELIVERED` order or challan; preview seller & buyer GSTIN, line items (medicine, batch, expiry, qty, free qty, HSN, MRP, trade rate, trade discount, SGST/CGST), taxable value, and grand total; finalize statutory GST invoice.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `Combobox` (Order/Challan), `GSTBreakdown`, `DataTable`, `ConfirmationDialog`, `Button` (Finalize GST Invoice).
- **GraphQL Operations:** `Query: invoiceDraftFromOrder(orderId: ID!)`, `Mutation: generateGstInvoice(orderId: ID!)`
- **Loading / Error States:** Prevents double-invoicing an already invoiced order; server calculates all GST slabs and rounding.
- **Acceptance Criteria:**
  - Finalizing an invoice posts a debit entry to the retailer's ledger.

### #59 `/dashboard/invoices/[id]` — Invoice Details
- **Status:** Existing Core · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own — `RS-21`)
- **Layout & Spec:** Uses `DetailTemplate` (`WH-34`). Complete statutory GST invoice view: Seller/Buyer GSTIN & Drug Licence, line items with batch/expiry/HSN/rate/MRP/discount/SGST/CGST, payment allocation history, and actions (`Print / PDF`, `Record Payment`, `Create Credit Note`).
- **UI Components:** `Breadcrumbs`, `PageHeader`, `InvoicePreview`, `GSTBreakdown`, `DataTable`, `StatusBadge`, `Button` (Print / PDF / Record Payment).
- **GraphQL Operations:** `Query: invoice(id: ID!)`
- **Loading / Error States:** Detail skeleton; 404/403 guard.
- **Acceptance Criteria:**
  - All currency figures use INR formatting with tabular numerals.

### #60 `/dashboard/invoices/[id]/print` — Invoice Print
- **Status:** Existing Core · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own — `RS-22`)
- **Layout & Spec:** Clean A4 print-optimized statutory GST invoice layout (`WH-35`) with print stylesheet (`@media print`) and PDF view/download trigger.
- **UI Components:** `DocumentPreview`, `InvoicePreview` (A4 layout), `Button` (Print / Download PDF / Back).
- **GraphQL Operations:** `Query: invoice(id: ID!)`
- **Loading / Error States:** Print skeleton; handles multi-page invoice line pagination cleanly.
- **Acceptance Criteria:**
  - Includes all mandatory GST fields (Seller/Buyer GSTIN, HSN summary, SGST/CGST, Batch & Expiry, Authorised Signatory).

### #61 `/dashboard/challans` — Delivery Challans
- **Status:** Existing Core · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate`. All dispatch challans with challan number, order ref, retailer, carton count, transporter/delivery boy, status (`Issued`, `In Transit`, `Delivered`, `Returned`, `Invoiced`), and `Create Challan Drawer`.
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Status), `DataTable` / `RecordCard`, `StatusBadge`, `CreateChallanDrawer`.
- **GraphQL Operations:** `Query: challans(filter: ChallanFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Clearly indicates whether a challan has been converted to a GST invoice.

### #62 `/dashboard/challans/create` — Create Challan
- **Status:** Proposed Addition (also `Create Challan Drawer`) · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `FormTemplate` (`WH-30`). Select `PACKED` order, verify carton count, transporter/delivery personnel, batch breakdown, and issue delivery challan.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `Combobox` (Packed Order), `TextField` (Transporter, Vehicle/Cartons), `DataTable` (Batch Breakdown), `Button` (Issue Challan).
- **GraphQL Operations:** `Mutation: createDeliveryChallan(input: CreateChallanInput!)`
- **Loading / Error States:** Duplicate-submit guard; validates order is in `PACKED` state.
- **Acceptance Criteria:**
  - Generates printable challan immediately upon creation.

### #63 `/dashboard/challans/[id]` — Challan Details
- **Status:** Proposed Addition · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `DELIVERY` (assigned), `RETAILER` (own)
- **Layout & Spec:** Uses `DetailTemplate` (`WH-31`). `DeliveryChallanPreview` showing destination, cartons, transporter, batch-level items, print action, and `Challan Return` / `Generate Invoice` shortcuts.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `DeliveryChallanPreview`, `StatusBadge`, `Button` (Print / Challan Return / Generate Invoice).
- **GraphQL Operations:** `Query: challan(id: ID!)`
- **Loading / Error States:** Detail skeleton; 404/403 guard.
- **Acceptance Criteria:**
  - Batch numbers and expiries match the FEFO-allocated picking records.

### #64 `/dashboard/challans/returns` — Challan Returns
- **Status:** Proposed Addition (also `Challan Return Drawer`) · **Phase:** 5
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `ListTemplate` + `FormTemplate` (`WH-32`). Pre-invoice return workflow: select non-invoiced challan, specify returned item/batch quantities and reason, confirm stock reconciliation back to warehouse (or quarantine if damaged).
- **UI Components:** `PageHeader`, `InlineAlert` ("Pre-Invoice Challan Return — No GST Credit Note Issued"), `DataTable`, `ChallanReturnDrawer`, `ReturnReasonSelector`, `ConfirmationDialog`.
- **GraphQL Operations:** `Query: challanReturns(pagination: PaginationInput)`, `Mutation: recordChallanReturn(input: ChallanReturnInput!)`
- **Loading / Error States:** Blocks selection of challans that are already invoiced (directs user to Credit Notes instead).
- **Acceptance Criteria:**
  - Visually distinct from post-invoice Credit Notes; updates stock without creating a GST credit note.

### #65 `/dashboard/credit-notes` — Credit Notes
- **Status:** Proposed Addition (also `Credit Note Drawer`) · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (read-only own)
- **Layout & Spec:** Uses `ListTemplate` (`WH-36`, `WH-37`). Post-invoice sales returns with GST reversal. Lists credit note number, linked invoice, retailer, return reason, GST reversed, total credit amount, and `Create Credit Note` action.
- **UI Components:** `PageHeader`, `InlineAlert` ("Post-Invoice Sales Return & GST Reversal"), `DataTable` / `RecordCard`, `CreditNoteDrawer`, `CurrencyDisplay`.
- **GraphQL Operations:** `Query: creditNotes(filter: CreditNoteFilterInput, pagination: PaginationInput)`, `Mutation: createCreditNote(input: CreditNoteInput!)`
- **Loading / Error States:** Validates returned quantity per batch does not exceed invoiced quantity; confirmation modal shows ledger credit impact.
- **Acceptance Criteria:**
  - Issuing a credit note reverses SGST/CGST proportionally and credits the retailer's ledger.

### #66 `/dashboard/credit-notes/[id]` — Credit Note Details
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own)
- **Layout & Spec:** Uses `DetailTemplate`. Full credit note breakdown: original invoice reference, returned items & batches, tax reversal (`SGST`/`CGST`), ledger credit entry, and printable PDF view.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `GSTBreakdown`, `DataTable`, `Button` (Print Credit Note).
- **GraphQL Operations:** `Query: creditNote(id: ID!)`
- **Loading / Error States:** Detail skeleton; 404/403 guard.
- **Acceptance Criteria:**
  - Links cleanly back to the original `/dashboard/invoices/[id]` and retailer ledger.

---

## 10. Retailer & Chemist Management Pages (Routes #67–#73)

### #67 `/dashboard/shopkeepers` — Pharmacy Directory
- **Status:** Existing Core · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (read-only/order context)
- **Layout & Spec:** Uses `ListTemplate` (`SA-09` / `OA-05`). Searchable directory of registered retail chemists. Filter by KYC status (`Pending`, `Verified`, `Rejected`), credit status (`Healthy`, `Near Limit`, `Overdue`), delivery area, and account status (`Active`, `Suspended`).
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (KYC Status, Area, Account Status), `DataTable` / `RecordCard`, `StatusBadge`, `CreditLimitMeter`, `RetailerProfileDrawer`, `Button` (Add Pharmacy).
- **GraphQL Operations:** `Query: shopkeepers(filter: ShopkeeperFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table/card skeleton; empty state with `Add Pharmacy` CTA.
- **Acceptance Criteria:**
  - Displays shop name, owner, contact, GSTIN/KYC badge, credit limit, and outstanding balance.

### #68 `/dashboard/shopkeepers/[id]` — Pharmacy Profile
- **Status:** Existing Core (also `Retailer Profile Drawer`) · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (summary), `RETAILER` (own profile via `/dashboard/profile` or scoped view)
- **Layout & Spec:** Uses `DetailTemplate` (`SA-10` / `OA-08`). Complete retailer profile: Shop name, owner name, contact number, shop address & delivery area, GSTIN, Drug Licence number, approved credit limit, outstanding balance, total purchases, total payments, account status, and tabs for `Orders`, `Ledger`, `KYC Documents`, and `Statements`.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `StatCard`, `CreditLimitMeter`, `Tabs`, `DataTable`, `CreditLimitDrawer`, `Button` (Edit / Adjust Credit / Record Payment).
- **GraphQL Operations:** `Query: shopkeeper(id: ID!)`, `Query: shopkeeperOrders(id: ID!)`, `Query: shopkeeperLedger(id: ID!)`
- **Loading / Error States:** Detail skeleton; 404/403 guard.
- **Acceptance Criteria:**
  - All 11 required retailer profile fields are visible and accurately formatted.

### #69 `/dashboard/shopkeepers/create` — Add Pharmacy
- **Status:** Proposed Addition · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Uses `FormTemplate` (`OA-06`). Admin onboarding form for a new chemist: Shop name, owner name, phone, email, address, delivery area, GSTIN, Drug Licence number & expiry, initial credit limit, and KYC document upload.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `TextField`, `DatePicker` (Licence Expiry), `FileUpload`, `CurrencyDisplay`, `Button` (Create Pharmacy).
- **GraphQL Operations:** `Mutation: createShopkeeper(input: CreateShopkeeperInput!)`
- **Loading / Error States:** Inline validation for phone, GSTIN, and Drug Licence; duplicate phone/GSTIN warning; preserves form on error.
- **Acceptance Criteria:**
  - Sends account activation/credentials according to auth policy upon creation.

### #70 `/dashboard/shopkeepers/verification` — KYC Verification
- **Status:** Proposed Addition · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Uses `ListTemplate` + Review Drawer (`OA-07`). Queue of pharmacies awaiting GSTIN and Drug Licence verification. Side-by-side document viewer, checklist (GSTIN valid, Drug Licence valid & unexpired, Shop address verified), and `Approve` / `Reject with Reason` actions.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `SideDrawer` (KYC Review), `DocumentPreview`, `Checkbox` (Verification Checklist), `ConfirmationDialog`, `Button` (Approve / Reject).
- **GraphQL Operations:** `Query: pendingKycShopkeepers`, `Mutation: verifyShopkeeperKyc(shopkeeperId: ID!, approved: Boolean!, notes: String)`
- **Loading / Error States:** Reject requires a clear reason shown to the retailer; duplicate-submit guard.
- **Acceptance Criteria:**
  - Approved retailers transition to `Verified` and can place wholesale orders up to their credit limit.

### #71 `/dashboard/shopkeepers/credit-limits` — Credit Limit Management
- **Status:** Proposed Addition (also `Credit Limit Drawer`) · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Uses `ListTemplate` (`OA-09`). Monitor all pharmacies' credit ceilings, current utilization (`CreditLimitMeter`), overdue aging, and adjust credit limits with mandatory reason & audit trail.
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Utilization: Near Limit / Exceeded), `DataTable` / `RecordCard`, `CreditLimitMeter`, `CreditLimitDrawer`, `ConfirmationDialog`.
- **GraphQL Operations:** `Query: shopkeeperCreditOverview(filter: CreditFilterInput)`, `Mutation: updateShopkeeperCreditLimit(shopkeeperId: ID!, newLimit: Float!, reason: String!)`
- **Loading / Error States:** Confirmation modal displays old limit, new limit, current outstanding, and resulting headroom; server enforces authority.
- **Acceptance Criteria:**
  - Credit limit changes are logged in `/dashboard/audit-logs` and visible in `RS-25` history.

### #72 `/dashboard/shopkeepers/transactions` — Retailer Transactions
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Uses `ListTemplate`. Cross-retailer financial transaction feed (Invoices, Payments, Advances, Credit Notes) filterable by retailer, transaction type, and date range.
- **UI Components:** `PageHeader`, `Combobox` (Retailer), `Select` (Type), `DateRangePicker`, `DataTable` / `RecordCard`, `CurrencyDisplay`.
- **GraphQL Operations:** `Query: retailerTransactions(filter: TransactionFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Every row links to its source Invoice, Payment Receipt, or Credit Note.

### #73 `/dashboard/shopkeepers/statements` — Account Statements
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `RETAILER` (own statement only — `RS-27`)
- **Layout & Spec:** Select retailer (pre-bound for `RETAILER`) and date range to generate an opening-balance-to-closing-balance account statement with printable/PDF export.
- **UI Components:** `PageHeader`, `Combobox` (Retailer), `DateRangePicker`, `StatCard` (Opening, Debits, Credits, Closing), `DataTable`, `Button` (Print / Export Statement).
- **GraphQL Operations:** `Query: shopkeeperStatement(shopkeeperId: ID!, dateRange: DateRangeInput!)`
- **Loading / Error States:** Statement skeleton; empty state if no transactions in period (still shows opening/closing balance).
- **Acceptance Criteria:**
  - `Opening Balance + Debits - Credits === Closing Balance` verified by server.

---

## 11. Payment & Accounting Pages (Routes #74–#82)

### #74 `/dashboard/payments` — Payment Overview
- **Status:** Existing Core · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own payment history — `RS-23`)
- **Layout & Spec:** Uses `ListTemplate` (`OA-20`). All recorded payments with payment reference, retailer, date, method (`Cash`, `UPI`, `Cheque`, `Bank Transfer`), amount, allocation status, and `Record Payment` CTA.
- **UI Components:** `PageHeader`, `StatCard` (Today's Collections, Cash, UPI/Bank), `SearchInput`, `Select` (Method), `DateRangePicker`, `DataTable` / `RecordCard`, `CurrencyDisplay`.
- **GraphQL Operations:** `Query: payments(filter: PaymentFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table/card skeleton; empty state.
- **Acceptance Criteria:**
  - `RETAILER` sees only their own payment records and receipts.

### #75 `/dashboard/payments/collect` — Record Payment
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Uses `FormTemplate` (`WH-39`). Select retailer, view current outstanding & unallocated invoices, enter payment amount, select method (`Cash`, `UPI`, `Cheque`, `Bank Transfer`), enter method-specific reference (UPI UTR / Cheque No. / Bank Ref), review balance impact, and confirm.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `Combobox` (Retailer), `CurrencyDisplay` (Outstanding & Impact), `PaymentMethodSelector`, `TextField` (Reference/Notes), `DataTable` (Invoice Allocation), `ConfirmationDialog`, `Button`.
- **GraphQL Operations:** `Query: shopkeeperUnpaidInvoices(shopkeeperId: ID!)`, `Mutation: recordPayment(input: RecordPaymentInput!)`
- **Loading / Error States:** Validates positive amount and required reference for UPI/Cheque/Bank; duplicate-submit guard; generates receipt on server confirmation.
- **Acceptance Criteria:**
  - Ledger and invoice paid status update immediately upon server confirmation.

### #76 `/dashboard/payments/advances` — Advance Payments
- **Status:** Existing Core (also `Advance Payment Drawer`) · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (read-only own)
- **Layout & Spec:** Uses `ListTemplate` + `AdvancePaymentDrawer` (`WH-38`). Track and record advance payments received from chemists prior to invoicing, showing unadjusted advance balance available for future invoice settlement.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `AdvancePaymentDrawer`, `CurrencyDisplay`, `StatusBadge` (Unadjusted / Partially Used / Settled).
- **GraphQL Operations:** `Query: advancePayments(filter: AdvanceFilterInput, pagination: PaginationInput)`, `Mutation: recordAdvancePayment(input: AdvancePaymentInput!)`
- **Loading / Error States:** Table skeleton; duplicate-submit guard on drawer submit.
- **Acceptance Criteria:**
  - Advance payment posts a credit entry to the retailer's ledger with a downloadable receipt.

### #77 `/dashboard/payments/receipts` — Payment Receipts
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`, `RETAILER` (own)
- **Layout & Spec:** Uses `ListTemplate` + `DocumentPreview`. Searchable archive of issued payment receipts with one-click `PaymentReceipt` modal/print view.
- **UI Components:** `PageHeader`, `SearchInput`, `DateRangePicker`, `DataTable` / `RecordCard`, `PaymentReceipt`, `Button` (Print Receipt).
- **GraphQL Operations:** `Query: paymentReceipts(filter: ReceiptFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Receipt displays receipt number, retailer name, GSTIN, amount in figures/words, method, reference, and received-by actor.

### #78 `/dashboard/ledger` — General Ledger
- **Status:** Existing Core · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN` (and `RETAILER` redirected/scoped to own ledger `RS-26`)
- **Layout & Spec:** Uses `ListTemplate` (`SA-17`). Chronological double-entry style ledger across accounts: date, voucher/reference, account/retailer, entry type (`Invoice Debit`, `Payment Credit`, `Advance`, `Credit Note`), debit, credit, and running balance.
- **UI Components:** `PageHeader`, `SearchInput`, `DateRangePicker`, `Select` (Entry Type), `DataTable`, `LedgerEntryRow`, `CurrencyDisplay`.
- **GraphQL Operations:** `Query: generalLedger(filter: LedgerFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Debits and credits are right-aligned in tabular numerals with clear `Dr` / `Cr` indicators.

### #79 `/dashboard/ledger/[shopkeeperId]` — Retailer Ledger
- **Status:** Existing Core · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (`WH-40`), `RETAILER` (own `shopkeeperId` only — `RS-26`)
- **Layout & Spec:** Uses `DetailTemplate` (`WH-40` / `RS-26`). Retailer header with credit limit, current outstanding, unadjusted advances, and full chronological `LedgerEntryRow` list (Invoices, Payments, Advances, Credit Notes) with running balance.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `StatCard`, `CreditLimitMeter`, `DateRangePicker`, `DataTable`, `LedgerEntryRow`, `Button` (Record Payment / Export Statement).
- **GraphQL Operations:** `Query: shopkeeperLedger(shopkeeperId: ID!, dateRange: DateRangeInput, pagination: PaginationInput)`
- **Loading / Error States:** Ledger skeleton; 403 if `RETAILER` requests another `shopkeeperId`.
- **Acceptance Criteria:**
  - Running balance is server-computed and matches the retailer's `Outstanding Balance` KPI.

### #80 `/dashboard/ledger/reconciliation` — Payment Reconciliation
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Match unallocated payments/advances and delivery boy cash/UPI handovers against open GST invoices.
- **UI Components:** `PageHeader`, `Combobox` (Retailer), `DataTable` (Unallocated Payments vs Open Invoices), `Button` (Reconcile Selected), `ConfirmationDialog`.
- **GraphQL Operations:** `Query: unreconciledPayments(shopkeeperId: ID)`, `Mutation: reconcilePaymentToInvoices(paymentId: ID!, allocations: [InvoiceAllocationInput!]!)`
- **Loading / Error States:** Validates total allocated amount does not exceed payment/advance available balance; confirmation modal before committing.
- **Acceptance Criteria:**
  - Reconciled invoices automatically update to `Paid` or `Partial` status.

### #81 `/dashboard/accounts/receivables` — Accounts Receivable
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Uses `DashboardTemplate` / `ListTemplate` (`SA-16`, `OA-10`). Aging analysis (`0–15d`, `16–30d`, `31–60d`, `60+d`) of outstanding retailer balances, total receivables KPI, overdue alerts, and quick `Record Payment` / `Send Reminder` actions.
- **UI Components:** `PageHeader`, `StatCard` (Total Receivable, Overdue), `Tabs` (Aging Buckets), `DataTable` / `RecordCard`, `CurrencyDisplay`, `StatusBadge`.
- **GraphQL Operations:** `Query: accountsReceivableAging(bucket: AgingBucket, pagination: PaginationInput)`
- **Loading / Error States:** KPI + table skeletons; empty state ("No overdue balances").
- **Acceptance Criteria:**
  - Aging buckets sum accurately to total outstanding receivables.

### #82 `/dashboard/accounts/payables` — Accounts Payable
- **Status:** Proposed Addition · **Phase:** 6
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Uses `ListTemplate`. Track unpaid and partially paid supplier purchase invoices, due dates, aging, and record supplier settlements.
- **UI Components:** `PageHeader`, `StatCard` (Total Payable, Overdue), `DataTable` / `RecordCard`, `SideDrawer` (Record Supplier Payment), `CurrencyDisplay`.
- **GraphQL Operations:** `Query: accountsPayable(filter: PayableFilterInput, pagination: PaginationInput)`, `Mutation: recordSupplierPayment(input: SupplierPaymentInput!)`
- **Loading / Error States:** Table skeleton; duplicate-submit guard on payment recording.
- **Acceptance Criteria:**
  - Never visible to `RETAILER`, `DELIVERY`, or `WAREHOUSE`.

---

## 12. Reports & Analytics Pages (Routes #83–#92)

> **Reporting Standard:** All report routes support `DateRangePicker`, tabular numerals, accessible chart summaries (`ChartCard`), and server-generated CSV/PDF export where authorized.

### #83 `/dashboard/reports` — Reports Overview
- **Status:** Existing Core · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Hub page (`DashboardTemplate`) displaying high-level business performance cards and categorized directory links to all 9 specialized report routes (`#84`–`#92`).
- **UI Components:** `PageHeader`, `DateRangePicker`, `StatCard`, `ReportDirectoryGrid`, `ChartCard`.
- **GraphQL Operations:** `Query: reportsOverview(dateRange: DateRangeInput!)`
- **Loading / Error States:** Card skeletons; partial failure isolation.
- **Acceptance Criteria:**
  - Each report card states its purpose and links directly to its dedicated route.

### #84 `/dashboard/reports/sales` — Sales Reports
- **Status:** Existing Core · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Daily/monthly sales trend (`SA-03` / `OA-21`), gross vs. net sales (after credit notes), order count, average order value, and breakdown by retailer/category/area.
- **UI Components:** `PageHeader`, `DateRangePicker`, `Select` (Group By: Day/Month/Retailer), `StatCard`, `ChartCard`, `DataTable`, `Button` (Export).
- **GraphQL Operations:** `Query: salesReport(dateRange: DateRangeInput!, groupBy: SalesGroupBy!)`
- **Loading / Error States:** Chart + table skeletons; empty state for period with zero sales.
- **Acceptance Criteria:**
  - Export matches the currently filtered date range and grouping.

### #85 `/dashboard/reports/purchases` — Purchase Reports
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Supplier-wise purchase volume, inward batch counts, free quantity received, and purchase returns summary.
- **UI Components:** `PageHeader`, `DateRangePicker`, `StatCard`, `ChartCard`, `DataTable`, `Button` (Export).
- **GraphQL Operations:** `Query: purchaseAnalyticsReport(dateRange: DateRangeInput!)`
- **Loading / Error States:** Chart + table skeletons; empty state.
- **Acceptance Criteria:**
  - Separates billed quantity from free quantity in supplier totals.

### #86 `/dashboard/reports/products` — Product Performance
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Best-selling SKUs, slow-moving/dead stock SKUs, revenue contribution, and return-rate leaders.
- **UI Components:** `PageHeader`, `DateRangePicker`, `Tabs` (Top Selling / Slow Moving), `DataTable`, `CurrencyDisplay`, `Button` (Export).
- **GraphQL Operations:** `Query: productPerformanceReport(dateRange: DateRangeInput!, mode: ProductReportMode!)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Slow-moving tab highlights days since last sale and current stock at risk of expiry.

### #87 `/dashboard/reports/inventory` — Inventory Reports
- **Status:** Existing Core · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (without cost valuation if restricted)
- **Layout & Spec:** Stock valuation at purchase & trade value, opening/inward/outward/closing movement summary, and category-wise stock distribution.
- **UI Components:** `PageHeader`, `DateRangePicker`, `StatCard`, `ChartCard`, `DataTable`, `Button` (Export).
- **GraphQL Operations:** `Query: inventoryValuationReport(dateRange: DateRangeInput)`
- **Loading / Error States:** Chart + table skeletons.
- **Acceptance Criteria:**
  - Valuation totals reconcile with active batch quantities.

### #88 `/dashboard/reports/expiry` — Expiry Reports
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Expiry risk report across 30/60/90-day buckets and already-expired/quarantined stock value loss.
- **UI Components:** `PageHeader`, `Select` (Expiry Window), `StatCard`, `ExpiryRiskBadge`, `DataTable`, `Button` (Export).
- **GraphQL Operations:** `Query: expiryReport(windowDays: Int!)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Ranks highest value at-risk batches first.

### #89 `/dashboard/reports/retailers` — Retailer Reports
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Pharmacy-wise purchase volume, order frequency, average payment cycle (DSO), credit utilization, and return rate.
- **UI Components:** `PageHeader`, `DateRangePicker`, `DataTable`, `CreditLimitMeter`, `CurrencyDisplay`, `Button` (Export).
- **GraphQL Operations:** `Query: retailerPerformanceReport(dateRange: DateRangeInput!)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Clicking a retailer row navigates to `/dashboard/shopkeepers/[id]`.

### #90 `/dashboard/reports/delivery` — Delivery Reports
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Delivery staff performance, on-time vs. delayed completions, failed delivery reasons breakdown, and cash/UPI collection totals per driver.
- **UI Components:** `PageHeader`, `DateRangePicker`, `StatCard`, `ChartCard`, `DataTable`, `Button` (Export).
- **GraphQL Operations:** `Query: deliveryPerformanceReport(dateRange: DateRangeInput!)`
- **Loading / Error States:** Chart + table skeletons; empty state.
- **Acceptance Criteria:**
  - Failed deliveries are categorized by reason code.

### #91 `/dashboard/reports/financial` — Financial Reports
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Revenue vs. collections, gross margin summary (`SUPER_ADMIN`), outstanding receivables, payables, and cash/UPI/bank inflow breakdown.
- **UI Components:** `PageHeader`, `DateRangePicker`, `StatCard`, `ChartCard`, `DataTable`, `CurrencyDisplay`, `Button` (Export).
- **GraphQL Operations:** `Query: financialSummaryReport(dateRange: DateRangeInput!)`
- **Loading / Error States:** Chart + table skeletons.
- **Acceptance Criteria:**
  - Margin/cost figures are omitted for roles lacking cost-view permission.

### #92 `/dashboard/reports/gst` — GST Reports
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Statutory tax report (`SA-18` / `OA-24`) for GSTR-1 preparation: B2B invoice summary, Credit Note adjustments, HSN-wise taxable value, SGST, CGST, IGST, and JSON/CSV export.
- **UI Components:** `PageHeader`, `DateRangePicker` (Tax Period / Month), `Tabs` (B2B Invoices / Credit Notes / HSN Summary), `GSTBreakdown`, `DataTable`, `Button` (Export GSTR-1).
- **GraphQL Operations:** `Query: gstReport(period: TaxPeriodInput!)`
- **Loading / Error States:** Table skeleton; validates tax period selection.
- **Acceptance Criteria:**
  - HSN summary totals match the sum of finalized B2B invoices minus credit notes for the period.

---

## 13. User & Staff Management Pages (Routes #93–#100)

> **Hierarchy Rule:** `SUPER_ADMIN` has full authority. `OPS_ADMIN` can manage all roles **except** `SUPER_ADMIN` (cannot view/create/assign/modify Super Admin accounts).

### #93 `/dashboard/users` — User Directory
- **Status:** Existing Core · **Phase:** 1
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN` (excluding `SUPER_ADMIN` accounts)
- **Layout & Spec:** Uses `ListTemplate` (`SA-11` / `OA-11`). Search by name, email, or phone; filter by role, branch, and account status (`Active`, `Pending`, `Suspended`). Includes `Create User` CTA (`User Creation Drawer`).
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Role, Status), `DataTable` / `RecordCard`, `RoleBadge`, `StatusBadge`, `UserCreationDrawer`.
- **GraphQL Operations:** `Query: users(filter: UserFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table/card skeleton; empty state.
- **Acceptance Criteria:**
  - `OPS_ADMIN` never sees `SUPER_ADMIN` role in filter options or row actions.

### #94 `/dashboard/users/create` — Create User
- **Status:** Proposed Addition (also `User Creation Drawer`) · **Phase:** 1
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN` (restricted from `SUPER_ADMIN` role)
- **Layout & Spec:** Uses `FormTemplate` (`SA-13` / `OA-12`). Full name, phone, email, role selector, branch assignment, and invitation/activation method.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `TextField`, `Select` (Role, Branch), `Button` (Create & Invite).
- **GraphQL Operations:** `Mutation: createUser(input: CreateUserInput!)`
- **Loading / Error States:** Duplicate phone/email validation; server rejects `OPS_ADMIN` attempting to pass `SUPER_ADMIN`.
- **Acceptance Criteria:**
  - `SUPER_ADMIN` option is absent from `OPS_ADMIN`'s role dropdown and rejected by server RBAC.

### #95 `/dashboard/users/[id]` — User Details
- **Status:** Proposed Addition · **Phase:** 1
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN` (non-Super-Admin users only)
- **Layout & Spec:** Uses `DetailTemplate` (`SA-12`). User identity, `RoleBadge`, effective permissions summary, branch assignment, active status toggle, and recent activity timeline.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `RoleBadge`, `StatusBadge`, `Timeline`, `RoleAssignmentDrawer`, `ConfirmationDialog` (Suspend/Activate).
- **GraphQL Operations:** `Query: user(id: ID!)`, `Mutation: toggleUserStatus(id: ID!, active: Boolean!)`
- **Loading / Error States:** Detail skeleton; prevents user from suspending their own active `SUPER_ADMIN` session.
- **Acceptance Criteria:**
  - Suspending a user immediately revokes active sessions on the server.

### #96 `/dashboard/users/[id]/edit` — Edit User
- **Status:** Proposed Addition · **Phase:** 1
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN` (non-Super-Admin users only)
- **Layout & Spec:** Uses `FormTemplate`. Edit user profile fields, branch, and role assignment (`Role Assignment Drawer` inline).
- **UI Components:** `Breadcrumbs`, `PageHeader`, `TextField`, `Select` (Role, Branch), `ConfirmationDialog`, `Button` (Save Changes).
- **GraphQL Operations:** `Query: user(id: ID!)`, `Mutation: updateUser(id: ID!, input: UpdateUserInput!)`
- **Loading / Error States:** Preserves edits on error; confirms role changes before saving.
- **Acceptance Criteria:**
  - Role change updates audit logs and effective permissions immediately.

### #97 `/dashboard/roles` — Role Management
- **Status:** Proposed Addition · **Phase:** 1
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN` (read-only for non-Super-Admin roles)
- **Layout & Spec:** Overview of the five-role hierarchy (`SA-14`), user counts per role, role scope summary, and link to permission matrix.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `RoleBadge`, `Button` (Inspect Permissions).
- **GraphQL Operations:** `Query: rolesOverview`
- **Loading / Error States:** Table skeleton.
- **Acceptance Criteria:**
  - Clearly documents the 5-role hierarchy and non-escalation rules.

### #98 `/dashboard/permissions` — Permission Management
- **Status:** Proposed Addition · **Phase:** 1
- **Roles:** `SUPER_ADMIN` (manage), `OPS_ADMIN` (read-only view of operational roles)
- **Layout & Spec:** Interactive `PermissionMatrix` (`SA-15`) grouped by module (Products, Inventory, Orders, Deliveries, Invoices, Payments, Shopkeepers, Users, System) and action (`View`, `Create`, `Edit`, `Approve`, `Delete/Cancel`).
- **UI Components:** `PageHeader`, `PermissionMatrix`, `Checkbox`, `ConfirmationDialog`, `Button` (Save Policy).
- **GraphQL Operations:** `Query: permissionMatrix`, `Mutation: updateRolePermissions(role: RoleCode!, permissions: [PermissionInput!]!)`
- **Loading / Error States:** Matrix skeleton; confirmation required before modifying permissions; `SUPER_ADMIN` core permissions locked against accidental lockout.
- **Acceptance Criteria:**
  - Server enforces updated permissions on subsequent GraphQL requests.

### #99 `/dashboard/staff` — Staff Directory
- **Status:** Proposed Addition · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (view delivery/warehouse colleagues)
- **Layout & Spec:** Operational directory (`OA-11`) focused on `WAREHOUSE` and `DELIVERY` staff: branch, shift/availability status, active assigned orders/deliveries count, and contact details.
- **UI Components:** `PageHeader`, `SearchInput`, `Tabs` (All / Warehouse / Delivery), `DataTable` / `RecordCard`, `StatusBadge`.
- **GraphQL Operations:** `Query: operationalStaff(filter: StaffFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table/card skeleton; empty state.
- **Acceptance Criteria:**
  - Shows current workload (e.g., active delivery runs) to assist assignment.

### #100 `/dashboard/staff/[id]` — Staff Details
- **Status:** Proposed Addition · **Phase:** 4
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Operational profile (`OA-13`) for a warehouse or delivery staff member: contact, branch, assigned deliveries/picking tasks, collection handover history, and performance summary.
- **UI Components:** `Breadcrumbs`, `PageHeader`, `StatCard`, `Tabs` (Overview, Assignments, Collections, Activity), `DataTable`.
- **GraphQL Operations:** `Query: staffMember(id: ID!)`
- **Loading / Error States:** Detail skeleton; 404 guard.
- **Acceptance Criteria:**
  - Links directly to assigned delivery runs or warehouse tasks.

---

## 14. System Administration Pages (Routes #101–#110)

> **Governance Note:** Routes `#102`–`#110` are production administration additions restricted strictly to `SUPER_ADMIN`.

### #101 `/dashboard/audit-logs` — Audit Logs
- **Status:** Proposed Addition · **Phase:** 7
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN` (scoped to operational modules)
- **Layout & Spec:** Uses `ListTemplate` (`SA-19`). Immutable security & operational audit trail: timestamp, actor + role, action (`CREATE`, `UPDATE`, `DELETE`, `APPROVE`, `LOGIN_FAILED`, `PERMISSION_CHANGE`), entity type & ID, IP/device metadata, and expandable before/after JSON diff (authorized fields only).
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Action, Entity), `DateRangePicker`, `DataTable`, `SideDrawer` (Diff Inspector), `Pagination`.
- **GraphQL Operations:** `Query: auditLogs(filter: AuditFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state; never exposes password hashes or tokens in diff.
- **Acceptance Criteria:**
  - Every stock adjustment, credit limit change, KYC decision, and role change appears in audit logs.

### #102 `/dashboard/system/settings` — System Configuration
- **Status:** Proposed Addition · **Phase:** 8
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** Global business profile (`SA-20`): Company legal name, wholesale GSTIN, registered Drug Licence numbers, default invoice prefix/numbering, default credit terms, and operational toggles (e.g., require OTP verification, strict credit block).
- **UI Components:** `PageHeader`, `Tabs` (Company Profile, Order & Credit Rules, Invoice Defaults), `TextField`, `Switch`, `ConfirmationDialog`, `Button`.
- **GraphQL Operations:** `Query: systemSettings`, `Mutation: updateSystemSettings(input: SystemSettingsInput!)`
- **Loading / Error States:** Form skeleton; confirmation required for invoice numbering or credit-block policy changes.
- **Acceptance Criteria:**
  - Changes apply consistently across invoice headers and order validation.

### #103 `/dashboard/system/branches` — Warehouse/Branch Management
- **Status:** Proposed Addition · **Phase:** 10
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** Manage multiple warehouse/distribution branches (`SA-21`): branch code, address, state/GSTIN, Drug Licence, manager, and active/inactive status.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `SideDrawer` (Add/Edit Branch), `StatusBadge`.
- **GraphQL Operations:** `Query: branches`, `Mutation: upsertBranch(input: BranchInput!)`
- **Loading / Error States:** Table skeleton; prevents deactivating a branch with active open orders.
- **Acceptance Criteria:**
  - Active branches populate the workspace/branch switcher in the `AppShell`.

### #104 `/dashboard/system/tax-settings` — Tax Configuration
- **Status:** Proposed Addition · **Phase:** 8
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** Configure GST slabs (`0%`, `5%`, `12%`, `18%`, `28%`), intra-state (`CGST+SGST`) vs. inter-state (`IGST`) rules based on branch state code, and default HSN mappings (`SA-22`).
- **UI Components:** `PageHeader`, `DataTable`, `SideDrawer` (Edit Tax Rule), `ConfirmationDialog`.
- **GraphQL Operations:** `Query: taxConfiguration`, `Mutation: updateTaxConfiguration(input: TaxConfigInput!)`
- **Loading / Error States:** Form skeleton; confirmation dialog warns that changes affect future invoices only (historical invoices remain immutable).
- **Acceptance Criteria:**
  - State code mismatch between seller branch and buyer GSTIN automatically selects `IGST` on invoices.

### #105 `/dashboard/system/notifications` — Notification Configuration
- **Status:** Proposed Addition · **Phase:** 8
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** Configure system-wide event triggers and delivery channels (`In-App`, `Email`, `SMS`, `Push`, `WhatsApp`) per role (`SA-23`) for events like new order, low stock, expiry alert, and overdue payment.
- **UI Components:** `PageHeader`, `DataTable` (Event × Channel matrix), `Switch`, `Button` (Save Preferences).
- **GraphQL Operations:** `Query: notificationConfig`, `Mutation: updateNotificationConfig(input: NotificationConfigInput!)`
- **Loading / Error States:** Matrix skeleton; channel toggles disable gracefully if provider integration is unconfigured.
- **Acceptance Criteria:**
  - Clearly indicates when an external channel (SMS/WhatsApp) is not yet connected.

### #106 `/dashboard/system/integrations` — Integrations
- **Status:** Proposed Addition · **Phase:** 9
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** Manage external integrations (`SA-24`): Tally ERP accounting sync, WhatsApp Business API, Payment Gateway / UPI verification, and SMS provider. Shows connection status, last sync timestamp, and test-connection action.
- **UI Components:** `PageHeader`, `IntegrationCard` grid, `StatusBadge` (Connected / Disconnected / Error), `SideDrawer` (Configure Credentials), `Button` (Test Connection).
- **GraphQL Operations:** `Query: integrations`, `Mutation: updateIntegration(key: String!, config: JSON!)`, `Mutation: testIntegration(key: String!)`
- **Loading / Error States:** Secret keys/tokens are masked after save; test-connection shows clear pass/fail diagnostic.
- **Acceptance Criteria:**
  - Never returns plaintext API secrets in GraphQL query responses.

### #107 `/dashboard/system/backups` — Database Backups
- **Status:** Proposed Addition · **Phase:** 8
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** Backup schedule, snapshot history (`SA-26`), size, verification status, manual backup trigger, and governed restore workflow with multi-step confirmation.
- **UI Components:** `PageHeader`, `StatCard` (Last Backup, Retention), `DataTable`, `ConfirmationDialog` (Restore Warning), `Button` (Trigger Backup).
- **GraphQL Operations:** `Query: databaseBackups`, `Mutation: triggerDatabaseBackup`, `Mutation: restoreDatabaseBackup(backupId: ID!, confirmationCode: String!)`
- **Loading / Error States:** Explicit warning & typed confirmation required for restore; duplicate-submit guard.
- **Acceptance Criteria:**
  - Every backup/restore trigger is recorded in `/dashboard/audit-logs`.

### #108 `/dashboard/system/health` — System Health
- **Status:** Proposed Addition · **Phase:** 8
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** Real-time infrastructure diagnostics (`SA-25`): FastAPI/GraphQL API latency, PostgreSQL connection pool, Redis cache/queue status, background worker queues, and storage usage.
- **UI Components:** `PageHeader`, `StatCard`, `StatusBadge` (Healthy / Degraded / Down), `DataTable` (Worker Queues), `Button` (Refresh).
- **GraphQL Operations:** `Query: systemHealth`
- **Loading / Error States:** Health skeleton; last-checked timestamp; degraded banner if any subsystem fails.
- **Acceptance Criteria:**
  - Displays honest service status without leaking internal credentials or server IPs.

### #109 `/dashboard/system/sessions` — Session Management
- **Status:** Proposed Addition · **Phase:** 8
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** View active authenticated sessions across users (`SA-27`): user, role, device/browser, IP, login time, last active, and `Revoke Session` / `Revoke All for User` actions.
- **UI Components:** `PageHeader`, `SearchInput`, `DataTable` / `RecordCard`, `ConfirmationDialog`, `Button` (Revoke).
- **GraphQL Operations:** `Query: activeSessions(filter: SessionFilterInput, pagination: PaginationInput)`, `Mutation: revokeSession(sessionId: ID!)`
- **Loading / Error States:** Table skeleton; confirms before revoking session.
- **Acceptance Criteria:**
  - Revoking a session invalidates the user's token on their next API request (`AUTH-09`).

### #110 `/dashboard/system/security` — Security Settings
- **Status:** Proposed Addition · **Phase:** 8
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** Configure password complexity policy, session timeout duration, failed-login lockout thresholds, 2FA/OTP enforcement for privileged roles, and IP allowlist rules (`SA-27`).
- **UI Components:** `PageHeader`, `TextField` (Numeric thresholds), `Switch` (2FA enforcement), `ConfirmationDialog`, `Button` (Save Security Policy).
- **GraphQL Operations:** `Query: securityPolicy`, `Mutation: updateSecurityPolicy(input: SecurityPolicyInput!)`
- **Loading / Error States:** Form skeleton; confirmation dialog summarizing security impact.
- **Acceptance Criteria:**
  - Updated lockout and password policies take effect immediately for new logins and password resets.

---

## 15. Compliance & Statutory Pages (Routes #111–#116)

> **Roadmap Note:** Routes `#111`–`#116` cover statutory pharmaceutical and GST compliance workflows (Phase 9).

### #111 `/dashboard/compliance` — Compliance Overview
- **Status:** Future Roadmap · **Phase:** 9
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Compliance dashboard summarizing expiring retail/warehouse drug licences, Schedule H1 register completeness, pending e-way bills, and upcoming GST filing deadlines.
- **UI Components:** `PageHeader`, `StatCard`, `InlineAlert` (Expiring Licences), `DataTable` (Compliance Tasks).
- **GraphQL Operations:** `Query: complianceOverview`
- **Loading / Error States:** KPI + table skeletons.
- **Acceptance Criteria:**
  - Highlights expired drug licences blocking order dispatch.

### #112 `/dashboard/compliance/drug-licenses` — Drug Licence Register
- **Status:** Future Roadmap · **Phase:** 9
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE` (read-only)
- **Layout & Spec:** Central register of warehouse and retailer Drug Licences (`Form 20B` / `21B` etc.), issue/expiry dates, document scans, and renewal alerts.
- **UI Components:** `PageHeader`, `SearchInput`, `Select` (Status: Valid / Expiring / Expired), `DataTable`, `DocumentPreview`.
- **GraphQL Operations:** `Query: drugLicenseRegister(filter: LicenseFilterInput, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Flags licences expiring within 30 days.

### #113 `/dashboard/compliance/schedule-h1` — Schedule H1 Register
- **Status:** Future Roadmap · **Phase:** 9
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Statutory register for Schedule H1 controlled medicines: date, medicine name, batch, quantity sold, buyer pharmacy & drug licence number, invoice reference, and printable statutory export.
- **UI Components:** `PageHeader`, `DateRangePicker`, `SearchInput`, `DataTable`, `Button` (Export H1 Register).
- **GraphQL Operations:** `Query: scheduleH1Register(dateRange: DateRangeInput!, pagination: PaginationInput)`
- **Loading / Error States:** Table skeleton; empty state.
- **Acceptance Criteria:**
  - Automatically populated from finalized invoices containing Schedule H1 SKUs.

### #114 `/dashboard/compliance/e-way-bills` — E-Way Bills
- **Status:** Future Roadmap · **Phase:** 9
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`, `WAREHOUSE`
- **Layout & Spec:** Manage government E-Way Bills for consignments exceeding statutory value thresholds: invoice/challan link, transporter ID, vehicle number, EWB number, validity, and generation/cancellation status.
- **UI Components:** `PageHeader`, `DataTable` / `RecordCard`, `SideDrawer` (Generate/Update EWB), `StatusBadge`.
- **GraphQL Operations:** `Query: eWayBills(filter: EwbFilterInput, pagination: PaginationInput)`, `Mutation: generateEWayBill(invoiceId: ID!, transportInput: TransportInput!)`
- **Loading / Error States:** Validates transporter/vehicle format; clear error display from NIC/GST portal integration.
- **Acceptance Criteria:**
  - Flags eligible high-value invoices missing an E-Way Bill before dispatch.

### #115 `/dashboard/compliance/gst-returns` — GST Returns
- **Status:** Future Roadmap · **Phase:** 9
- **Roles:** `SUPER_ADMIN`, `OPS_ADMIN`
- **Layout & Spec:** Tax return preparation workspace (`GSTR-1`, `GSTR-3B` summary) reconciling outward B2B invoices, credit notes, and inward purchase ITC, with filing status tracking.
- **UI Components:** `PageHeader`, `Select` (Return Type, Period), `StatCard` (Outward Tax, ITC, Net Liability), `GSTBreakdown`, `Button` (Export Return JSON).
- **GraphQL Operations:** `Query: gstReturnSummary(returnType: GstReturnType!, period: TaxPeriodInput!)`
- **Loading / Error States:** Summary skeleton; highlights mismatched/unverified buyer GSTINs before export.
- **Acceptance Criteria:**
  - Reconciles cleanly with `/dashboard/reports/gst`.

### #116 `/dashboard/compliance/archives` — Statutory Archives
- **Status:** Future Roadmap · **Phase:** 9
- **Roles:** `SUPER_ADMIN`
- **Layout & Spec:** Immutable long-term archive of historical financial-year invoices, credit notes, audit logs, and statutory registers for tax/regulatory inspection.
- **UI Components:** `PageHeader`, `Select` (Financial Year, Record Type), `DataTable`, `Button` (Download Archive Bundle).
- **GraphQL Operations:** `Query: statutoryArchives(fy: String!, type: ArchiveType)`
- **Loading / Error States:** Table skeleton; async export status indicator for large bundles.
- **Acceptance Criteria:**
  - Archived records are strictly read-only.

---

## 16. Shared UI Components & SideDrawers Matrix

To avoid route-switching friction during high-frequency workflows, these **24 reusable drawers, panels, and dialogs** mount directly inside parent routes while sharing the same GraphQL mutations and validation rules as their corresponding dedicated routes:

| # | Component | Mounted In (Parent Routes) | Equivalent Dedicated Route(s) |
|---|---|---|---|
| 1 | `ProductDetailsDrawer` | `#15` `/dashboard/products` | `#16` `/dashboard/products/[id]` |
| 2 | `AddProductDrawer` | `#15` `/dashboard/products` | `#17` `/dashboard/products/create` |
| 3 | `BatchDetailsDrawer` | `#23` `/dashboard/inventory/batches` | `#24` `/dashboard/inventory/batches/[id]` |
| 4 | `InwardPurchaseDrawer` | `#22` `/dashboard/inventory`, `#33` `/dashboard/purchases` | `#25` `/dashboard/inventory/inward`, `#34` |
| 5 | `StockAdjustmentDrawer` | `#22` `/dashboard/inventory`, `#23` `/dashboard/inventory/batches` | `#26` `/dashboard/inventory/adjustments` |
| 6 | `NewOrderDrawer` | `#38` `/dashboard/orders`, `#10` `/dashboard` | `#39` `/dashboard/orders/new` |
| 7 | `OrderDetailsDrawer` | `#38` `/dashboard/orders`, `#41`–`#47` | `#40` `/dashboard/orders/[id]` |
| 8 | `FEFOAllocationPanel` | `#40` `/dashboard/orders/[id]`, `#41` `/dashboard/orders/pending` | Inline / `#41` |
| 9 | `PickingSlipDrawer` | `#42` `/dashboard/orders/confirmed`, `#43` `/dashboard/orders/picking` | `#43` |
| 10 | `PackingConfirmationDrawer` | `#44` `/dashboard/orders/packing` | `#44` |
| 11 | `AssignDeliveryDrawer` | `#48` `/dashboard/deliveries`, `#44` `/dashboard/orders/packing` | `#49` `/dashboard/deliveries/assignments` |
| 12 | `SignatureCaptureDrawer` | `#50` `/dashboard/deliveries/my-runs`, `#51` `/dashboard/deliveries/[id]` | `#54` `/dashboard/deliveries/pod` |
| 13 | `CameraCaptureDrawer` | `#50`–`#51` Deliveries, `#23` Barcode Scan | `#54` `/dashboard/deliveries/pod` |
| 14 | `InvoicePreviewDrawer` | `#57` `/dashboard/invoices`, `#40` `/dashboard/orders/[id]` | `#59` `/dashboard/invoices/[id]` |
| 15 | `CreateChallanDrawer` | `#61` `/dashboard/challans`, `#44` `/dashboard/orders/packing` | `#62` `/dashboard/challans/create` |
| 16 | `ChallanReturnDrawer` | `#61` `/dashboard/challans`, `#63` `/dashboard/challans/[id]` | `#64` `/dashboard/challans/returns` |
| 17 | `CreditNoteDrawer` | `#65` `/dashboard/credit-notes`, `#59` `/dashboard/invoices/[id]` | `#65` |
| 18 | `AdvancePaymentDrawer` | `#74` `/dashboard/payments`, `#76` `/dashboard/payments/advances` | `#76` |
| 19 | `RetailerProfileDrawer` | `#67` `/dashboard/shopkeepers` | `#68` `/dashboard/shopkeepers/[id]` |
| 20 | `CreditLimitDrawer` | `#67`–`#68` Shopkeepers, `#71` Credit Limits | `#71` |
| 21 | `UserCreationDrawer` | `#93` `/dashboard/users` | `#94` `/dashboard/users/create` |
| 22 | `RoleAssignmentDrawer` | `#93` `/dashboard/users`, `#95` `/dashboard/users/[id]` | `#96`, `#97` |
| 23 | `ConfirmationDialog` | All operational & financial mutation modules | Global Modal |
| 24 | `NotificationPanel` | `TopAppBar` across all `/dashboard/*` routes | `#12` `/dashboard/notifications` |

---

## 17. Phased Implementation Roadmap (116 Routes)

| Phase | Priority | Scope | Routes Covered |
|---|---|---|---|
| **1** | Critical | Public entry, Auth, RBAC, Users/Roles, 5 Role Dashboards | `#1`, `#4`–`#10`, `#13`, `#93`–`#98` |
| **2** | Critical | Product Catalogue, Categories, Manufacturers, Trade Schemes | `#15`–`#21` |
| **3** | Critical | Inventory, Batches, Inward Stock, Suppliers, Purchases, FEFO | `#22`–`#36` |
| **4** | Critical | Retailers, KYC, Credit Limits, Wholesale Ordering & Staff | `#38`–`#41`, `#67`–`#71`, `#99`–`#100` |
| **5** | Critical | Picking, Packing, Delivery Challans, Delivery Runs & POD | `#42`–`#51`, `#54`–`#55`, `#61`–`#64` |
| **6** | Critical | GST Invoices, Credit Notes, Payments, Advances & Ledgers | `#56`–`#60`, `#65`–`#66`, `#72`–`#82` |
| **7** | High | Operational/Financial/GST Reports, Activity Timeline & Audit Logs | `#11`, `#37`, `#83`–`#92`, `#101` |
| **8** | High | Notifications, Settings, Public Pages, System Administration | `#2`–`#3`, `#12`, `#14`, `#102`, `#104`–`#105`, `#107`–`#110` |
| **9** | Advanced | Schedule H1, Drug Licence Register, E-Way Bills, GST Returns, Tally/Integrations | `#106`, `#111`–`#116` |
| **10** | Advanced | Multi-Warehouse Branches, Route Management, Live Fleet Tracking | `#52`–`#53`, `#103` |

---

**End of `pages.md` Specification.**

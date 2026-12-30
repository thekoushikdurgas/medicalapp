# Pharmacy Fantasy — UI/UX Reference, Pixel-to-Pixel Audit & Implementation Playbook

> **Canonical Design Authority:** Stitch Project **`10804518956669211489`** (*"Pharmacy Fantasy"*, `DESIGN_V2`)  
> **Local HTML/PNG Mirror:** `docs/Pharmacy Fantasy/` (`849` subdirectories, `849` `code.html`, `837` `screen.png`)  
> **Design System Kit:** `"Pharmacy Fantasy — Design System kit"` (`assets/canvas_node_node_16168625505022489497` in Stitch) & [`docs/Pharmacy Fantasy/pharmacy_fantasy_design_system_kit.md`](Pharmacy%20Fantasy/pharmacy_fantasy_design_system_kit.md)  
> **Canonical Route Manifest:** [`docs/requirements/canonical-route-manifest-v1.csv`](requirements/canonical-route-manifest-v1.csv) (`419` canonical routes: `320` WEB / `99` MOBILE)

---

## 1. Canonical UI/UX Reference & Workspace Topology

All UI/UX design, component architecture, visual tokens, and screen parity for **Pharmacy Fantasy** are governed by a single source-of-truth chain:

1. **Stitch Project `10804518956669211489` (`DESIGN_V2`)** — Primary visual and interactive design authority (`849` screens in `list_screens`; `850` `screenInstances` in `get_project`).
2. **`docs/Pharmacy Fantasy/`** — Local pixel-to-pixel HTML & screenshot mirror (`849` subdirectories, `849` `code.html`, `837` `screen.png`, `12` missing PNGs) plus [`pharmacy_fantasy_design_system_kit.md`](Pharmacy%20Fantasy/pharmacy_fantasy_design_system_kit.md).
3. **`docs/requirements/canonical-route-manifest-v1.csv`** — Authoritative route & scope manifest (`419` canonical routes: `411` `IN_SCOPE_PROPOSED`, `7` `CONTEXT_ONLY`, `1` `OUT_OF_SCOPE_PENDING_REVIEW`; all `419` currently `DOCUMENTED_ONLY`).
4. **Application Targets (`DEC-002` / `ADR-0102`)**:
   - **Web (`apps/web`, Next.js `^15.1.3` App Router + React `^19.0.0` + TypeScript `^5.7.2`):** Owns `PUBLIC_GUEST` (`PUB`), `GUEST_AUTH` (`AUTH`), `SUPER_ADMIN` (`SA`), `ADMIN` / Operations Admin (`OA`), `WAREHOUSE` (`WH`), `SHARED_ACCOUNT` (`ACC`), `COMMS` (`COM`), `LEGAL` (`LEG`), `SUPPORT` (`SUP`), `SYSTEM` (`SYS`), and `SHR`.
   - **Mobile (`apps/mobile`, Expo `~52.0.23` + `expo-router ~4.0.17` + React Native `0.76.5`):** Owns `SHOPKEEPER` (`RS`, `RET`, `SH`) and `DELIVERY` (`DB`, `DEL`, `DR`, `MOB`).
   - **Backend (`backend/`, FastAPI + SQLAlchemy 2 async + PostgreSQL + Alembic):** Serves `POST /graphql` (`backend/app/api/graphql_route.py`), `PUT /v1/uploads/{file_id}` & `GET /v1/files/{file_id}/content` (`backend/app/api/files.py`), and `GET /health` & `GET /ready` (`backend/app/api/health.py`).

---

## 2. Mandatory Future Workflow (For Every UI/UX & Feature Chat)

Every future chat that creates, modifies, or wires any UI page or component **MUST** follow this 4-step sequence without skipping gates:

### Step 1: Design / Update in Stitch Project `10804518956669211489` First
- Before editing `apps/web` or `apps/mobile`, generate or update the target screen(s) in **Stitch Project `10804518956669211489`** using the canonical `"Pharmacy Fantasy — Design System kit"`.
- Verify both Desktop (`1440px`) and Mobile (`430px`) frames, light & dark themes, and all operational states.

### Step 2: Port Pixel-to-Pixel into `docs/Pharmacy Fantasy` & `apps/web` / `apps/mobile`
- Sync the Stitch `code.html` and `screen.png` into `docs/Pharmacy Fantasy/<screen_dir>/`.
- Port pixel-to-pixel into `apps/web` or `apps/mobile` using canonical `.pf-*` semantic CSS classes and design tokens (`styles/tokens.css`, `styles/components.css`, `styles/responsive-a11y.css`, plus `sidebar.css` for `SA`/`OA`/`WH` or shared RN token constants for `apps/mobile`).
- **Hard Bans:**
  - **NO Tailwind** (`cdn.tailwindcss.com`, `tailwind.config.js`, utility-class sprawl) unless an explicit ADR changes `DEC-002` / `.cursor/rules/01-frontend.mdc`.
  - **NO `pf-tw-compat.css`** legacy compatibility shim.
  - **NO `unpkg.com/lucide` CDN `<script>`** tags (use `lucide-react` in `apps/web` and inline SVG `pfIcon()` in `docs/Pharmacy Fantasy`).
  - **NO decorative gradients** (`bg-gradient-*`), **NO `backdrop-blur`**, **NO emoji** in navigation or status indicators.
  - **NO web/DOM/CSS imports** inside `apps/mobile` React Native code.
- **Mandatory Parity:** Full `data-theme="light|dark"` parity and responsive parity from `320px` to `1920px` (zero horizontal overflow: `scrollWidth <= innerWidth`, `min-w-0` on grid/flex children, `.pf-table-wrap` on tables).

### Step 3: Evaluate & Modify Backend DB & API (One Page at a Time)
- For the specific page under construction, audit its data, permissions, and mutations against:
  - `backend/app/db/tables.py` (`118` tables) & `backend/alembic/versions/` (`0001..0016`)
  - `backend/app/services/` (`33` non-`__init__.py` service modules)
  - `backend/app/graphql/handlers/` (`15` non-`__init__.py` handler modules: `14` domain modules + `_common.py`) & `backend/app/api/files.py`
  - `packages/contracts/` (`openapi.yaml`, `schema.graphql`, `events.schema.json`, `src/index.ts`)
- All `164 / 164` GraphQL operations in `backend/app/graphql/manifest.py` are now `IMPLEMENTED` in `registry.HANDLERS` (`0` `NOT_IMPLEMENTED`, plus `147` `FIELD_RESOLVERS`). If any new table/column, GraphQL query/mutation, or contract type is needed for a page, implement the Alembic migration, service logic (`Decimal` for money, timezone-aware timestamps, transactional & idempotent mutations, authoritative RBAC), GraphQL handler, and contract types **before** wiring the page.

### Step 4: Wire Page-by-Page to Live DB/API & Verify All 6 States
- Connect the page directly to live `/graphql` and `/v1/files` endpoints (zero mock data, zero fake API fallbacks, zero fabricated metrics).
- Verify **all 6 mandatory lifecycle & access states** on every data-backed route:
  1. **Loading** (`.pf-skeleton` shimmer matching final layout)
  2. **Empty** (clear empty-state copy + primary action where permitted)
  3. **Error** (actionable error banner/card with retry handler)
  4. **Success** (live data with `tabular-nums` on INR/quantities/invoices/dates and `.pf-font-mono` on batch/HSN/GSTIN/SKU)
  5. **Offline / Queued** (explicit offline banner & queued mutation handling, mandatory for `apps/mobile` `RS`/`DB`)
  6. **AUTH-10 (Forbidden / RBAC Denied)** (server-enforced permission gate + clean forbidden state)
- Verify `375px`–`1920px` responsiveness, `light`/`dark` themes, `44px` desktop / `48dp` mobile touch targets, `:focus-visible`, `prefers-reduced-motion`, and Bengali (`Noto Sans Bengali`) typography.
- Update the **Rollout Tracker** in Section 7 of this Playbook.

---

## 3. Elite UI/UX Consultant Pixel-to-Pixel Audit Summary

### 3.1 Cross-Surface Inventory Parity

| Surface | Total Screens / Routes | Desktop | Mobile | Other / Kit | Implementation / Wiring Status |
| --- | ---: | ---: | ---: | ---: | --- |
| **Stitch `10804518956669211489`** (`list_screens`) | **849** | 336 (`1440px`) | 440 (`430px`) | 73 (`NONE`/Kit) | Design source of truth (`get_project` `screenInstances`: 850) |
| **`docs/Pharmacy Fantasy/`** (`code.html`) | **849** | 408 (desktop/other) | 441 (`mob_*`/`*_mob*`/`mobile`) | — | `849` `code.html`, `837` `screen.png` (`12` missing), `57` `pub_*` HTML files (`57/57` verified HTTP `200` on `http://localhost:8080/`), `0` `.css`/`.js` |
| **Canonical Route Manifest** (`canonical-route-manifest-v1.csv`) | **419** | 320 (`WEB`) | 99 (`MOBILE`) | — | `70` `SOURCE_EXPLICIT`, `349` `PROPOSED` (`411` `IN_SCOPE_PROPOSED`, `7` `CONTEXT_ONLY`, `1` `OUT_OF_SCOPE_PENDING_REVIEW`); **all `419` `DOCUMENTED_ONLY`** / `FROZEN_PENDING_PHASE1_APPROVAL` |
| **`apps/web`** (Next.js App Router `page.tsx`) | **51** | 51 responsive routes | responsive (`320px`–`1920px`) | — | **51** `page.tsx` routes (**40** API-wired, **11** static/editorial; **54/54** static pages built in `next build`; **27/27** public & auth routes verified HTTP `200` on `http://localhost:3000` with `0` console/network errors) |
| **`apps/mobile`** (Expo Router `.tsx`) | **13** | — | 12 screens (`+ _layout.tsx`) | — | **13** `.tsx` files in `apps/mobile/app/` (**11** API-wired via `src/lib/api.ts`, `index.tsx` & `_layout.tsx` entry/static) |

### 3.2 Screen & Route Breakdown by Prefix / Role

| Prefix / Domain | Stitch (`849`) | `docs/Pharmacy Fantasy` (`849`) | Canonical Manifest (`419`) | Target App |
| --- | ---: | ---: | ---: | --- |
| `SA` (Super Admin) | 186 (93 D / 93 M) | 186 | 90 | `apps/web` |
| `WH` (Warehouse) | 186 (93 D / 93 M) | 186 | 91 | `apps/web` |
| `OA` (Operations Admin) | 140 (70 D / 70 M) | 140 | 69 | `apps/web` |
| `KITS` / `*_kit` (Design System) | 74 (1 D / 73 NONE) | 74 | — | Reference Kit |
| `RET` (Retail Shopkeeper) | 69 (0 D / 69 M) | 69 | 28 | `apps/mobile` |
| `PUB` (Public Website / Guest) | 57 (29 D / 28 M) | 57 | 24 | `apps/web` |
| `DEL` (Delivery Boy) | 32 (0 D / 32 M) | 32 | 11 | `apps/mobile` |
| `AUTH` (Auth & Access) | 28 (14 D / 14 M) | 28 | 13 | `apps/web` (+ mobile auth) |
| `ACC` (Account & Preferences) | 16 (8 D / 8 M) | 16 | 8 | `apps/web` |
| `COM` (Search, Notifications, Activity) | 14 (7 D / 7 M) | 14 | 7 | `apps/web` |
| `SUP` (Support & Help) | 12 (6 D / 6 M) | 12 | 6 | `apps/web` |
| `SHR` (Shared Sessions/Theme/Help/Tickets) | 10 (5 D / 5 M) | 10 | 5 | `apps/web` |
| `BN` (Bilingual EN/বাংলা) | 6 (2 D / 4 M) | 6 | — | Cross-cutting |
| `SYS` (Maintenance/Offline/Update) | 6 (3 D / 3 M) | 6 | 3 | `apps/web` |
| `LEG` (Privacy & Terms) | 4 (2 D / 2 M) | 4 | 2 | `apps/web` |
| `SH` (Shopkeeper Workspace/Catalog) | 4 (2 D / 2 M) | 4 | 1 | `apps/mobile` |
| `MOB` (Android Splash/OTP) | 2 (0 D / 2 M) | 2 | 2 | `apps/mobile` |
| `RS` (`RS-32` Onboarding / Retail) | 2 (1 D / 1 M) | 2 | 34 | `apps/mobile` |
| `DR` (`DR-00` Delivery Rider Workspace) | 1 (0 D / 1 M) | 1 | 1 | `apps/mobile` |
| `DB` (Delivery Boy canonical prefix) | — | — | 24 | `apps/mobile` |

---

## 4. Canonical Design System & Component Contracts (`designMd`)

- **Visual Direction:** Corporate / Modern Clinical Operations (`DirectionA_ClinicalEnterprise.html` adopted; `DirectionB` archived). Crisp white cards (`#FFFFFF`) on cool slate canvas (`#F8FAFC`), `1px` borders (`#E2E8F0`), elevation reserved for drawers/overlays, disciplined emerald primary (`#059669`).
- **Colors (`data-theme="light|dark"`):**
  - **Brand Emerald:** `#059669` (`#047857` hover, `#ECFDF5` soft)
  - **Light Mode:** Canvas `#F8FAFC`, Card `#FFFFFF`, Ink `#0F172A` / `#475569` / `#64748B`, Border `#E2E8F0` / `#CBD5E1`
  - **Dark Mode:** Canvas `#0B1120`, Card `#1E293B`, Ink `#F8FAFC`, Border `#334155`, Primary `#10B981`
  - **Semantic Status (always paired with text + inline Lucide SVG):**
    - `success`: `#15803D` / `#DCFCE7` container (`#14532D` ink)
    - `warning`: `#B45309` / `#FEF3C7` container (`#78350F` ink)
    - `danger`: `#B91C1C` / `#FEE2E2` container (`#7F1D1D` ink)
    - `info`: `#1D4ED8` / `#DBEAFE` container (`#1E3A8A` ink)
- **Typography:** `Inter` + `Noto Sans Bengali` fallback + `Source Code Pro` (`.pf-font-mono` for batch/HSN/GSTIN/SKU); `tabular-nums` on all INR (`₹12,450.00`), quantities, invoice numbers, and dates.
  - Scale: `display-lg` `36px` (`28px` mobile, public/auth only), `headline-lg` `26px`, `headline-md` `20px`, `title-md` `16px`, `kpi-value` `28px`, `body-lg` `16px`, `body-md` `14px`, `label-lg` `14px`, `label-md` `13px`, `caption` `12px`, `mono-sm` `12px`.
- **Layout, Spacing & Viewports:**
  - `4px` base scale (`space-1`..`space-12`); gutters `16px` (`<768px`) / `24px` (`768–1279px`) / `32px` (`1280px+`); cards `16px`/`20px`/`24px`; table cells `16×12px` std / `12×8px` compact.
  - Widths: `content-narrow` `960px`, `content-standard` `1280px`, `content-max` `1440px`.
  - Chrome: sidebar `256px` / `64px` rail / `288px` cookbook; topbar `64px` desktop / `56px` mobile; bottom-nav `64px` (`44px+` desktop / `48dp` mobile touch targets); drawers `420px`/`560px`/`280px` mobile; modals `448px`/`512px`/`672px`.
  - Tested across `10` viewports (`320px`..`1920px`) with zero horizontal overflow.
- **Elevation, Z-Index, Shape & Motion:**
  - Z-index: `base:0`, `sticky-table:10`, `app-chrome:30`, `dropdown:40`, `tooltip:50`, `drawer:60`, `modal:70`, `toast:80`, `global-blocker:90`.
  - Radii: `control-sm:6px`, `control:8px`, `card-compact:8px`, `card:14px`, `modal/sheet:16px`, `drawer:0px`, `pill:9999px`, **`accented-side:0px`** on `border-l-4`/`border-t-4` corners.
  - Motion: `state-change` `120ms`, `toast-enter` `180ms`, `drawer-enter` `240ms`, `drawer-exit` `160ms`, `progress-fill` `300ms`, `skeleton-pulse` `1500ms` + `prefers-reduced-motion` support.
- **Canonical Component Contracts (v2.1/v3.0 BEM):**
  - `.pf-btn`, `.pf-icon-btn`, `.pf-badge` (+ 4-tier FEFO expiry), `.pf-input`/`.pf-field`/`.pf-otp-grid`/`.pf-file-input` (`aria-invalid` + `aria-describedby`), `.pf-select` + ARIA combobox + `<768px` `.pf-bottom-sheet`, `.pf-sidebar`/`.pf-topbar`/`.pf-bottom-nav` (4-col & 5-col), `.pf-drawer`/`.pf-modal`/`.pf-toast-stack`, `.pf-scroll-bar`, `.pf-item-group`, `.pf-table-wrap`, `.pf-hero-card`, `.pf-verdict-box`, `.pf-pillar-grid`.

---

## 5. Compliance, Token & Backend-to-UI Parity Gaps

### 5.1 `docs/Pharmacy Fantasy/` HTML Compliance (849 `code.html` files)
- `tokens.css` linked: **849 / 849 (100%)**
- `data-theme` present: **849 / 849 (100%)**
- Inline `<style>` tags: **849 / 849 (100%)**
- `responsive-a11y.css` linked: **840 / 849 (98.9%)**
- `sidebar.css` linked: **128 / 849 (15.1%)**
- `components.css` linked: **11 / 849 (1.3%)**
- `pf-tw-compat.css` still present: **3 / 849 (0.4%)**
- `unpkg.com/lucide` CDN script: **1 / 849 (0.1%)**
- `cdn.tailwindcss.com` / `tailwind.config`: **1 / 849 (0.1%)**

### 5.2 Stitch `designMd` Migration Backlog (993-Screen / 1,001-Item Audit)
- **8 Missing Col 1 Kit Primitives:** `MobileBottomNav`/`MobileBottomSheet`, `SkeletonShimmer` (`.pf-skeleton`), `ToastSnackbar` (`.pf-toast`), `AccordionFaq` (`.pf-accordion`), `OtpPinInput` (`.pf-otp-group`), `PodScannerCapture`, `RouteMapTracker`, `GstInvoicePrint`.
- **Legacy Cleanup Backlog:**
  - Link `styles/tokens.css` in remaining `51 / 993` screens (`43` SA, `6` MOB, `2` QA).
  - Retire `pf-tw-compat.css` & migrate `614 / 993` screens to `components.css` + `responsive-a11y.css` (`387` MOB, `81` WH, `67` Retail, `31` DEL, `48` Other).
  - Replace `unpkg.com/lucide` CDN `<script>` with inline SVG (`pfIcon()`) across `792 / 993` screens.
  - Add `data-theme="light|dark"` support to `140 / 993` light-only screens (`81` WH, `20` OA, `19` MOB, `10` SA, `4` DEL, `6` Other).
  - Propagate `430px` `.board__preview-stage--mobile` + bottom-anchored `.pf-bottom-nav--preview` across all kit boards & mobile screens.

### 5.3 Codebase (`apps/web`, `apps/mobile`, `packages/contracts`) Status & Remaining Gaps
- **`apps/web/app/globals.css` & `apps/web/styles/*.css` (`19,430` total lines across `8` CSS files):**
  - `apps/web/app/globals.css` (`29` lines): imports all `7` canonical `apps/web/styles/*.css` stylesheets plus starter `.shell`/`.hero`/`.grid` compatibility classes (`0` `--*` defs, `0` `.pf-*` classes).
  - `styles/tokens.css` (`432` lines): `269` var definitions (`220` unique `--*` tokens across `:root` light + `[data-theme="dark"]` at line 299), `2` unique `.pf-*` classes.
  - `styles/components.css` (`9,078` lines): `36` var defs (`20` unique), `885` unique `.pf-*` classes.
  - `styles/mobile-ui.css` (`4,187` lines): `4` var defs (`1` unique), `266` unique `.pf-*` classes.
  - `styles/public.css` (`2,730` lines): `3` var defs (`3` unique), `187` unique `.pf-*` classes.
  - `styles/shell.css` (`1,428` lines): `139` unique `.pf-*` classes.
  - `styles/sidebar.css` (`1,269` lines): `89` unique `.pf-*` classes.
  - `styles/responsive-a11y.css` (`277` lines): `49` unique `.pf-*` classes.
  - *Remaining CSS gap:* Remove residual `backdrop-filter` in `mobile-ui.css`/`sidebar.css` and `linear-gradient()` in `components.css` to achieve 100% hard-ban compliance across all stylesheets.
- **`apps/mobile/` (`13` `.tsx` files in `apps/mobile/app/`):**
  - `apps/mobile/src/theme/tokens.ts` (`143` lines): exports `brandColors`, `lightPalette`, `darkPalette`, `spacing`, `radii`, `typography`, `getPalette` (all `13` UI files import `lightPalette`).
  - `apps/mobile/src/lib/api.ts` (`889` lines): typed GraphQL client powering `11` API-wired screens (`login`, `chemist/{index,cart,orders,ledger,returns,team}`, `delivery/{index,trip,pod,handover}`).
  - *Remaining mobile gaps:* Runtime dark-mode switching (`darkPalette` wiring), offline mutation queue persistence, native camera/location/POD hardware modules, and two API contract fixes (`setRiderDuty(isOnDuty)` vs `onDuty`, `confirmCashHandover` RBAC).
- **`packages/contracts/`:**
  - `src/index.ts` (`56` lines): exports `10` type unions (`UserRole`, `RoleCode`, `ActiveStatus`, `UserStatus`, `RecordStatus`, `KycStatus`, `ThemeMode`, `LocaleCode`, `OrderStatus`, `FilePurpose`) and `4` interfaces (`ApiHealth`, `ApiReady`, `GraphQLErrorItem`, `GraphQLResponse`).
  - `schema.graphql` (`2,630` lines, `98,136` bytes): byte-identical to `backend/app/graphql/schema.graphql`; `55` Query + `108` Mutation fields (`163` Q/M ops).
  - `openapi.yaml` (`290` lines, `7,987` bytes): `8` paths / `8` methods (`/health`, `/ready`, `/graphql`, `/v1/uploads/{fileId}`, `/v1/files/{fileId}/content`, `/v1/invoices/{invoiceId}/document`, `/v1/challans/{challanId}/document`, `/v1/exports/{exportJobId}/download`).
  - *Remaining contracts gap:* `packages/contracts/README.md` still contains stale `"Status: PROPOSED ... no resolvers exist yet"` text despite `164 / 164` implemented backend handlers.

### 5.4 Backend (`backend/`) API & DB Readiness
- **Database:** **118** SQLAlchemy `Table` definitions (`metadata.tables` = `118`) across `16` Alembic migrations (`0001_foundation.py` through `0016_seed_reference_data.py`) in `backend/app/db/tables.py`.
- **Services & GraphQL:** `33` non-`__init__.py` service modules (`backend/app/services/`), `15` non-`__init__.py` GraphQL handler modules (`14` domain modules + `_common.py` in `backend/app/graphql/handlers/`), plus `147` `FIELD_RESOLVERS`.
- **Operation Coverage (`backend/app/graphql/manifest.py` vs `registry.HANDLERS`):**
  - **`164 / 164` GraphQL operations `IMPLEMENTED` (`0` `NOT_IMPLEMENTED`):** `55` Query + `108` Mutation + `1` Subscription (`deliveryStatusUpdated`).
  - **Per-domain breakdown (all `0` `NOT_IMPLEMENTED`):** `inventory` (`27/27`), `identity` (`22/22`), `delivery` (`15/15`, incl. 1 Subscription), `governance` (`15/15`), `onboarding` (`13/13`), `comms` (`12/12`), `finance` (`12/12`), `catalogue` (`11/11`), `orders` (`10/10`), `procurement` (`10/10`), `returns` (`10/10`), `credit` (`7/7`).

---

## 6. Recommended Phased Rollout Order

1. **Phase 0 — Design System & API Client Foundation:** Port `styles/tokens.css`, `components.css`, `responsive-a11y.css`, `sidebar.css` into `apps/web`; create shared RN token constants for `apps/mobile`; add typed `/graphql` & `/v1/files` clients + expanded `packages/contracts`.
2. **Phase 1 — Auth, Public & Shared Chrome (`AUTH`, `PUB`, `ACC`, `LEG`, `SYS`, `SHR`, `COM`):** Login, OTP, RBAC session guard (`AUTH-10`), `SA`/`OA`/`WH` AppShell, public landing/catalogue preview.
3. **Phase 2 — Warehouse & Inventory (`WH`):** Leverage `27/27` `inventory` ops and `10/10` `procurement` ops (including `addStockBatch`, `importSupplierPurchases`).
4. **Phase 3 — Orders, Onboarding & Admin (`OA`, `SA`):** Leverage `10/10` `orders`, `13/13` `onboarding`, `11/11` `catalogue`, and `7/7` `credit` ops.
5. **Phase 4 — Mobile Apps (`RS`/`RET`/`SH` & `DB`/`DEL`/`DR`/`MOB`):** Build Expo Shopkeeper & Delivery Rider flows with offline queue, camera POD, location, and `15/15` `delivery` ops (including `confirmCashHandover`, `deliveryStatusUpdated`).
6. **Phase 5 — Finance Completion, Returns, Comms & Governance:** Wire the completed `finance` (`12/12`), `returns` (`10/10`), `comms` (`12/12`), `governance` (`15/15`), and `identity` (`22/22`) backend operations to their UI pages.

---

## 7. Page-by-Page Rollout Tracker

> **Verified Totals (2026-12-30 Audit):**
> - **Backend (`backend/`):** `164 / 164` GraphQL operations `IMPLEMENTED` (`0` missing in `registry.HANDLERS` vs `manifest.OPERATIONS`; `55` Query + `108` Mutation + `1` Subscription + `147` `FIELD_RESOLVERS`), `118` SQLAlchemy tables across `16` Alembic migrations (`0001..0016`), `33` service modules, `15` handler modules.
> - **Web (`apps/web/app/`):** `51` Next.js App Router `page.tsx` routes (**`40`** API-wired, **`11`** static/editorial; **`54/54`** static pages built in `next build`).
> - **Mobile (`apps/mobile/app/`):** `13` `.tsx` files (**`12`** screens + `_layout.tsx`; **`11`** API-wired via `src/lib/api.ts`).

### 7.1 Verified Browser & Viewport Parity Audit (`2026-12-30`)
- **Local Stitch Mirror (`http://localhost:8080/`):** `57 / 57` `pub_*` HTML pages verified HTTP `200`.
- **`PUB-01` (`/`) Desktop (`1280x800`) vs Stitch Parity:** `0` horizontal overflow (`scrollWidth <= innerWidth`), `65px` header, `32px` action buttons, `49px` footer, total height `5221.55px` vs `5101.55px` (`+120px`).
- **`PUB-01` (`/`) Mobile (`430x932`) vs Stitch Parity:** `0` horizontal overflow, `65px` header vs `57px` (`+8px` for `44px` tap targets), `95.59px` footer vs `95px`, total height `14457.45px` vs `13876.72px` (`+580.73px`).
- **Live Next.js Public & Auth Routes (`http://localhost:3000`):** All **`27 / 27`** public & auth routes verified HTTP `200` with **`0` console/network errors** (`12 + 10 + 5 = 27`; excluding authenticated `/settings`):
  - Public API-wired (`12`): `/` (`PUB-01`), `/catalogue` (`PUB-02`), `/catalogue/product`, `/categories` (`publicCatalogue` taxonomy), `/brands` (`publicCatalogue` taxonomy), `/manufacturers` (`publicCatalogue` taxonomy), `/knowledge-center` (`publicCatalogue`), `/track` (`PUB-05` `trackDeliveryPublic`), `/partner-enquiry` (`submitPartnerEnquiry`), `/privacy` (`legalDocuments` + baseline policy fallback), `/terms` (`legalDocuments` + baseline policy fallback), `/support` (`PublicSupportDesk` via `helpAndSupportTickets` / `createSupportTicket`).
  - Public Static / Editorial (`10`): `/about`, `/faq`, `/for-distributors`, `/for-retailers`, `/guest-hub`, `/how-it-works`, `/refund-policy`, `/shipping-policy`, `/verification-status`, `/health` (note: `/access-denied` `AUTH-10` is the 11th static route).
  - Auth (`5`): `/login`, `/register`, `/verify-otp`, `/forgot-password`, `/reset-password`.

### 7.2 Route & Screen Rollout Matrix

| Phase | Route / Screen ID | Target App | Backend API & DB Table Mapping | Desktop (`1280x800`/`1440px`) vs Mobile (`430x932`) Parity & Diff | Status & 6-State Verification |
| --- | --- | --- | --- | --- | --- |
| Phase 0 | Design Tokens + `.pf-*` + GraphQL Client | `apps/web`, `apps/mobile` | `apps/web/lib/api.ts`, `apps/mobile/src/lib/api.ts`, `packages/contracts/src/index.ts`, `/graphql`, `/v1/files/{id}/content`, `/health`, `/ready` | `apps/web/styles/*.css` (`19,430` lines, `220` `--*` tokens, light/dark parity); `apps/mobile/src/theme/tokens.ts` (`143` lines, `lightPalette` active) | **Done** (`typecheck` & `54/54` `next build` passed; mobile `darkPalette` switching pending) |
| Phase 1 | `PUB-01` Landing Page (`/`) | `apps/web` (`app/page.tsx`) | `PublicCatalogue` (`products`, `product_prices`, `categories`, `brands`, `manufacturers`) | **Verified (`0` overflow):** Desktop `1280x800` (`65px` hdr, `32px` btns, `49px` ftr, `5221.55px` vs `5101.55px`, `+120px`); Mobile `430x932` (`65px` vs `57px` hdr `+8px` tap target, `95.59px` vs `95px` ftr, `14457.45px` vs `13876.72px`, `+580.73px`) | **Browser Verified HTTP 200 (`0` errors);** Loading (`.pf-skeleton`), Empty, Error/Retry & Success verified |
| Phase 1 | `PUB-02` Catalogue & Product (`/catalogue`, `/catalogue/product`, `/knowledge-center`) | `apps/web` | `PublicCatalogue` (`products`, `product_prices`, `categories`, `brands`, `manufacturers`) | Responsive `PublicShell` (`320px`–`1920px`, `0` overflow) | **Browser Verified HTTP 200 (`0` errors);** Loading/Empty/Error/Success wired (`AUTH-10` N/A public) |
| Phase 1 | `PUB` Taxonomy (`/categories`, `/brands`, `/manufacturers`) | `apps/web` | `PublicCatalogue` (`fetchPublicTaxonomy` -> `categories`, `brands`, `manufacturers`, `products`) | Responsive `PublicShell` (`320px`–`1920px`, `0` overflow) | **Browser Verified HTTP 200 (`0` errors);** live `publicCatalogue` taxonomy + Loading/Empty/Error/Success |
| Phase 1 | `PUB-05` Public Delivery Tracking (`/track`) | `apps/web` | `TrackDeliveryPublic` (`tracking_tokens`, `orders`, `delivery_trips`, `delivery_stops`, `delivery_milestones`) | Responsive `PublicShell` (`320px`–`1920px`, `0` overflow) | **Browser Verified HTTP 200 (`0` errors);** Loading/Empty/Error/Success wired |
| Phase 1 | `PUB` Partner Enquiry (`/partner-enquiry`) | `apps/web` | `SubmitPartnerEnquiry` (`partner_enquiries`) | Responsive `PublicShell` (`320px`–`1920px`, `0` overflow) | **Browser Verified HTTP 200 (`0` errors);** validation, Loading/Error/Success wired |
| Phase 1 | `LEG-01` / `LEG-02` Privacy & Terms (`/privacy`, `/terms`) | `apps/web` | `LegalDocuments` (`legal_documents`) + baseline policy fallback | Responsive `PublicShell` (`320px`–`1920px`, `0` overflow) | **Browser Verified HTTP 200 (`0` errors);** live `LegalDocuments` + baseline fallback verified |
| Phase 1 | `PUB` / `SYS` Static & Editorial (`/about`, `/faq`, `/for-distributors`, `/for-retailers`, `/guest-hub`, `/how-it-works`, `/refund-policy`, `/shipping-policy`, `/verification-status`, `/health`) | `apps/web` | Static editorial (`0` GraphQL calls; `/health` checks backend `/health`) | Responsive `PublicShell` (`320px`–`1920px`, `0` overflow; `/health` standalone) | **All `10/10` Browser Verified HTTP 200 (`0` errors);** `/verification-status` added & verified |
| Phase 1 | `AUTH-03`–`AUTH-07` Auth Flows (`/login`, `/register`, `/verify-otp`, `/forgot-password`, `/reset-password`) | `apps/web` | `LoginWithCredentials`, `RegisterChemist`, `VerifyOtp`, `RequestPasswordReset`, `CompletePasswordReset` (`users`, `user_sessions`, `otp_challenges`, `shops`, `kyc_cases`) | Responsive auth layout (`320px`–`1920px`, `0` overflow; OTP login tab notes email/mobile OTP not-yet-enabled) | **All `5/5` Browser Verified HTTP 200 (`0` errors);** Loading/Error/Success wired |
| Phase 1 | `AUTH-10` Access Denied (`/access-denied`) | `apps/web` | Client/server RBAC guard (`ThemeLangBar`) | Responsive (`320px`–`1920px`, `0` overflow) | **Browser Verified HTTP 200 (`0` errors);** `AUTH-10` Forbidden state verified |
| Phase 1 | `ACC-04` Account Settings (`/settings`) | `apps/web` | `UpdateMyPreferences`, `ChangeMyPassword` (`user_preferences`, `users`) | `AppShell` responsive (`320px`–`1920px`) | **Ported & Wired;** `typecheck` & `next build` passed (authenticated 6-state live E2E pending) |
| Phase 1/5 | `COM-01` / `SUP-01` Notifications & Support (`/notifications`, `/support`) | `apps/web` | `NotificationsInbox`, `MarkNotificationsRead`, `HelpAndSupportTickets`, `CreateSupportTicket` (`notifications`, `support_tickets`, `support_ticket_messages`) | `AppShell` (`/notifications`) & `PublicSupportDesk` (`/support` unauthenticated + authenticated) | **`/support` Browser Verified HTTP 200 (`0` errors);** `/notifications` wired & built |
| Phase 2 | `WH-01` Warehouse Dashboard (`/wh`) | `apps/web` | `WarehousesList`, `WarehouseInventorySummary`, `RecentOrders` (`warehouses`, `stock_balances`, `orders`) | `AppShell` + `sidebar.css` responsive (`320px`–`1920px`) | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 2 | `WH-09` Batch Inventory (`/wh/batches`) | `apps/web` | `WarehousesList`, `WarehouseInventorySummary`, `BatchesFefo` (`warehouses`, `stock_batches`, `stock_balances`, `quarantine_holds`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 2 | `WH-14` Procurement & Stock Batch (`/wh/procurement`) | `apps/web` | `WarehousesList`, `SuppliersList`, `AddStockBatch`, `ImportSupplierPurchases` (`warehouses`, `suppliers`, `stock_batches`, `purchase_orders`, `goods_receipts`, `import_jobs`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 2 | `WH-18` Stock Audit & Cycle Count (`/wh/audit`) | `apps/web` | `WarehousesList`, `StockAuditsList`, `StartStockAudit`, `ApproveStockAudit` (`warehouses`, `stock_audits`, `stock_audit_lines`, `stock_adjustments`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 2 | `WH-22` Orders Queue (`/wh/orders`) | `apps/web` | `RecentOrders`, `ConfirmOrder`, `AllocateFefoAndPackOrder` (`orders`, `order_items`, `stock_reservations`, `pick_lists`, `packages`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 2 | `WH-30` / `WH-33` Invoices & Challans (`/wh/invoices`) | `apps/web` | `InvoicesList`, `ChallansList`, `GenerateDeliveryChallan`, `GenerateGstInvoice` (`invoices`, `invoice_lines`, `challans`, `challan_lines`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 5 | `WH-39` Payment Collection (`/wh/payments`) | `apps/web` | `RetailersList`, `PaymentsList`, `RecordPayment`, `ConfirmPayment` (`shops`, `payments`, `payment_allocations`, `ledger_entries`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 5 | `WH-60` UTR Reconciliation & Credit Notes (`/wh/reconcile`) | `apps/web` | `CreditNotesList`, `ReconcilePaymentUtr`, `AllocatePayment` (`credit_notes`, `utr_reconciliation_batches`, `utr_reconciliation_lines`, `payments`, `payment_allocations`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 5 | `WH-32` / `WH-36` / `WH-37` Returns & Credit Notes (`/wh/returns`) | `apps/web` | `SalesReturnsList`, `ChallanReturnsList`, `ReviewSalesReturn`, `IssueCreditNote` (`sales_returns`, `challan_returns`, `credit_notes`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 3 | `OA-01` Operations Dashboard (`/oa`) | `apps/web` | `RecentOrders`, `RetailersList`, `RiderProfilesList` (`orders`, `shops`, `rider_profiles`) | `AppShell` + `sidebar.css` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 3 | `OA-02` Orders & Dispatch Monitor (`/oa/orders`) | `apps/web` | `OaOrders`, `DeliveryMonitor`, `AssignDeliveryBoy`, `WarehousesList`, `RiderProfilesList` (`orders`, `delivery_trips`, `trip_offers`, `warehouses`, `rider_profiles`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 3 | `OA-09` Credit Limit Management (`/oa/credit`) | `apps/web` | `CreditApplicationsList`, `RetailersList`, `ReviewCreditApplication`, `UpdateRetailerCreditLimit` (`credit_applications`, `credit_accounts`, `credit_terms`, `shops`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 3 | `OA-11` Delivery Riders & Verification (`/oa/riders`) | `apps/web` | `RiderProfilesList`, `ReviewRiderVerification` (`rider_profiles`, `rider_documents`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 3 | `OA-20` / `OA-21` Reports & Metrics (`/oa/reports`) | `apps/web` | `DashboardMetrics`, `PaymentCollectionReports`, `WarehousesList` (`orders`, `payments`, `delivery_collections`, `warehouses`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 3 | `SA-01` Super Admin Dashboard (`/sa`) | `apps/web` | `UsersList`, `RetailersList`, `WarehousesList`, `RecentOrders` (`users`, `shops`, `warehouses`, `orders`) | `AppShell` + `sidebar.css` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 3 | `SA-11` Staff Directory (`/sa/staff`) | `apps/web` | `UsersList`, `CreateUser`, `DeactivateUser` (`users`, `user_scope_assignments`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 3 | `SA-14` / `SA-15` Roles & Permissions (`/sa/roles`) | `apps/web` | `RolesWithPermissions`, `UpdateRolePermissions` (`roles`, `permissions`, `role_permissions`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 5 | `SA-18` GST Reports (`/sa/gst`) | `apps/web` | `GstSummaryReport`, `WarehousesList` (`invoices`, `invoice_lines`, `tax_rates`, `gst_registrations`, `warehouses`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 5 | `SA-19` / `SA-25` Audit Logs & System Health (`/sa/audit`, `/sa/health`) | `apps/web` | `AuditLogs`, `SystemHealth` (`audit_logs`, `security_events`, `job_runs`, `outbox_events`) | `AppShell` + `.pf-table-wrap` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 3 | `SA-20` Org, Branches & Tax Settings (`/sa/settings`) | `apps/web` | `OrganizationProfile`, `UpsertOrganization`, `BranchesList`, `UpsertBranch`, `UpdateTaxAndSystemSettings` (`organizations`, `branches`, `system_settings`, `tax_rates`) | `AppShell` responsive | **Ported & Wired;** `typecheck` & `next build` passed |
| Phase 4 | `MOB` / `RS` / `DB` Entry & Auth (`_layout.tsx`, `index.tsx`, `login.tsx`) | `apps/mobile` | `MobileLogin` (`users`, `user_sessions`) | Mobile RN (`tokens.ts` `lightPalette`) | **Ported & Wired** (`index.tsx` static entry, `login.tsx` wired; `tsc --noEmit` passed) |
| Phase 4 | `RS-01`–`RS-25` Chemist App (`chemist/{index,cart,orders,ledger,returns,team}.tsx`) | `apps/mobile` | `ChemistProducts`, `SetCartItem`, `ChemistCart`, `QuoteOrder`, `CreateOrder`, `ChemistOrders`, `ChemistLedgerAndInvoices`, `ChemistReturnRequests`, `CreateSalesReturn`, `ShopTeamMembers`, `InviteShopMember`, `RemoveShopMember` (`products`, `carts`, `cart_items`, `quotes`, `orders`, `invoices`, `ledger_entries`, `sales_returns`, `shop_members`) | Mobile RN (`tokens.ts` `lightPalette`; offline queue & dark mode pending) | **All `6/6` Ported & Wired;** `tsc --noEmit` passed (device/offline 6-state E2E pending) |
| Phase 4 | `DB-04`–`DB-16` Delivery App (`delivery/{index,trip,pod,handover}.tsx`) | `apps/mobile` | `RiderDashboard`, `RespondToTripOffer`, `SetRiderDuty`, `RecordMilestone`, `RecordFailedDelivery`, `RecordDeliveryVerification`, `SubmitDeliveryPod`, `ConfirmCashHandover` (`rider_profiles`, `delivery_trips`, `trip_offers`, `delivery_stops`, `delivery_milestones`, `delivery_verifications`, `proof_of_delivery`, `cash_handovers`, `rider_earnings`) | Mobile RN (`tokens.ts` `lightPalette`; offline/camera/location pending) | **All `4/4` Ported & Wired;** `tsc --noEmit` passed (fix `setRiderDuty` param & `confirmCashHandover` RBAC) |
| Phase 5 | Remaining Canonical Routes (`269` WEB + `87` MOBILE `DOCUMENTED_ONLY`) | `apps/web`, `apps/mobile` | Backend `164 / 164` GraphQL ops & `118` DB tables ready | Pending per-screen Stitch -> Port -> Wire cycle | Secondary `SA`/`OA`/`WH`/`RS`/`DB` routes queued behind Phase 1–5 core rollout |

---

## 8. Playbook Changelog

| Date | Scope / Screen | Stitch `10804518956669211489` | Local Mirror (`docs/Pharmacy Fantasy`) | App & Backend Changes | Notes |
| --- | --- | --- | --- | --- | --- |
| `2026-12-30` | All Authenticated Dashboard Pages — Spacing, Gaps & Alignment (`SA`, `OA`, `WH`, `DEL`, `CHEM`, `/settings`, `/notifications`, `/support`) | Audited (`849` screens) | `sa_*`, `oa_*`, `wh_*`, `del_*`, `ret_*`, `app_shell` | Added `.pf-shell__content` outer padding (`16px` mobile / `24px` desktop) & `20px` vertical gap (`shell.css`); unified `.pf-input`, `.pf-select`, `.pf-btn` heights (`40px` desktop / `44px` mobile, `32px` `--sm` desktop), `.pf-tabs--pills` (`8px` gap + `flex-wrap: wrap`), `.pf-toolbar-group:has(.pf-field)` (`align-items: flex-end`), `.pf-toolbar-group__filters` inline search+select flex sizing, `.pf-section-stack > .pf-kpi-grid` (`margin-bottom: 0` for `24px` rhythm), `.pf-table__actions` (`8px` gap) (`components.css`); restored 2-col `.pf-form-grid` on `>=768px` (`responsive-a11y.css`); removed duplicate `<h2>` & aligned Tab 3 `Audit Reason *` in `sa/settings/page.tsx`; used `pf-kpi-grid--3` & `pf-stack-md` in `oa/reports/page.tsx`; replaced `.pf-toolbar-group` button box with `.pf-cluster-sm` in `support/page.tsx` | Re-verified in `/browser` at `1280x800` & `430x932` across `SA`, `OA`, `Shared`, `WH`, `DEL` (`4/4` routes with `delivery.601@pharmacyfantasy.test`), and `CHEM`: `24px`/`16px` outer padding, `20px` post-header gap, `24px` KPI rhythm, `0px` baseline delta on aligned toolbars, `0` tab clipping on mobile, `0` horizontal overflow (`typecheck` & `64/64` `next build` passed) |
| `2026-12-30` | All `34` Connected Dashboard Routes (`/sa*`, `/oa*`, `/wh*`, `/delivery*`, `/chemist*`, `/settings`, `/notifications`, `/support`) | Audited (`849` screens) | `sa_*`, `oa_*`, `wh_*`, `del_*`, `ret_*`, `app_shell` | Fixed `notificationsInbox` & `helpAndSupportTickets` `paginate(conn, q, [NF.c.created_at, NF.c.id], ...)` / `[ST.c.created_at, ST.c.id]` crash in `backend/app/services/comms.py`; fixed `.pf-search .pf-input` `paddingLeft: 36px` (`var(--space-9, 36px)`) in `apps/web/styles/components.css`; skipped `fetchRetailers` for `WAREHOUSE` role in `apps/web/app/wh/payments/page.tsx`; replaced duplicate inner `<h1>` with `<h2>` in `apps/web/app/sa/{staff,roles,settings}/page.tsx`; added `Account Settings` (`/settings`) to `COMMS_NAV_GROUPS` in `apps/web/app/{notifications,support}/page.tsx`; unified `SA_NAV_GROUPS` (`sa/{gst,audit,health}`), `OA_NAV_GROUPS` (`oa/page.tsx`), and `WH_NAV_GROUPS` + `roleLabel="Warehouse Operator"` (`wh/{page,invoices,payments,reconcile,returns}/page.tsx`) | Verified `34/34` routes HTTP `200`, `0` broken links, `0` horizontal overflow at `1280x800`, and re-verified fixed routes (`/notifications`, `/support`, `/sa*`, `/oa`, `/oa/orders`, `/wh`, `/wh/invoices`, `/wh/payments`, `/wh/reconcile`, `/wh/returns`, `/chemist`, `/chemist/orders`) in `/browser` with `0` console errors, `0` `AUTHZ`/`INTERNAL_ERROR` on fixed queries, `h1 === 1`, and `paddingLeft: 36px` (`typecheck` & `64/64` `next build` passed) |
| `2026-12-30` | Shared Dashboard Sidebar (`AppShell.tsx`, `sidebar.css`) | Audited (`849` screens) | `app_shell` / `sa`/`oa`/`wh`/`del`/`ret` | Updated `.pf-sidebar` in `apps/web/styles/sidebar.css` to sticky `100vh` (`min-height: 0`) on desktop `>=768px` so `.pf-sidebar__footer` (`Sign Out` + user avatar/role) stays pinned on-screen at `1280x800`; added `.pf-sidebar__user-avatar` initials, collapsed `data-tooltip` / `title` attributes, and `.pf-desktop-only` / `.pf-mobile-only` responsive visibility for collapse vs close buttons in `apps/web/components/AppShell.tsx` | `corepack pnpm --filter @pf/web typecheck` & `64/64` `next build` passed |
| `2026-12-30` | Shared Dashboard Topbar, Page Header & Sidebar (`AppShell.tsx`, `shell.css`, `sidebar.css`) | Audited (`849` screens) | `app_shell` / `sa`/`oa`/`wh`/`del`/`ret` | Refactored `apps/web/components/AppShell.tsx` so `.pf-shell__header` renders a clean single-line topbar (`64px` desktop / `56px` mobile) with `ThemeLangBar iconOnlyTheme`, moved `.pf-shell__breadcrumbs` & `.pf-shell__page-header` (`<h1>` + `headerActions`) into `<main className="pf-shell__content">`, aligned sidebar classes with `sidebar.css` (`.pf-sidebar__brand-mark`, `.pf-sidebar__brand-text`, `.pf-sidebar__group`, `.pf-sidebar__item`), fixed mobile `.pf-shell__header-left` truncation in `apps/web/styles/shell.css`, and set `color: var(--text-primary)` on `.pf-sidebar__brand` in `apps/web/styles/sidebar.css` | Verified in `/browser` across `/sa`, `/oa`, `/wh`, `/delivery`, `/chemist` at `1280x800` & `430x932` (`0` overlap, `0` horizontal overflow, `EN / বাংলা` unclipped with `8px` gap, styled `.pf-sidebar__item` nav links) |
| `2026-12-30` | Retail Chemist / Shopkeeper Web & Mobile (`RS-01`–`RS-25`) + `ShopAddress.line1` & `own_shop(conn, p)` Fixes + `200` More `SHOPKEEPER` Users (`801` `SHOPKEEPER` / `3,801` Total) | Audited (`849` screens) | `retail_01`, `ret_cat_01`, `ret_ord_*`, `ret_fin_*`, `rs_*` `code.html` | Aligned all 6 mobile chemist screens (`apps/mobile/app/chemist/{index,cart,orders,ledger,returns,team}.tsx`) with Stitch `getPalette` light/dark tokens; created web `/chemist`, `/chemist/cart`, `/chemist/orders`, `/chemist/ledger`, `/chemist/returns`, `/chemist/team` + `apps/web/lib/chemist.ts` + `apps/web/components/chemistNav.tsx` + updated `getRoleHomeRoute("SHOPKEEPER")` -> `"/chemist"` in `apps/web/lib/auth.ts`; fixed `ShopAddress.line1` in `chemist.ts`/`cart/page.tsx` and `own_shop(conn, p)` in `backend/app/services/{payments,returns}.py`; seeded `200` more `SHOPKEEPER` accounts (`chemist.601`–`chemist.800`) + `800` `VERIFIED` `shops`/`shop_members`/`shop_licences` via `scripts/seed_chemist_users_200.py` + `docs/qa/chemist-users-200.md` (`801` `SHOPKEEPER`, `3,801` total users in `pf_dry_run`) | Verified `chemist.601` & `chemist.201` manual logins -> `/chemist`, and all `6/6` `/chemist*` routes HTTP `200` (`0` console/GraphQL errors, `0` alerts, `0` horizontal overflow) at `1280x800` & mobile (`430x932`); mobile/web `typecheck` & `64/64` `next build` passed |
| `2026-12-30` | Delivery Rider Web & Mobile (`DB-04`–`DB-16`) + `setRiderDuty` Fix + `200` More `DELIVERY` Users (`800` `DELIVERY` / `3,601` Total) | Audited (`849` screens) | `del_04`, `del_06`, `del_15`, `del_22`, `del_23`, `del_27` `code.html` | Fixed `setRiderDuty(onDuty: Boolean!)` in `apps/mobile/src/lib/api.ts` & aligned `apps/mobile/app/delivery/{index,trip,pod,handover}.tsx` (`getPalette`, 5 states); created web `/delivery`, `/delivery/trip`, `/delivery/pod`, `/delivery/handover` + `apps/web/lib/delivery.ts` + updated `getRoleHomeRoute("DELIVERY")` -> `"/delivery"` in `apps/web/lib/auth.ts`; seeded `200` more `DELIVERY` accounts (`delivery.601`–`delivery.800`) & `800` `VERIFIED` `rider_profiles` via `scripts/seed_delivery_users_200.py` + `docs/qa/delivery-users-200.md` (`800` `DELIVERY`, `3,601` total users in `pf_dry_run`) | Verified `delivery.601` & `delivery.201` manual logins -> `/delivery`, live `setRiderDuty` toggle (`isOnDuty: true`), and all `4/4` `/delivery*` routes HTTP `200` (`0` console/GraphQL errors, `0` overflow) at `1280x800` & `430x932`; mobile/web `typecheck` & `58/58` `next build` passed (non-blocking polish note: `AppShell` sidebar `<a>` link styling) |
| `2026-12-30` | All `9` Warehouse Pages (`WH-01`–`WH-60`) + Backend `payments`/`returns` Fixes + `200` More `WAREHOUSE` Users (`800` `WAREHOUSE` / `3,401` Total) | Audited (`849` screens) | `wh_01`, `wh_08`, `wh_09`, `wh_14`, `wh_18`, `wh_22`, `wh_30`, `wh_32`, `wh_33`, `wh_36`, `wh_37`, `wh_39`, `wh_60` `code.html` | Aligned all 9 `/wh*` routes (`/wh`, `/wh/batches`, `/wh/procurement`, `/wh/audit`, `/wh/orders`, `/wh/invoices`, `/wh/payments`, `/wh/reconcile`, `/wh/returns`) with Stitch `.pf-*` layout and 9-route `WH_NAV_GROUPS`; fixed `paginate()` & `shop_scope_clause(p)` in `backend/app/services/payments.py` and `returns.py` (`payments`, `creditNotes`, `returnRequests`, `challanReturns`) plus `Promise.allSettled` in `apps/web/app/wh/payments/page.tsx`; seeded `200` more `WAREHOUSE` accounts (`wh.601`–`wh.800`) via `scripts/seed_warehouse_users_200.py` + `docs/qa/warehouse-users-200.md` (`800` `WAREHOUSE`, `3,401` total users in `pf_dry_run`) | Verified `wh.601@pharmacyfantasy.test` & `wh.201@pharmacyfantasy.test` manual logins -> `/wh`, and all `9/9` `/wh*` routes HTTP `200` (`0` console errors, `0` UI error alerts, `0` horizontal overflow) at `1280x800` & mobile (`430x932`); `54/54` `next build` passed (note: `retailers` query on `/wh/payments` returns `AUTHZ` for `WAREHOUSE` and is handled gracefully; `pf_dry_run` has `0` seeded `warehouses`) |
| `2026-12-30` | All `5` Operations Admin Pages (`OA-01`–`OA-58`) + `paymentCollectionReports` Fix + `200` More `ADMIN` Users (`800` `ADMIN` / `3,201` Total) | Audited (`849` screens) | `oa_01`, `oa_02`, `oa_09`, `oa_11`, `oa_15`, `oa_20`, `oa_58` `code.html` | Aligned `/oa`, `/oa/orders`, `/oa/credit`, `/oa/riders`, `/oa/reports` with Stitch `.pf-*` layout and 5-route `OA_NAV_GROUPS`; fixed `payment_collection_reports` `shop_scope_clause(p)` signature + `T.shops` join in `backend/app/services/payments.py`; seeded `200` more `ADMIN` accounts (`admin.601`–`admin.800`) via `scripts/seed_admin_users_200.py` + `docs/qa/admin-users-200.md` (`800` `ADMIN`, `3,201` total users in `pf_dry_run`) | Verified `admin.601@pharmacyfantasy.test` & `admin.201@pharmacyfantasy.test` manual logins -> `/oa`, and all `5/5` `/oa*` routes HTTP `200` (`0` console errors, `0` GraphQL errors, `0` horizontal overflow) at `1280x800` & mobile (`430x932`); `54/54` `next build` passed |
| `2026-12-30` | All `7` Super Admin Pages (`SA-01`–`SA-25`) + Backend `User.roleCode` & `auditLogs` Fixes + Batch 3 `1,000` Users (`3,001` Total) | Audited (`849` screens) | `sa_01`, `sa_11`, `sa_14`, `sa_15`, `sa_18`, `sa_19`, `sa_20`, `sa_25` `code.html` | Fixed `User.roleCode` (`backend/app/services/users.py`, `backend/app/graphql/handlers/identity.py`, `apps/web/lib/admin.ts`) and `auditLogs` `paginate()` call (`backend/app/services/governance.py`); aligned `/sa`, `/sa/staff` (server-side `filter: { search }`), `/sa/roles`, `/sa/settings` (`Promise.allSettled` for unconfigured org), `/sa/gst`, `/sa/audit`, `/sa/health` with Stitch & 7-route `SA_NAV_GROUPS`; fixed mobile `.pf-page-title` wrapping in `apps/web/styles/shell.css`; seeded `1,000` more active users via `scripts/seed_test_users_batch3_1000.py` + `docs/qa/test-users-batch3-1000.md` (`3,001` total in `pf_dry_run`) | Verified `sa.401@pharmacyfantasy.test` manual login -> `/sa` Dashboard and all `7/7` `/sa/*` routes HTTP `200` (`0` errors, `0` overflow) at `1280x800` & `430x932`; `54/54` `next build` passed |
| `2026-12-30` | All `7` Auth Pages (`AUTH-03`–`07`, `AUTH-10`, `AUTH-13`) + Batch 2 `1,000` Users (`2,000` Total) + `auth.ts` Fix | Audited (`849` screens) | `auth_03`–`auth_07`, `auth_10`, `auth_13` `code.html` | Aligned `/login`, `/register`, `/verify-otp`, `/forgot-password`, `/reset-password`, `/verification-status`, `/access-denied` with Stitch `.pf-auth-*` layout; fixed `apps/web/lib/auth.ts` `LOGIN_MUTATION` & `VERIFY_OTP_MUTATION` (`user { role { code } }` instead of `roleCode`); seeded `1,000` more active users via `scripts/seed_test_users_batch2_1000.py` + `docs/qa/test-users-batch2-1000.md` (`2,000` total: `400` per role in `pf_dry_run`) | Verified `7/7` Auth routes HTTP `200` (`0` errors, `0` doc overflow) at `1280x800` & `430x932`, `10/10` API logins, `4/4` browser manual logins (`sa.001`->`/sa`, `admin.201`->`/oa`, `wh.201`->`/wh`, `chemist.201`->`/health`), and manual `/register`->`/verify-otp`; next-phase findings: `/sa` `"Something went wrong"` alert, `SHOPKEEPER` web redirect to `/health`, and mobile `Help` link clip on `/register` |
| `2026-12-30` | All `19` Remaining Public Pages (`PUB-02`–`PUB-25`, `PUB-GUEST`, `PUB-KC`) + Mobile `.pf-pub-header` Fix | Audited (`849` screens) | `pub_02`–`pub_25`, `pub_guest`, `pub_kc` `code.html` | Ported all 19 remaining public routes in `apps/web/app/` (`/about`, `/how-it-works`, `/for-retailers`, `/for-distributors`, `/guest-hub`, `/catalogue`, `/catalogue/product`, `/categories`, `/brands`, `/manufacturers`, `/knowledge-center`, `/track`, `/partner-enquiry`, `/support`, `/faq`, `/privacy`, `/terms`, `/refund-policy`, `/shipping-policy`) to Stitch parity using canonical `.pf-*`/`.pub-*` classes & `lucide-react`; fixed `@media (max-width: 639px)` `.pf-pub-header` overflow in `apps/web/styles/public.css` (`Theme` & `Open menu` on-screen inside `415px`) and `"12% GST"` formatting in `/catalogue/product` | Verified `19/19` Desktop (`1280x800`) + Mobile (`430x932`) in `/browser` (`0` console errors, `0` failed requests, `0` overflow); `54/54` `next build` passed |
| `2026-12-30` | `PUB-01` Desktop/Mobile Parity + `57/57` `pub_*` HTML Check + 7 Public-Route Fixes + Playbook Sync | Audited (`849` screens) | `57/57` `pub_*` HTML HTTP `200` on `http://localhost:8080/` | Verified `PUB-01` (`/`) on `1280x800` (`0` overflow, `65px` hdr, `32px` btns, `49px` ftr, `5221.55px` vs `5101.55px`, `+120px`) & `430x932` (`0` overflow, `65px` vs `57px` hdr `+8px` tap targets, `95.59px` vs `95px` ftr, `14457.45px` vs `13876.72px`, `+580.73px`); verified all `27/27` public/auth routes HTTP `200` on `http://localhost:3000` (`0` console/network errors) including 7 public-route fixes (`/categories`, `/brands`, `/manufacturers` via `publicCatalogue`; `/support` `PublicSupportDesk`; `/verification-status`; `/privacy` & `/terms` baseline policy fallback); synced Playbook Sections 2, 3.1, 5.3, 5.4 & 7 to audited counts (`51` web routes, `13` mobile files, `164/164` backend ops, `19,430` CSS lines) | Supersedes stale `0/320`, `2` web routes, `35`-line `globals.css`, and `57/164 NOT_IMPLEMENTED` counts |
| `2026-12-30` | `PUB-01` Landing Page (`/`) + Live `publicCatalogue` Wiring | Audited (`849` screens) | `pub_01_landing_page_desktop_screen/code.html` | Ported all `PUB-01` sections into `apps/web/app/page.tsx`, matched `PublicShell.tsx` / `ThemeLangBar.tsx` header & 3-link footer on `/`, defined `.pf-font-mono` in `tokens.css`, removed `linear-gradient()` from `public.css`, and wired `/` `#catalog` preview to live `/graphql` `publicCatalogue(first: 15)` (`apps/web/lib/public.ts` + PostgreSQL seeded via `scripts/seed_public_catalogue.py`) with `.pf-skeleton` loading, empty, error/retry, and success states | Remaining global CSS cleanup (`backdrop-filter` in `mobile-ui.css`/`sidebar.css`, `linear-gradient` in `components.css`) & 2 mobile API bugs (`setRiderDuty(isOnDuty)` vs `onDuty`, `confirmCashHandover` RBAC) |

---
name: "Pharmacy Fantasy Enterprise"
description: "Clean, high-trust B2B pharmaceutical wholesale distribution design system in emerald and slate, built for five role-based workspaces across West Bengal."
---

## Overview

**Pharmacy Fantasy** is a B2B pharmaceutical wholesale distribution and supply chain operations system connecting a central warehouse in West Bengal, retail chemists, operations administrators, delivery personnel, and super-admin governance.

The interface follows a **Corporate / Modern Clinical Operations** direction: crisp white cards (`#FFFFFF`) resting on a cool slate canvas (`#F8FAFC`), restrained `1px` borders (`#E2E8F0`), subtle elevation reserved for drawers and overlays, and a disciplined emerald primary (`#059669`). Every surface is engineered for high-frequency operational clarity, low cognitive load, strict role boundaries, and zero decorative clutter—no excessive gradients, no glassmorphism, no emoji navigation, and no oversized hero banners inside operational views.

Light mode is the primary operational theme, paired with a deliberate dark mode (`#0B1120` canvas, `#1E293B` surface, `#334155` border, `#F8FAFC` text) for low-light warehouse and evening dispatch environments.

---

## Colors

The palette anchors on **Emerald** for primary brand actions and active operational states, structured over **Slate** neutrals for data-dense tables, ledgers, and forms. Semantic status colors (`Success`, `Warning`, `Danger`, `Info`) are strictly paired with text labels and Lucide-style line icons—color is never the sole indicator of status.

- **Brand Emerald (`#059669` / `#047857` hover / `#ECFDF5` soft):** Primary brand identity, active navigation indicators, primary CTAs, and verified/in-stock highlights.
- **Slate Neutrals:** Cool-gray app background (`#F8FAFC`), crisp card surfaces (`#FFFFFF`), hairline dividers (`#E2E8F0`), and high-contrast ink (`#0F172A`, `#475569`, `#64748B`).
- **Semantic Statuses:**
  - `success` (`#15803D` / `#DCFCE7` container): Delivered, Paid, Active, Verified, In Stock.
  - `warning` (`#B45309` / `#FEF3C7` container): Pending, Near Expiry (30–90d), Credit Near Limit, Awaiting Review.
  - `danger` (`#B91C1C` / `#FEE2E2` container): Failed, Overdue, Expired, Excluded from FEFO, Rejected, Critical Stock.
  - `info` (`#1D4ED8` / `#DBEAFE` container): Assigned, In Transit, Processing, Draft.

```yaml
colors:
  brand-emerald: "#059669"
  brand-emerald-hover: "#047857"
  brand-emerald-soft: "#ECFDF5"
  success: "#15803D"
  on-success: "#FFFFFF"
  success-container: "#DCFCE7"
  on-success-container: "#14532D"
  warning: "#B45309"
  on-warning: "#FFFFFF"
  warning-container: "#FEF3C7"
  on-warning-container: "#78350F"
  danger: "#B91C1C"
  on-danger: "#FFFFFF"
  danger-container: "#FEE2E2"
  on-danger-container: "#7F1D1D"
  info: "#1D4ED8"
  on-info: "#FFFFFF"
  info-container: "#DBEAFE"
  on-info-container: "#1E3A8A"
  light:
    primary: "#047857"
    on-primary: "#FFFFFF"
    primary-container: "#ECFDF5"
    on-primary-container: "#065F46"
    surface: "#F8FAFC"
    surface-card: "#FFFFFF"
    on-surface: "#0F172A"
    on-surface-secondary: "#475569"
    on-surface-muted: "#64748B"
    border: "#E2E8F0"
    border-strong: "#CBD5E1"
  dark:
    primary: "#10B981"
    on-primary: "#022C22"
    primary-container: "#064E3B"
    on-primary-container: "#A7F3D0"
    surface: "#0B1120"
    surface-card: "#1E293B"
    on-surface: "#F8FAFC"
    on-surface-secondary: "#CBD5E1"
    on-surface-muted: "#94A3B8"
    border: "#334155"
    border-strong: "#475569"
```

---

## Typography

**Inter** is the primary typeface across headlines, UI labels, and body copy, paired with **Noto Sans Bengali** as the system fallback for Bengali (`bn`) product names, chemist shop titles, and localized UI strings. **Source Code Pro** is used for monospaced identifiers such as batch numbers, HSN codes, GSTINs, and SKU references.

All financial figures (INR `₹12,450.00`), quantities, invoice numbers, and dates must use `tabular-nums` (`font-variant-numeric: tabular-nums`) so columns align vertically in tables and ledgers.

Icons: Lucide

```yaml
typography:
  display-lg:
    fontFamily: "Inter"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Inter"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Inter"
    fontSize: 26px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Inter"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.1px
  title-md:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  kpi-value:
    fontFamily: "Inter"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.5px
    fontFeature: "'tnum' 1, 'cv05' 1"
  body-lg:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Inter"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
  caption:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0.1px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

---

## Layout & Spacing

The application uses a **Role-Aware App Shell** across seven responsive breakpoints:
- **320px (Small Mobile):** Single column, `56px` compact top bar, bottom navigation, zero horizontal overflow.
- **375px (Mobile):** Single column, role-specific bottom nav (`4–5` destinations for Delivery Boy and Retail Shopkeeper), full-screen forms, `RecordCard` instead of tables.
- **768px (Tablet):** Slide-over navigation drawer, 2-column KPI and form grids, horizontally scrollable dense tables with scroll cues.
- **1024px (Small Desktop):** Fixed `256px` left sidebar (collapsible to `72px` icon rail), `64px` sticky top bar, responsive data tables.
- **1280px (Desktop):** Full sidebar + multi-column operational tables + contextual `420px` `SideDrawer`.
- **1440px (Wide Desktop):** Centered workspace (`1440px` max content width), 3–4 column KPI grids.
- **1920px (Large Display):** Centered workspace with controlled max-width so tables and form lines never over-stretch.

Spacing follows a strict **4px base scale** (`space-1` = `4px`, `space-2` = `8px`, `space-4` = `16px`, `space-6` = `24px`, `space-8` = `32px`). Internal component padding (`8px–16px`) stays distinctly tighter than section and page gutters (`24px–32px`).

```yaml
spacing:
  space-1: 4px
  space-1.5: 6px
  space-2: 8px
  space-2.5: 10px
  space-3: 12px
  space-3.5: 14px
  space-4: 16px
  space-5: 20px
  space-6: 24px
  space-8: 32px
  space-10: 40px
  space-12: 48px
```

---

## Elevation & Depth

Hierarchy is established primarily through **surface contrast and hairline `1px` borders** (`#E2E8F0` in light mode, `#334155` in dark mode) rather than heavy drop shadows:
- **Level 0 (Canvas):** `#F8FAFC` app background / `#0B1120` dark background.
- **Level 1 (Cards, Tables, Panels):** `#FFFFFF` / `#1E293B` with `1px` border and minimal `0 1px 2px rgba(15, 23, 42, 0.04)` shadow.
- **Level 2 (Dropdowns, Popovers, Sticky Headers):** Subtle `0 4px 12px rgba(15, 23, 42, 0.08)` shadow with `1px` border.
- **Level 3 (SideDrawers, Confirmation Modals):** Elevated `0 16px 32px rgba(15, 23, 42, 0.14)` shadow over a `rgba(15, 23, 42, 0.45)` backdrop.

---

## Shapes

Corners are crisp and functional—soft enough to feel modern, tight enough for dense enterprise tables and financial forms.

```yaml
rounded:
  xs: 4px
  sm: 6px
  DEFAULT: 8px
  md: 10px
  lg: 14px
  xl: 16px
  full: 9999px
```

---

## Motion & Micro-interaction

Motion is restrained, fast, and purposeful—supporting operational speed without delaying high-frequency warehouse or delivery tasks. All transitions honour `prefers-reduced-motion: reduce`.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  drawer-enter:
    duration: 240ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  drawer-exit:
    duration: 160ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
  toast-enter:
    duration: 180ms
    delay: 0ms
    timingFunction: ease-out
```

---

## Voice & Content Strategy

- **Tone:** Direct, clinical, auditable, and plain-spoken. Avoid marketing fluff inside operational workspaces.
- **Capitalisation:** Sentence case for all page titles, table headers, form labels, and button actions (e.g., `Confirm FEFO allocation`, `Record advance payment`, `Mark delivery failed`).
- **Domain Terminology:** Use exact Indian B2B pharmaceutical terms consistently: `Retail Shopkeeper` / `Chemist`, `Trade Rate` (never confused with `MRP`), `Free Qty`, `FEFO`, `Delivery Challan`, `GST Invoice`, `Challan Return` (pre-invoice) vs. `Credit Note` (post-invoice), `POD` (Proof of Delivery), `HSN`, `GSTIN`, `Drug Licence`.
- **Currency & Numbers:** Always format INR with Indian grouping and two decimals (`₹12,450.00`) in `tabular-nums`. Clearly label sample/placeholder figures as `Demo Data`.
- **Action Labels & Confirmations:** Buttons name the outcome (`Allocate batches`, `Finalize GST invoice`, `Submit POD`). High-impact stock, credit, or financial mutations require an explicit `ConfirmationDialog` stating what changes and whether it is reversible.
- **Do's and Don'ts:**
  - **Do** pair every status color with text and a Lucide line icon.
  - **Do** show excluded/expired batches with clear exclusion reasons in FEFO panels.
  - **Don't** show exact warehouse batch counts or purchase costs to `Retail Shopkeeper` (show availability indicators only).
  - **Don't** show `Super Admin` role creation/assignment to `Operations Admin`.
  - **Don't** use emoji icons anywhere in navigation, status badges, or buttons.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`

---

## Interaction Patterns

- **Drawers & Modals:** Contextual detail panels use a right-aligned `420px` `SideDrawer` on desktop (`>=1024px`) and a full-height slide-up sheet on mobile (`<768px`), with `Escape` key and backdrop-click dismissal plus focus restoration. Destructive or financial mutations (credit limit override, FEFO batch exclusion, GST invoice finalization, POD submission) require an explicit `ConfirmationDialog`.
- **Tables vs. Record Cards:** Desktop viewports render dense tabular data with sticky headers, `tabular-nums` alignment on currency/quantities, and explicit horizontal scroll cues at `768px`. Below `768px`, multi-column tables collapse into stacked `RecordCard` items preserving key identifiers, status badges, and primary actions.
- **State Coverage:** Every operational workflow includes explicit **loading** (skeleton rows/cards), **empty** (actionable zero-state), **error** (inline recovery), **offline/pending-sync** (field delivery & warehouse queue banner), **permission-denied** (`AUTH-10`), and **confirmation** states.
- **Prototype Flows (Connected):**
  - **Flow A — Retail Chemist Order:** `RS-01` → `RS-02` → `RS-03` → `RS-05` → `RS-09` → `RS-11` → `RS-12` → `RS-13` → `RS-14` → `RS-15` → `RS-17`
  - **Flow B — Warehouse Fulfilment:** `WH-01` → `WH-22` → `WH-23` → `WH-24` → `WH-25` → `WH-26` → `WH-27` → `WH-28` → `WH-29` → `WH-30` → `WH-33`
  - **Flow C — Delivery & POD:** `DB-01` → `DB-02` → `DB-03` → `DB-04` → `DB-06`/`DB-07` → `DB-10` → `DB-11` → `DB-12` → `DB-13` → `DB-14` → `DB-16`/`DB-17` → `DB-19`
  - **Flow D — Retailer Onboarding:** `OA-01` → `OA-05` → `OA-06` → `OA-07` → `OA-08` → `OA-09`
  - **Flow E — Finance & Returns:** `OA-08` / `WH-40` → `WH-32` (Challan Return) vs. `WH-36` (Invoice Return) → `WH-37` (Credit Note) → `WH-39` (Payment Collection)
  - **Flow F — Super Admin Governance:** `SA-01` → `SA-03` / `SA-06` / `SA-07` → `SA-11` → `SA-14` → `SA-15` → `SA-19`

---

## Role-Specific Navigation

Each of the five roles operates inside a strictly scoped navigation shell—unauthorized routes are hidden from navigation and guarded by `AUTH-10` / `Mobile AUTH-10`:

1. **Super Admin (`SA-01`–`SA-27`):** Desktop `256px` sidebar + mobile drawer covering Executive Overview, Analytics, Stock & Operations, Retailers & Staff, RBAC (`SA-13`–`SA-15`), Finance & Audit (`SA-16`–`SA-19`), and System Settings (`SA-20`–`SA-27`).
2. **Operations Admin (`OA-01`–`OA-25`):** Desktop `256px` sidebar + mobile drawer covering Operations Dashboard, Orders, Retailers & Credit (`OA-05`–`OA-10`), Staff & Delivery Dispatch (`OA-11`–`OA-16`), Catalogue/Stock Oversight, and Reports (`OA-21`–`OA-24`). Cannot create Super Admin roles or alter system tax/security settings.
3. **Warehouse Staff (`WH-01`–`WH-40`):** Desktop `256px` sidebar + mobile drawer covering Warehouse Dashboard, Catalogue & Master, Stock & Batches (`WH-08`–`WH-21`), FEFO Fulfilment & Packing (`WH-22`–`WH-28`), Dispatch & Challans (`WH-29`–`WH-32`), GST Invoicing & Credit Notes (`WH-33`–`WH-37`), and Collections/Ledger (`WH-38`–`WH-40`).
4. **Delivery Boy (`DB-01`–`DB-21`):** Mobile-first field app (`390px`) with 5-tab bottom navigation: **Home** (`DB-01`), **Pickup** (`DB-02`–`DB-05`), **Route** (`DB-06`–`DB-15`), **Collections** (`DB-16`–`DB-19`), **Profile** (`DB-20`–`DB-21`). Scoped strictly to assigned deliveries with mandatory POD gates.
5. **Retail Shopkeeper (`RS-01`–`RS-31`):** Mobile-first wholesale ordering app (`390px`) with 5-tab bottom navigation: **Home** (`RS-01`), **Catalogue** (`RS-02`–`RS-08`), **Cart** (`RS-09`–`RS-14`), **Orders** (`RS-15`–`RS-19`), **Account** (`RS-20`–`RS-31`). Scoped strictly to own shop's orders, invoices, credit headroom, and ledger; warehouse batch counts and other retailers' data are never exposed.


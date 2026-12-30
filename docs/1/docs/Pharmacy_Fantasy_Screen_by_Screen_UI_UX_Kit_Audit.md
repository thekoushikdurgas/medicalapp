# Pharmacy Fantasy — Screen-by-Screen HTML UI/UX Audit & Required Design Kit

**Audit basis:** the supplied Stitch ZIP export, not the live Stitch canvas. Every HTML file in the archive was opened and parsed individually for page title, headings, visible text, controls, forms, tables, navigation, dialog semantics, SVG/canvas usage, ARIA attributes, event handlers, and external assets.

**Scope:** 873 HTML files. This is an HTML-file audit, not a claim that there are 873 unique production routes. Some files are variants, responsive frames, themes, localization versions, design boards, or prototype/QA artifacts.

## 1. Executive findings

- HTML files inspected individually: **873**.
- Exact normalized duplicate groups detected: **1** (1 extra duplicate file(s)).
- HTML element totals: **305,882**.
- Buttons: **11,934**; inputs: **7,743**; selects: **2,656**; textareas: **179**; forms: **1,230**; tables: **351**; table rows: **1,322**.
- Inline event handlers: **14,393** (onclick 12,287, onsubmit 1,213, oninput 562, onchange 331).
- ARIA / semantic attributes: **55,764** total occurrences; `aria-label` 7,471, `role` 3,821, `aria-labelledby` 1,903.
- SVG and canvas elements: **100 SVG** and **1 canvas** elements.

**Important interpretation:** inline handlers indicate prototype wiring, not verified backend functionality. A working-looking button is not evidence of persistence, API integration, authorization, payment processing, or real-time synchronization.

## 2. Screen families found in the HTML export

| Family (automatically classified from file naming) | HTML files |
|---|---:|
| Public Website | 24 |
| Authentication | 15 |
| Super Admin | 74 |
| Operations Admin | 59 |
| Warehouse | 80 |
| Delivery | 30 |
| Retail Chemist | 69 |
| Mobile / Shared | 331 |
| Account / Preferences | 6 |
| Shared / Common | 6 |
| Support | 3 |
| System States | 3 |
| Design System / Direction | 6 |
| QA / Prototype / Domain | 6 |
| Other / inspect naming | 128 |
| Design System / QA | 33 |

**Caution:** family counts above are filename-based classification. Treat the per-file register below as the source of truth for each file; confirm role assignment against the actual route registry before implementation.

## 3. Existing component and primitive usage

| HTML primitive / pattern | Occurrences | Design-system requirement |
|---|---:|---|
| `button` | 11,934 | Canonical button variants, sizes, icon-only controls, loading/disabled/focus states, destructive confirmation. |
| `input` | 7,743 | Text, search, numeric, phone, email, date, password, checkbox, radio, file, time and month field variants. |
| `select` | 2,656 | Single-select, searchable select, multi-select, async loading, empty, disabled and validation states. |
| `textarea` | 179 | Character count, resize rules, helper/error text and autosave/dirty states where appropriate. |
| `form` | 1,230 | Field groups, sectioned forms, validation summary, unsaved changes, submit lifecycle and server errors. |
| `table` | 351 | Dense operational table, sortable/filterable headers, selection, bulk actions, sticky columns, pagination and responsive record-card fallback. |
| `tr` | 1,322 | Row density, selection, hover/focus, status, expandable detail and row-action rules. |
| `nav` | 1,167 | Role-aware navigation, active route, collapsed state, mobile drawer and permission-aware items. |
| `aside` | 2,270 | Sidebar, contextual panel, notification tray and detail drawer patterns. |
| `header` | 863 | Page header, app topbar, section header and mobile header. |
| `section` | 4,181 | Consistent page sections, section header, actions, content spacing and responsive stacking. |
| `svg` | 100 | Icon system, charts, status illustrations, diagrams and accessible labels. |
| `canvas` | 1 | Chart primitive only when SVG/HTML alternative and data summary are provided. |
| `dialog` | 0 | Native dialog or accessible dialog wrapper with focus trap, Escape, focus return and clear confirmation semantics. |

## 4. Repeated control labels and navigation vocabulary

Most repeated button labels (top 100) are listed to expose naming collisions and repeated shell actions. These should become shared tokens/components rather than individually styled controls.

| Label | Occurrences |
|---|---:|
| Cancel | 1074 |
| Close | 345 |
| Toggle theme | 318 |
| Open navigation menu | 317 |
| Close navigation | 316 |
| Toggle dark mode | 308 |
| Collapse sidebar | 297 |
| Expand sidebar | 296 |
| Close order details panel | 207 |
| Mark all read | 206 |
| Unread | 205 |
| Close notifications panel | 203 |
| Refresh notifications | 203 |
| System | 149 |
| Exceptions | 148 |
| Create Branch | 141 |
| My Profile | 140 |
| Order Details | 132 |
| Save Changes | 128 |
| All (4) | 128 |
| Staff Details | 125 |
| Close staff details panel | 125 |
| Save Supplier Record | 125 |
| Close add product panel | 82 |
| Save Product SKU | 82 |
| Close edit product panel | 82 |
| Update Product | 82 |
| Close add batch panel | 82 |
| Record Inward Batch | 82 |
| Close purchase details panel | 82 |
| Approve & Post to Stock | 82 |
| Close stock adjustment panel | 82 |
| Confirm Stock Adjustment | 82 |
| 2 | 81 |
| All (3) | 80 |
| Add Product | 79 |
| Add Batch | 79 |
| Edit Product | 78 |
| Purchase Details | 77 |
| Stock Adjustment | 77 |
| SB Suman Biswas Warehouse Operator | 77 |
| Register Warehouse | 72 |
| Save Organization | 71 |
| Create Warehouse | 71 |
| Save Legal Profile | 71 |
| 4 | 71 |
| Create Organization | 71 |
| Create User | 71 |
| Create Product | 70 |
| Retailer Details | 70 |
| Create Supplier | 70 |
| Organization Details | 70 |
| Company Settings | 70 |
| SD Subhajit Dutta Super Admin | 70 |
| Close create user panel | 70 |
| Test Ops Guard | 70 |
| Create & Invite | 70 |
| Override Hold | 70 |
| Approve & Dispatch | 70 |
| Close create product panel | 70 |
| Save Product Master | 70 |
| Close retailer details panel | 70 |
| Adjust Credit Limit | 70 |
| Suspend Account | 70 |
| Close super admin profile panel | 70 |
| Revoke Other Sessions | 70 |
| Save Profile | 70 |
| Close create supplier panel | 70 |
| Close company profile panel | 70 |
| Close register warehouse panel | 70 |
| Close create branch panel | 70 |
| Close organization details panel | 70 |
| Add Branch | 70 |
| Close create organization panel | 70 |
| Delivery | 62 |
| Orders | 61 |
| 3 | 58 |
| Notifications | 57 |
| Add Retailer | 56 |
| Add Staff | 56 |
| Credit | 56 |
| Warehouse Details | 55 |
| Add Supplier | 55 |
| AK Anirban Kar Operations Admin | 55 |
| KYC | 55 |
| Flag Review | 55 |
| Release / Advance | 55 |
| Close add retailer panel | 55 |
| Create & Queue for Verification | 55 |
| Close add staff panel | 55 |
| Create Staff Account | 55 |
| Close warehouse details panel | 55 |
| Close add supplier panel | 55 |
| Dismiss | 39 |
| Open menu | 22 |
| Toggle menu | 21 |
| All | 16 |
| Dark Mode | 15 |
| Approve | 12 |
| + | 11 |

## 5. Form-field inventory

| Element | Type | Occurrences |
|---|---|---:|
| `input` | `text` | 4,039 |
| `select` | `select` | 2,656 |
| `input` | `checkbox` | 961 |
| `input` | `tel` | 673 |
| `input` | `number` | 606 |
| `input` | `search` | 567 |
| `input` | `email` | 387 |
| `input` | `date` | 243 |
| `textarea` | `textarea` | 179 |
| `input` | `file` | 129 |
| `input` | `time` | 71 |
| `input` | `radio` | 42 |
| `input` | `password` | 22 |
| `input` | `month` | 3 |

## 6. Required UI/UX kit — foundations

### 6.1 Brand and visual language
- Retain the existing clinical B2B direction: Emerald primary, Slate neutral surfaces, white cards, restrained borders, limited elevation, clear operational hierarchy.
- Avoid decorative gradients, glassmorphism, oversized marketing treatments in internal workspaces, and color-only status communication.
- Establish a single semantic token source for light and dark themes. Remove duplicated/inconsistent per-screen overrides.
- Keep the role identity consistent while allowing each role workspace to prioritize its own workflows.

### 6.2 Design tokens to formalize
- **Color:** brand, interactive, surface, text, border, focus, success, warning, danger, info, disabled, overlay, chart series, inventory/expiry and finance semantic states.
- **Typography:** Inter for Latin UI; Noto Sans Bengali for Bengali; Source Code Pro for SKU, batch, GSTIN, invoice and transaction references; tabular numerals for money, quantity and dates.
- **Spacing:** 4px base scale; semantic page gutter, card padding, table cell padding, form gap and compact density aliases.
- **Shape/elevation:** control radii, card radius, modal/drawer radius, border widths, shadow levels and scrim.
- **Layout:** max content width, sidebar width/collapsed rail, topbar height, mobile bottom navigation, content grid, drawer widths and modal widths.
- **Motion:** duration/easing tokens, reduced-motion behavior, progress/feedback transitions and skeleton animation.
- **Z-index:** app chrome, sticky table header, dropdown, tooltip, drawer, modal, toast and global blocker layers.

### 6.3 Responsive layout primitives
- Five role-aware application shells: Super Admin, Operations Admin, Warehouse, Delivery, Retail Chemist.
- Desktop: fixed/collapsible sidebar, sticky topbar, page header, content canvas and contextual detail drawer.
- Tablet: collapsible navigation, two-column cards/forms, horizontal table scroll with visible edge cues.
- Mobile: role-specific bottom navigation, full-screen or bottom-sheet forms, stacked cards instead of dense tables, large touch targets, sticky primary action where safe.
- Define and test 320/360/375/390/430/768/1024/1280/1440/1920 viewport behavior; ensure no horizontal page overflow.

## 7. Required reusable component catalogue

### A. Application shell and navigation
1. `AppShell` — role-aware root layout and permission-aware route frame.
2. `DesktopSidebar` / `CollapsedSidebar` / `MobileNavigationDrawer` / `BottomNavigation`.
3. `TopBar` — workspace/warehouse context, global search, notification entry, profile menu.
4. `Breadcrumbs`, `PageHeader`, `PageTabs`, `SectionHeader`, `ContextSwitcher`, `WarehouseSwitcher`.
5. `CommandSearch`, `GlobalSearchResults`, `QuickActions`, `RecentItems`.
6. `NotificationBell`, `NotificationDrawer`, `NotificationInbox`, `NotificationDetail`, `ActivityTimeline`.
7. `ProfileMenu`, `ThemeSwitcher`, `LanguageSwitcher`, `HelpLauncher`, `SessionStatus`.

### B. Buttons, inputs and form composition
1. Buttons: primary, secondary, tertiary, outline, ghost, danger, link, icon-only, split, segmented, loading, disabled.
2. Fields: text, search, numeric, currency, phone, email, password, date, date range, time, month, textarea, checkbox, radio, switch, file upload, image upload, barcode input, OTP, autocomplete, single/multi-select.
3. Compound fields: address, GSTIN, drug licence, contact person, bank account, UPI ID, product SKU, batch, HSN/tax, quantity/unit, price/discount, credit terms.
4. Form structures: field row, field group, sectioned form, wizard/stepper, review summary, sticky action footer, unsaved-change guard.
5. Validation: required marker, helper text, inline error, warning, server error, field-level success, validation summary, async validation and duplicate detection.

### C. Data display and navigation
1. Data table: sortable, filterable, selectable, expandable, pinned columns, bulk actions, column visibility, density, pagination, server loading, empty and error states.
2. Mobile `RecordCard` and `RecordList` equivalents with key ID, status, primary metrics and safe action menu.
3. KPI/stat card, trend card, metric comparison, progress card, chart card, data legend, accessible chart summary.
4. Detail panel, key-value list, definition list, metadata panel, audit trail, event timeline, status history, document preview.
5. Filter bar, advanced filter builder, saved views, date range picker, search chips, sort menu, table toolbar.
6. Pagination, infinite-scroll sentinel, result count, bulk-selection bar, export menu, import preview.

### D. Overlays and feedback
1. Confirmation dialog; destructive confirmation; financial confirmation; unsaved-changes dialog.
2. Right-side detail drawer; create/edit drawer; mobile bottom sheet; full-screen mobile workflow sheet.
3. Dropdown, popover, tooltip, context menu, command palette, date picker popup.
4. Toast, inline alert, banner, snackbar, field error, global error boundary, permission-denied panel.
5. Loading skeleton, spinner, progress bar, upload progress, background job status, offline/pending-sync banner.
6. Empty state, no-results state, first-use onboarding state, maintenance state, 403/404/500 state.

### E. Pharmacy and wholesale domain components
- **Medicine/Product:** medicine identity card, product search result, brand/manufacturer row, molecule/strength/form/pack-size metadata, SKU, barcode, HSN, GST slab, prescription/schedule flag where applicable, product image placeholder, price/discount/MRP/trade price block.
- **Batch/stock:** batch card, batch register row, expiry badge, FEFO priority marker, stock availability, reserved/available/quarantined quantity, low-stock threshold, stock movement row, stock ageing, expiry bucket, warehouse stock split.
- **Procurement:** supplier card, purchase order summary, goods-receipt line, GRN status, invoice matching, purchase discrepancy, supplier payment status.
- **Order:** order summary, order line item, order status stepper, fulfilment progress, shortage/substitution indicator, cancellation reason, reorder action, order timeline.
- **Warehouse fulfilment:** picking task, bin/rack locator, barcode scan result, pick verification, packing/carton summary, dispatch checklist, handover manifest.
- **Delivery:** delivery assignment card, stop/route card, route progress, pickup verification, recipient verification, POD capture, signature/photo attachment, failed-delivery reason, return-to-warehouse flow, cash/UPI collection and settlement.
- **Finance:** invoice summary, GST tax breakdown, payment record, UTR reference, payment allocation, reconciliation match/unmatched item, credit-limit meter, ledger entry, ageing bucket, advance payment, refund, return, credit note.
- **Retail chemist:** chemist verification/KYC card, drug licence/GST document preview, credit eligibility, catalogue item, cart line, reorder list, order tracking and retailer ledger.
- **Governance:** user/role/permission matrix, approval queue, audit log row, system health metric, integration status, backup status, policy editor and feature flag.

### F. Charts, reports and exports
- Standard chart types: line, bar, stacked bar, area, donut, horizontal ranking, heatmap only where operationally meaningful.
- Common report controls: period, warehouse, supplier, chemist, product, status, export format, saved filters.
- Always pair charts with title, period, units, legend, accessible text summary, and tabular data alternative.
- Print/export templates: GST invoice, delivery challan, purchase order, GRN, credit note, payment receipt, dispatch manifest and reconciliation report.

## 8. Required state and interaction matrix

Every interactive component must specify the states below. These are part of the kit, not optional per-screen embellishments.

| State / behavior | Required design behavior |
|---|---|
| Default / hover / pressed / focus-visible | Predictable interaction feedback and visible focus ring.
| Disabled / read-only / permission-restricted | Explain why action is unavailable where useful; do not rely on opacity alone.
| Loading / refreshing / optimistic update | Skeleton or progress; prevent duplicate submission; show retry where safe.
| Empty / no results / filtered empty | Explain why there is no data and offer a relevant next action or filter reset.
| Error / partial failure / server validation | Preserve entered data; identify field or operation; provide safe retry/recovery.
| Success / saved / submitted | Show confirmation and next destination/reference ID.
| Pending approval / rejected / needs correction | Show owner, reason, next action, due date if available.
| Offline / reconnecting / pending sync | Show sync status and conflict handling; never imply unsynced work is saved server-side.
| Stale data / real-time update | Display last-updated time and refresh/reconnect behavior.
| Destructive / financial / stock mutation | Preview impact, require explicit confirmation, log actor/time/reason and provide reversal path if supported.
| Empty permissions / session expired | Explain access/session state and route safely to login or request-access path.

## 9. Content and data presentation standards

- Use sentence case, direct labels, consistent verbs, and one clear primary action per page section.
- Define a glossary for Chemist/Retailer, Stockist/Supplier/Distributor, Warehouse/Branch, GRN, FEFO, POD, UTR, GSTIN, HSN, MRP, PTR, PTS and credit terms. Use one approved term per concept.
- All monetary values in INR with Indian digit grouping and consistent precision; align numeric columns using tabular figures.
- Every sample record must be marked as demo data. Never show realistic-looking sample GSTIN, licence numbers, payment references or patient information as real records.
- Every list/detail screen must define: title, purpose, primary CTA, filters, sort, visible fields, row actions, bulk actions, status vocabulary, empty state, loading state, error state, permissions and responsive fallback.
- Every form must define: field labels, types, required/optional, validation, helper text, error copy, submit lifecycle, cancel behavior, duplicate handling and success destination.
- Medicine data needs stable identity and hierarchy: generic/molecule, brand, strength, dosage form, pack size, manufacturer, SKU/barcode, tax classification, trade price, MRP, stock and batch/expiry context.

## 10. Role-specific design kit priorities

| Role | UI priority | High-value reusable patterns |
|---|---|---|
| Super Admin | Governance, financial visibility, business health, auditability | KPI/report grids, organization/user/role management, approval queue, audit timeline, integration health, reconciliation and policy editors.
| Operations Admin | Daily order, chemist, credit, staff and delivery coordination | Exception queue, retailer verification, order board, credit meter, delivery assignment, collection reconciliation, operational activity feed.
| Warehouse | Accuracy, speed, scan-first stock/order workflows | Barcode scanner panel, batch/FEFO selector, stock movement, picking/packing checklist, GRN, dispatch manifest, return/credit-note workflow.
| Delivery | Minimal, task-focused mobile workflow under variable connectivity | Assignment card, route/stop list, pickup/POD capture, recipient verification, collection receipt, offline sync queue, failed delivery flow.
| Retail Chemist | Fast medicine discovery and repeat ordering | Search-first catalogue, product/pack card, stock/price visibility, cart, reorder, order tracker, payment/credit balance and ledger.

## 11. High-priority gaps to resolve before implementation

1. **Canonical route registry:** reconcile the ZIP's multiple internal inventories (116 canonical routes, 567-screen and 601-screen inventories, and 338-screen redesign registry). Do not build a component or route count from a single historical count without a signed canonical manifest.
2. **Variants vs routes:** classify each HTML as canonical route, mobile layout, tablet/desktop layout, dark theme, Bengali localization, design board, QA/prototype, modal/overlay example or duplicate.
3. **Semantic CSS migration:** the included audit says most screens use Tailwind CDN; standardize tokens and semantic component classes before production implementation. Remove runtime CDN dependency if the selected production stack requires bundled styles.
4. **Accessible overlays:** standardize modal/drawer roles, labels, focus trap, Escape handling, focus return, keyboard operation and mobile sheet behavior.
5. **Operational states:** complete reusable loading, empty, error, offline, stale, permission-denied, validation, success and pending-approval templates across every route.
6. **Missing workflows called out by the internal gap document:** standalone stock-transfer creation and bank/gateway UTR reconciliation workbench; also verify missing public, retailer and admin routes against the final route manifest.
7. **Backend truthfulness:** separate prototype click behavior from real API-backed persistence, authorization, payment, inventory reservation, GST integration, notifications and live delivery tracking.
8. **Design QA automation:** add screenshot tests, responsive overflow checks, contrast checks, keyboard/focus tests, route-to-screen link checks and visual regression gates.
9. **Content governance:** normalize status labels, role terminology, pharmacy product fields, currency/date/time formats, Bengali localization and demo-data rules.

## 12. External assets and implementation dependencies found

| Asset / dependency | Files referencing it |
|---|---:|
| `https://unpkg.com/lucide@latest` | 796 |
| `https://cdn.tailwindcss.com?plugins=forms,container-queries` | 477 |
| `https://cdn.tailwindcss.com` | 351 |
| `https://cdn.jsdelivr.net/npm/lucide@latest/dist/umd/lucide.min.js` | 16 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Bengali:wght@400;500;600;700&family=Source+Code+Pro:wght@500;600&display=swap` | 394 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Bengali:wght@400;500;600;700&family=Source+Code+Pro:wght@400;500;600&display=swap` | 308 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Bengali:wght@400;500;600;700&family=Source+Code+Pro:wght@400;500;600;700&display=swap` | 69 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Bengali:wght@400;500;600;700&display=swap` | 27 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Code+Pro:wght@400;500;600&display=swap` | 22 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Code+Pro:wght@400;600&display=swap` | 20 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Bengali:wght@400;500;600&family=Source+Code+Pro:wght@400;500;600&display=swap` | 18 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Code+Pro:wght@500;600&display=swap` | 10 |
| `https://fonts.googleapis.com/css2?family=Source+Code+Pro:wght@500;600&display=swap` | 9 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700&display=swap` | 2 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Bengali:wght@400;500;600;700&family=Source+Code+Pro:wght@500&display=swap` | 1 |
| `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@600;700&display=swap` | 1 |
| `https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500&family=Outfit:wght@500;600;700&display=swap` | 1 |

**Recommendation:** use a bundled, version-pinned icon package and locally managed fonts or a controlled font-loading strategy in production. Avoid `@latest` CDN references for production-critical UI assets.

## 13. Screen-by-screen register (all HTML files)

For each file: headings show the visible content hierarchy; controls list the first extracted button labels; fields list the first input/select/textarea descriptors; counts show major structures found in the HTML. This is a structural/content extraction, not a human visual screenshot review of every rendered viewport.

### 1. `acc_01_profile`
- **Family:** Account / Preferences
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/acc_01_profile/code.html`
- **Document title:** ACC-01 Profile — Pharmacy Fantasy
- **Headings:** Anirban Roy · Personal & Contact Information
- **Opening content/context:** ACC-01 Profile — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | Operations Home | My Profile
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 19,531 bytes.

### 2. `acc_02_edit_profile`
- **Family:** Account / Preferences
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/acc_02_edit_profile/code.html`
- **Document title:** ACC-02 Edit Profile — Pharmacy Fantasy
- **Headings:** Edit Profile
- **Opening content/context:** ACC-02 Edit Profile — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | My Profile | Edit Profile
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme · Save Changes
- **Field descriptors (sample):** text · tel · email · text · Name & phone number
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 16,653 bytes.

### 3. `acc_03_change_password`
- **Family:** Account / Preferences
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/acc_03_change_password/code.html`
- **Document title:** ACC-03 Change Password — Pharmacy Fantasy
- **Headings:** Change Password
- **Opening content/context:** ACC-03 Change Password — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | My Profile | Edit Profile
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme · Toggle current password visibility · Toggle new password visibility · Toggle confirm password visibility · Update Password
- **Field descriptors (sample):** Enter current password · Minimum 10 characters · Re-enter new password
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 18,505 bytes.

### 4. `acc_04_app_settings`
- **Family:** Account / Preferences
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/acc_04_app_settings/code.html`
- **Document title:** ACC-04 App Settings — Pharmacy Fantasy
- **Headings:** App Settings · Appearance & Theme · Display Language · Notification Preferences
- **Opening content/context:** ACC-04 App Settings — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | My Profile | App Settings
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme · Save Preferences · Active Light Surface High clarity for warehouse & daytime billing. · Dark Surface Reduced glare for night dispatch shifts. · System Default Follows OS light or dark preference.
- **Field descriptors (sample):** checkbox · checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 20,401 bytes.

### 5. `acc_05_language_selection`
- **Family:** Account / Preferences
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/acc_05_language_selection/code.html`
- **Document title:** ACC-05 Language Selection — Pharmacy Fantasy
- **Headings:** Language Selection · Order Queue & FEFO Allocation
- **Opening content/context:** ACC-05 Language Selection — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | My Profile | App Settings
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme · English (India) Selected Primary operational language with Inter & Source Code Pro. · বাংলা (Bengali) Regional পশ্চিমবঙ্গের খুচরা রসায়নবিদ ও ডেলিভারি কর্মীদের জন্য বাংলা ইন্টা… · Apply Language
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 17,021 bytes.

### 6. `acc_06_device_permissions`
- **Family:** Account / Preferences
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/acc_06_device_permissions/code.html`
- **Document title:** ACC-06 Device Permissions — Pharmacy Fantasy
- **Headings:** Device Permissions · Camera Access · Location (GPS) · Push Notifications
- **Opening content/context:** ACC-06 Device Permissions — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | My Profile | App Settings
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme · Manage in Browser · Enable Access · Manage in Browser
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 17,129 bytes.

### 7. `api_and_database_test_screens`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/api_and_database_test_screens/code.html`
- **Document title:** API & Database Test Screens — Pharmacy Fantasy QA
- **Headings:** Pharmacy Fantasy · API & Database QA · All QA Test Suites
- **Opening content/context:** API & Database Test Screens — Pharmacy Fantasy QA | Pharmacy Fantasy · API & Database QA | Live Runner Disconnected | 12 verification suites · Pre-execution specification & defect tracking · Zero fabricated passes | All
- **Button labels (sample):** All · Not Run · Blocked (Proposed) · Run Suite (Offline) · Copy
- **Field descriptors (sample):** Filter test, API op, table, defect...
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 0 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 65,053 bytes.

### 8. `api_error_and_state_library`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/api_error_and_state_library/code.html`
- **Document title:** API Error & State Library — Pharmacy Fantasy
- **Headings:** Pharmacy Fantasy · API Error & State Library · Affected API Operations · Affected Screens · Error Payload
- **Opening content/context:** API Error & State Library — Pharmacy Fantasy | Pharmacy Fantasy · API Error & State Library | 16 Reusable States | Standardized UI error components mapped to API contracts and role-based screens | All (16)
- **Button labels (sample):** All (16) · Auth · Data · Domain · System · Full Card · Inline Banner · Compact Toast · Copy
- **Field descriptors (sample):** Search state, HTTP, API, screen...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 50,602 bytes.

### 9. `auth_01_splash`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_01_splash/code.html`
- **Document title:** AUTH-01 Splash — Pharmacy Fantasy
- **Headings:** Pharmacy Fantasy
- **Opening content/context:** AUTH-01 Splash — Pharmacy Fantasy | Verified B2B Hub | v2.4.1 | EN / বাংলা | Pharmacy Fantasy
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 11,907 bytes.

### 10. `auth_02_portal_selector`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_02_portal_selector/code.html`
- **Document title:** AUTH-02 Portal Selector — Pharmacy Fantasy
- **Headings:** Select Your Pharmacy Fantasy Portal · Retail Shopkeeper (Chemist) · Delivery Personnel · Warehouse Staff · Operations Admin · Super Admin Governance
- **Opening content/context:** AUTH-02 Portal Selector — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Product Categories | How It Works
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 19,848 bytes.

### 11. `auth_03_login`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_03_login/code.html`
- **Document title:** AUTH-03 Login — Pharmacy Fantasy
- **Headings:** Sign in to Pharmacy Fantasy
- **Opening content/context:** AUTH-03 Login — Pharmacy Fantasy | Back to Portal | EN / বাংলা | Sign in to Pharmacy Fantasy | Enter your registered email or mobile number to access your role workspace.
- **Button labels (sample):** Show password · Sign In
- **Field descriptors (sample):** name@pharmacy.in or +91 98XXXXXXXX · Enter your password · checkbox
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 13,352 bytes.

### 12. `auth_04_registration`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_04_registration/code.html`
- **Document title:** AUTH-04 Registration — Pharmacy Fantasy
- **Headings:** Register for Pharmacy Fantasy
- **Opening content/context:** AUTH-04 Registration — Pharmacy Fantasy | Back to Sign In | Self-Service Onboarding | Register for Pharmacy Fantasy | Select your account type. Administrative and warehouse staff accounts are provisioned internally.
- **Button labels (sample):** Retail Shopkeeper Licensed chemist purchasing wholesale stock · Delivery Boy Distribution courier for assigned beats
- **Field descriptors (sample):** Full name · e.g. Ma Tara Pharmacy · +91 98XXXXXXXX · pharmacy@example.in · 19XXXXXXXXXXXXX · WB/KOL/20/XXXXX · date · Minimum 8 characters · Street address, landmark, PIN code, State · file
- **Structure:** 2 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 21,812 bytes.

### 13. `auth_05_otp_verification`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_05_otp_verification/code.html`
- **Document title:** AUTH-05 OTP Verification — Pharmacy Fantasy
- **Headings:** Verify your mobile number
- **Opening content/context:** AUTH-05 OTP Verification — Pharmacy Fantasy | Verify your mobile number | Enter the 6-digit verification code sent to | +91 98XXXXXX10 | .
- **Button labels (sample):** Verify Code
- **Field descriptors (sample):** Digit 1 · Digit 2 · Digit 3 · Digit 4 · Digit 5 · Digit 6
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 11,169 bytes.

### 14. `auth_06_forgot_password`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_06_forgot_password/code.html`
- **Document title:** AUTH-06 Forgot Password — Pharmacy Fantasy
- **Headings:** Reset your password
- **Opening content/context:** AUTH-06 Forgot Password — Pharmacy Fantasy | Reset your password | Enter your registered email or mobile number. If an active account matches, we will send recovery instructions. | Email or mobile number | *
- **Button labels (sample):** Send Recovery Instructions
- **Field descriptors (sample):** name@pharmacy.in or +91 98XXXXXXXX
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,828 bytes.

### 15. `auth_07_reset_password`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_07_reset_password/code.html`
- **Document title:** AUTH-07 Reset Password — Pharmacy Fantasy
- **Headings:** Set a new password
- **Opening content/context:** AUTH-07 Reset Password — Pharmacy Fantasy | Set a new password | Choose a strong password. Existing active sessions will be signed out once updated. | New Password | *
- **Button labels (sample):** Update Password
- **Field descriptors (sample):** Minimum 8 characters · Re-enter new password
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,494 bytes.

### 16. `auth_08_account_activation`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_08_account_activation/code.html`
- **Document title:** AUTH-08 Account Activation — Pharmacy Fantasy
- **Headings:** Account awaiting activation
- **Opening content/context:** AUTH-08 Account Activation — Pharmacy Fantasy | Pending Administrator Review | AUTH-08 | Account awaiting activation | Your registration details have been received. An Operations Admin or Super Admin must review your submitted information and activate your ro…
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,703 bytes.

### 17. `auth_09_session_expired`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_09_session_expired/code.html`
- **Document title:** AUTH-09 Session Expired — Pharmacy Fantasy
- **Headings:** Your session has expired
- **Opening content/context:** AUTH-09 Session Expired — Pharmacy Fantasy | Your session has expired | For your account security, you were signed out after a period of inactivity or session revocation. Sign in again to continue where you left … | Sign In Again
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 7,547 bytes.

### 18. `auth_10_access_denied`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_10_access_denied/code.html`
- **Document title:** AUTH-10 Access Denied — Pharmacy Fantasy
- **Headings:** Access denied
- **Opening content/context:** AUTH-10 Access Denied — Pharmacy Fantasy | 403 · Permission Required | Access denied | Your current role does not have permission to view this page or perform this action. Contact a Super Admin or Operations Admin if you believ… | Return to Dashboard
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 7,920 bytes.

### 19. `auth_11_verify_email`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_11_verify_email/code.html`
- **Document title:** AUTH-11 Verify Email — Pharmacy Fantasy
- **Headings:** Verify your email address
- **Opening content/context:** AUTH-11 Verify Email — Pharmacy Fantasy | Verify your email address | We sent a verification code to | pharmacy@example.in | . Confirm your email to receive KYC review updates and GST invoices.
- **Button labels (sample):** Confirm Email · Resend email
- **Field descriptors (sample):** e.g. 482910
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,107 bytes.

### 20. `auth_12_registration_success`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_12_registration_success/code.html`
- **Document title:** AUTH-12 Registration Success — Pharmacy Fantasy
- **Headings:** Registration submitted
- **Opening content/context:** AUTH-12 Registration Success — Pharmacy Fantasy | KYC Pending Approval | Registration submitted | Your application and KYC documents have been received. Wholesale pricing, order placement, and credit ledger access remain locked until an O… | Application ID
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,738 bytes.

### 21. `auth_13_account_verification_status`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_13_account_verification_status/code.html`
- **Document title:** AUTH-13 Account Verification Status — Pharmacy Fantasy
- **Headings:** Your account is under verification · Re-upload Drug License document · Application could not be approved · Your pharmacy account is active
- **Opening content/context:** AUTH-13 Account Verification Status — Pharmacy Fantasy | Verification State: | Pending | Correction Required | Rejected
- **Button labels (sample):** Pending · Correction Required · Rejected · Approved · Submit Correction
- **Field descriptors (sample):** file
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 16,496 bytes.

### 22. `auth_chemist_onboarding_19_routes_desktop`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_chemist_onboarding_19_routes_desktop/code.html`
- **Document title:** Authentication & Chemist Onboarding — Pharmacy Fantasy
- **Opening content/context:** Authentication & Chemist Onboarding — Pharmacy Fantasy | PF | Pharmacy Fantasy | 19 Auth & Onboarding Flows | Public Portal
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 113,001 bytes.

### 23. `auth_chemist_onboarding_19_routes_mobile`
- **Family:** Authentication
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/auth_chemist_onboarding_19_routes_mobile/code.html`
- **Document title:** Authentication & Chemist Onboarding — Pharmacy Fantasy
- **Opening content/context:** Authentication & Chemist Onboarding — Pharmacy Fantasy | PF | Pharmacy Fantasy | 19 Auth & Onboarding Flows | Public Portal
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 112,999 bytes.

### 24. `bil_01..09_invoices_challans_domain_suite_5_tables`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/bil_01..09_invoices_challans_domain_suite_5_tables/code.html`
- **Document title:** BIL-01..09 Invoices & Challans Domain Suite — Pharmacy Fantasy
- **Headings:** Invoice Register
- **Opening content/context:** BIL-01..09 Invoices & Challans Domain Suite — Pharmacy Fantasy | PF | Invoices & Challans | BIL-01..09 · 5 Tables | API Contract Legend
- **Button labels (sample):** + Create Challan
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 46,655 bytes.

### 25. `bn_db_01_delivery_dashboard_en`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/bn_db_01_delivery_dashboard_en/code.html`
- **Document title:** BN-DB-01 Delivery Dashboard (EN / বাংলা) — Pharmacy Fantasy
- **Headings:** Subhajit Das
- **Opening content/context:** BN-DB-01 Delivery Dashboard (EN / বাংলা) — Pharmacy Fantasy | Subhajit Das | Online · All PODs synced | EN | বাংলা
- **Button labels (sample):** EN · বাংলা · Sync State
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,039 bytes.

### 26. `bn_oa_01_operations_dashboard_en`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/bn_oa_01_operations_dashboard_en/code.html`
- **Document title:** BN-OA-01 Operations Dashboard (EN / বাংলা) — Pharmacy Fantasy
- **Headings:** Operations Dashboard · Credit & Overdue Exceptions · Recent Operational Activity
- **Opening content/context:** BN-OA-01 Operations Dashboard (EN / বাংলা) — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Dashboard | Orders & Dispatch
- **Button labels (sample):** Close navigation · Open navigation menu · EN · বাংলা · Toggle theme
- **Field descriptors (sample):** Search order #, chemist, challan or delivery run...
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 30,951 bytes.

### 27. `bn_rs_01_chemist_home_en`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/bn_rs_01_chemist_home_en/code.html`
- **Document title:** BN-RS-01 Chemist Home (EN / বাংলা) — Pharmacy Fantasy
- **Headings:** Maa Kali Medical Hall · Fast Reorder (Wholesale PTR)
- **Opening content/context:** BN-RS-01 Chemist Home (EN / বাংলা) — Pharmacy Fantasy | Maa Kali Medical Hall | DL 20B/21B | Verified | ·
- **Button labels (sample):** EN · বাংলা
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,306 bytes.

### 28. `bn_rs_02_medicine_catalogue_en`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/bn_rs_02_medicine_catalogue_en/code.html`
- **Document title:** BN-RS-02 Medicine Catalogue (EN / বাংলা) — Pharmacy Fantasy
- **Headings:** Medicine Catalogue
- **Opening content/context:** BN-RS-02 Medicine Catalogue (EN / বাংলা) — Pharmacy Fantasy | Medicine Catalogue | EN | বাংলা | Categories
- **Button labels (sample):** EN · বাংলা · All · Antibiotics · Gastro · Analgesics
- **Field descriptors (sample):** Search medicines
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 21,901 bytes.

### 29. `bn_rs_09_wholesale_cart_en`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/bn_rs_09_wholesale_cart_en/code.html`
- **Document title:** BN-RS-09 Wholesale Cart (EN / বাংলা) — Pharmacy Fantasy
- **Headings:** Wholesale Cart · Price Breakdown
- **Opening content/context:** BN-RS-09 Wholesale Cart (EN / বাংলা) — Pharmacy Fantasy | Wholesale Cart | 3 SKUs · Maa Kali Medical Hall | EN | বাংলা
- **Button labels (sample):** EN · বাংলা · - · + · - · + · - · +
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 22,576 bytes.

### 30. `bn_wh_22_warehouse_order_queue_en`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/bn_wh_22_warehouse_order_queue_en/code.html`
- **Document title:** BN-WH-22 Warehouse Order Queue (EN / বাংলা) — Pharmacy Fantasy
- **Headings:** New Orders Queue · Fulfilment Queue
- **Opening content/context:** BN-WH-22 Warehouse Order Queue (EN / বাংলা) — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Staff | Warehouse Dashboard | Fulfilment Queue
- **Button labels (sample):** Close navigation · Open navigation menu · EN · বাংলা · Toggle theme · All (5) · Newly Placed (3) · Allocating (1) · Picking (1)
- **Field descriptors (sample):** Search orders
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 1 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 32,563 bytes.

### 31. `bulk_data_table_preview`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/bulk_data_table_preview/code.html`
- **Document title:** BULK-01 — Bulk Data Table Preview | Pharmacy Fantasy
- **Headings:** products · Export Preview — products · Import Validation — products
- **Opening content/context:** BULK-01 — Bulk Data Table Preview | Pharmacy Fantasy | BD | Bulk Data Preview | 62 Datasets | Back
- **Button labels (sample):** Back · Table · JSON View · Export Preview · Import Validation · Reset filters · Copy JSON · First · Prev · Next · Last · CSV
- **Field descriptors (sample):** Filter 62 tables... · Search ID, name, FK, GSTIN... · select · select · select · Paste JSON array of rows to validate...
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 83,516 bytes.

### 32. `cat_01..10_product_catalogue_domain_suite_6_tables`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/cat_01..10_product_catalogue_domain_suite_6_tables/code.html`
- **Document title:** Pharmacy Fantasy — Product Catalogue Domain Suite
- **Headings:** Product Directory
- **Opening content/context:** Pharmacy Fantasy — Product Catalogue Domain Suite | PF | Product Catalogue | 6 Tables • 10 Screens | POST /graphql
- **Button labels (sample):** Dark Mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 28,314 bytes.

### 33. `chemist_onboarding_api_flow`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/chemist_onboarding_api_flow/code.html`
- **Document title:** FLOW-01 — Chemist Onboarding API Flow | Pharmacy Fantasy
- **Headings:** Chemist Onboarding API Flow · Database Writes & Mutations · Live Linked Record State
- **Opening content/context:** FLOW-01 — Chemist Onboarding API Flow | Pharmacy Fantasy | API | Chemist Onboarding API Flow | 5 PROPOSED · 1 DOCUMENTED | End-to-end state machine: Registration → User Profile → Documents → Verification → Credit Review → Catalogue Access
- **Button labels (sample):** Reset · Execute Step 1
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 7 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 30,526 bytes.

### 34. `com_01_notifications_inbox`
- **Family:** Shared / Common
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/com_01_notifications_inbox/code.html`
- **Document title:** COM-01 Notifications Inbox — Pharmacy Fantasy
- **Headings:** Notifications Inbox · No matching notifications
- **Opening content/context:** COM-01 Notifications Inbox — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | Workspace | Operations Home
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme · Mark all as read · All (6) · Unread ( 3 ) · Orders · Stock & Expiry · Delivery & POD · Credit & GST · Mark read · Mark read
- **Field descriptors (sample):** Search notifications, order IDs, batches...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 39,889 bytes.

### 35. `com_02_notification_detail`
- **Family:** Shared / Common
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/com_02_notification_detail/code.html`
- **Document title:** COM-02 Notification Detail — Pharmacy Fantasy
- **Headings:** New wholesale order ORD-WB-2026-0842 placed · Event Summary · Delivery & Audit Metadata
- **Opening content/context:** COM-02 Notification Detail — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | Operations Home | Notifications
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme · Mark as Read
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 19,757 bytes.

### 36. `com_03_activity_timeline`
- **Family:** Shared / Common
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/com_03_activity_timeline/code.html`
- **Document title:** COM-03 Activity Timeline — Pharmacy Fantasy
- **Headings:** Activity Timeline · Today · 14 Dec 2026
- **Opening content/context:** COM-03 Activity Timeline — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | Operations Home | Notifications
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Filter by actor, action, or record ID... · Filter by module
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 20,432 bytes.

### 37. `com_04_unified_notifications_inbox`
- **Family:** Shared / Common
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/com_04_unified_notifications_inbox/code.html`
- **Document title:** COM-04 Unified Notifications Inbox — Pharmacy Fantasy
- **Headings:** Notifications Inbox
- **Opening content/context:** COM-04 Unified Notifications Inbox — Pharmacy Fantasy | Pharmacy Fantasy | Unified Notification Hub | Notification Center | Inbox
- **Button labels (sample):** Close navigation · Open navigation menu · Mark all as read · Super Admin · Operations Admin · Warehouse Manager · Retail Chemist · Delivery Boy · All · Unread · Read
- **Field descriptors (sample):** Search order IDs, batches, chemists, alerts... · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 32,254 bytes.

### 38. `com_05_unified_notification_detail`
- **Family:** Shared / Common
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/com_05_unified_notification_detail/code.html`
- **Document title:** COM-05 Unified Notification Detail — Pharmacy Fantasy
- **Headings:** Wholesale order ORD-2026-8845 ready for review
- **Opening content/context:** COM-05 Unified Notification Detail — Pharmacy Fantasy | Pharmacy Fantasy | Unified Notification Hub | Notification Center | Inbox
- **Button labels (sample):** Close navigation · Open navigation menu · Mark as Read
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 17,354 bytes.

### 39. `com_06_account_notification_preferences`
- **Family:** Shared / Common
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/com_06_account_notification_preferences/code.html`
- **Document title:** COM-06 Account Notification Preferences — Pharmacy Fantasy
- **Headings:** Notification Preferences · Category Channels
- **Opening content/context:** COM-06 Account Notification Preferences — Pharmacy Fantasy | Pharmacy Fantasy | Unified Notification Hub | Notification Center | Inbox
- **Button labels (sample):** Close navigation · Open navigation menu · Save Preferences
- **Field descriptors (sample):** checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 19,336 bytes.

### 40. `complete_database_api_screen_graph`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/complete_database_api_screen_graph/code.html`
- **Document title:** Complete Database API Screen Graph — Pharmacy Fantasy
- **Headings:** Pharmacy Fantasy · Complete Architecture Graph
- **Opening content/context:** Complete Database API Screen Graph — Pharmacy Fantasy | Pharmacy Fantasy · Complete Architecture Graph | 6-Layer Topology | Database Tables ↔ GraphQL APIs ↔ Services ↔ Screens ↔ Routes ↔ User Roles | Orphans & Broken (5)
- **Button labels (sample):** Orphans & Broken (5) · Reset
- **Field descriptors (sample):** Search any node... · select · select · select · select · select · select · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 1 SVG/canvas element(s), 37,939 bytes.

### 41. `complete_overlay_modal_registry`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/complete_overlay_modal_registry/code.html`
- **Document title:** Complete Overlay & Modal Registry — Pharmacy Fantasy
- **Headings:** Complete Panels, Drawers, Sheets & Popups Registry · Overlay Preview
- **Opening content/context:** Complete Overlay & Modal Registry — Pharmacy Fantasy | 74 Panel & Popup Records | 864 Screens Audited | Left · Right · Up · Down · Center | Complete Panels, Drawers, Sheets & Popups Registry
- **Button labels (sample):** All · Left · Right · Up (Top) · Down (Bottom) · Center · Close
- **Field descriptors (sample):** Filter by ID, DOM selector, role, or screen...
- **Structure:** 0 form(s), 1 table(s), 1 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 82,643 bytes.

### 42. `complete_panel_architecture_coverage_matrix`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/complete_panel_architecture_coverage_matrix/code.html`
- **Document title:** Complete Panel Architecture & Coverage Matrix — Pharmacy Fantasy
- **Headings:** Complete Left, Center, Right, Top & Bottom Panel Coverage Matrix · Desktop Shell Anatomy · Mobile Shell Anatomy
- **Opening content/context:** Complete Panel Architecture & Coverage Matrix — Pharmacy Fantasy | 11 Panel Regions Audited | 242+ Views Covered | Complete Left, Center, Right, Top & Bottom Panel Coverage Matrix | Right contextual panels are included only where additive (such as Checkout or Print Preview) and intentionally omitted on wide tables and 39…
- **Button labels (sample):** All Apps (11) · Desktop Admin & WH · Mobile PWA & Android
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 58,057 bytes.

### 43. `complete_route_and_api_coverage_audit`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/complete_route_and_api_coverage_audit/code.html`
- **Document title:** Complete Route & API Coverage Audit — Pharmacy Fantasy
- **Headings:** Pharmacy Fantasy · Complete Route & API Coverage Audit · All Routes (116)
- **Opening content/context:** Complete Route & API Coverage Audit — Pharmacy Fantasy | Pharmacy Fantasy · Complete Route & API Coverage Audit | 116 Routes · 596 Screens | 13-point verification across routes, screens, RBAC, tables, GraphQL ops, UI states, and workflows | Coverage Matrix
- **Button labels (sample):** Coverage Matrix · Issue List ( )
- **Field descriptors (sample):** Filter route, path, issue...
- **Structure:** 0 form(s), 2 table(s), 0 dialog semantics, 0 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 123,084 bytes.

### 44. `connected_role_based_user_journeys_7_workflows`
- **Family:** QA / Prototype / Domain
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/connected_role_based_user_journeys_7_workflows/code.html`
- **Document title:** Connected Role-Based User Journeys — Pharmacy Fantasy
- **Opening content/context:** Connected Role-Based User Journeys — Pharmacy Fantasy | Pharmacy Fantasy | 7 Cross-Role Journeys | Connected Handoff Prototype | Live Role Sync
- **Button labels (sample):** Previous Step · Advance Handoff →
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 74,382 bytes.

### 45. `dark_mode_account_comms_support_family`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/dark_mode_account_comms_support_family/code.html`
- **Document title:** Dark Mode — Account, Comms & Support Family
- **Headings:** Account & Support (Dark Mode)
- **Opening content/context:** Dark Mode — Account, Comms & Support Family | Account & Support (Dark Mode) | English / বাংলা | COM-01 Notification | Order ORD-2026-4115 Dispatched
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 7,838 bytes.

### 46. `dark_mode_delivery_boy_mobile_family`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/dark_mode_delivery_boy_mobile_family/code.html`
- **Document title:** Dark Mode — Delivery Boy Mobile Family
- **Headings:** Stop #3 · Maa Kali Medical
- **Opening content/context:** Dark Mode — Delivery Boy Mobile Family | Stop #3 · Maa Kali Medical | CHL-2026-0918 · Dark Mode | In Transit | POD Signature Canvas (#0F172A)
- **Button labels (sample):** Confirm Delivery & POD
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,567 bytes.

### 47. `dark_mode_design_system_component_tokens`
- **Family:** Design System / Direction
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/dark_mode_design_system_component_tokens/code.html`
- **Document title:** Dark Mode — Design System & Component Tokens
- **Headings:** Pharmacy Fantasy — Dark Mode Tokens & Surfaces · Dark Semantic Badges & Alerts · Dark Inputs, Dialogs & Document Surface
- **Opening content/context:** Dark Mode — Design System & Component Tokens | Dark Mode System | Pharmacy Fantasy — Dark Mode Tokens & Surfaces | App #0B1120 · Card #1E293B · Secondary #0F172A · Border #334155 · Text #F8FAFC / #CBD5E1 / #94A3B8 | Secondary
- **Button labels (sample):** Secondary · Primary Action
- **Field descriptors (sample):** Chemist · Payment Mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,957 bytes.

### 48. `dark_mode_operations_admin_family`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/dark_mode_operations_admin_family/code.html`
- **Document title:** Dark Mode — Operations Admin Family
- **Headings:** OA-02 Order & Credit Management (Dark Mode) · Wholesale Orders Queue
- **Opening content/context:** Dark Mode — Operations Admin Family | Pharmacy Fantasy | Operations Admin | Dashboard | Orders
- **Button labels (sample):** + Verify Chemist · Send to Warehouse
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 1 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 12,838 bytes.

### 49. `dark_mode_public_auth_family`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/dark_mode_public_auth_family/code.html`
- **Document title:** Dark Mode — Public & Auth Family
- **Headings:** Pharmacy Fantasy · Session Timed Out · Sign out of Pharmacy Fantasy?
- **Opening content/context:** Dark Mode — Public & Auth Family | Pharmacy Fantasy | Wholesale B2B Sign In · Dark Mode | Mobile Number / Staff ID | 6-Digit OTP
- **Button labels (sample):** Verify & Sign In · Cancel · Sign Out
- **Field descriptors (sample):** text · text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 12,122 bytes.

### 50. `dark_mode_retail_shopkeeper_mobile_family`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/dark_mode_retail_shopkeeper_mobile_family/code.html`
- **Document title:** Dark Mode — Retail Shopkeeper Mobile Family
- **Headings:** Maa Kali Medical Hall
- **Opening content/context:** Dark Mode — Retail Shopkeeper Mobile Family | Maa Kali Medical Hall | Wholesale Catalogue · Dark Mode | Headroom ₹1.25L | Augmentin 625 Duo (10s)
- **Button labels (sample):** + Add
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,890 bytes.

### 51. `dark_mode_super_admin_family`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/dark_mode_super_admin_family/code.html`
- **Document title:** Dark Mode — Super Admin Family
- **Headings:** SA-01 Super Admin Dashboard (Dark Mode) · 7-Day Wholesale Revenue Trend (Dark Chart)
- **Opening content/context:** Dark Mode — Super Admin Family | Pharmacy Fantasy | Super Admin | Dashboard | Sales Analytics
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 10,041 bytes.

### 52. `dark_mode_warehouse_gst_invoice_family`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/dark_mode_warehouse_gst_invoice_family/code.html`
- **Document title:** Dark Mode — Warehouse & GST Invoice Family
- **Headings:** WH-35 GST Invoice Preview & FEFO (Dark Mode) · FEFO Batch Allocation · Tax Invoice Document Surface
- **Opening content/context:** Dark Mode — Warehouse & GST Invoice Family | Pharmacy Fantasy | Warehouse Floor | Dashboard | Batch FEFO
- **Button labels (sample):** Issue & Print Tax Invoice
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 12,761 bytes.

### 53. `data_01_deterministic_sample_data_explorer_all_tables_50_1_000_rows`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/data_01_deterministic_sample_data_explorer_all_tables_50_1_000_rows/code.html`
- **Document title:** DATA-01 — Deterministic Sample Data Explorer | Pharmacy Fantasy
- **Headings:** products
- **Opening content/context:** DATA-01 — Deterministic Sample Data Explorer | Pharmacy Fantasy | DB | Sample Data Registry | 62 Tables · Seeded | 1,000 ROWS
- **Button labels (sample):** JSON / SQL Seed · Prev · Next
- **Field descriptors (sample):** Filter 62 tables... · Search rows...
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 44,065 bytes.

### 54. `database_api_route_screen_technical_mapping`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/database_api_route_screen_technical_mapping/code.html`
- **Document title:** Database, API, Route & Screen Mapping — Pharmacy Fantasy
- **Headings:** Database, API, Route & Screen Technical Mapping · Screen Technical Spec
- **Opening content/context:** Database, API, Route & Screen Mapping — Pharmacy Fantasy | API.md Missing | 0 Documented | Database, API, Route & Screen Technical Mapping | Full 15-dimension technical contract per screen group. No proposed operation is marked as implemented.
- **Button labels (sample):** All Groups (11) · Proposed Ops · With Future Subs · Close
- **Structure:** 0 form(s), 1 table(s), 1 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 61,388 bytes.

### 55. `del_01..12_delivery_domain_suite_7_tables`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_01..12_delivery_domain_suite_7_tables/code.html`
- **Document title:** DEL-01..12 Delivery Domain Suite — Pharmacy Fantasy
- **Headings:** Delivery Dashboard
- **Opening content/context:** DEL-01..12 Delivery Domain Suite — Pharmacy Fantasy | PF | Delivery Domain | DEL-01..12 · 7 Tables | API Contract Legend
- **Button labels (sample):** Live GPS (Future Sub) · Assign Delivery
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 42,224 bytes.

### 56. `del_01_rider_onboarding_delivery_onboarding`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_01_rider_onboarding_delivery_onboarding/code.html`
- **Document title:** DEL-01 Rider Onboarding — Pharmacy Fantasy Courier
- **Headings:** Set Up Your Courier Device
- **Opening content/context:** DEL-01 Rider Onboarding — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Allow
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 42,466 bytes.

### 57. `del_02_rider_verification_delivery_verification`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_02_rider_verification_delivery_verification/code.html`
- **Document title:** DEL-02 Rider Verification — Pharmacy Fantasy Courier
- **Opening content/context:** DEL-02 Rider Verification — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 37,624 bytes.

### 58. `del_03_rider_login_delivery_login`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_03_rider_login_delivery_login/code.html`
- **Document title:** DEL-03 Rider Login — Pharmacy Fantasy Courier
- **Opening content/context:** DEL-03 Rider Login — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · tel · password
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 37,071 bytes.

### 59. `del_04_courier_dashboard_delivery_dashboard`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_04_courier_dashboard_delivery_dashboard/code.html`
- **Document title:** DEL-04 Courier Dashboard — Pharmacy Fantasy
- **Headings:** Maa Kali Medical Hall · Cash & UPI Collection
- **Opening content/context:** DEL-04 Courier Dashboard — Pharmacy Fantasy | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Maps
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 44,316 bytes.

### 60. `del_05_duty_availability_delivery_availability`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_05_duty_availability_delivery_availability/code.html`
- **Document title:** DEL-05 Duty Availability — Pharmacy Fantasy Courier
- **Opening content/context:** DEL-05 Duty Availability — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · duty · duty · duty
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 37,530 bytes.

### 61. `del_06_trip_assignments_delivery_assignments`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_06_trip_assignments_delivery_assignments/code.html`
- **Document title:** DEL-06 Trip Assignments — Pharmacy Fantasy Courier
- **Headings:** Maa Kali Medical Hall · Saha Pharmacy & Surgical
- **Opening content/context:** DEL-06 Trip Assignments — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Go · Call
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 41,490 bytes.

### 62. `del_07_new_trip_offer_delivery_assignments_new`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_07_new_trip_offer_delivery_assignments_new/code.html`
- **Document title:** DEL-07 New Trip Offer — Pharmacy Fantasy Courier
- **Opening content/context:** DEL-07 New Trip Offer — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 37,598 bytes.

### 63. `del_08_stop_execution_pod_delivery_assignments_id`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_08_stop_execution_pod_delivery_assignments_id/code.html`
- **Document title:** DEL-08 Stop Execution & POD — Pharmacy Fantasy Courier
- **Headings:** Proof of Delivery (POD) · Payment Mode
- **Opening content/context:** DEL-08 Stop Execution & POD — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Navigate GPS · Call Chemist · Capture Carton Photo · Chemist Signature · Credit Order · Cash Collected · UPI QR Paid
- **Field descriptors (sample):** Jump to page... · Enter PIN from Chemist app
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 43,120 bytes.

### 64. `del_09_delivery_history_delivery_history`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_09_delivery_history_delivery_history/code.html`
- **Document title:** DEL-09 Delivery History — Pharmacy Fantasy Courier
- **Opening content/context:** DEL-09 Delivery History — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 37,389 bytes.

### 65. `del_10_rider_notifications_delivery_notifications`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_10_rider_notifications_delivery_notifications/code.html`
- **Document title:** DEL-10 Rider Notifications — Pharmacy Fantasy Courier
- **Opening content/context:** DEL-10 Rider Notifications — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 36,847 bytes.

### 66. `del_11_rider_profile_delivery_profile`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_11_rider_profile_delivery_profile/code.html`
- **Document title:** DEL-11 Rider Profile — Pharmacy Fantasy Courier
- **Opening content/context:** DEL-11 Rider Profile — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 37,567 bytes.

### 67. `del_12_offline_device_settings_delivery_settings`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_12_offline_device_settings_delivery_settings/code.html`
- **Document title:** DEL-12 Offline & Device Settings — Pharmacy Fantasy Courier
- **Opening content/context:** DEL-12 Offline & Device Settings — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · checkbox · checkbox · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 37,323 bytes.

### 68. `del_13_courier_help_hub_desk_delivery_help`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_13_courier_help_hub_desk_delivery_help/code.html`
- **Document title:** DEL-13 Courier Help & Hub Desk — Pharmacy Fantasy Courier
- **Headings:** Quick Field Protocols
- **Opening content/context:** DEL-13 Courier Help & Hub Desk — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Call Hub Dispatch (+91 33 4090 2299)
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 39,985 bytes.

### 69. `del_14_trip_detail`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_14_trip_detail/code.html`
- **Document title:** DEL-14 Trip Detail — Pharmacy Fantasy Courier
- **Headings:** Behala Central Hub · Bay B2 · Delivery Stop Sequence · Maa Kali Medical Hall · Saha Pharmacy & Surgical · New Life Drug House · Roy Chowdhury Chemists
- **Opening content/context:** DEL-14 Trip Detail — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 44,388 bytes.

### 70. `del_15_multi_stop_routes`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_15_multi_stop_routes/code.html`
- **Document title:** DEL-15 Multi-Stop Routes — Pharmacy Fantasy Courier
- **Headings:** Optimized Stop Sequence · Saha Pharmacy & Surgical
- **Opening content/context:** DEL-15 Multi-Stop Routes — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 1 SVG/canvas element(s), 42,730 bytes.

### 71. `del_16_turn_by_turn_navigation`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_16_turn_by_turn_navigation/code.html`
- **Document title:** DEL-16 Turn-by-Turn Navigation — Pharmacy Fantasy Courier
- **Headings:** Saha Pharmacy & Surgical
- **Opening content/context:** DEL-16 Turn-by-Turn Navigation — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Call
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 1 SVG/canvas element(s), 42,633 bytes.

### 72. `del_17_warehouse_pickup_verification`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_17_warehouse_pickup_verification/code.html`
- **Document title:** DEL-17 Warehouse Pickup Verification — Pharmacy Fantasy Courier
- **Headings:** Scan Gate Pass or Carton · Order Cartons to Load (4 Orders)
- **Opening content/context:** DEL-17 Warehouse Pickup Verification — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Scan Carton Barcode
- **Field descriptors (sample):** Jump to page... · checkbox · checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 44,389 bytes.

### 73. `del_18_in_transit_trip_progress`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_18_in_transit_trip_progress/code.html`
- **Document title:** DEL-18 In-Transit Trip Progress — Pharmacy Fantasy Courier
- **Headings:** Trip Progress · Saha Pharmacy & Surgical · Remaining Stops (2) · Completed (1)
- **Opening content/context:** DEL-18 In-Transit Trip Progress — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Call
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 43,558 bytes.

### 74. `del_19_delivery_stop_arrival`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_19_delivery_stop_arrival/code.html`
- **Document title:** DEL-19 Delivery Stop & Arrival — Pharmacy Fantasy Courier
- **Headings:** Saha Pharmacy & Surgical · Handover & Collection
- **Opening content/context:** DEL-19 Delivery Stop & Arrival — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Call Chemist
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 42,803 bytes.

### 75. `del_20_recipient_verification`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_20_recipient_verification/code.html`
- **Document title:** DEL-20 Recipient Verification — Pharmacy Fantasy Courier
- **Headings:** Quantity & Carton Check · Recipient Details
- **Opening content/context:** DEL-20 Recipient Verification — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Owner / Pharmacist · Store Manager · Counter Staff · Authorized Helper
- **Field descriptors (sample):** Jump to page... · checkbox · text · number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 43,659 bytes.

### 76. `del_21_signature_shop_stamp`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_21_signature_shop_stamp/code.html`
- **Document title:** DEL-21 Signature & Shop Stamp — Pharmacy Fantasy Courier
- **Headings:** Recipient Signature Pad · Chemist Shop Stamp Photo
- **Opening content/context:** DEL-21 Signature & Shop Stamp — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Clear
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 1 SVG/canvas element(s), 39,317 bytes.

### 77. `del_22_proof_of_delivery_summary`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_22_proof_of_delivery_summary/code.html`
- **Document title:** DEL-22 Proof of Delivery Summary — Pharmacy Fantasy Courier
- **Headings:** POD Validation Gate · Invoice INV-2026-4421
- **Opening content/context:** DEL-22 Proof of Delivery Summary — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 39,805 bytes.

### 78. `del_23_pod_camera_capture`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_23_pod_camera_capture/code.html`
- **Document title:** DEL-23 POD Camera Capture — Pharmacy Fantasy Courier
- **Opening content/context:** DEL-23 POD Camera Capture — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Carton Photo · Shop Stamp
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 40,922 bytes.

### 79. `del_24_payment_collection_receipt`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_24_payment_collection_receipt/code.html`
- **Document title:** DEL-24 Payment Collection & Receipt — Pharmacy Fantasy Courier
- **Headings:** Select Collection Method · Receipt Preview
- **Opening content/context:** DEL-24 Payment Collection & Receipt — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Cash ₹4,250 · UPI QR
- **Field descriptors (sample):** Jump to page... · number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 43,181 bytes.

### 80. `del_25_failed_delivery_report`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_25_failed_delivery_report/code.html`
- **Document title:** DEL-25 Failed Delivery Report — Pharmacy Fantasy Courier
- **Headings:** Select Failure Reason · Closed Shop Photo Proof
- **Opening content/context:** DEL-25 Failed Delivery Report — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · failReason · failReason · failReason · failReason · text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 38,879 bytes.

### 81. `del_26_return_to_warehouse`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_26_return_to_warehouse/code.html`
- **Document title:** DEL-26 Return to Warehouse — Pharmacy Fantasy Courier
- **Headings:** New Life Drug House · Hub Return Handover
- **Opening content/context:** DEL-26 Return to Warehouse — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 38,059 bytes.

### 82. `del_27_cash_settlement`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_27_cash_settlement/code.html`
- **Document title:** DEL-27 Cash Settlement — Pharmacy Fantasy Courier
- **Headings:** Cash Collected Breakdown
- **Opening content/context:** DEL-27 Cash Settlement — Pharmacy Fantasy Courier | Pharmacy Fantasy | Delivery Rider | Filter Delivery Rider pages | Courier Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Enter 4-digit Cashier PIN
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 39,136 bytes.

### 83. `del_app_delivery_android_complete_application_15_screens`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/del_app_delivery_android_complete_application_15_screens/code.html`
- **Document title:** DEL-APP — Delivery Android Application | Pharmacy Fantasy
- **Opening content/context:** DEL-APP — Delivery Android Application | Pharmacy Fantasy | 14:58 · 5G | DRV-309 · GPS ON | Bikramjit Ghosh · Fleet | Auth Scope: driver_id = DRV-309
- **Button labels (sample):** All 15 Android Screens · Online (0 Queued) · Home · Trips · Stops · POD · COD
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 32,166 bytes.

### 84. `delivery_android_27_views`
- **Family:** Delivery
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/delivery_android_27_views/code.html`
- **Document title:** Delivery Android — Pharmacy Fantasy
- **Opening content/context:** Delivery Android — Pharmacy Fantasy | Menu (27) | Arjun Das • Rider | On Duty • Online | Online
- **Button labels (sample):** Menu (27) · Online · Home · Trips · Stops · Cash · Close
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 78,753 bytes.

### 85. `direction_a_clinical_enterprise`
- **Family:** Design System / Direction
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/direction_a_clinical_enterprise/code.html`
- **Document title:** Direction A — Clinical Enterprise | Pharmacy Fantasy
- **Headings:** Clinical Enterprise · Super Admin Dashboard · Sales & Order Trend · Critical Exceptions · Recent Wholesale Orders · Recent Activity · Warehouse Dashboard
- **Opening content/context:** Direction A — Clinical Enterprise | Pharmacy Fantasy | Direction A | Clinical Enterprise | Cool white/slate surfaces · Emerald (#047857) actions · Inter + Source Code Pro · Crisp 1px borders & high data density | #F8FAFC Surface
- **Structure:** 0 form(s), 2 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 1 SVG/canvas element(s), 34,731 bytes.

### 86. `direction_b_modern_operations_saas`
- **Family:** Design System / Direction
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/direction_b_modern_operations_saas/code.html`
- **Document title:** Direction B — Modern Operations SaaS | Pharmacy Fantasy
- **Headings:** Modern Operations SaaS · Super Admin Dashboard · Sales & Order Trend · Critical Exceptions · Recent Wholesale Orders · Recent Activity · Warehouse Dashboard
- **Opening content/context:** Direction B — Modern Operations SaaS | Pharmacy Fantasy | Direction B | Modern Operations SaaS | Warm stone neutrals (#FAF9F6) · Emerald-teal (#0F766E) accent · Plus Jakarta Sans + Inter · Calm compact density | #FAF9F6 Warm Stone
- **Structure:** 0 form(s), 2 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 1 SVG/canvas element(s), 35,233 bytes.

### 87. `direction_c_premium_pharmacy_network`
- **Family:** Design System / Direction
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/direction_c_premium_pharmacy_network/code.html`
- **Document title:** Direction C — Premium Pharmacy Network | Pharmacy Fantasy
- **Headings:** Premium Pharmacy Network · Super Admin Dashboard · Sales & Order Trend · Critical Exceptions · Recent Wholesale Orders · Recent Activity · Warehouse Dashboard
- **Opening content/context:** Direction C — Premium Pharmacy Network | Pharmacy Fantasy | Direction C | Premium Pharmacy Network | Refined Outfit + DM Sans typography · Subtle forest/sage (#166534) accent · Spacious 16px cards & strong hierarchy | #F6F8F7 Alabaster
- **Structure:** 0 form(s), 2 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 1 SVG/canvas element(s), 35,642 bytes.

### 88. `example_bulk_seed_data_manager`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/example_bulk_seed_data_manager/code.html`
- **Document title:** Example — Bulk Seed Data Manager | Pharmacy Fantasy
- **Headings:** Bulk Seed Data Manager · Rollback Preview (Dry Run)
- **Opening content/context:** Example — Bulk Seed Data Manager | Pharmacy Fantasy | Pharmacy Fantasy | Example Screen | QA & Relational Seed Data Sandbox | Reference Sandbox · Non-Production
- **Button labels (sample):** Toggle theme · 1. Preview · 2. Validate · 3. Import · Rollback Preview · Planned Rows · Existing Parent Rows · Foreign-Key Errors · Duplicates · Invalid Data · Import Result · Close
- **Field descriptors (sample):** select · select · select · select · select · select · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 42,351 bytes.

### 89. `fin_01..10_finance_ledger_domain_suite_7_tables`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/fin_01..10_finance_ledger_domain_suite_7_tables/code.html`
- **Document title:** FIN-01..10 Finance & Ledger Domain Suite — Pharmacy Fantasy
- **Headings:** Payment Register
- **Opening content/context:** FIN-01..10 Finance & Ledger Domain Suite — Pharmacy Fantasy | PF | Finance & Ledger | FIN-01..10 · 7 Tables | API Contract Legend
- **Button labels (sample):** + Record Advance
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 40,627 bytes.

### 90. `final_pharmacy_fantasy_design_handoff_index`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/final_pharmacy_fantasy_design_handoff_index/code.html`
- **Document title:** Final Pharmacy Fantasy Design Handoff Index
- **Headings:** Final Pharmacy Fantasy Design Handoff Index · Design Kit & Tokens · Shells & Components · Public & Admin Apps · Warehouse & Mobile · Panels & Journeys · QA Audits & Handoff
- **Opening content/context:** Final Pharmacy Fantasy Design Handoff Index | Final Pharmacy Fantasy Design Handoff Index | Single-source-of-truth handoff registry verified against the live Stitch canvas (706 nodes). Tracks all 28 required deliverables across Stag… | 28 / 28 Handoff Items | 15 Canonical Apps
- **Button labels (sample):** All 28 Items · 1–12 Design Kit · 13–19 Screens · 20–24 Registries & Flows · 25–28 QA & Coverage
- **Field descriptors (sample):** Filter handoff items
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 74,166 bytes.

### 91. `final_screen_coverage_duplicate_audit_dashboard`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/final_screen_coverage_duplicate_audit_dashboard/code.html`
- **Document title:** Final Screen Coverage & Duplicate Audit Dashboard
- **Headings:** Final Screen Coverage & Duplicate Audit Dashboard · 1. Canonical Role, Route & Responsive Coverage Matrix · 2. Duplicate Page & Component Resolution · 3. Consistency, States & Accessibility Verification · Status Colors · Naming & Spacing · Navigation & Controls
- **Opening content/context:** Final Screen Coverage & Duplicate Audit Dashboard | Final Screen Coverage & Duplicate Audit Dashboard | Cross-workspace verification of all routes, roles, components, templates, modals, drawers, responsive viewports (360px–1920px), user journey… | 15 Canonical Apps Clean | 185+ Routes Covered
- **Button labels (sample):** All Sections · Role & Route Coverage · Duplicate Resolution · Consistency & States · Journeys, Panels & Modals
- **Field descriptors (sample):** Filter audit rows
- **Structure:** 0 form(s), 3 table(s), 0 dialog semantics, 5 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 73,348 bytes.

### 92. `final_stitch_handoff`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/final_stitch_handoff/code.html`
- **Document title:** Final Stitch Handoff — Pharmacy Fantasy
- **Headings:** Pharmacy Fantasy · Final Stitch Engineering Handoff
- **Opening content/context:** Final Stitch Handoff — Pharmacy Fantasy | Pharmacy Fantasy · Final Stitch Engineering Handoff | UI Prototypes Ready · Backend & DB Not Implemented | Production handoff package: Next.js + Apollo Client + FastAPI + Strawberry GraphQL + PostgreSQL | Handoff Package (16)
- **Field descriptors (sample):** Search handoff sections...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 30,590 bytes.

### 93. `iam_01..14_identity_access_domain_suite_12_tables`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/iam_01..14_identity_access_domain_suite_12_tables/code.html`
- **Document title:** Pharmacy Fantasy — Identity & Access Domain Suite
- **Headings:** User List
- **Opening content/context:** Pharmacy Fantasy — Identity & Access Domain Suite | PF | Identity & Access | 12 Tables • 14 Screens | POST /graphql
- **Button labels (sample):** Dark Mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 39,497 bytes.

### 94. `inv_01..13_inventory_domain_suite_8_tables`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/inv_01..13_inventory_domain_suite_8_tables/code.html`
- **Document title:** INV-01..13 Inventory Domain Suite — Pharmacy Fantasy
- **Headings:** Inventory Overview
- **Opening content/context:** INV-01..13 Inventory Domain Suite — Pharmacy Fantasy | PF | Inventory Domain | INV-01..13 · 8 Tables | API Contract Legend
- **Field descriptors (sample):** select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 87,926 bytes.

### 95. `leg_01_privacy_policy`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/leg_01_privacy_policy/code.html`
- **Document title:** LEG-01 Privacy Policy — Pharmacy Fantasy
- **Headings:** Privacy Policy · 1. Information We Collect · 2. Operational & Regulatory Use · 3. Device Permissions & Location · 4. Data Retention & Statutory Compliance
- **Opening content/context:** LEG-01 Privacy Policy — Pharmacy Fantasy | Pharmacy Fantasy | Legal & Compliance | Operations Home | Privacy Policy
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 14,520 bytes.

### 96. `leg_02_terms_and_conditions`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/leg_02_terms_and_conditions/code.html`
- **Document title:** LEG-02 Terms and Conditions — Pharmacy Fantasy
- **Headings:** Terms and Conditions · 1. Eligible B2B Accounts & Licensing · 2. Order Acceptance, Credit Limits & FEFO · 3. Delivery Challans, POD & Returns · 4. Statutory GST Billing & Settlements
- **Opening content/context:** LEG-02 Terms and Conditions — Pharmacy Fantasy | Pharmacy Fantasy | Legal & Compliance | Operations Home | Privacy Policy
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 14,419 bytes.

### 97. `mob_01_splash_onboarding_android`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_01_splash_onboarding_android/code.html`
- **Document title:** MOB-01 Splash & Onboarding — Pharmacy Fantasy
- **Headings:** Pharmacy Fantasy · Fast B2B Chemist Ordering
- **Opening content/context:** MOB-01 Splash & Onboarding — Pharmacy Fantasy | Splash | Onboarding | Skip | Pharmacy Fantasy
- **Button labels (sample):** Splash · Onboarding · Continue to Onboarding · Slide 1 · Slide 2 · Slide 3 · Back · Next
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 14,002 bytes.

### 98. `mob_02_mobile_login_otp`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_02_mobile_login_otp/code.html`
- **Document title:** MOB-02 Mobile Login & OTP — Pharmacy Fantasy
- **Headings:** Sign in to Pharmacy Fantasy · Verify 6-Digit OTP
- **Opening content/context:** MOB-02 Mobile Login & OTP — Pharmacy Fantasy | Sign In | OTP Verify | Sign in to Pharmacy Fantasy | Enter your registered phone number or email to continue.
- **Button labels (sample):** Sign In · OTP Verify · Show or hide password · Continue with OTP · Resend OTP · Verify & Open App
- **Field descriptors (sample):** +91 98300 00000 or name@pharmacy.in · Enter password · checkbox · OTP digit 1 · OTP digit 2 · OTP digit 3 · OTP digit 4 · OTP digit 5 · OTP digit 6
- **Structure:** 2 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 16,952 bytes.

### 99. `mob_03_mobile_app_shell_5_role_navs`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_03_mobile_app_shell_5_role_navs/code.html`
- **Document title:** MOB-03 Mobile App Shell & 5 Role Navs — Pharmacy Fantasy
- **Headings:** Switch Role Bottom Navigation · Navigation Flow
- **Opening content/context:** MOB-03 Mobile App Shell & 5 Role Navs — Pharmacy Fantasy | Pharmacy Fantasy | Retail Shopkeeper | MT | Switch Role Bottom Navigation
- **Button labels (sample):** MT · Retail Shopkeeper · Delivery Boy · Warehouse Staff · Operations Admin · Super Admin · Close account menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,231 bytes.

### 100. `mob_04_mobile_forms_sheets_dialogs`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_04_mobile_forms_sheets_dialogs/code.html`
- **Document title:** MOB-04 Mobile Forms, Sheets & Dialogs — Pharmacy Fantasy
- **Headings:** Full-Screen Form · Bottom Sheet Actions · Confirm Submission?
- **Opening content/context:** MOB-04 Mobile Forms, Sheets & Dialogs — Pharmacy Fantasy | Full-Screen Form | Back returns to Role Home | Options | Action confirmed and saved.
- **Button labels (sample):** Options · Open Bottom Sheet · Open Dialog · Save & Confirm · Close bottom sheet · Filter by Batch Expiry · Switch Warehouse Bay · Cancel · Confirm
- **Field descriptors (sample):** text · number · Optional delivery or batch note...
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 13,427 bytes.

### 101. `mob_com_04_unified_notifications_inbox`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_com_04_unified_notifications_inbox/code.html`
- **Document title:** Unified Notifications Inbox — Pharmacy Fantasy
- **Headings:** Notifications Inbox
- **Opening content/context:** Unified Notifications Inbox — Pharmacy Fantasy | Notifications | 5 | Notifications Inbox | Full system visibility across all 15 notification categories.
- **Button labels (sample):** Toggle dark mode · All · Unread · Read · Mark all read
- **Field descriptors (sample):** select · Search notifications · Filter by category
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 24,823 bytes.

### 102. `mob_com_05_unified_notification_detail`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_com_05_unified_notification_detail/code.html`
- **Document title:** Notification Detail — Pharmacy Fantasy
- **Headings:** Wholesale order ORD-2026-8845 ready for review · Permission-Checked Link
- **Opening content/context:** Notification Detail — Pharmacy Fantasy | Event Detail | Notifications | NTF-8421 | Orders
- **Button labels (sample):** Toggle dark mode · Mark as Read
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,082 bytes.

### 103. `mob_com_06_account_notification_preferences`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_com_06_account_notification_preferences/code.html`
- **Document title:** Notification Preferences — Pharmacy Fantasy
- **Headings:** Notification Preferences · Orders & Picking / Packing · Chemist Verification & Credit · Procurement, Inventory & Expiry · Dispatch, Delivery & POD · Payments, Returns & Support · Security & System Alerts
- **Opening content/context:** Notification Preferences — Pharmacy Fantasy | Preferences | Role-Scoped | Notification Preferences | Choose how alerts are delivered for categories permitted to your role. Critical security and compliance alerts remain always-on.
- **Button labels (sample):** Toggle dark mode · Save Preferences
- **Field descriptors (sample):** checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 18,968 bytes.

### 104. `mob_del_01_rider_onboarding`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_del_01_rider_onboarding/code.html`
- **Document title:** Rider Onboarding — Pharmacy Fantasy Courier
- **Headings:** Set Up Your Courier Device
- **Opening content/context:** Rider Onboarding — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Rohan Sen · WB-04-E-4812 | Behala Central Hub · Shift 09:00–19:00
- **Button labels (sample):** Toggle dark mode · Allow
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 14,532 bytes.

### 105. `mob_pub_19_privacy_policy`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_pub_19_privacy_policy/code.html`
- **Document title:** Privacy Policy — Pharmacy Fantasy
- **Headings:** Privacy Policy · 1. Information We Collect · 2. Data Protection & Access Controls · 3. Contact for Privacy Requests
- **Opening content/context:** Privacy Policy — Pharmacy Fantasy | Privacy Policy | Login | Home | Terms
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,897 bytes.

### 106. `mob_pub_20_terms_conditions`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_pub_20_terms_conditions/code.html`
- **Document title:** Terms & Conditions — Pharmacy Fantasy
- **Headings:** Terms & Conditions · 1. B2B Eligibility & Drug License Compliance · 2. Wholesale Pricing, Credit & Invoicing · 3. Related Policies
- **Opening content/context:** Terms & Conditions — Pharmacy Fantasy | Terms & Conditions | Login | Home | Privacy
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,245 bytes.

### 107. `mob_pub_21_refund_return_policy`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_pub_21_refund_return_policy/code.html`
- **Document title:** Refund & Return Policy — Pharmacy Fantasy
- **Headings:** Refund & Return Policy · 1. Eligible Returns & Credit Notes · 2. Cold-Chain Non-Returnable Items
- **Opening content/context:** Refund & Return Policy — Pharmacy Fantasy | Refund Policy | Login | Home | Terms
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,963 bytes.

### 108. `mob_pub_22_shipping_cold_chain_policy`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_pub_22_shipping_cold_chain_policy/code.html`
- **Document title:** Shipping & Cold-Chain Policy — Pharmacy Fantasy
- **Headings:** Shipping & Cold-Chain Policy · 1. Dispatch Cut-Offs & Regional Routes · 2. Cold-Chain & Proof of Delivery
- **Opening content/context:** Shipping & Cold-Chain Policy — Pharmacy Fantasy | Shipping Policy | Login | Home | Delivery
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,921 bytes.

### 109. `mob_pub_23_404_page_not_found`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_pub_23_404_page_not_found/code.html`
- **Document title:** 404 Page Not Found — Pharmacy Fantasy
- **Headings:** Page Not Found
- **Opening content/context:** 404 Page Not Found — Pharmacy Fantasy | Pharmacy Fantasy | Login | ERROR 404 | Page Not Found
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 11,174 bytes.

### 110. `mob_pub_24_500_server_error`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_pub_24_500_server_error/code.html`
- **Document title:** 500 Server Error — Pharmacy Fantasy
- **Headings:** Something Went Wrong
- **Opening content/context:** 500 Server Error — Pharmacy Fantasy | Pharmacy Fantasy | Login | ERROR 500 | Something Went Wrong
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 11,205 bytes.

### 111. `mob_sa_28_bulk_seed_data_manager`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_28_bulk_seed_data_manager/code.html`
- **Document title:** Bulk Seed Data Manager — Pharmacy Fantasy
- **Headings:** Bulk Seed Data · Select Scenario
- **Opening content/context:** Bulk Seed Data Manager — Pharmacy Fantasy | Synthetic Sandbox | Rollback Ready | Bulk Seed Data | Preview, validate & import records
- **Button labels (sample):** Toggle dark mode · Dismiss · Preview · Import Seed · Rollback Last Seed Batch
- **Field descriptors (sample):** scenario · scenario · scenario
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,759 bytes.

### 112. `mob_sa_29_analytics_hub`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_29_analytics_hub/code.html`
- **Document title:** Analytics Hub — Pharmacy Fantasy
- **Headings:** Analytics Hub
- **Opening content/context:** Analytics Hub — Pharmacy Fantasy | Sample Data · FY 2026–27 | All 4 Hubs | Analytics Hub | Revenue, margin & hub filter
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,916 bytes.

### 113. `mob_sa_30_organizations_directory`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_30_organizations_directory/code.html`
- **Document title:** Organizations — Pharmacy Fantasy
- **Headings:** Organizations
- **Opening content/context:** Organizations — Pharmacy Fantasy | 3 Active Organizations | 4 Branches · 4 WH | Organizations | Legal entities & 20B/21B hubs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,358 bytes.

### 114. `mob_sa_31_create_organization`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_31_create_organization/code.html`
- **Document title:** Create Organization — Pharmacy Fantasy
- **Headings:** Create Organization
- **Opening content/context:** Create Organization — Pharmacy Fantasy | New Legal Entity | GSTIN Required | Create Organization | Corporate registration & tax ID
- **Button labels (sample):** Toggle dark mode · Dismiss · Save Organization
- **Field descriptors (sample):** e.g. Bengal Medicos Pvt. Ltd. · select · 19AABCP4821K1Z5 · compliance@pharmacyfantasy.in · +91 33 4000 8800
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,401 bytes.

### 115. `mob_sa_32_organization_details`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_32_organization_details/code.html`
- **Document title:** Organization Details — Pharmacy Fantasy
- **Headings:** Pharmacy Fantasy Dist. · Linked Branches
- **Opening content/context:** Organization Details — Pharmacy Fantasy | ORG-01 · Holding | GSTIN Verified | Pharmacy Fantasy Dist. | Salt Lake Sector V, Kolkata
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,402 bytes.

### 116. `mob_sa_33_branches_directory`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_33_branches_directory/code.html`
- **Document title:** Branches — Pharmacy Fantasy
- **Headings:** Branches
- **Opening content/context:** Branches — Pharmacy Fantasy | 4 Regional Branches | 354+ Chemists | Branches | District coverage & linked hubs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,912 bytes.

### 117. `mob_sa_34_create_branch`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_34_create_branch/code.html`
- **Document title:** Create Branch — Pharmacy Fantasy
- **Headings:** Create Branch
- **Opening content/context:** Create Branch — Pharmacy Fantasy | New Regional Branch | West Bengal | Create Branch | Assign parent org & districts
- **Button labels (sample):** Toggle dark mode · Dismiss · Save Branch
- **Field descriptors (sample):** select · e.g. South 24 Parganas · BR-05 · Baruipur, Diamond Harbour, Canning
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,833 bytes.

### 118. `mob_sa_35_branch_details`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_35_branch_details/code.html`
- **Document title:** Branch Details — Pharmacy Fantasy
- **Headings:** Kolkata Metro
- **Opening content/context:** Branch Details — Pharmacy Fantasy | BR-01 · Kolkata Metro | 28 Staff | Kolkata Metro | Monthly Sales & Hub Metrics
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,464 bytes.

### 119. `mob_sa_36_register_warehouse`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_36_register_warehouse/code.html`
- **Document title:** Create Warehouse — Pharmacy Fantasy
- **Headings:** Create Warehouse
- **Opening content/context:** Create Warehouse — Pharmacy Fantasy | New Fulfillment Hub | DL 20B / 21B | Create Warehouse | Register hub & drug license
- **Button labels (sample):** Toggle dark mode · Dismiss · Create Warehouse
- **Field descriptors (sample):** select · e.g. Howrah Logistics Hub · WH-05 · WB-KOL-20B-44821 / 21B-44822
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,796 bytes.

### 120. `mob_sa_37_warehouse_details`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_37_warehouse_details/code.html`
- **Document title:** Warehouse Details — Pharmacy Fantasy
- **Headings:** WH-01 Dankuni Hub
- **Opening content/context:** Warehouse Details — Pharmacy Fantasy | Cold Room 2.4°C | 98.1% SLA | WH-01 Dankuni Hub | 1,840 Monthly Dispatch · 16 Staff
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,313 bytes.

### 121. `mob_sa_38_warehouse_staff`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_38_warehouse_staff/code.html`
- **Document title:** Warehouse Staff — Pharmacy Fantasy
- **Headings:** WH-01 Staff
- **Opening content/context:** Warehouse Staff — Pharmacy Fantasy | WH-01 Staff Roster | 16 Active | WH-01 Staff | Shifts & role assignments
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,133 bytes.

### 122. `mob_sa_39_warehouse_inventory`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_39_warehouse_inventory/code.html`
- **Document title:** Warehouse Inventory — Pharmacy Fantasy
- **Headings:** WH-01 Inventory
- **Opening content/context:** Warehouse Inventory — Pharmacy Fantasy | 9 Near-Expiry (<30d) | WH-01 Dankuni | WH-01 Inventory | ₹2.48 Cr Stock Valuation
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,586 bytes.

### 123. `mob_sa_40_warehouse_orders`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_40_warehouse_orders/code.html`
- **Document title:** Warehouse Orders — Pharmacy Fantasy
- **Headings:** WH-01 Orders (30d)
- **Opening content/context:** Warehouse Orders — Pharmacy Fantasy | 98.1% On-Time Dispatch | 22 Active Picking | WH-01 Orders (30d) | 1,840 orders fulfilled
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,118 bytes.

### 124. `mob_sa_41_user_permissions`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_41_user_permissions/code.html`
- **Document title:** User Permissions — Pharmacy Fantasy
- **Headings:** Anirban Roy
- **Opening content/context:** User Permissions — Pharmacy Fantasy | Escalation Guard Active | ADMIN Blocked | Anirban Roy | Role: WAREHOUSE · WH-01
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,604 bytes.

### 125. `mob_sa_42_teams_staff_groups`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_42_teams_staff_groups/code.html`
- **Document title:** Teams Management — Pharmacy Fantasy
- **Headings:** Teams Management
- **Opening content/context:** Teams Management — Pharmacy Fantasy | Operational Teams | 4 Hubs Covered | Teams Management | Hub leads & member rosters
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,422 bytes.

### 126. `mob_sa_43_staff_activity`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_43_staff_activity/code.html`
- **Document title:** Staff Activity — Pharmacy Fantasy
- **Headings:** Staff Activity
- **Opening content/context:** Staff Activity — Pharmacy Fantasy | 1 Security Block | Live Feed | Staff Activity | Privilege & operational events
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,192 bytes.

### 127. `mob_sa_44_active_sessions`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_44_active_sessions/code.html`
- **Document title:** Sessions Management — Pharmacy Fantasy
- **Headings:** Sessions
- **Opening content/context:** Sessions Management — Pharmacy Fantasy | Active Admin Sessions | 2FA Verified | Sessions | Token & IP session control
- **Button labels (sample):** Toggle dark mode · Dismiss · Emergency Revoke All Other Sessions
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,485 bytes.

### 128. `mob_sa_45_products_master`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_45_products_master/code.html`
- **Document title:** Products Master — Pharmacy Fantasy
- **Headings:** Products Master
- **Opening content/context:** Products Master — Pharmacy Fantasy | Master Catalog | 4,280 SKUs | Products Master | Search & hub availability
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Search SKU, EAN, composition...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,541 bytes.

### 129. `mob_sa_46_create_product`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_46_create_product/code.html`
- **Document title:** Create Product — Pharmacy Fantasy
- **Headings:** Create Product
- **Opening content/context:** Create Product — Pharmacy Fantasy | New Catalog SKU | HSN & GST | Create Product | Trade name, generic & brand
- **Button labels (sample):** Toggle dark mode · Dismiss · Publish Product SKU
- **Field descriptors (sample):** e.g. Telma-40 Tablet · Telmisartan 40mg · select · select · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,593 bytes.

### 130. `mob_sa_47_product_details`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_47_product_details/code.html`
- **Document title:** Product Details — Pharmacy Fantasy
- **Headings:** Augmentin 625 Duo
- **Opening content/context:** Product Details — Pharmacy Fantasy | SKU-AUG-625 | HSN 300410 · 12% GST | Augmentin 625 Duo | 10 Tabs/Strip · GSK Pharma
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,107 bytes.

### 131. `mob_sa_48_categories_master`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_48_categories_master/code.html`
- **Document title:** Categories Master — Pharmacy Fantasy
- **Headings:** Categories Master
- **Opening content/context:** Categories Master — Pharmacy Fantasy | Therapeutic Categories | Storage Rules | Categories Master | Ambient & cold-chain classes
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,067 bytes.

### 132. `mob_sa_49_brands_master`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_49_brands_master/code.html`
- **Document title:** Brands Master — Pharmacy Fantasy
- **Headings:** Brands Master
- **Opening content/context:** Brands Master — Pharmacy Fantasy | Pharma Brands | SKU Mapping | Brands Master | Manufacturer-linked brands
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,018 bytes.

### 133. `mob_sa_50_manufacturers_master`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_50_manufacturers_master/code.html`
- **Document title:** Manufacturers Master — Pharmacy Fantasy
- **Headings:** Manufacturers
- **Opening content/context:** Manufacturers Master — Pharmacy Fantasy | WHO-GMP Verified | Manufacturers | Manufacturers | GMP licenses & SKU counts
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,096 bytes.

### 134. `mob_sa_51_suppliers_directory`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_51_suppliers_directory/code.html`
- **Document title:** Suppliers Directory — Pharmacy Fantasy
- **Headings:** Suppliers Directory
- **Opening content/context:** Suppliers Directory — Pharmacy Fantasy | Internal Only | No V1 Portal Login | Suppliers Directory | Stockists, C&Fs & direct
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,170 bytes.

### 135. `mob_sa_52_create_supplier`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_52_create_supplier/code.html`
- **Document title:** Create Supplier — Pharmacy Fantasy
- **Headings:** Create Supplier
- **Opening content/context:** Create Supplier — Pharmacy Fantasy | Internal Supplier | DL 20B / 21B | Create Supplier | GSTIN, Drug License & primary WH
- **Button labels (sample):** Toggle dark mode · Dismiss · Save Supplier
- **Field descriptors (sample):** e.g. Bengal Pharma Agencies Pvt. Ltd. · select · 19AAACB4412K1Z5 · WB-KOL-20B-9012 · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,426 bytes.

### 136. `mob_sa_53_supplier_details`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_53_supplier_details/code.html`
- **Document title:** Supplier Details — Pharmacy Fantasy
- **Headings:** Bengal Pharma Agencies · Mapped Rate Contract SKUs
- **Opening content/context:** Supplier Details — Pharmacy Fantasy | Internal Only | WH-01 Dankuni | Bengal Pharma Agencies | 19AAACB4412K1Z5
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,986 bytes.

### 137. `mob_sa_54_distributors_directory`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_54_distributors_directory/code.html`
- **Document title:** Distributors Directory — Pharmacy Fantasy
- **Headings:** Distributors
- **Opening content/context:** Distributors Directory — Pharmacy Fantasy | Regional Distributors | West Bengal | Distributors | Territory & warehouse mapping
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,316 bytes.

### 138. `mob_sa_55_batches_fefo_master`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_55_batches_fefo_master/code.html`
- **Document title:** Batches Master — Pharmacy Fantasy
- **Headings:** Batches Master
- **Opening content/context:** Batches Master — Pharmacy Fantasy | FEFO Batch Ledger | All 4 Hubs | Batches Master | Expiry priority & hub stock
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,668 bytes.

### 139. `mob_sa_56_low_stock_alerts`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_56_low_stock_alerts/code.html`
- **Document title:** Low Stock Alerts — Pharmacy Fantasy
- **Headings:** Low Stock Alerts
- **Opening content/context:** Low Stock Alerts — Pharmacy Fantasy | Critical Reorder Thresholds | 2 Hubs Flagged | Low Stock Alerts | Inter-hub transfer recommendations
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,598 bytes.

### 140. `mob_sa_57_stock_adjustments`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_sa_57_stock_adjustments/code.html`
- **Document title:** Stock Adjustments — Pharmacy Fantasy
- **Headings:** Stock Adjustments
- **Opening content/context:** Stock Adjustments — Pharmacy Fantasy | 1 Pending Approval | Audit Trail | Stock Adjustments | Breakage, write-offs & approvals
- **Button labels (sample):** Toggle dark mode · Dismiss · Approve Adjustment
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,544 bytes.

### 141. `mob_wh_41_challan_returns`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_41_challan_returns/code.html`
- **Document title:** Pre-Invoice Challan Returns — Pharmacy Fantasy
- **Headings:** Challan Returns · Challan Return Records
- **Opening content/context:** Pre-Invoice Challan Returns — Pharmacy Fantasy | WH-01 Pre-Invoice | No GST Reversal | Challan Returns | Pre-invoice stock restoration
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,179 bytes.

### 142. `mob_wh_42_invoice_returns`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_42_invoice_returns/code.html`
- **Document title:** Post-Invoice Sales Returns — Pharmacy Fantasy
- **Headings:** Invoice Returns · Sales Return Queue
- **Opening content/context:** Post-Invoice Sales Returns — Pharmacy Fantasy | WH-01 Post-Invoice | GST Credit Note Required | Invoice Returns | QC inspection & CGST/SGST reversal
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,253 bytes.

### 143. `mob_wh_43_credit_notes`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_43_credit_notes/code.html`
- **Document title:** Warehouse Credit Notes — Pharmacy Fantasy
- **Headings:** Credit Notes
- **Opening content/context:** Warehouse Credit Notes — Pharmacy Fantasy | WH Limit ≤ ₹25,000 | OA Sign-Off > ₹25k | Credit Notes | Permission-gated GST credit notes
- **Button labels (sample):** Toggle dark mode · Issue CN
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,077 bytes.

### 144. `mob_wh_44_warehouse_payments`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_44_warehouse_payments/code.html`
- **Document title:** Payment Collection Records — Pharmacy Fantasy
- **Headings:** Warehouse Payments
- **Opening content/context:** Payment Collection Records — Pharmacy Fantasy | WH-01 Collections | Counter & Driver UPI/Cash | Warehouse Payments | Counter & driver settlements
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,646 bytes.

### 145. `mob_wh_45_advance_receipts`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_45_advance_receipts/code.html`
- **Document title:** Advance Receipts — Pharmacy Fantasy
- **Headings:** Advance Receipts
- **Opening content/context:** Advance Receipts — Pharmacy Fantasy | WH-01 Advances | Available for Settlement | Advance Receipts | Unadjusted chemist advance deposits
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,549 bytes.

### 146. `mob_wh_46_customer_ledger`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_46_customer_ledger/code.html`
- **Document title:** Customer Ledger — Pharmacy Fantasy
- **Headings:** Saha Medical Hall · Ledger Entries
- **Opening content/context:** Customer Ledger — Pharmacy Fantasy | WH-01 Customer Ledger | Bal ₹45,700 Dr | Saha Medical Hall | Running Dr/Cr Statement
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,694 bytes.

### 147. `mob_wh_47_stock_transfers`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_47_stock_transfers/code.html`
- **Document title:** Warehouse Transfers — Pharmacy Fantasy
- **Headings:** Hub Transfers · Active Transfers
- **Opening content/context:** Warehouse Transfers — Pharmacy Fantasy | Inter-Hub Transfers | 1 In Transit · 1 Short | Hub Transfers | Outbound & inbound stock moves
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,132 bytes.

### 148. `mob_wh_48_transfer_detail`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_48_transfer_detail/code.html`
- **Document title:** Transfer Detail — Pharmacy Fantasy
- **Headings:** TRF-2026-0409 · Batch Line Items
- **Opening content/context:** Transfer Detail — Pharmacy Fantasy | Discrepancy Logged | 4 Short · 2 Damaged | TRF-2026-0409 | Kolkata Central → Siliguri Depot
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,861 bytes.

### 149. `mob_wh_49_transfer_receive`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_49_transfer_receive/code.html`
- **Document title:** Receive Transfer — Pharmacy Fantasy
- **Headings:** Destination Receipt
- **Opening content/context:** Receive Transfer — Pharmacy Fantasy | TRF-2026-0412 | Howrah → Kolkata Central | Destination Receipt | Verify sellable & damaged units
- **Button labels (sample):** Toggle dark mode · Dismiss · Confirm Destination Receipt
- **Field descriptors (sample):** number · number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,607 bytes.

### 150. `mob_wh_50_warehouse_deliveries`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_50_warehouse_deliveries/code.html`
- **Document title:** Warehouse Deliveries — Pharmacy Fantasy
- **Headings:** Warehouse Deliveries · Dispatched Trips
- **Opening content/context:** Warehouse Deliveries — Pharmacy Fantasy | WH-01 Dispatch Trips | 1 Active Manifest | Warehouse Deliveries | Runner manifests & handover status
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,109 bytes.

### 151. `mob_wh_51_dispatch_ready_staging`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_51_dispatch_ready_staging/code.html`
- **Document title:** Deliveries Ready — Pharmacy Fantasy
- **Headings:** Staged for Dispatch · Dispatch Bays
- **Opening content/context:** Deliveries Ready — Pharmacy Fantasy | WH-01 Dispatch Bays A–D | 6 Cold-Chain | Staged for Dispatch | 18 Staged · 14 Cleared
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,190 bytes.

### 152. `mob_wh_52_delivery_staff_handover`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_52_delivery_staff_handover/code.html`
- **Document title:** Assign Runner — Pharmacy Fantasy
- **Headings:** Assign Runner · Scanned Orders
- **Opening content/context:** Assign Runner — Pharmacy Fantasy | Carton Scan Handover | 3 Orders · 9 Cartons | Assign Runner | Scan cartons & generate manifest
- **Button labels (sample):** Toggle dark mode · Dismiss · Confirm Handover & Print Manifest
- **Field descriptors (sample):** select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,660 bytes.

### 153. `mob_wh_53_delivery_handover_detail`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_53_delivery_handover_detail/code.html`
- **Document title:** Delivery Detail — Pharmacy Fantasy
- **Headings:** TRIP-KOL-14
- **Opening content/context:** Delivery Detail — Pharmacy Fantasy | Handed Over · 09:42 IST | By Amit Roy | TRIP-KOL-14 | Rohan Sen · Van WB-04-H-8821
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,587 bytes.

### 154. `mob_wh_54_warehouse_reports`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_54_warehouse_reports/code.html`
- **Document title:** Warehouse Reports — Pharmacy Fantasy
- **Headings:** Warehouse Reports
- **Opening content/context:** Warehouse Reports — Pharmacy Fantasy | WH-01 Operational Reports | Dec 2026 | Warehouse Reports | Stock, expiry, picking & transfers
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,841 bytes.

### 155. `mob_wh_55_stock_movement_report`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_55_stock_movement_report/code.html`
- **Document title:** Stock Movement Report — Pharmacy Fantasy
- **Headings:** Stock Movement
- **Opening content/context:** Stock Movement Report — Pharmacy Fantasy | 1,284 Movement Events | WH-01 Audit | Stock Movement | Batch-level inward & outward log
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,627 bytes.

### 156. `mob_wh_56_expiry_quarantine_report`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_56_expiry_quarantine_report/code.html`
- **Document title:** Expiry Report — Pharmacy Fantasy
- **Headings:** Expiry & Quarantine · Flagged Batches
- **Opening content/context:** Expiry Report — Pharmacy Fantasy | 6 Expired Quarantined | ₹48,200 | Expiry & Quarantine | FEFO aging risk buckets
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,466 bytes.

### 157. `mob_wh_57_picking_productivity`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_57_picking_productivity/code.html`
- **Document title:** Picking Productivity — Pharmacy Fantasy
- **Headings:** Picking Productivity · Picker Leaderboard
- **Opening content/context:** Picking Productivity — Pharmacy Fantasy | 99.4% Scan Accuracy | 1,842 / 1,853 | Picking Productivity | Shift throughput & shortage rate
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,007 bytes.

### 158. `mob_wh_58_transfer_discrepancy`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_58_transfer_discrepancy/code.html`
- **Document title:** Transfer Discrepancy Report — Pharmacy Fantasy
- **Headings:** Transfer Discrepancy
- **Opening content/context:** Transfer Discrepancy Report — Pharmacy Fantasy | -16 Units Variance | ₹8,420 Loss | Transfer Discrepancy | Inter-hub dispatch vs receipt
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,159 bytes.

### 159. `mob_wh_59_create_stock_transfer`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_59_create_stock_transfer/code.html`
- **Document title:** Create Transfer — Pharmacy Fantasy
- **Headings:** Create Transfer
- **Opening content/context:** Create Transfer — Pharmacy Fantasy | FEFO Batch Transfer | Draft → In Transit | Create Transfer | Select hubs & FEFO batch
- **Button labels (sample):** Toggle dark mode · Dismiss · Dispatch Inter-Hub Transfer
- **Field descriptors (sample):** select · select · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,450 bytes.

### 160. `mob_wh_select_warehouse_selection`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mob_wh_select_warehouse_selection/code.html`
- **Document title:** Select Warehouse — Pharmacy Fantasy
- **Headings:** Switch Warehouse
- **Opening content/context:** Select Warehouse — Pharmacy Fantasy | Server-Enforced Scope | 3 Assigned Hubs | Switch Warehouse | All 4 Hubs · 2 Cold-Chain
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,381 bytes.

### 161. `mobile_acc_01_profile`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_acc_01_profile/code.html`
- **Document title:** Mobile ACC-01 Profile — Pharmacy Fantasy
- **Headings:** Account & Profile · Anirban Roy · Personal & Contact Information
- **Opening content/context:** Mobile ACC-01 Profile — Pharmacy Fantasy | Account & Profile | Workspace | My Profile | AR
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 15,094 bytes.

### 162. `mobile_acc_02_edit_profile`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_acc_02_edit_profile/code.html`
- **Document title:** Mobile ACC-02 Edit Profile — Pharmacy Fantasy
- **Headings:** Edit Profile · Edit Profile
- **Opening content/context:** Mobile ACC-02 Edit Profile — Pharmacy Fantasy | Edit Profile | Profile | Edit Profile | Edit Profile
- **Button labels (sample):** Save Changes · Save Changes
- **Field descriptors (sample):** text · tel · email · text · Name & phone number
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,267 bytes.

### 163. `mobile_acc_03_change_password`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_acc_03_change_password/code.html`
- **Document title:** Mobile ACC-03 Change Password — Pharmacy Fantasy
- **Headings:** Change Password · Change Password
- **Opening content/context:** Mobile ACC-03 Change Password — Pharmacy Fantasy | Change Password | Profile | Change Password | Change Password
- **Button labels (sample):** Toggle current password visibility · Toggle new password visibility · Toggle confirm password visibility · Update Password · Update Password
- **Field descriptors (sample):** Enter current password · Minimum 10 characters · Re-enter new password
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,137 bytes.

### 164. `mobile_acc_04_app_settings`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_acc_04_app_settings/code.html`
- **Document title:** Mobile ACC-04 App Settings — Pharmacy Fantasy
- **Headings:** App Settings · App Settings · Appearance & Theme · Display Language · Notification Preferences
- **Opening content/context:** Mobile ACC-04 App Settings — Pharmacy Fantasy | App Settings | Account | App Settings | App Settings
- **Button labels (sample):** Save Preferences · Active Light Surface High clarity for warehouse & daytime billing. · Dark Surface Reduced glare for night dispatch shifts. · System Default Follows OS light or dark preference. · Save Preferences
- **Field descriptors (sample):** checkbox · checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,926 bytes.

### 165. `mobile_acc_05_language_selection`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_acc_05_language_selection/code.html`
- **Document title:** Mobile ACC-05 Language Selection — Pharmacy Fantasy
- **Headings:** Language Selection · Language Selection · Order Queue & FEFO Allocation
- **Opening content/context:** Mobile ACC-05 Language Selection — Pharmacy Fantasy | Language Selection | আপনার পছন্দের ভাষা নির্বাচন করুন | App Settings | Language Selection
- **Button labels (sample):** English (India) Selected Primary operational language with Inter & Source Code Pro. · বাংলা (Bengali) Regional পশ্চিমবঙ্গের খুচরা রসায়নবিদ ও ডেলিভারি কর্মীদের জন্য বাংলা ইন্টা… · Apply Language · Apply Language
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,848 bytes.

### 166. `mobile_acc_06_device_permissions`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_acc_06_device_permissions/code.html`
- **Document title:** Mobile ACC-06 Device Permissions — Pharmacy Fantasy
- **Headings:** Device Permissions · Device Permissions · Camera Access · Location (GPS) · Push Notifications
- **Opening content/context:** Mobile ACC-06 Device Permissions — Pharmacy Fantasy | Device Permissions | Account | Device Permissions | Device Permissions
- **Button labels (sample):** Manage in Browser · Enable Access · Manage in Browser
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,343 bytes.

### 167. `mobile_auth_01_splash`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_01_splash/code.html`
- **Document title:** Mobile AUTH-01 Splash — Pharmacy Fantasy
- **Headings:** Pharmacy Fantasy
- **Opening content/context:** Mobile AUTH-01 Splash — Pharmacy Fantasy | Verified B2B Hub | v2.4.1 | Pharmacy Fantasy | West Bengal B2B Pharmaceutical Distribution & Wholesale Operations
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,601 bytes.

### 168. `mobile_auth_02_onboarding`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_02_onboarding/code.html`
- **Document title:** Mobile AUTH-02 Onboarding — Pharmacy Fantasy
- **Headings:** Select Your Pharmacy Fantasy Portal · Retail Shopkeeper (Chemist) · Delivery Personnel · Warehouse Staff · Operations Admin · Super Admin Governance
- **Opening content/context:** Mobile AUTH-02 Onboarding — Pharmacy Fantasy | Pharmacy Fantasy | Skip | Already signed in. | Jump directly to your role-scoped workspace.
- **Button labels (sample):** Back · Next
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 20,478 bytes.

### 169. `mobile_auth_03_login`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_03_login/code.html`
- **Document title:** Mobile AUTH-03 Login — Pharmacy Fantasy
- **Headings:** Sign in to Pharmacy Fantasy
- **Opening content/context:** Mobile AUTH-03 Login — Pharmacy Fantasy | Pharmacy Fantasy | B2B Wholesale Portal | EN / বাংলা | Sign in to Pharmacy Fantasy
- **Button labels (sample):** Show password · Sign In · Send OTP
- **Field descriptors (sample):** name@pharmacy.in or +91 98XXXXXXXX · Enter your password · checkbox
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 18,559 bytes.

### 170. `mobile_auth_04_registration`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_04_registration/code.html`
- **Document title:** Mobile AUTH-04 Registration — Pharmacy Fantasy
- **Headings:** Create Account · Register for Pharmacy Fantasy
- **Opening content/context:** Mobile AUTH-04 Registration — Pharmacy Fantasy | Create Account | Self-service partner onboarding | Register for Pharmacy Fantasy | Select your account type. Administrative and warehouse staff accounts are provisioned internally.
- **Button labels (sample):** Retail Shopkeeper Licensed chemist purchasing wholesale stock · Delivery Boy Distribution courier for assigned beats · Continue & Verify Mobile
- **Field descriptors (sample):** Full name · e.g. Ma Tara Pharmacy · +91 98XXXXXXXX · pharmacy@example.in · 19XXXXXXXXXXXXX · WB/KOL/20/XXXXX · date · Minimum 8 characters · Street address, landmark, PIN code, State · file
- **Structure:** 2 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 23,124 bytes.

### 171. `mobile_auth_05_otp_verification`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_05_otp_verification/code.html`
- **Document title:** Mobile AUTH-05 OTP Verification — Pharmacy Fantasy
- **Headings:** OTP Verification · Verify your mobile number
- **Opening content/context:** Mobile AUTH-05 OTP Verification — Pharmacy Fantasy | OTP Verification | Verify your mobile number | Enter the 6-digit verification code sent to | +91 98XXXXXX10
- **Button labels (sample):** Verify Code
- **Field descriptors (sample):** Digit 1 · Digit 2 · Digit 3 · Digit 4 · Digit 5 · Digit 6
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 12,615 bytes.

### 172. `mobile_auth_06_forgot_password`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_06_forgot_password/code.html`
- **Document title:** Mobile AUTH-06 Forgot Password — Pharmacy Fantasy
- **Headings:** Forgot Password · Reset your password
- **Opening content/context:** Mobile AUTH-06 Forgot Password — Pharmacy Fantasy | Forgot Password | Reset your password | Enter your registered email or mobile number. If an active account matches, we will send recovery instructions. | Email or mobile number
- **Button labels (sample):** Send Recovery Instructions · Send Reset Code
- **Field descriptors (sample):** name@pharmacy.in or +91 98XXXXXXXX
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 13,176 bytes.

### 173. `mobile_auth_07_reset_password`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_07_reset_password/code.html`
- **Document title:** Mobile AUTH-07 Reset Password — Pharmacy Fantasy
- **Headings:** Reset Password · Set a new password
- **Opening content/context:** Mobile AUTH-07 Reset Password — Pharmacy Fantasy | Reset Password | Set a new password | Choose a strong password. Existing active sessions will be signed out once updated. | New Password
- **Button labels (sample):** Update Password · Update Password
- **Field descriptors (sample):** Minimum 8 characters · Re-enter new password
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 12,948 bytes.

### 174. `mobile_auth_08_account_activation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_08_account_activation/code.html`
- **Document title:** Mobile AUTH-08 Account Activation — Pharmacy Fantasy
- **Headings:** Account Activation · Account awaiting activation
- **Opening content/context:** Mobile AUTH-08 Account Activation — Pharmacy Fantasy | Account Activation | Pending KYC | Pending Administrator Review | AUTH-08
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,005 bytes.

### 175. `mobile_auth_09_session_expired`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_09_session_expired/code.html`
- **Document title:** Mobile AUTH-09 Session Expired — Pharmacy Fantasy
- **Headings:** Your session has expired
- **Opening content/context:** Mobile AUTH-09 Session Expired — Pharmacy Fantasy | Your session has expired | For your account security, you were signed out after a period of inactivity or session revocation. Sign in again to continue where you left … | Sign In Again | Sign In Again
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,636 bytes.

### 176. `mobile_auth_10_access_denied`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_10_access_denied/code.html`
- **Document title:** Mobile AUTH-10 Access Denied — Pharmacy Fantasy
- **Headings:** Restricted Area · Access denied
- **Opening content/context:** Mobile AUTH-10 Access Denied — Pharmacy Fantasy | Restricted Area | 403 · Permission Required | Access denied | Your current role does not have permission to view this page or perform this action. Contact a Super Admin or Operations Admin if you believ…
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,356 bytes.

### 177. `mobile_auth_11_logout_confirmation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_11_logout_confirmation/code.html`
- **Document title:** Mobile AUTH-11 Logout Confirmation — Pharmacy Fantasy
- **Headings:** Sign Out · Sign out of Pharmacy Fantasy?
- **Opening content/context:** Mobile AUTH-11 Logout Confirmation — Pharmacy Fantasy | Sign Out | Sign out of Pharmacy Fantasy? | You are currently signed in on this mobile device. Signing out will clear your active session token and require OTP or password verification… | Active Session
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,206 bytes.

### 178. `mobile_auth_12_registration_success`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_12_registration_success/code.html`
- **Document title:** Mobile AUTH-12 Registration Success — Pharmacy Fantasy
- **Headings:** Registration Submitted · Registration submitted
- **Opening content/context:** Mobile AUTH-12 Registration Success — Pharmacy Fantasy | Registration Submitted | KYC Pending | AUTH-12 | Registration submitted
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 11,017 bytes.

### 179. `mobile_auth_13_account_verification_status`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_auth_13_account_verification_status/code.html`
- **Document title:** Mobile AUTH-13 Account Verification Status — Pharmacy Fantasy
- **Headings:** Verification Status · Your account is under verification · Re-upload Drug License document · Application could not be approved · Your pharmacy account is active
- **Opening content/context:** Mobile AUTH-13 Account Verification Status — Pharmacy Fantasy | Verification Status | AUTH-13 | Verification State | Pending
- **Button labels (sample):** Pending · Correction · Rejected · Approved · Submit Correction
- **Field descriptors (sample):** file
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 5 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 21,152 bytes.

### 180. `mobile_com_01_notifications_inbox`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_com_01_notifications_inbox/code.html`
- **Document title:** Mobile COM-01 Notifications Inbox — Pharmacy Fantasy
- **Headings:** Notifications · Notifications Inbox · No matching notifications
- **Opening content/context:** Mobile COM-01 Notifications Inbox — Pharmacy Fantasy | Notifications | Mark all read | All (4) | Orders
- **Button labels (sample):** Mark all read · All (4) · Orders · Payments · Account · Mark all as read · All (6) · Unread ( 3 ) · Orders · Stock & Expiry · Delivery & POD · Credit & GST
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 29,530 bytes.

### 181. `mobile_com_02_notification_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_com_02_notification_detail/code.html`
- **Document title:** Mobile COM-02 Notification Detail — Pharmacy Fantasy
- **Headings:** Notification Detail · New wholesale order ORD-WB-2026-0842 placed · Event Summary · Delivery & Audit Metadata
- **Opening content/context:** Mobile COM-02 Notification Detail — Pharmacy Fantasy | Notification Detail | Notifications | NTF-2026-08421 | Order Queue Event
- **Button labels (sample):** Mark as Read
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,499 bytes.

### 182. `mobile_com_03_activity_timeline`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_com_03_activity_timeline/code.html`
- **Document title:** Mobile COM-03 Activity Timeline — Pharmacy Fantasy
- **Headings:** Activity Timeline · Today · 14 Dec 2026
- **Opening content/context:** Mobile COM-03 Activity Timeline — Pharmacy Fantasy | Activity Timeline | Kolkata Central Hub | Search timeline | All
- **Button labels (sample):** Toggle theme · All · Orders & FEFO · Delivery & POD · GST & Credit · Security
- **Field descriptors (sample):** Filter by actor, action, or ID...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 19,477 bytes.

### 183. `mobile_db_01_delivery_dashboard`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_01_delivery_dashboard/code.html`
- **Document title:** Mobile DB-01 Delivery Dashboard — Pharmacy Fantasy
- **Headings:** Subhajit Das
- **Opening content/context:** Mobile DB-01 Delivery Dashboard — Pharmacy Fantasy | Subhajit Das | Online · All PODs synced | Sync State | Assigned Today
- **Button labels (sample):** Sync State
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,677 bytes.

### 184. `mobile_db_02_assigned_deliveries`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_02_assigned_deliveries/code.html`
- **Document title:** Mobile DB-02 Assigned Deliveries — Pharmacy Fantasy
- **Headings:** Assigned Deliveries
- **Opening content/context:** Mobile DB-02 Assigned Deliveries — Pharmacy Fantasy | Assigned Deliveries | Scoped to Subhajit Das · 6 Stops | Verify Pickup | All (6)
- **Button labels (sample):** All (6) · Pending (3) · Retry (1) · Completed (2) · Retry Sync
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,540 bytes.

### 185. `mobile_db_03_delivery_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_03_delivery_details/code.html`
- **Document title:** Mobile DB-03 Delivery Details — Pharmacy Fantasy
- **Headings:** CHL-2026-0918
- **Opening content/context:** Mobile DB-03 Delivery Details — Pharmacy Fantasy | CHL-2026-0918 | Stop #3 of 6 · ORD-2026-4110 | Assigned | Maa Kali Medical Hall
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,540 bytes.

### 186. `mobile_db_04_pickup_verification`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_04_pickup_verification/code.html`
- **Document title:** Mobile DB-04 Pickup Verification — Pharmacy Fantasy
- **Headings:** Pickup Verification
- **Opening content/context:** Mobile DB-04 Pickup Verification — Pharmacy Fantasy | Pickup Verification | Loading Bay 1 · CHL-2026-0918 | 1 / 2 | Carton #1 of 2
- **Button labels (sample):** Verified · Tap Verify
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,293 bytes.

### 187. `mobile_db_05_pickup_confirmation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_05_pickup_confirmation/code.html`
- **Document title:** Mobile DB-05 Pickup Confirmation — Pharmacy Fantasy
- **Headings:** Pickup Confirmed
- **Opening content/context:** Mobile DB-05 Pickup Confirmation — Pharmacy Fantasy | Pickup Confirmed | 6 Stops Loaded | Gate Pass GP-2026-0441 · Van WB-02-AB-4410 | Total Cartons
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,423 bytes.

### 188. `mobile_db_06_route_map`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_06_route_map/code.html`
- **Document title:** Mobile DB-06 Route Map — Pharmacy Fantasy
- **Headings:** Route Map
- **Opening content/context:** Mobile DB-06 Route Map — Pharmacy Fantasy | Route Map | Behala South Beat · 3.8 km to Stop #3 | All Stops (6) | ETA 14 mins
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 10,375 bytes.

### 189. `mobile_db_07_delivery_stops`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_07_delivery_stops/code.html`
- **Document title:** Mobile DB-07 Delivery Stops — Pharmacy Fantasy
- **Headings:** Delivery Stops (6)
- **Opening content/context:** Mobile DB-07 Delivery Stops — Pharmacy Fantasy | Delivery Stops (6) | 2 Completed · 1 Retry · 3 Remaining | STOP #1 | Tarakeswar Medicos
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,543 bytes.

### 190. `mobile_db_08_shop_contact`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_08_shop_contact/code.html`
- **Document title:** Mobile DB-08 Shop Contact — Pharmacy Fantasy
- **Headings:** Shop Contact
- **Opening content/context:** Mobile DB-08 Shop Contact — Pharmacy Fantasy | Shop Contact | Maa Kali Medical Hall | Proprietor: Tapas Dey | 42 Diamond Harbour Rd, Near Behala Tram Depot, Kolkata 700034
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 7,959 bytes.

### 191. `mobile_db_09_in_transit`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_09_in_transit/code.html`
- **Document title:** Mobile DB-09 In Transit — Pharmacy Fantasy
- **Headings:** Stop #3 · In Transit
- **Opening content/context:** Mobile DB-09 In Transit — Pharmacy Fantasy | Stop #3 · In Transit | CHL-2026-0918 | ETA 14m | Maa Kali Medical Hall
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,026 bytes.

### 192. `mobile_db_10_arrival_confirmation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_10_arrival_confirmation/code.html`
- **Document title:** Mobile DB-10 Arrival Confirmation — Pharmacy Fantasy
- **Headings:** Arrival Confirmation
- **Opening content/context:** Mobile DB-10 Arrival Confirmation — Pharmacy Fantasy | Arrival Confirmation | Stop #3 · CHL-2026-0918 | Arrived at Shop Location | GPS matched within 35m of Maa Kali Medical Hall · 04:12 PM
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,426 bytes.

### 193. `mobile_db_11_item_verification`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_11_item_verification/code.html`
- **Document title:** Mobile DB-11 Item Verification — Pharmacy Fantasy
- **Headings:** Item Verification
- **Opening content/context:** Mobile DB-11 Item Verification — Pharmacy Fantasy | Item Verification | CHL-2026-0918 · Step 1 of 3 POD | 3 / 3 | Pan-D Capsule SR
- **Field descriptors (sample):** checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,946 bytes.

### 194. `mobile_db_12_pod_signature`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_12_pod_signature/code.html`
- **Document title:** Mobile DB-12 POD Signature — Pharmacy Fantasy
- **Headings:** POD Signature
- **Opening content/context:** Mobile DB-12 POD Signature — Pharmacy Fantasy | POD Signature | CHL-2026-0918 · Step 2 of 3 POD | Required | Receiver Name
- **Button labels (sample):** Clear
- **Field descriptors (sample):** text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 1 SVG/canvas element(s), 9,341 bytes.

### 195. `mobile_db_13_shop_stamp_photo`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_13_shop_stamp_photo/code.html`
- **Document title:** Mobile DB-13 Shop Stamp / Photo — Pharmacy Fantasy
- **Headings:** Shop Stamp / Photo
- **Opening content/context:** Mobile DB-13 Shop Stamp / Photo — Pharmacy Fantasy | Shop Stamp / Photo | CHL-2026-0918 · Step 3 of 3 POD | Required | Capture signed challan with chemist rubber stamp
- **Button labels (sample):** Capture Photo
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,023 bytes.

### 196. `mobile_db_14_delivery_confirmation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_14_delivery_confirmation/code.html`
- **Document title:** Mobile DB-14 Delivery Confirmation — Pharmacy Fantasy
- **Headings:** Delivery Confirmation
- **Opening content/context:** Mobile DB-14 Delivery Confirmation — Pharmacy Fantasy | Delivery Confirmation | Test Offline | Delivery Completed | POD & Server Confirmation Synced · CHL-2026-0918
- **Button labels (sample):** Test Offline
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,163 bytes.

### 197. `mobile_db_15_failed_delivery`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_15_failed_delivery/code.html`
- **Document title:** Mobile DB-15 Failed Delivery — Pharmacy Fantasy
- **Headings:** Failed Delivery / Retry
- **Opening content/context:** Mobile DB-15 Failed Delivery — Pharmacy Fantasy | Failed Delivery / Retry | Stop #4 · CHL-2026-0915 | Attempt 1 | Saha Pharmacy & Clinic
- **Button labels (sample):** Attach Closed Shop Photo · Confirm Failed / Schedule Retry
- **Field descriptors (sample):** select · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,553 bytes.

### 198. `mobile_db_16_cash_collection`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_16_cash_collection/code.html`
- **Document title:** Mobile DB-16 Cash Collection — Pharmacy Fantasy
- **Headings:** Cash Collection
- **Opening content/context:** Mobile DB-16 Cash Collection — Pharmacy Fantasy | Cash Collection | Maa Kali Medical · CHL-2026-0918 | Cash Received (₹) | Invoice Due: ₹23,140.00
- **Button labels (sample):** Confirm Cash
- **Field descriptors (sample):** number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,582 bytes.

### 199. `mobile_db_17_upi_collection`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_17_upi_collection/code.html`
- **Document title:** Mobile DB-17 UPI Collection — Pharmacy Fantasy
- **Headings:** UPI Collection
- **Opening content/context:** Mobile DB-17 UPI Collection — Pharmacy Fantasy | UPI Collection | Maa Kali Medical · ₹23,140.00 | pharmacyfantasy@hdfc | ₹23,140.00
- **Button labels (sample):** Verify & Confirm
- **Field descriptors (sample):** text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,845 bytes.

### 200. `mobile_db_18_collection_summary`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_18_collection_summary/code.html`
- **Document title:** Mobile DB-18 Collection Summary — Pharmacy Fantasy
- **Headings:** Collections
- **Opening content/context:** Mobile DB-18 Collection Summary — Pharmacy Fantasy | Collections | 14 Dec 2026 · Shift Total | Handover | Cash in Hand
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 10,089 bytes.

### 201. `mobile_db_19_handover_summary`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_19_handover_summary/code.html`
- **Document title:** Mobile DB-19 Handover Summary — Pharmacy Fantasy
- **Headings:** Hub Handover Summary
- **Opening content/context:** Mobile DB-19 Handover Summary — Pharmacy Fantasy | Hub Handover Summary | Cash to Deposit | ₹18,450.00 | UPI Settled
- **Button labels (sample):** Confirm Hub Handover
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,601 bytes.

### 202. `mobile_db_20_delivery_history`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_20_delivery_history/code.html`
- **Document title:** Mobile DB-20 Delivery History — Pharmacy Fantasy
- **Headings:** Delivery History
- **Opening content/context:** Mobile DB-20 Delivery History — Pharmacy Fantasy | Delivery History | CHL-2026-0911 | Delivered | Tarakeswar Medicos
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,166 bytes.

### 203. `mobile_db_21_delivery_profile`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_db_21_delivery_profile/code.html`
- **Document title:** Mobile DB-21 Delivery Profile — Pharmacy Fantasy
- **Headings:** Delivery Profile
- **Opening content/context:** Mobile DB-21 Delivery Profile — Pharmacy Fantasy | Delivery Profile | SD | Subhajit Das | Van WB-02-AB-4410 · Behala Beat
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 10,025 bytes.

### 204. `mobile_del_02_rider_kyc_verification`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_02_rider_kyc_verification/code.html`
- **Document title:** Rider KYC Verification — Pharmacy Fantasy Courier
- **Headings:** KYC & Vehicle Clearance · Driving License (DL) · Vehicle Registration (RC) · Aadhaar & Police Clearance
- **Opening content/context:** Rider KYC Verification — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Rohan Sen · WB-04-E-4812 | Behala Central Hub · Step 2 of 3
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 15,430 bytes.

### 205. `mobile_del_03_rider_shift_sign_in`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_03_rider_shift_sign_in/code.html`
- **Document title:** Rider Sign In — Pharmacy Fantasy Courier
- **Headings:** Rider Shift Sign In
- **Opening content/context:** Rider Sign In — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Pharmacy Fantasy Courier | Behala Central Hub · Step 3 of 3
- **Button labels (sample):** Toggle dark mode · Show PIN
- **Field descriptors (sample):** tel · password
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 13,730 bytes.

### 206. `mobile_del_04_courier_dashboard`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_04_courier_dashboard/code.html`
- **Document title:** Courier Dashboard — Pharmacy Fantasy Courier
- **Headings:** Maa Kali Medical Hall · Cash & UPI Collection
- **Opening content/context:** Courier Dashboard — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Rohan Sen · WB-04-E-4812 | Behala Central Hub · Shift 09:00–19:00
- **Button labels (sample):** Toggle dark mode · Maps
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 20,026 bytes.

### 207. `mobile_del_05_duty_availability`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_05_duty_availability/code.html`
- **Document title:** Duty & Availability — Pharmacy Fantasy Courier
- **Headings:** Duty & Availability
- **Opening content/context:** Duty & Availability — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Rohan Sen · WB-04-E-4812 | Behala Central Hub · Shift 09:00–19:00
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** duty · duty · duty
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 14,407 bytes.

### 208. `mobile_del_06_assigned_runs`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_06_assigned_runs/code.html`
- **Document title:** Assigned Runs — Pharmacy Fantasy Courier
- **Headings:** Maa Kali Medical Hall · Saha Pharmacy & Surgical
- **Opening content/context:** Assigned Runs — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Assigned Runs | TRP-411 · 4 Active Stops
- **Button labels (sample):** Toggle dark mode · All (2) · Cold Chain (1) · COD Due (1) · Go · Call
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,304 bytes.

### 209. `mobile_del_07_new_trip_alert`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_07_new_trip_alert/code.html`
- **Document title:** New Trip Alert — Pharmacy Fantasy Courier
- **Headings:** New Trip Offer: TRP-412
- **Opening content/context:** New Trip Alert — Pharmacy Fantasy Courier | New Dispatch Offer · Respond in 02:45 | TRP-412 | Rohan Sen · WB-04-E-4812 | Behala Central Hub · Bay B2
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 13,817 bytes.

### 210. `mobile_del_08_stop_handover_pod`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_08_stop_handover_pod/code.html`
- **Document title:** Stop Handover & POD — Pharmacy Fantasy Courier
- **Headings:** Stop Handover · Proof of Delivery (POD) · Payment Mode
- **Opening content/context:** Stop Handover & POD — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Maa Kali Medical Hall | STOP 1 · ORD-2026-8841
- **Button labels (sample):** Toggle dark mode · Navigate GPS · Call Chemist · Capture Carton · Chemist Sign · Credit Order · Cash Collected · UPI QR Paid
- **Field descriptors (sample):** Enter PIN from Chemist app
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 17,080 bytes.

### 211. `mobile_del_09_delivery_history`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_09_delivery_history/code.html`
- **Document title:** Delivery History — Pharmacy Fantasy Courier
- **Headings:** Dasgupta Medicals · New Alipore Pharma · Metro Chemists
- **Opening content/context:** Delivery History — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Delivery History | Today · 5 Delivered, 1 Failed
- **Button labels (sample):** Toggle dark mode · All (3) · Delivered (2) · Failed (1)
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,936 bytes.

### 212. `mobile_del_10_courier_notifications`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_10_courier_notifications/code.html`
- **Document title:** Courier Notifications — Pharmacy Fantasy Courier
- **Headings:** Alerts · Trip TRP-412 assigned to you · ₹8,400 COD settlement due by 19:00
- **Opening content/context:** Courier Notifications — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Notifications | 2 Unread · Behala Central Hub
- **Button labels (sample):** Toggle dark mode · Mark all read
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,270 bytes.

### 213. `mobile_del_11_courier_profile`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_11_courier_profile/code.html`
- **Document title:** Courier Profile — Pharmacy Fantasy Courier
- **Headings:** Courier Profile
- **Opening content/context:** Courier Profile — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Rohan Sen · WB-04-E-4812 | Behala Central Hub · Shift 09:00–19:00
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,263 bytes.

### 214. `mobile_del_12_delivery_settings`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_12_delivery_settings/code.html`
- **Document title:** App Settings — Pharmacy Fantasy Courier
- **Headings:** Device Settings
- **Opening content/context:** App Settings — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | App Settings | Offline Sync, Battery & Language
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** checkbox · checkbox · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 12,444 bytes.

### 215. `mobile_del_13_help_support`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_13_help_support/code.html`
- **Document title:** Help & Breakdown Support — Pharmacy Fantasy Courier
- **Headings:** Help & Breakdown · Emergency Dispatch & Breakdown · Quick Field Protocols
- **Opening content/context:** Help & Breakdown Support — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Hub Support | Behala Central Hub · 24×7 Dispatch
- **Button labels (sample):** Toggle dark mode · Call Hub Dispatch (+91 33 4090 2299)
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,687 bytes.

### 216. `mobile_del_14_trip_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_14_trip_detail/code.html`
- **Document title:** Trip Detail — Pharmacy Fantasy Courier
- **Headings:** Behala Central Hub · Bay B2 · Delivery Stop Sequence · Maa Kali Medical Hall · Saha Pharmacy & Surgical · New Life Drug House · Roy Chowdhury Chemists
- **Opening content/context:** Trip Detail — Pharmacy Fantasy Courier | Online · Synced 13:42 | TRP-412 · Active | Trip TRP-412 | Behala–Thakurpukur · 11.4 km
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 21,740 bytes.

### 217. `mobile_del_15_multi_stop_routes`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_15_multi_stop_routes/code.html`
- **Document title:** Multi-Stop Routes — Pharmacy Fantasy Courier
- **Headings:** Optimized Stop Sequence · Saha Pharmacy & Surgical
- **Opening content/context:** Multi-Stop Routes — Pharmacy Fantasy Courier | Online · Synced 13:42 | GPS Locked · Bat 84% | Multi-Stop Route | TRP-412 · 3 Stops Remaining
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 1 SVG/canvas element(s), 19,929 bytes.

### 218. `mobile_del_16_turn_by_turn_navigation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_16_turn_by_turn_navigation/code.html`
- **Document title:** Turn-by-Turn Navigation — Pharmacy Fantasy Courier
- **Headings:** Saha Pharmacy & Surgical
- **Opening content/context:** Turn-by-Turn Navigation — Pharmacy Fantasy Courier | Online · GPS Locked | ETA 13:51 · 2.4 km | Turn-by-Turn | Stop 2 of 4 · Behala
- **Button labels (sample):** Toggle dark mode · Call
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 1 SVG/canvas element(s), 14,905 bytes.

### 219. `mobile_del_17_warehouse_pickup`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_17_warehouse_pickup/code.html`
- **Document title:** Warehouse Pickup — Pharmacy Fantasy Courier
- **Headings:** Scan Gate Pass or Carton · Cartons to Load (4)
- **Opening content/context:** Warehouse Pickup — Pharmacy Fantasy Courier | Hub Bay 04 · Synced | Trip TRP-2026-412 | Warehouse Pickup | 11 Cartons · 4 Orders
- **Button labels (sample):** Toggle dark mode · Scan Carton Barcode
- **Field descriptors (sample):** checkbox · checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 16,868 bytes.

### 220. `mobile_del_18_in_transit_trip`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_18_in_transit_trip/code.html`
- **Document title:** In-Transit Trip — Pharmacy Fantasy Courier
- **Headings:** Trip Progress · Saha Pharmacy & Surgical · Remaining Stops (2) · Completed (1)
- **Opening content/context:** In-Transit Trip — Pharmacy Fantasy Courier | Online · In Transit | TRP-2026-412 · Est. 14:35 | Active Trip | South Kolkata · 4 Stops
- **Button labels (sample):** Toggle dark mode · Call
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,441 bytes.

### 221. `mobile_del_19_delivery_stop_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_19_delivery_stop_detail/code.html`
- **Document title:** Delivery Stop Detail — Pharmacy Fantasy Courier
- **Headings:** Saha Pharmacy & Surgical · Handover & Collection
- **Opening content/context:** Delivery Stop Detail — Pharmacy Fantasy Courier | GPS Verified (12 m) | Stop 2 of 4 · 13:50 | Stop Detail | ORD-2026-8845
- **Button labels (sample):** Toggle dark mode · Call Chemist
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 14,859 bytes.

### 222. `mobile_del_20_recipient_verification`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_20_recipient_verification/code.html`
- **Document title:** Recipient Verification — Pharmacy Fantasy Courier
- **Headings:** Quantity & Carton Check · Recipient Details
- **Opening content/context:** Recipient Verification — Pharmacy Fantasy Courier | POD Step 1 of 3 | ORD-2026-8845 | Recipient Verification | Saha Pharmacy & Surgical
- **Button labels (sample):** Toggle dark mode · Owner / Pharmacist · Store Manager · Counter Staff · Authorized Helper
- **Field descriptors (sample):** checkbox · text · number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 17,024 bytes.

### 223. `mobile_del_21_recipient_signature`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_21_recipient_signature/code.html`
- **Document title:** Recipient Signature — Pharmacy Fantasy Courier
- **Headings:** Recipient Signature Pad · Chemist Shop Stamp Photo
- **Opening content/context:** Recipient Signature — Pharmacy Fantasy Courier | POD Step 2 of 3 | ORD-2026-8845 | Signature & Stamp | Saha Pharmacy & Surgical
- **Button labels (sample):** Toggle dark mode · Clear
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 1 SVG/canvas element(s), 14,421 bytes.

### 224. `mobile_del_22_proof_of_delivery`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_22_proof_of_delivery/code.html`
- **Document title:** Proof of Delivery — Pharmacy Fantasy Courier
- **Headings:** POD Validation Gate · Invoice INV-2026-4421
- **Opening content/context:** Proof of Delivery — Pharmacy Fantasy Courier | POD Step 3 of 3 | All 4 Gates Passed | Proof of Delivery | ORD-2026-8845 · Saha Pharmacy
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 15,454 bytes.

### 225. `mobile_del_23_pod_camera_capture`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_23_pod_camera_capture/code.html`
- **Document title:** POD Camera Capture — Pharmacy Fantasy Courier
- **Headings:** POD Photo Capture
- **Opening content/context:** POD Camera Capture — Pharmacy Fantasy Courier | Geo-Tagged Camera | 22.4981°N, 88.3104°E | POD Photo Capture | ORD-2026-8845 · Saha Pharmacy
- **Button labels (sample):** Toggle dark mode · Carton Photo · Shop Stamp
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 13,116 bytes.

### 226. `mobile_del_24_delivery_payment`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_24_delivery_payment/code.html`
- **Document title:** Delivery Payment — Pharmacy Fantasy Courier
- **Headings:** ₹4,250.00 · Select Collection Method · Receipt Preview
- **Opening content/context:** Delivery Payment — Pharmacy Fantasy Courier | COD Collection | POD Verified | Collect Payment | INV-2026-4421 · Saha Pharmacy
- **Button labels (sample):** Toggle dark mode · Cash ₹4,250 · UPI QR
- **Field descriptors (sample):** number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 16,941 bytes.

### 227. `mobile_del_25_failed_delivery`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_25_failed_delivery/code.html`
- **Document title:** Failed Delivery — Pharmacy Fantasy Courier
- **Headings:** Select Failure Reason · Closed Shop Photo Proof
- **Opening content/context:** Failed Delivery — Pharmacy Fantasy Courier | Exception Report | ORD-2026-8849 | Failed Delivery | New Life Drug House
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** failReason · failReason · failReason · failReason · text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 14,026 bytes.

### 228. `mobile_del_26_return_to_warehouse`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_26_return_to_warehouse/code.html`
- **Document title:** Return to Warehouse — Pharmacy Fantasy Courier
- **Headings:** New Life Drug House · Hub Return Handover
- **Opening content/context:** Return to Warehouse — Pharmacy Fantasy Courier | Return Bay R1 | 2 Sealed Cartons | Return to Hub | ORD-2026-8849
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 12,523 bytes.

### 229. `mobile_del_27_cash_settlement`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_del_27_cash_settlement/code.html`
- **Document title:** Cash Settlement — Pharmacy Fantasy Courier
- **Headings:** Cash Breakdown
- **Opening content/context:** Cash Settlement — Pharmacy Fantasy Courier | End-of-Shift Settlement | 2 COD Orders | Cash Settlement | Rohan Sen · Hub Cashier Desk
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Enter 4-digit Cashier PIN
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 14,522 bytes.

### 230. `mobile_leg_01_privacy_policy`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_leg_01_privacy_policy/code.html`
- **Document title:** Privacy Policy — Pharmacy Fantasy
- **Headings:** Data Privacy & Statutory Compliance · 1. Information We Collect · 2. Operational & Regulatory Use · 3. Device Permissions & Location · 4. Data Retention & Statutory Compliance
- **Opening content/context:** Privacy Policy — Pharmacy Fantasy | Privacy Policy | Policy Version 2.4 | Effective Date: 01 Dec 2026 | Data Privacy & Statutory Compliance
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 5 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 13,554 bytes.

### 231. `mobile_leg_02_terms_and_conditions`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_leg_02_terms_and_conditions/code.html`
- **Document title:** Terms & Conditions — Pharmacy Fantasy
- **Headings:** B2B Wholesale Trade Terms · 1. Eligible B2B Accounts & Licensing · 2. Order Acceptance, Credit Limits & FEFO · 3. Delivery Challans, POD & Returns · 4. Statutory GST Billing & Settlements
- **Opening content/context:** Terms & Conditions — Pharmacy Fantasy | Terms & Conditions | Wholesale Agreement v3.1 | Last Updated: 01 Dec 2026 · Kolkata, West Bengal | B2B Wholesale Trade Terms
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 5 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 13,469 bytes.

### 232. `mobile_oa_01_operations_dashboard`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_01_operations_dashboard/code.html`
- **Document title:** Operations Desk — Pharmacy Fantasy
- **Headings:** Operations Desk · Priority Task Inbox
- **Opening content/context:** Operations Desk — Pharmacy Fantasy | Dispatch SLA Active | WH-01 & WH-02 Live | Operations Desk | Wholesale Triage · West Bengal
- **Button labels (sample):** Chemist · Toggle dark mode · Stock & POs 5 Short · 18 Exp 4 POs · 3 Inward → · All (8) · Critical (3) · High (3) · Reschedule → · Inspect Stock → · Verify UTR → · Assign Rider → · View PO → · Review Batches →
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 27,350 bytes.

### 233. `mobile_oa_02_order_management`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_02_order_management/code.html`
- **Document title:** Order Management — Pharmacy Fantasy
- **Headings:** Order Management · New Bengal Medical Hall · Seva Kendra Chemists · Deshbandhu Pharmacy · Maa Tara Pharmacy
- **Opening content/context:** Order Management — Pharmacy Fantasy | Order Lifecycle | 4 Active Orders | Order Management | Credit, Picking & Dispatch
- **Button labels (sample):** Toggle dark mode · All (4) · Credit Hold (1) · Picking (1) · Transit (1) · Delivered (1) · Open · Track · View
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 20,495 bytes.

### 234. `mobile_oa_04_pending_orders`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_04_pending_orders/code.html`
- **Document title:** Pending Orders — Pharmacy Fantasy
- **Headings:** Pending Orders · Seva Kendra Chemists (Barasat) · Saha Medical Stores (Durgapur)
- **Opening content/context:** Pending Orders — Pharmacy Fantasy | Action Required | 2 Pending Orders | Pending Orders | Credit Hold & Assignment Queue
- **Button labels (sample):** Toggle dark mode · Inspect · Approve Override · Inspect · Assign Courier
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,124 bytes.

### 235. `mobile_oa_05_retailer_directory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_05_retailer_directory/code.html`
- **Document title:** Retailer Directory — Pharmacy Fantasy
- **Headings:** Retailer Directory · New Bengal Medical Hall · North Point Pharmacy
- **Opening content/context:** Retailer Directory — Pharmacy Fantasy | West Bengal Chemists | KYC & Credit | Retailer Directory | Onboard & Manage Shops
- **Button labels (sample):** Add · Toggle dark mode · Details · Verify
- **Field descriptors (sample):** Search chemist or drug license...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,098 bytes.

### 236. `mobile_oa_07_retailer_verification`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_07_retailer_verification/code.html`
- **Document title:** Retailer Verification — Pharmacy Fantasy
- **Headings:** Retailer Verification · Verification Queue · North Point Pharmacy · Submitted Documents (3 of 3)
- **Opening content/context:** Retailer Verification — Pharmacy Fantasy | KYC Compliance Desk | 6 Pending Review | Retailer Verification | Form 20B/21B & GSTIN Review
- **Button labels (sample):** Toggle dark mode · North Point Pharmacy Siliguri · 14 Dec, 09:15 AM DL-WB-DAR-77214 Ready · Kalyani Care Chemist Nadia · 13 Dec, 05:40 PM DL-WB-NAD-55109 Re-upload · Durgapur City Medicos Paschim Bardhaman · 13 Dec, 02:10 PM DL-WB-PBR-88240 Ready · Request Re-upload · Approve & Activate
- **Field descriptors (sample):** Optional audit note or reason for re-upload...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 24,586 bytes.

### 237. `mobile_oa_08_retailer_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_08_retailer_details/code.html`
- **Document title:** Retailer Details — Pharmacy Fantasy
- **Headings:** New Bengal Medical Hall · Recent Wholesale Orders · Compliance & Activity
- **Opening content/context:** Retailer Details — Pharmacy Fantasy | Verified Chemist | DL-WB-HOW-44821 | New Bengal Medical Hall | Shibpur, Howrah · 711102
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 20,291 bytes.

### 238. `mobile_oa_09_credit_limit_management`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_09_credit_limit_management/code.html`
- **Document title:** Credit Limit Management — Pharmacy Fantasy
- **Headings:** Credit Limit Control · Retailer Credit Accounts · Maa Tara Pharmacy
- **Opening content/context:** Credit Limit Management — Pharmacy Fantasy | Policy Cap: ₹2,50,000 | 3 Accounts Selected | Credit Limit Control | Utilization & Limit Revisions
- **Button labels (sample):** Toggle dark mode · Maa Tara Pharmacy 95.4% Used Limit ₹1,20,000 Headroom ₹5,500 · New Bengal Medical Hall Healthy Limit ₹1,50,000 Headroom ₹1,01,800 · Shanti Drug House 77.5% Used Limit ₹80,000 Headroom ₹18,000 · Confirm & Apply New Limit
- **Field descriptors (sample):** number · e.g., Consistent 90-day on-time settlement; winter dema… · checkbox
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 20,963 bytes.

### 239. `mobile_oa_10_outstanding_payments`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_10_outstanding_payments/code.html`
- **Document title:** Outstanding Payments — Pharmacy Fantasy
- **Headings:** Outstanding Payments
- **Opening content/context:** Outstanding Payments — Pharmacy Fantasy | Total Overdue: ₹7,84,200 | 2 Credit Holds | Outstanding Payments | Receivables Aging & Collection
- **Button labels (sample):** Toggle dark mode · All (3) · 60+ Days · 31–60 Days
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 20,434 bytes.

### 240. `mobile_oa_11_staff_directory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_11_staff_directory/code.html`
- **Document title:** Staff Directory — Pharmacy Fantasy
- **Headings:** Staff Directory
- **Opening content/context:** Staff Directory — Pharmacy Fantasy | 28 Active Staff | Dankuni & Howrah Hubs | Staff Directory | Warehouse, Delivery & Ops
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Search name, ID, or hub...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,407 bytes.

### 241. `mobile_oa_14_delivery_assignment`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_14_delivery_assignment/code.html`
- **Document title:** Delivery Assignment — Pharmacy Fantasy
- **Headings:** Delivery Assignment · Packed Orders (4) · Delivery Staff Availability · Assignment Review
- **Opening content/context:** Delivery Assignment — Pharmacy Fantasy | Dankuni Bay 2 | 4 Packed Orders | Delivery Assignment | Beat Grouping & Rider Dispatch
- **Button labels (sample):** Toggle dark mode · Confirm & Dispatch Run
- **Field descriptors (sample):** checkbox · checkbox · checkbox · driver · driver
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,718 bytes.

### 242. `mobile_oa_15_delivery_tracking`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_15_delivery_tracking/code.html`
- **Document title:** Delivery Tracking — Pharmacy Fantasy
- **Headings:** Delivery Tracking
- **Opening content/context:** Delivery Tracking — Pharmacy Fantasy | 3 Active Dispatch Runs | 1 Exception | Delivery Tracking | Live Driver Stop Updates
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,395 bytes.

### 243. `mobile_oa_16_delivery_history`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_16_delivery_history/code.html`
- **Document title:** Delivery History — Pharmacy Fantasy
- **Headings:** Delivery History
- **Opening content/context:** Delivery History — Pharmacy Fantasy | POD & Cash Audit | 23 / 24 Stops Delivered | Delivery History | Completed Runs & Collections
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,584 bytes.

### 244. `mobile_oa_17_product_catalogue`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_17_product_catalogue/code.html`
- **Document title:** Product Catalogue — Pharmacy Fantasy
- **Headings:** Product Catalogue
- **Opening content/context:** Product Catalogue — Pharmacy Fantasy | Wholesale SKU Master | GST & PTR Verified | Product Catalogue | HSN, GST Slabs & PTR/MRP
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Search medicine, SKU, or manufacturer...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,678 bytes.

### 245. `mobile_oa_18_inventory_overview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_18_inventory_overview/code.html`
- **Document title:** Inventory Overview — Pharmacy Fantasy
- **Headings:** Inventory Overview · Critical & Low-Stock SKUs
- **Opening content/context:** Inventory Overview — Pharmacy Fantasy | FEFO Warehouse Stock | 19 Low · 4 OOS | Inventory Overview | Stock Levels & Reorder Alerts
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 19,759 bytes.

### 246. `mobile_oa_19_expiry_monitoring`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_19_expiry_monitoring/code.html`
- **Document title:** Expiry Monitoring — Pharmacy Fantasy
- **Headings:** Expiry Monitoring · Priority Clearance Batches
- **Opening content/context:** Expiry Monitoring — Pharmacy Fantasy | FEFO Expiry Watch | 6 Critical Batches | Expiry Monitoring | 30 / 60 / 90-Day Windows
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,577 bytes.

### 247. `mobile_oa_20_payment_collection_overview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_20_payment_collection_overview/code.html`
- **Document title:** Payment Collection Overview — Pharmacy Fantasy
- **Headings:** Payment Collections · Recent Driver Receipts
- **Opening content/context:** Payment Collection Overview — Pharmacy Fantasy | Today's Collection | ₹3,42,600 Received | Payment Collections | UPI, NEFT, Cheque & Cash
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,650 bytes.

### 248. `mobile_oa_21_sales_reports`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_21_sales_reports/code.html`
- **Document title:** Sales Reports — Pharmacy Fantasy
- **Headings:** Sales Reports · Net Sales by Beat
- **Opening content/context:** Sales Reports — Pharmacy Fantasy | 01–14 Dec 2026 | ₹33.71L Net Sales | Sales Reports | Volume by Beat & Tier
- **Button labels (sample):** Toggle dark mode · Chart · Breakdown · Export
- **Field descriptors (sample):** Start date · End date · Filter by beat
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,352 bytes.

### 249. `mobile_oa_22_purchase_reports`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_22_purchase_reports/code.html`
- **Document title:** Purchase Reports — Pharmacy Fantasy
- **Headings:** Purchase Reports · Supplier Spend Breakdown
- **Opening content/context:** Purchase Reports — Pharmacy Fantasy | GRN & Input Credit | 23 GRNs Logged | Purchase Reports | Supplier Spend & GST
- **Button labels (sample):** Toggle dark mode · Export
- **Field descriptors (sample):** Start date · End date · Filter by supplier
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,425 bytes.

### 250. `mobile_oa_23_stock_reports`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_23_stock_reports/code.html`
- **Document title:** Stock Reports — Pharmacy Fantasy
- **Headings:** Stock Reports · Stock Valuation by Category
- **Opening content/context:** Stock Reports — Pharmacy Fantasy | Dankuni & Siliguri | ₹32.60L Closing | Stock Reports | Opening, Inward & Closing
- **Button labels (sample):** Toggle dark mode · Export
- **Field descriptors (sample):** Filter by warehouse
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,721 bytes.

### 251. `mobile_oa_24_gst_reports`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_24_gst_reports/code.html`
- **Document title:** GST Reports — Pharmacy Fantasy
- **Headings:** GST Reports · Tax Breakdown by Slab
- **Opening content/context:** GST Reports — Pharmacy Fantasy | GSTR-1 Filing Ready | ₹3.61L Output Tax | GST Reports | CGST, SGST & Slab Summary
- **Button labels (sample):** Toggle dark mode · GSTR-1
- **Field descriptors (sample):** Filter by GST slab
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,439 bytes.

### 252. `mobile_oa_26_chemist_verification_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_26_chemist_verification_detail/code.html`
- **Document title:** Chemist Verification — Pharmacy Fantasy
- **Headings:** Chemist Verification
- **Opening content/context:** Chemist Verification — Pharmacy Fantasy | KYC Pending | Barasat Zone | Chemist Verification | DL-20B/21B & GSTIN KYC review
- **Button labels (sample):** Toggle dark mode · Dismiss · Approve Chemist KYC
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,209 bytes.

### 253. `mobile_oa_27_chemist_ledger`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_27_chemist_ledger/code.html`
- **Document title:** Chemist Ledger — Pharmacy Fantasy
- **Headings:** Chemist Ledger
- **Opening content/context:** Chemist Ledger — Pharmacy Fantasy | ₹1.18L Balance | 15d Credit | Chemist Ledger | Maa Tara Medical · Running balance
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,171 bytes.

### 254. `mobile_oa_28_chemist_orders`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_28_chemist_orders/code.html`
- **Document title:** Chemist Orders — Pharmacy Fantasy
- **Headings:** Chemist Orders
- **Opening content/context:** Chemist Orders — Pharmacy Fantasy | 14 Orders (30d) | ₹4.82L Total | Chemist Orders | Order history for Maa Tara Medical
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,281 bytes.

### 255. `mobile_oa_29_verification_case_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_29_verification_case_detail/code.html`
- **Document title:** Verification Case Detail — Pharmacy Fantasy
- **Headings:** Verification Case Detail
- **Opening content/context:** Verification Case Detail — Pharmacy Fantasy | Case #KYC-412 | SLA 4h Left | Verification Case Detail | KYC queue · Drug License expiry check
- **Button labels (sample):** Toggle dark mode · Dismiss · Mark Case Verified
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,233 bytes.

### 256. `mobile_oa_30_warehouse_staff_directory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_30_warehouse_staff_directory/code.html`
- **Document title:** Warehouse Staff — Pharmacy Fantasy
- **Headings:** Warehouse Staff
- **Opening content/context:** Warehouse Staff — Pharmacy Fantasy | 28 On Shift | 6 Hubs | Warehouse Staff | Pickers, packers & QA leads
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,298 bytes.

### 257. `mobile_oa_31_delivery_staff_beat_areas`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_31_delivery_staff_beat_areas/code.html`
- **Document title:** Delivery Staff & Beats — Pharmacy Fantasy
- **Headings:** Delivery Staff & Beats
- **Opening content/context:** Delivery Staff & Beats — Pharmacy Fantasy | 18 Active Riders | Kolkata & Dist. | Delivery Staff & Beats | Riders, vans & assigned zones
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,330 bytes.

### 258. `mobile_oa_32_warehouses_overview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_32_warehouses_overview/code.html`
- **Document title:** Warehouses Overview — Pharmacy Fantasy
- **Headings:** Warehouses Overview
- **Opening content/context:** Warehouses Overview — Pharmacy Fantasy | 6 Active Hubs | 98.6% Uptime | Warehouses Overview | All 6 West Bengal fulfillment hubs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,393 bytes.

### 259. `mobile_oa_33_warehouse_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_33_warehouse_details/code.html`
- **Document title:** Warehouse Details — Pharmacy Fantasy
- **Headings:** Warehouse Details
- **Opening content/context:** Warehouse Details — Pharmacy Fantasy | Cold Room 4.2°C | DL Active | Warehouse Details | WH-01 Kolkata Central · Capacity & SLA
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,066 bytes.

### 260. `mobile_oa_34_warehouse_staff_assignment`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_34_warehouse_staff_assignment/code.html`
- **Document title:** Warehouse Staff Assignment — Pharmacy Fantasy
- **Headings:** Warehouse Staff Assignment
- **Opening content/context:** Warehouse Staff Assignment — Pharmacy Fantasy | WH-01 Roster | 14 Assigned | Warehouse Staff Assignment | Shift roster & role allocation
- **Button labels (sample):** Toggle dark mode · Dismiss · Save Shift Assignment
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,039 bytes.

### 261. `mobile_oa_35_suppliers_directory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_35_suppliers_directory/code.html`
- **Document title:** Suppliers Directory — Pharmacy Fantasy
- **Headings:** Suppliers Directory
- **Opening content/context:** Suppliers Directory — Pharmacy Fantasy | 24 Active Suppliers | 96% Fill Rate | Suppliers Directory | C&F agents & pharma stockists
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,880 bytes.

### 262. `mobile_oa_36_add_internal_supplier`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_36_add_internal_supplier/code.html`
- **Document title:** Add Internal Supplier — Pharmacy Fantasy
- **Headings:** Add Internal Supplier
- **Opening content/context:** Add Internal Supplier — Pharmacy Fantasy | Supplier Onboarding | KYC Required | Add Internal Supplier | Onboard new C&F or stockist
- **Button labels (sample):** Toggle dark mode · Dismiss · Save Supplier
- **Field descriptors (sample):** Supplier Legal Name · GSTIN
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,338 bytes.

### 263. `mobile_oa_37_supplier_details_quotations`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_37_supplier_details_quotations/code.html`
- **Document title:** Supplier Details & Quotes — Pharmacy Fantasy
- **Headings:** Supplier Details & Quotes
- **Opening content/context:** Supplier Details & Quotes — Pharmacy Fantasy | Verified C&F | 30d Credit | Supplier Details & Quotes | East India Pharma C&F · Rates
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,839 bytes.

### 264. `mobile_oa_38_supplier_purchase_history`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_38_supplier_purchase_history/code.html`
- **Document title:** Supplier Purchase History — Pharmacy Fantasy
- **Headings:** Supplier Purchase History
- **Opening content/context:** Supplier Purchase History — Pharmacy Fantasy | 12 GRNs (90d) | ₹28.4L Total | Supplier Purchase History | GRNs & invoices from supplier
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,477 bytes.

### 265. `mobile_oa_39_distributors_directory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_39_distributors_directory/code.html`
- **Document title:** Distributors Directory — Pharmacy Fantasy
- **Headings:** Distributors Directory
- **Opening content/context:** Distributors Directory — Pharmacy Fantasy | 16 Distributors | WB Network | Distributors Directory | Authorized regional stockists
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,810 bytes.

### 266. `mobile_oa_40_manufacturers_directory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_40_manufacturers_directory/code.html`
- **Document title:** Manufacturers Directory — Pharmacy Fantasy
- **Headings:** Manufacturers Directory
- **Opening content/context:** Manufacturers Directory — Pharmacy Fantasy | 42 Manufacturers | 1,840 SKUs | Manufacturers Directory | Pharma companies & divisions
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,272 bytes.

### 267. `mobile_oa_41_purchase_orders`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_41_purchase_orders/code.html`
- **Document title:** Purchase Orders — Pharmacy Fantasy
- **Headings:** Purchase Orders
- **Opening content/context:** Purchase Orders — Pharmacy Fantasy | 5 Open POs | ₹18.6L Inbound | Purchase Orders | Inbound procurement & GRN status
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,841 bytes.

### 268. `mobile_oa_42_create_purchase_order`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_42_create_purchase_order/code.html`
- **Document title:** Create Purchase Order — Pharmacy Fantasy
- **Headings:** Create Purchase Order
- **Opening content/context:** Create Purchase Order — Pharmacy Fantasy | Draft PO | WH-01 Central | Create Purchase Order | Raise PO from reorder alerts
- **Button labels (sample):** Toggle dark mode · Dismiss · Issue Purchase Order
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,041 bytes.

### 269. `mobile_oa_43_purchase_order_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_43_purchase_order_details/code.html`
- **Document title:** Purchase Order Details — Pharmacy Fantasy
- **Headings:** Purchase Order Details
- **Opening content/context:** Purchase Order Details — Pharmacy Fantasy | PO-WB-1108 | ₹4,85,000 | Purchase Order Details | PO-WB-1108 · GRN & invoice match
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,439 bytes.

### 270. `mobile_oa_44_product_details_stock`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_44_product_details_stock/code.html`
- **Document title:** Product Details & Stock — Pharmacy Fantasy
- **Headings:** Product Details & Stock
- **Opening content/context:** Product Details & Stock — Pharmacy Fantasy | 1,420 Strips | MRP ₹223.00 | Product Details & Stock | Augmentin 625 Duo · Multi-hub stock
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,761 bytes.

### 271. `mobile_oa_45_inter_warehouse_transfers`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_45_inter_warehouse_transfers/code.html`
- **Document title:** Inter-Warehouse Transfers — Pharmacy Fantasy
- **Headings:** Inter-Warehouse Transfers
- **Opening content/context:** Inter-Warehouse Transfers — Pharmacy Fantasy | 4 Active Transfers | WB Network | Inter-Warehouse Transfers | Stock rebalancing across WB hubs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,680 bytes.

### 272. `mobile_oa_46_low_stock_reorder_alerts`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_46_low_stock_reorder_alerts/code.html`
- **Document title:** Low-Stock & Reorder Alerts — Pharmacy Fantasy
- **Headings:** Low-Stock & Reorder Alerts
- **Opening content/context:** Low-Stock & Reorder Alerts — Pharmacy Fantasy | 7 Critical SKUs | Reorder Now | Low-Stock & Reorder Alerts | SKUs below safety stock threshold
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,854 bytes.

### 273. `mobile_oa_47_order_exception_queue`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_47_order_exception_queue/code.html`
- **Document title:** Order Exception Queue — Pharmacy Fantasy
- **Headings:** Order Exception Queue
- **Opening content/context:** Order Exception Queue — Pharmacy Fantasy | 4 Exceptions | Action Needed | Order Exception Queue | Credit holds & stock-short orders
- **Button labels (sample):** Toggle dark mode · Dismiss · Release Exception
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,231 bytes.

### 274. `mobile_oa_48_orders_in_picking`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_48_orders_in_picking/code.html`
- **Document title:** Orders in Picking — Pharmacy Fantasy
- **Headings:** Orders in Picking
- **Opening content/context:** Orders in Picking — Pharmacy Fantasy | 19 In Picking | Avg 18m | Orders in Picking | Live warehouse FEFO pick waves
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,466 bytes.

### 275. `mobile_oa_49_packed_orders_trip_planning`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_49_packed_orders_trip_planning/code.html`
- **Document title:** Packed Orders & Trip Plan — Pharmacy Fantasy
- **Headings:** Packed Orders & Trip Plan
- **Opening content/context:** Packed Orders & Trip Plan — Pharmacy Fantasy | 14 Packed Cartons | 2 Cold-Boxes | Packed Orders & Trip Plan | Ready cartons awaiting dispatch
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,511 bytes.

### 276. `mobile_oa_50_deliveries_pod_settlement`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_50_deliveries_pod_settlement/code.html`
- **Document title:** Deliveries, POD & Settlement — Pharmacy Fantasy
- **Headings:** Deliveries, POD & Settlement
- **Opening content/context:** Deliveries, POD & Settlement — Pharmacy Fantasy | 14 Active Trips | ₹1.42L COD | Deliveries, POD & Settlement | Active trips & rider cash handover
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,535 bytes.

### 277. `mobile_oa_51_failed_deliveries_exceptions`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_51_failed_deliveries_exceptions/code.html`
- **Document title:** Failed Deliveries & Exceptions — Pharmacy Fantasy
- **Headings:** Failed Deliveries & Exceptions
- **Opening content/context:** Failed Deliveries & Exceptions — Pharmacy Fantasy | 2 Failed Drops | Reschedule | Failed Deliveries & Exceptions | Shop closed, refused & re-attempts
- **Button labels (sample):** Toggle dark mode · Dismiss · Schedule Re-Attempt
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,229 bytes.

### 278. `mobile_oa_52_gst_invoice_management`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_52_gst_invoice_management/code.html`
- **Document title:** GST Invoice Management — Pharmacy Fantasy
- **Headings:** GST Invoice Management
- **Opening content/context:** GST Invoice Management — Pharmacy Fantasy | E-Invoice Active | ₹18.4L Today | GST Invoice Management | B2B tax invoices & IRN status
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,509 bytes.

### 279. `mobile_oa_53_delivery_challans`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_53_delivery_challans/code.html`
- **Document title:** Delivery Challans — Pharmacy Fantasy
- **Headings:** Delivery Challans
- **Opening content/context:** Delivery Challans — Pharmacy Fantasy | 14 Active Challans | E-Way Ready | Delivery Challans | Trip challans & e-Way bills
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,519 bytes.

### 280. `mobile_oa_54_returns_credit_notes`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_54_returns_credit_notes/code.html`
- **Document title:** Returns & Credit Notes — Pharmacy Fantasy
- **Headings:** Returns & Credit Notes
- **Opening content/context:** Returns & Credit Notes — Pharmacy Fantasy | 3 Pending QC | ₹38,400 | Returns & Credit Notes | Expiry & breakage claims
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,310 bytes.

### 281. `mobile_oa_55_payment_verification_reconciliation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_55_payment_verification_reconciliation/code.html`
- **Document title:** Payment Verification — Pharmacy Fantasy
- **Headings:** Payment Verification
- **Opening content/context:** Payment Verification — Pharmacy Fantasy | 5 Unmatched UTRs | ₹3.45L | Payment Verification | UPI, NEFT & cheque matching
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,306 bytes.

### 282. `mobile_oa_56_chemist_advance_payments`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_56_chemist_advance_payments/code.html`
- **Document title:** Chemist Advance Payments — Pharmacy Fantasy
- **Headings:** Chemist Advance Payments
- **Opening content/context:** Chemist Advance Payments — Pharmacy Fantasy | ₹6.18L Unadjusted | 19 Chemists | Chemist Advance Payments | On-account credit deposits
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,302 bytes.

### 283. `mobile_oa_57_customer_statements_ledger`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_57_customer_statements_ledger/code.html`
- **Document title:** Customer Statements & Ledger — Pharmacy Fantasy
- **Headings:** Customer Statements & Ledger
- **Opening content/context:** Customer Statements & Ledger — Pharmacy Fantasy | ₹1.84Cr Total AR | DSO 14.2d | Customer Statements & Ledger | Chemist receivables & aging
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,359 bytes.

### 284. `mobile_oa_58_reports_export_hub`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_58_reports_export_hub/code.html`
- **Document title:** Reports & Export Hub — Pharmacy Fantasy
- **Headings:** Reports & Export Hub
- **Opening content/context:** Reports & Export Hub — Pharmacy Fantasy | 6 Report Suites | Ready | Reports & Export Hub | Operations & GST packs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,570 bytes.

### 285. `mobile_oa_59_collections_aging_report`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_59_collections_aging_report/code.html`
- **Document title:** Collections & Aging Report — Pharmacy Fantasy
- **Headings:** Collections & Aging Report
- **Opening content/context:** Collections & Aging Report — Pharmacy Fantasy | 94.6% Collected | DSO 14.2d | Collections & Aging Report | Daily recovery & overdue buckets
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,181 bytes.

### 286. `mobile_oa_60_warehouse_performance_report`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_60_warehouse_performance_report/code.html`
- **Document title:** Warehouse Performance — Pharmacy Fantasy
- **Headings:** Warehouse Performance
- **Opening content/context:** Warehouse Performance — Pharmacy Fantasy | 98.6% Fill Rate | 22m Avg Pick | Warehouse Performance | Pick SLA & fill rate by hub
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,156 bytes.

### 287. `mobile_oa_61_announcements_broadcasts`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_61_announcements_broadcasts/code.html`
- **Document title:** Announcements & Broadcasts — Pharmacy Fantasy
- **Headings:** Announcements & Broadcasts
- **Opening content/context:** Announcements & Broadcasts — Pharmacy Fantasy | 2 Active | All Zones | Announcements & Broadcasts | Ops notices to chemists & riders
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,184 bytes.

### 288. `mobile_oa_62_bank_utr_reconciliation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_oa_62_bank_utr_reconciliation/code.html`
- **Document title:** Bank & UTR Reconciliation — Pharmacy Fantasy
- **Headings:** Bank & UTR Reconciliation
- **Opening content/context:** Bank & UTR Reconciliation — Pharmacy Fantasy | Bank Feed Live | 98.4% Matched | Bank & UTR Reconciliation | HDFC & ICICI feed matching
- **Button labels (sample):** Toggle dark mode · Dismiss · Run Auto-Match
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,931 bytes.

### 289. `mobile_pub_01_landing_page`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_01_landing_page/code.html`
- **Document title:** Pharmacy Fantasy — B2B Wholesale Distribution
- **Headings:** Compliant Pharmaceutical Wholesale for Retail Chemists · Partner Portal Access · Built for Clinical Operations · FEFO & Compliance · 2–8°C Cold-Chain · Net-14 Credit · Medicine Catalog Preview
- **Opening content/context:** Pharmacy Fantasy — B2B Wholesale Distribution | Pharmacy Fantasy | B2B Pharma Wholesale | Login | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 5 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 29,902 bytes.

### 290. `mobile_pub_02_about_pharmacy_fantasy`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_02_about_pharmacy_fantasy/code.html`
- **Document title:** About Us — Pharmacy Fantasy
- **Headings:** India’s Compliant Digital Backbone for Pharma Wholesale · Why We Built Pharmacy Fantasy · KYC-Gated Network · Multi-Branch Warehousing · Governance & Quality Standards · Ready to onboard your pharmacy?
- **Opening content/context:** About Us — Pharmacy Fantasy | About Pharmacy Fantasy | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 5 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 20,271 bytes.

### 291. `mobile_pub_03_how_ordering_works`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_03_how_ordering_works/code.html`
- **Document title:** How It Works — Pharmacy Fantasy
- **Headings:** From KYC Onboarding to Doorstep POD · Pharmacy KYC & Credit · 24/7 Trade Ordering · FEFO Pick & GST Billing · Tracked Delivery & POD · Connected Operations Ecosystem · Retail Chemists
- **Opening content/context:** How It Works — Pharmacy Fantasy | How It Works | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 21,241 bytes.

### 292. `mobile_pub_04_public_products_catalogue`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_04_public_products_catalogue/code.html`
- **Document title:** Products Catalogue — Pharmacy Fantasy
- **Headings:** Augmed 625 Duo Tablet · Glycomet-GP 1 SR Tablet · Basalog 100 IU/ml Cartridge · Bro-Zedex LS Oral Syrup · Pantocid D SR Capsule · Telma 40 Tablet
- **Opening content/context:** Products Catalogue — Pharmacy Fantasy | Products Catalogue | Login | Home | Categories
- **Button labels (sample):** Open menu · Toggle dark mode
- **Field descriptors (sample):** Search medicine, molecule, or brand... · Filter by category · Filter by brand
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 29,561 bytes.

### 293. `mobile_pub_05_public_product_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_05_public_product_detail/code.html`
- **Document title:** Augmed 625 Duo Tablet — Pharmacy Fantasy
- **Headings:** Augmed 625 Duo Tablet · Regulatory & Storage Specifications · Protected B2B Wholesale Purchasing
- **Opening content/context:** Augmed 625 Duo Tablet — Pharmacy Fantasy | Product Details | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 20,267 bytes.

### 294. `mobile_pub_06_product_categories`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_06_product_categories/code.html`
- **Document title:** Categories — Pharmacy Fantasy
- **Headings:** Tablets & Capsules · Syrups & Suspensions · Injections & Cold Chain · Surgical & Consumables · Ayurvedic & OTC Wellness · Chronic & Specialty Care
- **Opening content/context:** Categories — Pharmacy Fantasy | Therapeutic Categories | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode · All · Ambient 15–25°C · Cold-Chain 2–8°C
- **Field descriptors (sample):** Search categories...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 24,502 bytes.

### 295. `mobile_pub_07_category_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_07_category_detail/code.html`
- **Document title:** Tablets & Capsules — Pharmacy Fantasy
- **Headings:** Tablets & Capsules · Augmed 625 Duo Tablet · Pantocid D SR Capsule · Dolo 650 Tablet
- **Opening content/context:** Tablets & Capsules — Pharmacy Fantasy | Tablets & Capsules | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode · All · Schedule H · OTC
- **Field descriptors (sample):** Search in Tablets & Capsules...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 21,624 bytes.

### 296. `mobile_pub_08_pharmaceutical_brands`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_08_pharmaceutical_brands/code.html`
- **Document title:** Brands — Pharmacy Fantasy
- **Headings:** Cipla · Sun Pharma · Dr. Reddy’s · Lupin · Mankind Pharma · Alkem Laboratories
- **Opening content/context:** Brands — Pharmacy Fantasy | Authorized Brands | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode · All · Acute & Respiratory · Chronic & Cardiac · Injectables & Cold Chain
- **Field descriptors (sample):** Search pharmaceutical manufacturer...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 24,608 bytes.

### 297. `mobile_pub_09_brand_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_09_brand_detail/code.html`
- **Document title:** Cipla — Brand Directory — Pharmacy Fantasy
- **Headings:** Cipla — Public SKU Directory · Augmed 625 Duo Tablet · Telma 40 Tablet · Asthalin 100mcg Inhaler
- **Opening content/context:** Cipla — Brand Directory — Pharmacy Fantasy | Cipla | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,913 bytes.

### 298. `mobile_pub_10_manufacturers`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_10_manufacturers/code.html`
- **Document title:** Manufacturers — Pharmacy Fantasy
- **Headings:** Pharmaceutical Manufacturers · Cipla Limited · Sun Pharmaceutical Industries · Dr. Reddy’s Laboratories · Lupin Limited · Torrent Pharmaceuticals · Abbott India
- **Opening content/context:** Manufacturers — Pharmacy Fantasy | Manufacturers | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode
- **Field descriptors (sample):** Search manufacturer or city...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 21,925 bytes.

### 299. `mobile_pub_11_manufacturer_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_11_manufacturer_detail/code.html`
- **Document title:** Cipla Limited — Manufacturer Detail — Pharmacy Fantasy
- **Headings:** Cipla Limited · Available Formulations · Augmed 625 Duo Tablet · Telma 40 Tablet · Montair LC Tablet
- **Opening content/context:** Cipla Limited — Manufacturer Detail — Pharmacy Fantasy | Cipla Limited | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,371 bytes.

### 300. `mobile_pub_12_for_retail_pharmacies`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_12_for_retail_pharmacies/code.html`
- **Document title:** For Retail Pharmacies — Pharmacy Fantasy
- **Headings:** Built for retail chemists who need 24/7 wholesale reliability. · Mobile-First Chemist PWA · Credit & Live Ledger · FEFO Shelf-Life Guarantee · 1-Click GST Invoices
- **Opening content/context:** For Retail Pharmacies — Pharmacy Fantasy | For Pharmacies | Login | Home | Catalogue
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,052 bytes.

### 301. `mobile_pub_13_for_distributors_stockists`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_13_for_distributors_stockists/code.html`
- **Document title:** For Distributors & Stockists — Pharmacy Fantasy
- **Headings:** Supply verified retail chemists through our managed procurement desk. · Managed Supplier Workflows · Predictable Offtake · GST & Settlement Clarity
- **Opening content/context:** For Distributors & Stockists — Pharmacy Fantasy | For Distributors | Login | Home | Pharmacies
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,287 bytes.

### 302. `mobile_pub_14_delivery_tracking`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_14_delivery_tracking/code.html`
- **Document title:** Delivery & Tracking — Pharmacy Fantasy
- **Headings:** Cold-chain & doorstep pharmaceutical delivery with digital POD. · 2°C–8°C Cold-Chain Boxes · Live Milestone Tracking · Signature & Stamp POD
- **Opening content/context:** Delivery & Tracking — Pharmacy Fantasy | Delivery & Tracking | Login | Home | How It Works
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,965 bytes.

### 303. `mobile_pub_15_become_a_partner`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_15_become_a_partner/code.html`
- **Document title:** Become a Partner — Pharmacy Fantasy
- **Headings:** Partner with Pharmacy Fantasy · Retail Pharmacy? · Partnership Application
- **Opening content/context:** Become a Partner — Pharmacy Fantasy | Become a Partner | Login | Home | Distributors
- **Button labels (sample):** Open menu · Toggle dark mode · Submit Partner Application
- **Field descriptors (sample):** e.g. Eastern Medico Distributors · select · 9830012345 · e.g. Kolkata, West Bengal · List major divisions, GSTIN status, or warehouse covera…
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 20,235 bytes.

### 304. `mobile_pub_16_contact_enquiry`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_16_contact_enquiry/code.html`
- **Document title:** Contact — Pharmacy Fantasy
- **Headings:** Contact & Wholesale Enquiry · Operations & Onboarding Desk · Send an Enquiry
- **Opening content/context:** Contact — Pharmacy Fantasy | Contact | Login | Home | Support
- **Button labels (sample):** Open menu · Toggle dark mode · Send Enquiry
- **Field descriptors (sample):** e.g. Subhashis Roy — Roy Medical Hall · 9830012345 · pharmacy@example.in · Tell us about your KYC, delivery zone, or wholesale req…
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 21,426 bytes.

### 305. `mobile_pub_17_public_support`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_17_public_support/code.html`
- **Document title:** Public Support — Pharmacy Fantasy
- **Headings:** Public Support & Help Resources · Frequently Asked Questions · General & Onboarding Enquiry · Partner Help Centre · Operations Desk Hours
- **Opening content/context:** Public Support — Pharmacy Fantasy | Public Support | Login | Home | FAQ
- **Button labels (sample):** Open menu · Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,493 bytes.

### 306. `mobile_pub_18_frequently_asked_questions`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_pub_18_frequently_asked_questions/code.html`
- **Document title:** FAQ — Pharmacy Fantasy
- **Headings:** Frequently Asked Questions
- **Opening content/context:** FAQ — Pharmacy Fantasy | FAQ | Login | Home | Support
- **Button labels (sample):** Open menu · Toggle dark mode · All · Onboarding · Ordering · Delivery
- **Field descriptors (sample):** Search FAQs
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 23,105 bytes.

### 307. `mobile_ret_01_retail_chemist_home`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_01_retail_chemist_home/code.html`
- **Document title:** Chemist Home — Pharmacy Fantasy
- **Headings:** Chemist Home
- **Opening content/context:** Chemist Home — Pharmacy Fantasy | Credit ₹1.31L Avail | WH-01 Kol | Chemist Home | Maa Tara Medical · Salt Lake
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,789 bytes.

### 308. `mobile_ret_02_medicine_catalog`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_02_medicine_catalog/code.html`
- **Document title:** Medicine Catalog — Pharmacy Fantasy
- **Headings:** Medicine Catalog
- **Opening content/context:** Medicine Catalog — Pharmacy Fantasy | 1,840 SKUs Live | FEFO Stock | Medicine Catalog | 1,840 B2B wholesale SKUs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,106 bytes.

### 309. `mobile_ret_03_medicine_scheme_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_03_medicine_scheme_detail/code.html`
- **Document title:** Medicine & Scheme Detail — Pharmacy Fantasy
- **Headings:** Medicine & Scheme Detail
- **Opening content/context:** Medicine & Scheme Detail — Pharmacy Fantasy | 10+1 Bonus Active | Oct 2027 Exp | Medicine & Scheme Detail | Augmentin 625 Duo · GSK
- **Button labels (sample):** Toggle dark mode · Dismiss · Add 10 + 1 Free to Cart
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,362 bytes.

### 310. `mobile_ret_04_cart_b2b_checkout`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_04_cart_b2b_checkout/code.html`
- **Document title:** Cart & B2B Checkout — Pharmacy Fantasy
- **Headings:** Cart & B2B Checkout
- **Opening content/context:** Cart & B2B Checkout — Pharmacy Fantasy | 4 Items · ₹14,280 | 15d Credit | Cart & B2B Checkout | 15-day credit & UPI checkout
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,637 bytes.

### 311. `mobile_ret_05_orders_list`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_05_orders_list/code.html`
- **Document title:** My Orders — Pharmacy Fantasy
- **Headings:** My Orders
- **Opening content/context:** My Orders — Pharmacy Fantasy | 1 Active Delivery | 14 Total | My Orders | Active & past wholesale orders
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,301 bytes.

### 312. `mobile_ret_06_order_tracking`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_06_order_tracking/code.html`
- **Document title:** Order Tracking — Pharmacy Fantasy
- **Headings:** Order Tracking
- **Opening content/context:** Order Tracking — Pharmacy Fantasy | ETA 12 Mins | Beat K-04 | Order Tracking | ORD-WB-8842 · Rider Subhajit
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,110 bytes.

### 313. `mobile_ret_07_invoices_ledger`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_07_invoices_ledger/code.html`
- **Document title:** Invoices & Ledger — Pharmacy Fantasy
- **Headings:** Invoices & Ledger
- **Opening content/context:** Invoices & Ledger — Pharmacy Fantasy | ₹1.18L Due | ₹1.31L Avail | Invoices & Ledger | Outstanding & GST bills
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,319 bytes.

### 314. `mobile_ret_08_gst_invoice_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_08_gst_invoice_detail/code.html`
- **Document title:** GST Invoice Detail — Pharmacy Fantasy
- **Headings:** GST Invoice Detail
- **Opening content/context:** GST Invoice Detail — Pharmacy Fantasy | IRN Verified | ₹48,920 | GST Invoice Detail | INV-26-4410 · IRN Verified
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,117 bytes.

### 315. `mobile_ret_09_chemist_account`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_09_chemist_account/code.html`
- **Document title:** Chemist Account — Pharmacy Fantasy
- **Headings:** Chemist Account
- **Opening content/context:** Chemist Account — Pharmacy Fantasy | KYC Verified | 15d Credit | Chemist Account | DL-20B/21B, GSTIN & credit
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,049 bytes.

### 316. `mobile_ret_10_notifications_offline`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_10_notifications_offline/code.html`
- **Document title:** Notifications & Offline — Pharmacy Fantasy
- **Headings:** Notifications & Offline
- **Opening content/context:** Notifications & Offline — Pharmacy Fantasy | Cached Mode | Sync Ready | Notifications & Offline | Order alerts & offline sync
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,114 bytes.

### 317. `mobile_ret_acc_01_notifications`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_01_notifications/code.html`
- **Document title:** Notifications — Pharmacy Fantasy
- **Headings:** Notifications
- **Opening content/context:** Notifications — Pharmacy Fantasy | 3 Unread Alerts | Live | Notifications | Order, credit & scheme alerts
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,675 bytes.

### 318. `mobile_ret_acc_02_support_hub`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_02_support_hub/code.html`
- **Document title:** Support Hub — Pharmacy Fantasy
- **Headings:** Support Hub
- **Opening content/context:** Support Hub — Pharmacy Fantasy | WH-01 Kolkata Desk · Online | SLA < 2 hrs | Support Hub | Help desk & relationship manager
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,725 bytes.

### 319. `mobile_ret_acc_03_support_tickets`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_03_support_tickets/code.html`
- **Document title:** Support Tickets — Pharmacy Fantasy
- **Headings:** Support Tickets
- **Opening content/context:** Support Tickets — Pharmacy Fantasy | 2 Open · 5 Resolved | Avg 45m | Support Tickets | Open & resolved cases
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,220 bytes.

### 320. `mobile_ret_acc_04_create_support_ticket`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_04_create_support_ticket/code.html`
- **Document title:** Create Ticket — Pharmacy Fantasy
- **Headings:** Create Ticket
- **Opening content/context:** Create Ticket — Pharmacy Fantasy | Avg Response: 45 mins | WH-01 Desk | Create Ticket | Report order, billing or app issue
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** select · e.g. Missing 1 strip in crate #2 · Mention order/invoice ID and batch details...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,818 bytes.

### 321. `mobile_ret_acc_05_ticket_conversation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_05_ticket_conversation/code.html`
- **Document title:** Ticket Conversation — Pharmacy Fantasy
- **Headings:** Ticket Conversation
- **Opening content/context:** Ticket Conversation — Pharmacy Fantasy | Open · Assigned to WH-01 | High Priority | Ticket Conversation | TKT-4921 · Short Delivery
- **Button labels (sample):** Toggle dark mode · Send
- **Field descriptors (sample):** Write a reply...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,815 bytes.

### 322. `mobile_ret_acc_06_account_profile_hub`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_06_account_profile_hub/code.html`
- **Document title:** Account & Profile — Pharmacy Fantasy
- **Headings:** Account & Profile
- **Opening content/context:** Account & Profile — Pharmacy Fantasy | KYC Verified · Gold Tier | CHM-WB-1042 | Account & Profile | Maa Tara Medical · Kolkata
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,994 bytes.

### 323. `mobile_ret_acc_07_shop_profile`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_07_shop_profile/code.html`
- **Document title:** Shop Profile — Pharmacy Fantasy
- **Headings:** Shop Profile
- **Opening content/context:** Shop Profile — Pharmacy Fantasy | Verified Business | CHM-WB-1042 | Shop Profile | Business identity & contacts
- **Button labels (sample):** Toggle dark mode · Save Contact Details
- **Field descriptors (sample):** text · text · tel
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,608 bytes.

### 324. `mobile_ret_acc_08_drug_licenses`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_08_drug_licenses/code.html`
- **Document title:** Drug Licenses — Pharmacy Fantasy
- **Headings:** Drug Licenses
- **Opening content/context:** Drug Licenses — Pharmacy Fantasy | Valid till 31 Mar 2028 | Verified | Drug Licenses | Form 20 & 21 compliance
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,937 bytes.

### 325. `mobile_ret_acc_09_gst_information`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_09_gst_information/code.html`
- **Document title:** GST Information — Pharmacy Fantasy
- **Headings:** GST Information
- **Opening content/context:** GST Information — Pharmacy Fantasy | GSTIN Verified · Regular | State 19 (WB) | GST Information | Tax registration & billing state
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,447 bytes.

### 326. `mobile_ret_acc_10_delivery_addresses`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_10_delivery_addresses/code.html`
- **Document title:** Delivery Addresses — Pharmacy Fantasy
- **Headings:** Delivery Addresses
- **Opening content/context:** Delivery Addresses — Pharmacy Fantasy | 2 Saved Addresses | South Kolkata | Delivery Addresses | Shop & godown drop points
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,319 bytes.

### 327. `mobile_ret_acc_11_authorized_team`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_11_authorized_team/code.html`
- **Document title:** Authorized Team — Pharmacy Fantasy
- **Headings:** Authorized Team
- **Opening content/context:** Authorized Team — Pharmacy Fantasy | 3 Active Members | Role-Based | Authorized Team | Staff with order & pay access
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,036 bytes.

### 328. `mobile_ret_acc_12_account_settings`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_12_account_settings/code.html`
- **Document title:** Account Settings — Pharmacy Fantasy
- **Headings:** Account Settings
- **Opening content/context:** Account Settings — Pharmacy Fantasy | English · Biometric On | App v4.2 | Account Settings | Language, alerts & security
- **Button labels (sample):** Toggle dark mode · English · বাংলা (Bengali)
- **Field descriptors (sample):** checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,648 bytes.

### 329. `mobile_ret_acc_13_help_center`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_acc_13_help_center/code.html`
- **Document title:** Help Center — Pharmacy Fantasy
- **Headings:** Help Center
- **Opening content/context:** Help Center — Pharmacy Fantasy | 24x7 Self-Service | 4 Topics | Help Center | Guides, SLAs & GST FAQs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,097 bytes.

### 330. `mobile_ret_cat_01_chemist_dashboard`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_cat_01_chemist_dashboard/code.html`
- **Document title:** Chemist Dashboard — Pharmacy Fantasy
- **Headings:** Chemist Dashboard
- **Opening content/context:** Chemist Dashboard — Pharmacy Fantasy | 1,840 SKUs | ₹1.31L Credit | Chemist Dashboard | Monthly spend, savings & credit
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,454 bytes.

### 331. `mobile_ret_cat_02_medicine_search`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_cat_02_medicine_search/code.html`
- **Document title:** Medicine Search — Pharmacy Fantasy
- **Headings:** Medicine Search
- **Opening content/context:** Medicine Search — Pharmacy Fantasy | Instant Search | FEFO Live | Medicine Search | Search by brand, salt or HSN
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,433 bytes.

### 332. `mobile_ret_cat_03_medicine_categories`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_cat_03_medicine_categories/code.html`
- **Document title:** Medicine Categories — Pharmacy Fantasy
- **Headings:** Medicine Categories
- **Opening content/context:** Medicine Categories — Pharmacy Fantasy | 12 Categories | 1,840 SKUs | Medicine Categories | Browse by therapy & form
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,467 bytes.

### 333. `mobile_ret_cat_04_brand_catalog_gsk`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_cat_04_brand_catalog_gsk/code.html`
- **Document title:** Brand Catalog: GSK — Pharmacy Fantasy
- **Headings:** Brand Catalog: GSK
- **Opening content/context:** Brand Catalog: GSK — Pharmacy Fantasy | GSK India | 94 SKUs | Brand Catalog: GSK | GlaxoSmithKline wholesale range
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,440 bytes.

### 334. `mobile_ret_cat_05_trade_offers`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_cat_05_trade_offers/code.html`
- **Document title:** Trade Offers — Pharmacy Fantasy
- **Headings:** Trade Offers
- **Opening content/context:** Trade Offers — Pharmacy Fantasy | 18 Active Deals | Save up to 12% | Trade Offers | Limited-time PTR discounts
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,440 bytes.

### 335. `mobile_ret_cat_06_bonus_schemes`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_cat_06_bonus_schemes/code.html`
- **Document title:** Bonus Schemes — Pharmacy Fantasy
- **Headings:** Bonus Schemes
- **Opening content/context:** Bonus Schemes — Pharmacy Fantasy | 10+1 & 5+1 | Auto-Applied | Bonus Schemes | Free-goods slab offers
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,415 bytes.

### 336. `mobile_ret_cat_07_favourites`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_cat_07_favourites/code.html`
- **Document title:** Favourites — Pharmacy Fantasy
- **Headings:** Favourites
- **Opening content/context:** Favourites — Pharmacy Fantasy | 24 Saved | 1-Tap Reorder | Favourites | Saved fast-moving SKUs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,401 bytes.

### 337. `mobile_ret_cat_08_recently_viewed`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_cat_08_recently_viewed/code.html`
- **Document title:** Recently Viewed — Pharmacy Fantasy
- **Headings:** Recently Viewed
- **Opening content/context:** Recently Viewed — Pharmacy Fantasy | 8 Items | Live PTR | Recently Viewed | Products checked today
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,406 bytes.

### 338. `mobile_ret_fin_01_invoices_list`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_01_invoices_list/code.html`
- **Document title:** Invoices List — Pharmacy Fantasy
- **Headings:** Invoices List
- **Opening content/context:** Invoices List — Pharmacy Fantasy | ₹48,500 Due · 2 Open | Net-21 Terms | Invoices List | GST tax invoices & due dates
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,250 bytes.

### 339. `mobile_ret_fin_02_invoice_detail_pdf`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_02_invoice_detail_pdf/code.html`
- **Document title:** Invoice Detail — Pharmacy Fantasy
- **Headings:** Invoice Detail
- **Opening content/context:** Invoice Detail — Pharmacy Fantasy | INV-WB-26-1042 · Unpaid | 14 Dec 2026 | Invoice Detail | Tax invoice & GST breakup
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,305 bytes.

### 340. `mobile_ret_fin_03_delivery_challans`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_03_delivery_challans/code.html`
- **Document title:** Delivery Challans — Pharmacy Fantasy
- **Headings:** Delivery Challans
- **Opening content/context:** Delivery Challans — Pharmacy Fantasy | 3 Challans This Week | 100% POD Signed | Delivery Challans | Dispatch & POD challans
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,284 bytes.

### 341. `mobile_ret_fin_04_payments_history`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_04_payments_history/code.html`
- **Document title:** Payments History — Pharmacy Fantasy
- **Headings:** Payments History
- **Opening content/context:** Payments History — Pharmacy Fantasy | ₹1,92,400 Paid (90d) | All Verified | Payments History | UPI, NEFT & cheque receipts
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,223 bytes.

### 342. `mobile_ret_fin_05_make_payment`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_05_make_payment/code.html`
- **Document title:** Make Payment — Pharmacy Fantasy
- **Headings:** Make Payment
- **Opening content/context:** Make Payment — Pharmacy Fantasy | Total Due: ₹48,500 | Advance: ₹3,200 | Make Payment | Settle open invoices via UPI/NEFT
- **Button labels (sample):** Toggle dark mode · UPI / QR · NEFT · Cheque
- **Field descriptors (sample):** checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,622 bytes.

### 343. `mobile_ret_fin_06_payment_receipt`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_06_payment_receipt/code.html`
- **Document title:** Payment Receipt — Pharmacy Fantasy
- **Headings:** Payment Receipt
- **Opening content/context:** Payment Receipt — Pharmacy Fantasy | Receipt #RCP-2026-88412 | Settled | Payment Receipt | Verified settlement voucher
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,628 bytes.

### 344. `mobile_ret_fin_07_chemist_ledger`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_07_chemist_ledger/code.html`
- **Document title:** Chemist Ledger — Pharmacy Fantasy
- **Headings:** Chemist Ledger
- **Opening content/context:** Chemist Ledger — Pharmacy Fantasy | Closing: ₹48,500 Dr | Net-21 | Chemist Ledger | Running debit/credit balance
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,668 bytes.

### 345. `mobile_ret_fin_08_ledger_statement`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_08_ledger_statement/code.html`
- **Document title:** Ledger Statement — Pharmacy Fantasy
- **Headings:** Ledger Statement
- **Opening content/context:** Ledger Statement — Pharmacy Fantasy | FY 2026–27 · Q3 | Dec 2026 | Ledger Statement | Monthly & FY reconciliation
- **Button labels (sample):** Toggle dark mode · Dec 2026 · Nov 2026 · Q3 FY26–27
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,068 bytes.

### 346. `mobile_ret_fin_09_credit_utilization`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_09_credit_utilization/code.html`
- **Document title:** Credit & Utilization — Pharmacy Fantasy
- **Headings:** Credit & Utilization
- **Opening content/context:** Credit & Utilization — Pharmacy Fantasy | ₹1,51,500 Available | 24% Used | Credit & Utilization | Approved limit & aging
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,129 bytes.

### 347. `mobile_ret_fin_10_advance_balance`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_10_advance_balance/code.html`
- **Document title:** Advance Balance — Pharmacy Fantasy
- **Headings:** Advance Balance
- **Opening content/context:** Advance Balance — Pharmacy Fantasy | ₹3,200.00 Available | Auto-Adjust On | Advance Balance | Unadjusted on-account credits
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,610 bytes.

### 348. `mobile_ret_fin_11_returns_credit_notes`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_11_returns_credit_notes/code.html`
- **Document title:** Returns & Credit Notes — Pharmacy Fantasy
- **Headings:** Returns & Credit Notes
- **Opening content/context:** Returns & Credit Notes — Pharmacy Fantasy | 1 Pending · 2 Credited | 3 Total | Returns & Credit Notes | Expiry, damage & shortage claims
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,616 bytes.

### 349. `mobile_ret_fin_12_create_return_request`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_12_create_return_request/code.html`
- **Document title:** Create Return — Pharmacy Fantasy
- **Headings:** Create Return
- **Opening content/context:** Create Return — Pharmacy Fantasy | Return Claim Form | WH-01 Kolkata | Create Return | Select invoice & batch items
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** select · select · text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,889 bytes.

### 350. `mobile_ret_fin_13_return_detail_credit_note`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_fin_13_return_detail_credit_note/code.html`
- **Document title:** Return & Credit Note — Pharmacy Fantasy
- **Headings:** Return & Credit Note
- **Opening content/context:** Return & Credit Note — Pharmacy Fantasy | RET-2026-041 · Credited | CN-2026-114 | Return & Credit Note | Claim status & CN adjustment
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,565 bytes.

### 351. `mobile_ret_ob_01_chemist_onboarding`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ob_01_chemist_onboarding/code.html`
- **Document title:** Chemist Onboarding — Pharmacy Fantasy
- **Headings:** Chemist Onboarding
- **Opening content/context:** Chemist Onboarding — Pharmacy Fantasy | Step 1 of 5 | KYC Flow | Chemist Onboarding | Complete KYC in 5 quick steps
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,919 bytes.

### 352. `mobile_ret_ob_02_shop_owner_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ob_02_shop_owner_details/code.html`
- **Document title:** Shop & Owner Details — Pharmacy Fantasy
- **Headings:** Shop & Owner Details
- **Opening content/context:** Shop & Owner Details — Pharmacy Fantasy | Step 2 of 5 | KYC Flow | Shop & Owner Details | Registered pharmacy name & phone
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,914 bytes.

### 353. `mobile_ret_ob_03_drug_license_20b_21b`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ob_03_drug_license_20b_21b/code.html`
- **Document title:** Drug License 20B/21B — Pharmacy Fantasy
- **Headings:** Drug License 20B/21B
- **Opening content/context:** Drug License 20B/21B — Pharmacy Fantasy | Step 3 of 5 | KYC Flow | Drug License 20B/21B | Mandatory WB retail license
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,874 bytes.

### 354. `mobile_ret_ob_04_gstin_tax_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ob_04_gstin_tax_details/code.html`
- **Document title:** GSTIN & Tax Details — Pharmacy Fantasy
- **Headings:** GSTIN & Tax Details
- **Opening content/context:** GSTIN & Tax Details — Pharmacy Fantasy | Step 4 of 5 | KYC Flow | GSTIN & Tax Details | For B2B e-Invoice & ITC
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,885 bytes.

### 355. `mobile_ret_ob_05_business_address`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ob_05_business_address/code.html`
- **Document title:** Business Address — Pharmacy Fantasy
- **Headings:** Business Address
- **Opening content/context:** Business Address — Pharmacy Fantasy | Step 5 of 5 | KYC Flow | Business Address | Delivery pin & beat mapping
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,861 bytes.

### 356. `mobile_ret_ob_06_document_upload_preview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ob_06_document_upload_preview/code.html`
- **Document title:** Document Upload — Pharmacy Fantasy
- **Headings:** Document Upload
- **Opening content/context:** Document Upload — Pharmacy Fantasy | Upload | KYC Flow | Document Upload | DL scan, GST cert & shopfront
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,854 bytes.

### 357. `mobile_ret_ob_07_application_submitted`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ob_07_application_submitted/code.html`
- **Document title:** Application Submitted — Pharmacy Fantasy
- **Headings:** Application Submitted
- **Opening content/context:** Application Submitted — Pharmacy Fantasy | Submitted | KYC Flow | Application Submitted | Under Operations Admin review
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,884 bytes.

### 358. `mobile_ret_ob_08_verification_status`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ob_08_verification_status/code.html`
- **Document title:** Verification Status — Pharmacy Fantasy
- **Headings:** Verification Status
- **Opening content/context:** Verification Status — Pharmacy Fantasy | In Review | KYC Flow | Verification Status | DL & GSTIN check in progress
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,857 bytes.

### 359. `mobile_ret_ob_09_verification_rejected`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ob_09_verification_rejected/code.html`
- **Document title:** Verification Rejected — Pharmacy Fantasy
- **Headings:** Verification Rejected
- **Opening content/context:** Verification Rejected — Pharmacy Fantasy | Re-Upload | KYC Flow | Verification Rejected | Action needed on DL-21B scan
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,906 bytes.

### 360. `mobile_ret_ord_01_retail_cart`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_01_retail_cart/code.html`
- **Document title:** Retail Cart — Pharmacy Fantasy
- **Headings:** Retail Cart
- **Opening content/context:** Retail Cart — Pharmacy Fantasy | 4 Items | ₹14,280 | Retail Cart | 4 SKUs + 1 Free Bonus
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,593 bytes.

### 361. `mobile_ret_ord_02_cart_review`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_02_cart_review/code.html`
- **Document title:** Cart Review — Pharmacy Fantasy
- **Headings:** Cart Review
- **Opening content/context:** Cart Review — Pharmacy Fantasy | FEFO Checked | ₹14,280 | Cart Review | Verify batch expiry & GST
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,628 bytes.

### 362. `mobile_ret_ord_03_checkout_overview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_03_checkout_overview/code.html`
- **Document title:** Checkout — Pharmacy Fantasy
- **Headings:** Checkout
- **Opening content/context:** Checkout — Pharmacy Fantasy | Same-Day Kol | ₹14,280 | Checkout | Address, hub & payment
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,607 bytes.

### 363. `mobile_ret_ord_04_delivery_address`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_04_delivery_address/code.html`
- **Document title:** Delivery Address — Pharmacy Fantasy
- **Headings:** Delivery Address
- **Opening content/context:** Delivery Address — Pharmacy Fantasy | Beat K-04 | Verified | Delivery Address | Salt Lake Sector I Shop
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,627 bytes.

### 364. `mobile_ret_ord_05_warehouse_selection`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_05_warehouse_selection/code.html`
- **Document title:** Warehouse Selection — Pharmacy Fantasy
- **Headings:** Warehouse Selection
- **Opening content/context:** Warehouse Selection — Pharmacy Fantasy | 100% In Stock | ETA 4h | Warehouse Selection | WH-01 Kolkata Central
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,631 bytes.

### 365. `mobile_ret_ord_06_payment_credit`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_06_payment_credit/code.html`
- **Document title:** Payment & Credit — Pharmacy Fantasy
- **Headings:** Payment & Credit
- **Opening content/context:** Payment & Credit — Pharmacy Fantasy | ₹1.31L Avail | 0% Fee | Payment & Credit | 15-Day Credit or Instant UPI
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,658 bytes.

### 366. `mobile_ret_ord_07_order_confirmation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_07_order_confirmation/code.html`
- **Document title:** Order Confirmation — Pharmacy Fantasy
- **Headings:** Order Confirmation
- **Opening content/context:** Order Confirmation — Pharmacy Fantasy | Confirmed | ₹14,280 | Order Confirmation | ORD-WB-8851 placed
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,613 bytes.

### 367. `mobile_ret_ord_08_orders_hub`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_08_orders_hub/code.html`
- **Document title:** Orders Hub — Pharmacy Fantasy
- **Headings:** Orders Hub
- **Opening content/context:** Orders Hub — Pharmacy Fantasy | 1 Active | 14 Past | Orders Hub | Active, delivered & drafts
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,618 bytes.

### 368. `mobile_ret_ord_09_active_orders`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_09_active_orders/code.html`
- **Document title:** Active Orders — Pharmacy Fantasy
- **Headings:** Active Orders
- **Opening content/context:** Active Orders — Pharmacy Fantasy | 2 Active | ₹63,200 | Active Orders | Orders in picking & transit
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,629 bytes.

### 369. `mobile_ret_ord_10_order_detail`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_10_order_detail/code.html`
- **Document title:** Order Detail — Pharmacy Fantasy
- **Headings:** Order Detail
- **Opening content/context:** Order Detail — Pharmacy Fantasy | In Transit | ₹48,920 | Order Detail | ORD-WB-8842 · 24 SKUs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,606 bytes.

### 370. `mobile_ret_ord_11_order_tracking`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_11_order_tracking/code.html`
- **Document title:** Order Tracking — Pharmacy Fantasy
- **Headings:** Order Tracking
- **Opening content/context:** Order Tracking — Pharmacy Fantasy | ETA 12m | Beat K-04 | Order Tracking | Live rider GPS & OTP 4821
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,628 bytes.

### 371. `mobile_ret_ord_12_order_invoice`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_12_order_invoice/code.html`
- **Document title:** Order Invoice — Pharmacy Fantasy
- **Headings:** Order Invoice
- **Opening content/context:** Order Invoice — Pharmacy Fantasy | IRN Verified | ₹48,920 | Order Invoice | INV-26-4410 · E-Invoice
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,611 bytes.

### 372. `mobile_ret_ord_13_order_history`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_13_order_history/code.html`
- **Document title:** Order History — Pharmacy Fantasy
- **Headings:** Order History
- **Opening content/context:** Order History — Pharmacy Fantasy | 14 Delivered · ₹2,84,920 YTD | FY 2026–27 | Order History | Past & archived orders
- **Button labels (sample):** Toggle dark mode · All (14) · Delivered · Returned · Cancelled
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,164 bytes.

### 373. `mobile_ret_ord_14_quick_reorder`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_ret_ord_14_quick_reorder/code.html`
- **Document title:** Quick Reorder — Pharmacy Fantasy
- **Headings:** Quick Reorder · Top Reordered Medicines
- **Opening content/context:** Quick Reorder — Pharmacy Fantasy | 3 Frequent Templates | WH-01 In Stock | Quick Reorder | 1-tap repeat from past orders
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,826 bytes.

### 374. `mobile_rs_01_chemist_home`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_01_chemist_home/code.html`
- **Document title:** Mobile RS-01 Chemist Home — Pharmacy Fantasy
- **Headings:** Maa Kali Medical Hall · Fast Reorder (Wholesale PTR)
- **Opening content/context:** Mobile RS-01 Chemist Home — Pharmacy Fantasy | Maa Kali Medical Hall | DL 20B/21B Verified · Behala | Search brand, salt composition, or category... | Available Credit Headroom
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,645 bytes.

### 375. `mobile_rs_02_medicine_catalogue`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_02_medicine_catalogue/code.html`
- **Document title:** Mobile RS-02 Medicine Catalogue — Pharmacy Fantasy
- **Headings:** Medicine Catalogue
- **Opening content/context:** Mobile RS-02 Medicine Catalogue — Pharmacy Fantasy | Medicine Catalogue | Categories | Search | All
- **Button labels (sample):** All · Antibiotics · Gastro · Analgesics
- **Field descriptors (sample):** Search medicines
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,104 bytes.

### 376. `mobile_rs_03_search_results`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_03_search_results/code.html`
- **Document title:** Mobile RS-03 Search Results — Pharmacy Fantasy
- **Headings:** Search Results
- **Opening content/context:** Mobile RS-03 Search Results — Pharmacy Fantasy | Search Results | 2 wholesale matches by composition & brand | Augmentin 625 Duo | Amoxycillin 500mg + Clavulanic · GSK · 10s
- **Button labels (sample):** Reset Search
- **Field descriptors (sample):** Search medicines
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,766 bytes.

### 377. `mobile_rs_04_category_listing`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_04_category_listing/code.html`
- **Document title:** Mobile RS-04 Category Listing — Pharmacy Fantasy
- **Headings:** Therapeutic Categories
- **Opening content/context:** Mobile RS-04 Category Listing — Pharmacy Fantasy | Therapeutic Categories | Antibiotics & Anti-Infectives | 142 SKUs · 18 Active Schemes | Gastro & Antacids
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,790 bytes.

### 378. `mobile_rs_05_medicine_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_05_medicine_details/code.html`
- **Document title:** Mobile RS-05 Medicine Details — Pharmacy Fantasy
- **Headings:** Augmentin 625 Duo
- **Opening content/context:** Mobile RS-05 Medicine Details — Pharmacy Fantasy | Augmentin 625 Duo | In Stock | GSK Pharmaceuticals · Strip of 10 Tablets | Amoxycillin 500mg + Clavulanic Acid 125mg
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,799 bytes.

### 379. `mobile_rs_06_trade_price_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_06_trade_price_details/code.html`
- **Document title:** Mobile RS-06 Trade Price Details — Pharmacy Fantasy
- **Headings:** Trade Price Details
- **Opening content/context:** Mobile RS-06 Trade Price Details — Pharmacy Fantasy | Trade Price Details | Augmentin 625 Duo (10s) | Consumer MRP | ₹223.40
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,405 bytes.

### 380. `mobile_rs_07_schemes_and_offers`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_07_schemes_and_offers/code.html`
- **Document title:** Mobile RS-07 Schemes and Offers — Pharmacy Fantasy
- **Headings:** Schemes & Trade Offers
- **Opening content/context:** Mobile RS-07 Schemes and Offers — Pharmacy Fantasy | Schemes & Trade Offers | 10 + 1 Free | Augmentin 625 Duo (10s) | Buy 10 strips, get 1 strip free · Valid till 31 Dec 2026
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,251 bytes.

### 381. `mobile_rs_08_availability`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_08_availability/code.html`
- **Document title:** Mobile RS-08 Availability — Pharmacy Fantasy
- **Headings:** Dispatch & Availability · Wholesale Supply Status · Route & Cold-Chain
- **Opening content/context:** Mobile RS-08 Availability — Pharmacy Fantasy | Dispatch & Availability | Live wholesale supply status | In Stock · Same-Day Dispatch | Augmentin 625 Duo (10s) is ready for dispatch from Kolkata Central Hub. Order before 3:00 PM for same-day van delivery.
- **Button labels (sample):** Notify Me
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,581 bytes.

### 382. `mobile_rs_09_cart`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_09_cart/code.html`
- **Document title:** Mobile RS-09 Cart — Pharmacy Fantasy
- **Headings:** Wholesale Cart · Price Breakdown
- **Opening content/context:** Mobile RS-09 Cart — Pharmacy Fantasy | Wholesale Cart | 3 SKUs · Maa Kali Medical Hall | Schemes Active | Augmentin 625 Duo (10s)
- **Button labels (sample):** - · + · - · + · - · +
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,489 bytes.

### 383. `mobile_rs_10_quantity_selection`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_10_quantity_selection/code.html`
- **Document title:** Mobile RS-10 Quantity Selection — Pharmacy Fantasy
- **Headings:** Select Wholesale Qty · Quick Pack Deals (10 + 1 Free)
- **Opening content/context:** Mobile RS-10 Quantity Selection — Pharmacy Fantasy | Select Wholesale Qty | Augmentin 625 Duo (10s) | Trade Price (PTR) | ₹164.80
- **Button labels (sample):** 10 Strips + 1 Free Strip · 20 Strips + 2 Free Strips · 50 Strips + 5 Free Strips · 100 Strips + 10 Free Strips · - · +
- **Field descriptors (sample):** number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 11,864 bytes.

### 384. `mobile_rs_11_order_summary`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_11_order_summary/code.html`
- **Document title:** Mobile RS-11 Order Summary — Pharmacy Fantasy
- **Headings:** Order Summary · Order Items (190 Billed + 21 Free)
- **Opening content/context:** Mobile RS-11 Order Summary — Pharmacy Fantasy | Order Summary | Review items & delivery before credit check | Deliver To | DL: WB-KOL-20B-4418
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,355 bytes.

### 385. `mobile_rs_12_credit_availability`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_12_credit_availability/code.html`
- **Document title:** Mobile RS-12 Credit Availability — Pharmacy Fantasy
- **Headings:** Credit Availability · Authoritative Server Check
- **Opening content/context:** Mobile RS-12 Credit Availability — Pharmacy Fantasy | Credit Availability | Maa Kali Medical Hall · 14-Day Terms | Available Credit Headroom | Within Limit
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,596 bytes.

### 386. `mobile_rs_13_place_order`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_13_place_order/code.html`
- **Document title:** Mobile RS-13 Place Order — Pharmacy Fantasy
- **Headings:** Place Wholesale Order · Payment / Credit Mode
- **Opening content/context:** Mobile RS-13 Place Order — Pharmacy Fantasy | Place Wholesale Order | Select settlement terms & submit | Payment / Credit Mode | Wholesale Credit (14 Days)
- **Field descriptors (sample):** paymode · paymode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,379 bytes.

### 387. `mobile_rs_14_order_confirmation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_14_order_confirmation/code.html`
- **Document title:** Mobile RS-14 Order Confirmation — Pharmacy Fantasy
- **Headings:** Order Confirmed · Credit Approved by Server
- **Opening content/context:** Mobile RS-14 Order Confirmation — Pharmacy Fantasy | Order Confirmed | Credit Approved | ORD-2026-4115 | Credit Approved by Server
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 10,546 bytes.

### 388. `mobile_rs_15_my_orders`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_15_my_orders/code.html`
- **Document title:** Mobile RS-15 My Orders — Pharmacy Fantasy
- **Headings:** My Orders
- **Opening content/context:** Mobile RS-15 My Orders — Pharmacy Fantasy | My Orders | Maa Kali Medical Hall | Invoices | All (4)
- **Button labels (sample):** All (4) · Active (2) · Delivered (2)
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,358 bytes.

### 389. `mobile_rs_16_order_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_16_order_details/code.html`
- **Document title:** Mobile RS-16 Order Details — Pharmacy Fantasy
- **Headings:** ORD-2026-4115 · Order Lifecycle · Items (190 Billed + 21 Free) · Billing Summary
- **Opening content/context:** Mobile RS-16 Order Details — Pharmacy Fantasy | ORD-2026-4115 | 15 Dec 2026 · Wholesale Credit | In Transit | Order Lifecycle
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 11,062 bytes.

### 390. `mobile_rs_17_live_order_tracking`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_17_live_order_tracking/code.html`
- **Document title:** Mobile RS-17 Live Order Tracking — Pharmacy Fantasy
- **Headings:** Live Order Tracking · Order Status Timeline
- **Opening content/context:** Mobile RS-17 Live Order Tracking — Pharmacy Fantasy | Live Order Tracking | ORD-2026-4115 · ETA 6:30 PM | Current Status | In Transit
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,417 bytes.

### 391. `mobile_rs_18_delivery_tracking`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_18_delivery_tracking/code.html`
- **Document title:** Mobile RS-18 Delivery Tracking — Pharmacy Fantasy
- **Headings:** Delivery Tracking · Delivery Verification
- **Opening content/context:** Mobile RS-18 Delivery Tracking — Pharmacy Fantasy | Delivery Tracking | ORD-2026-4115 · CHL-2026-0891 | Estimated Arrival | Today, 6:30 PM
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,796 bytes.

### 392. `mobile_rs_19_delivery_confirmation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_19_delivery_confirmation/code.html`
- **Document title:** Mobile RS-19 Delivery Confirmation — Pharmacy Fantasy
- **Headings:** Delivery Confirmation (POD) · Proof of Delivery
- **Opening content/context:** Mobile RS-19 Delivery Confirmation — Pharmacy Fantasy | Delivery Confirmation (POD) | ORD-2026-4082 · INV-2026-1840 | Delivered & Verified | 11 Dec 2026, 5:42 PM · Maa Kali Medical Hall
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,327 bytes.

### 393. `mobile_rs_20_invoice_list`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_20_invoice_list/code.html`
- **Document title:** Mobile RS-20 Invoice List — Pharmacy Fantasy
- **Headings:** My GST Invoices
- **Opening content/context:** Mobile RS-20 Invoice List — Pharmacy Fantasy | My GST Invoices | Maa Kali Medical Hall | INV-2026-1840 | Due 25 Dec
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,464 bytes.

### 394. `mobile_rs_21_invoice_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_21_invoice_details/code.html`
- **Document title:** Mobile RS-21 Invoice Details — Pharmacy Fantasy
- **Headings:** INV-2026-1840 · Invoice Line Items
- **Opening content/context:** Mobile RS-21 Invoice Details — Pharmacy Fantasy | INV-2026-1840 | 11 Dec 2026 · Tax Invoice | Due 25 Dec | Billed To
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,053 bytes.

### 395. `mobile_rs_22_invoice_download`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_22_invoice_download/code.html`
- **Document title:** Mobile RS-22 Invoice Download — Pharmacy Fantasy
- **Headings:** Tax Invoice Preview
- **Opening content/context:** Mobile RS-22 Invoice Download — Pharmacy Fantasy | Tax Invoice Preview | INV-2026-1840.pdf | GST Verified | Pharmacy Fantasy Distributors
- **Button labels (sample):** Save PDF Copy
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,678 bytes.

### 396. `mobile_rs_23_payment_history`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_23_payment_history/code.html`
- **Document title:** Mobile RS-23 Payment History — Pharmacy Fantasy
- **Headings:** Payment History
- **Opening content/context:** Mobile RS-23 Payment History — Pharmacy Fantasy | Payment History | Maa Kali Medical Hall | PAY-2026-0912 | Cleared
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,452 bytes.

### 397. `mobile_rs_24_outstanding_balance`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_24_outstanding_balance/code.html`
- **Document title:** Mobile RS-24 Outstanding Balance — Pharmacy Fantasy
- **Headings:** Outstanding Balance · Open Invoices
- **Opening content/context:** Mobile RS-24 Outstanding Balance — Pharmacy Fantasy | Outstanding Balance | Maa Kali Medical Hall | Total Payable Balance | No Overdue
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,234 bytes.

### 398. `mobile_rs_25_credit_limit_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_25_credit_limit_details/code.html`
- **Document title:** Mobile RS-25 Credit Limit Details — Pharmacy Fantasy
- **Headings:** Credit Limit Details · Authoritative Server Decision
- **Opening content/context:** Mobile RS-25 Credit Limit Details — Pharmacy Fantasy | Credit Limit Details | Maa Kali Medical Hall | Available Credit Headroom | Active
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,897 bytes.

### 399. `mobile_rs_26_ledger`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_26_ledger/code.html`
- **Document title:** Mobile RS-26 Ledger — Pharmacy Fantasy
- **Headings:** My Ledger
- **Opening content/context:** Mobile RS-26 Ledger — Pharmacy Fantasy | My Ledger | Maa Kali Medical Hall | Statement | Current Closing Balance
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,292 bytes.

### 400. `mobile_rs_27_account_statement`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_27_account_statement/code.html`
- **Document title:** Mobile RS-27 Account Statement — Pharmacy Fantasy
- **Headings:** Account Statement · Summary — Maa Kali Medical Hall
- **Opening content/context:** Mobile RS-27 Account Statement — Pharmacy Fantasy | Account Statement | 01 Dec – 15 Dec 2026 | Statement Period | December 2026 (Current)
- **Button labels (sample):** Save Statement Summary
- **Field descriptors (sample):** select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,050 bytes.

### 401. `mobile_rs_28_shop_profile`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_28_shop_profile/code.html`
- **Document title:** Mobile RS-28 Shop Profile — Pharmacy Fantasy
- **Headings:** Shop Account
- **Opening content/context:** Mobile RS-28 Shop Profile — Pharmacy Fantasy | Shop Account | Retailer Hub · Verified Chemist | Settings | MK
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,066 bytes.

### 402. `mobile_rs_29_drug_license_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_29_drug_license_details/code.html`
- **Document title:** Mobile RS-29 Drug License Details — Pharmacy Fantasy
- **Headings:** Drug License Details
- **Opening content/context:** Mobile RS-29 Drug License Details — Pharmacy Fantasy | Drug License Details | Verified | Form 20B (Retail Sale) | WB-KOL-20B-4418
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,723 bytes.

### 403. `mobile_rs_30_gstin_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_30_gstin_details/code.html`
- **Document title:** Mobile RS-30 GSTIN Details — Pharmacy Fantasy
- **Headings:** GSTIN Details
- **Opening content/context:** Mobile RS-30 GSTIN Details — Pharmacy Fantasy | GSTIN Details | Active | GST Identification Number | 19AAAFM4821K1Z8
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 8,542 bytes.

### 404. `mobile_rs_31_support_complaint`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_rs_31_support_complaint/code.html`
- **Document title:** Mobile RS-31 Support / Complaint — Pharmacy Fantasy
- **Headings:** Support & Complaints
- **Opening content/context:** Mobile RS-31 Support / Complaint — Pharmacy Fantasy | Support & Complaints | Maa Kali Medical Hall | Order or Invoice Reference | ORD-2026-4115 (In Transit)
- **Button labels (sample):** Submit Complaint
- **Field descriptors (sample):** select · select · Describe the item, quantity, or billing issue...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,202 bytes.

### 405. `mobile_sa_02_business_overview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_02_business_overview/code.html`
- **Document title:** Business Overview — Pharmacy Fantasy
- **Headings:** Business Overview · Branch & Warehouse Hubs
- **Opening content/context:** Business Overview — Pharmacy Fantasy | Super Admin · WB Network | 4 Active Hubs | Business Overview | Hubs, Staff & Chemist Network
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 19,725 bytes.

### 406. `mobile_sa_03_sales_analytics`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_03_sales_analytics/code.html`
- **Document title:** Sales Analytics — Pharmacy Fantasy
- **Headings:** Sales Analytics · Revenue Trend (₹L) · Top Products by Revenue
- **Opening content/context:** Sales Analytics — Pharmacy Fantasy | Jul–Dec 2026 | AOV: ₹4,179 | Sales Analytics | Revenue & Top SKUs
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Date range · Warehouse filter
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 1 SVG/canvas element(s), 16,874 bytes.

### 407. `mobile_sa_04_purchase_analytics`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_04_purchase_analytics/code.html`
- **Document title:** Purchase Analytics — Pharmacy Fantasy
- **Headings:** Purchase Analytics · Top Supplier Spend (30d)
- **Opening content/context:** Purchase Analytics — Pharmacy Fantasy | 112 Supplier GRNs (30d) | 38 Active C&Fs | Purchase Analytics | Procurement & C&F Spend
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,198 bytes.

### 408. `mobile_sa_05_inventory_overview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_05_inventory_overview/code.html`
- **Document title:** Inventory Overview — Pharmacy Fantasy
- **Headings:** Inventory Overview · Reorder Watchlist
- **Opening content/context:** Inventory Overview — Pharmacy Fantasy | All Hubs · 4,280 SKUs | 14 Low · 18 Expiry | Inventory Overview | Network Stock & Reorder Health
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,394 bytes.

### 409. `mobile_sa_06_expiry_overview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_06_expiry_overview/code.html`
- **Document title:** Expiry Overview — Pharmacy Fantasy
- **Headings:** Expiry Overview · Batch Register
- **Opening content/context:** Expiry Overview — Pharmacy Fantasy | 18 Urgent Batches (≤30d) | ₹3.42L At Risk | Expiry Overview | All Hubs · 30/60/90-Day Buckets
- **Button labels (sample):** Toggle dark mode · 0–30d 18 ₹3.42L · 31–60d 41 ₹7.19L · 61–90d 76 ₹14.92L · Show All
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,888 bytes.

### 410. `mobile_sa_07_order_monitoring`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_07_order_monitoring/code.html`
- **Document title:** Order Monitoring — Pharmacy Fantasy
- **Headings:** Order Monitoring
- **Opening content/context:** Order Monitoring — Pharmacy Fantasy | Live Order Pipeline | 96.8% 24h SLA | Order Monitoring | FEFO Picking, Holds & Transit
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Filter by status
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,465 bytes.

### 411. `mobile_sa_08_delivery_monitoring`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_08_delivery_monitoring/code.html`
- **Document title:** Delivery Monitoring — Pharmacy Fantasy
- **Headings:** Delivery Monitoring · Active Delivery Runs
- **Opening content/context:** Delivery Monitoring — Pharmacy Fantasy | 22 In Transit · 9 Beats | 3 Failed Stops | Delivery Monitoring | West Bengal Fleet Runs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,829 bytes.

### 412. `mobile_sa_09_retailer_directory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_09_retailer_directory/code.html`
- **Document title:** Retailer Directory — Pharmacy Fantasy
- **Headings:** Retailer Directory
- **Opening content/context:** Retailer Directory — Pharmacy Fantasy | 512 Licensed Chemists | 26 Pending KYC | Retailer Directory | KYC, Drug License & Credit
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Search shop, GSTIN, or DL... · Filter by status
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,657 bytes.

### 413. `mobile_sa_11_staff_directory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_11_staff_directory/code.html`
- **Document title:** Staff Directory — Pharmacy Fantasy
- **Headings:** User Directory
- **Opening content/context:** Staff Directory — Pharmacy Fantasy | 5 Platform Roles | 68 Internal Staff | User Directory | Admin, Warehouse & Delivery
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Search name, phone, or hub... · Filter by role
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,703 bytes.

### 414. `mobile_sa_14_role_management`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_14_role_management/code.html`
- **Document title:** Role Management — Pharmacy Fantasy
- **Headings:** Role Management
- **Opening content/context:** Role Management — Pharmacy Fantasy | RBAC Guarded | Admin → SA Blocked | Role Management | 5 Roles & Access Scopes
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,776 bytes.

### 415. `mobile_sa_15_permission_management`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_15_permission_management/code.html`
- **Document title:** Permission Management — Pharmacy Fantasy
- **Headings:** Permission Matrix · Module Permissions
- **Opening content/context:** Permission Management — Pharmacy Fantasy | RBAC Matrix | Audit-Logged | Permission Matrix | Granular Action Controls
- **Button labels (sample):** Toggle dark mode · Save Matrix Changes
- **Field descriptors (sample):** Select role to configure · checkbox · checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,999 bytes.

### 416. `mobile_sa_16_financial_overview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_16_financial_overview/code.html`
- **Document title:** Financial Overview — Pharmacy Fantasy
- **Headings:** Financial Overview · Receivables Aging Breakdown
- **Opening content/context:** Financial Overview — Pharmacy Fantasy | 30d Collections: ₹1.36 Cr | 68% UPI / NEFT | Financial Overview | Receivables & Aging Buckets
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,309 bytes.

### 417. `mobile_sa_17_ledger_overview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_17_ledger_overview/code.html`
- **Document title:** Ledger Overview — Pharmacy Fantasy
- **Headings:** Ledger Overview
- **Opening content/context:** Ledger Overview — Pharmacy Fantasy | Double-Entry Ledger | GST & Credit Notes | Ledger Overview | Debits, Credits & Balances
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,393 bytes.

### 418. `mobile_sa_18_gst_reports`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_18_gst_reports/code.html`
- **Document title:** GST Reports — Pharmacy Fantasy
- **Headings:** GST Reports · HSN-Wise GST Summary
- **Opening content/context:** GST Reports — Pharmacy Fantasy | GSTR-1 & HSN 3004 | West Bengal | GST Reports | CGST / SGST & ITC Summary
- **Button labels (sample):** Toggle dark mode · GSTR-1 JSON · Dismiss
- **Field descriptors (sample):** Filing period
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,258 bytes.

### 419. `mobile_sa_19_audit_logs`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_19_audit_logs/code.html`
- **Document title:** Audit Logs — Pharmacy Fantasy
- **Headings:** Audit Logs
- **Opening content/context:** Audit Logs — Pharmacy Fantasy | Immutable Audit Trail | IST Timestamps | Audit Logs | System Mutations & Access
- **Button labels (sample):** Toggle dark mode · CSV · Dismiss
- **Field descriptors (sample):** Search actor or ref ID...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,658 bytes.

### 420. `mobile_sa_20_system_settings`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_20_system_settings/code.html`
- **Document title:** System Settings — Pharmacy Fantasy
- **Headings:** System Settings · Organization & Legal Identity · FEFO & Credit Policy Defaults · Restricted Maintenance Actions
- **Opening content/context:** System Settings — Pharmacy Fantasy | Organization Policy | FEFO & Credit | System Settings | Identity, FEFO & Maintenance
- **Button labels (sample):** Toggle dark mode · Dismiss · Save Settings
- **Field descriptors (sample):** text · text · number · number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,677 bytes.

### 421. `mobile_sa_21_warehouse_branch_management`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_21_warehouse_branch_management/code.html`
- **Document title:** Warehouse / Branch Management — Pharmacy Fantasy
- **Headings:** Warehouses & Branches
- **Opening content/context:** Warehouse / Branch Management — Pharmacy Fantasy | 4 Regional Hubs | Cold-Chain Active | Warehouses & Branches | West Bengal Depot Network
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,878 bytes.

### 422. `mobile_sa_22_tax_settings`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_22_tax_settings/code.html`
- **Document title:** Tax Settings — Pharmacy Fantasy
- **Headings:** Tax Settings
- **Opening content/context:** Tax Settings — Pharmacy Fantasy | HSN GST Slabs | Statutory Series | Tax Settings | CGST, SGST & IGST Rules
- **Button labels (sample):** Toggle dark mode · Dismiss · Save Tax Rules
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,735 bytes.

### 423. `mobile_sa_23_notification_settings`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_23_notification_settings/code.html`
- **Document title:** Notification Settings — Pharmacy Fantasy
- **Headings:** Notification Settings
- **Opening content/context:** Notification Settings — Pharmacy Fantasy | SMS, WhatsApp & Email | DLT Verified | Notification Settings | Dispatch, OTP & Expiry Triggers
- **Button labels (sample):** Toggle dark mode · Dismiss · Save Channels
- **Field descriptors (sample):** checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,929 bytes.

### 424. `mobile_sa_24_integrations`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_24_integrations/code.html`
- **Document title:** Integrations — Pharmacy Fantasy
- **Headings:** Integrations
- **Opening content/context:** Integrations — Pharmacy Fantasy | API & Webhooks | 3 Connected · 1 Paused | Integrations | GST, UPI, SMS & TallyPrime
- **Button labels (sample):** Toggle dark mode · Dismiss · Configure API · Manage Webhooks · View Templates · Resume Sync
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,974 bytes.

### 425. `mobile_sa_25_system_health`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_25_system_health/code.html`
- **Document title:** System Health — Pharmacy Fantasy
- **Headings:** System Health · Core Services
- **Opening content/context:** System Health — Pharmacy Fantasy | All Core Services Operational | 99.97% Uptime | System Health | API, DB & FEFO Worker
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,973 bytes.

### 426. `mobile_sa_26_backup_management`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_26_backup_management/code.html`
- **Document title:** Backup Management — Pharmacy Fantasy
- **Headings:** Backup Management · Recent Snapshots
- **Opening content/context:** Backup Management — Pharmacy Fantasy | AES-256 Encrypted | Daily 03:00 IST | Backup Management | Orders, Ledgers & GST Snapshots
- **Button labels (sample):** Toggle dark mode · Run Manual Snapshot · Dismiss
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,410 bytes.

### 427. `mobile_sa_27_security_management`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_27_security_management/code.html`
- **Document title:** Security Management — Pharmacy Fantasy
- **Headings:** Security Management · Security Events & Reviews
- **Opening content/context:** Security Management — Pharmacy Fantasy | 1 Pending Review | 554 Active Users | Security Management | 2FA, Sessions & Access Reviews
- **Button labels (sample):** Toggle dark mode · Dismiss · Sign Off Review · Save Security Policy
- **Field descriptors (sample):** checkbox · number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,596 bytes.

### 428. `mobile_sa_58_inter_warehouse_transfers`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_58_inter_warehouse_transfers/code.html`
- **Document title:** Inter-Warehouse Transfers — Pharmacy Fantasy
- **Headings:** Inter-Warehouse Transfers
- **Opening content/context:** Inter-Warehouse Transfers — Pharmacy Fantasy | 4 Active Transfers | WB Network | Inter-Warehouse Transfers | WH-01 to WH-06 stock balancing
- **Button labels (sample):** Toggle dark mode · Dismiss · Approve Transfer
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,600 bytes.

### 429. `mobile_sa_59_inventory_audits`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_59_inventory_audits/code.html`
- **Document title:** Inventory Audits — Pharmacy Fantasy
- **Headings:** Inventory Audits
- **Opening content/context:** Inventory Audits — Pharmacy Fantasy | 1 Variance Open | Q4 Cycle | Inventory Audits | Cycle counts & variance signoff
- **Button labels (sample):** Toggle dark mode · Dismiss · Sign Off Audit
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,566 bytes.

### 430. `mobile_sa_60_order_details_timeline`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_60_order_details_timeline/code.html`
- **Document title:** Order Details & Timeline — Pharmacy Fantasy
- **Headings:** Order Details & Timeline · Fulfillment Timeline
- **Opening content/context:** Order Details & Timeline — Pharmacy Fantasy | Dispatched | ₹48,920 | Order Details & Timeline | ORD-WB-8842 · Maa Tara Medical
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,193 bytes.

### 431. `mobile_sa_61_delivery_tracking_pod`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_61_delivery_tracking_pod/code.html`
- **Document title:** Delivery Tracking & POD — Pharmacy Fantasy
- **Headings:** Delivery Tracking & POD
- **Opening content/context:** Delivery Tracking & POD — Pharmacy Fantasy | 14 Active Riders | 98.2% On-Time | Delivery Tracking & POD | Live fleet & proof of delivery
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,900 bytes.

### 432. `mobile_sa_62_delivery_assignments`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_62_delivery_assignments/code.html`
- **Document title:** Delivery Assignments — Pharmacy Fantasy
- **Headings:** Delivery Assignments
- **Opening content/context:** Delivery Assignments — Pharmacy Fantasy | 6 Unassigned | WH-01 & WH-02 | Delivery Assignments | Route dispatch & rider load
- **Button labels (sample):** Toggle dark mode · Dismiss · Assign Ready Orders
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,537 bytes.

### 433. `mobile_sa_63_gst_invoices_preview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_63_gst_invoices_preview/code.html`
- **Document title:** GST Invoices & Preview — Pharmacy Fantasy
- **Headings:** GST Invoices & Preview
- **Opening content/context:** GST Invoices & Preview — Pharmacy Fantasy | E-Invoice Synced | ₹42.8L Today | GST Invoices & Preview | Platform-wide tax invoices
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Search invoice number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,304 bytes.

### 434. `mobile_sa_64_delivery_challans_preview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_64_delivery_challans_preview/code.html`
- **Document title:** Delivery Challans & Preview — Pharmacy Fantasy
- **Headings:** Delivery Challans & Preview
- **Opening content/context:** Delivery Challans & Preview — Pharmacy Fantasy | 18 Active Challans | E-Way Ready | Delivery Challans & Preview | Dispatch challans & e-Way bills
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,826 bytes.

### 435. `mobile_sa_65_return_approval_inspection`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_65_return_approval_inspection/code.html`
- **Document title:** Return Approval & Inspection — Pharmacy Fantasy
- **Headings:** Return Approval & Inspection
- **Opening content/context:** Return Approval & Inspection — Pharmacy Fantasy | 3 Claims Pending | ₹38,400 Value | Return Approval & Inspection | Expiry & damaged return claims
- **Button labels (sample):** Toggle dark mode · Dismiss · Approve Credit Note
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,547 bytes.

### 436. `mobile_sa_66_credit_notes`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_66_credit_notes/code.html`
- **Document title:** Credit Notes — Pharmacy Fantasy
- **Headings:** Credit Notes
- **Opening content/context:** Credit Notes — Pharmacy Fantasy | 12 Issued This Week | ₹1.24L Total | Credit Notes | GST credit notes & adjustments
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,752 bytes.

### 437. `mobile_sa_67_payment_verification`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_67_payment_verification/code.html`
- **Document title:** Payment Verification — Pharmacy Fantasy
- **Headings:** Payment Verification
- **Opening content/context:** Payment Verification — Pharmacy Fantasy | 5 Pending UTRs | ₹3.45L | Payment Verification | NEFT, UPI & cheque reconciliation
- **Button labels (sample):** Toggle dark mode · Dismiss · Confirm Receipt
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,510 bytes.

### 438. `mobile_sa_68_advance_payments`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_68_advance_payments/code.html`
- **Document title:** Advance Payments — Pharmacy Fantasy
- **Headings:** Advance Payments
- **Opening content/context:** Advance Payments — Pharmacy Fantasy | ₹6.18L Unadjusted | 19 Accounts | Advance Payments | Chemist on-account deposits
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,741 bytes.

### 439. `mobile_sa_69_credit_exposure_financial_audit`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_69_credit_exposure_financial_audit/code.html`
- **Document title:** Credit Exposure & Audit — Pharmacy Fantasy
- **Headings:** Credit Exposure & Audit
- **Opening content/context:** Credit Exposure & Audit — Pharmacy Fantasy | 3 Over-Limit | ₹1.84Cr Exposure | Credit Exposure & Audit | Retailer credit limits & holds
- **Button labels (sample):** Toggle dark mode · Dismiss · Place Credit Hold
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,432 bytes.

### 440. `mobile_sa_70_reports_analytics_hub`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_70_reports_analytics_hub/code.html`
- **Document title:** Reports & Analytics Hub — Pharmacy Fantasy
- **Headings:** Reports & Analytics Hub
- **Opening content/context:** Reports & Analytics Hub — Pharmacy Fantasy | 5 Report Suites | Auto-Mail Active | Reports & Analytics Hub | Executive exports & scheduled packs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,868 bytes.

### 441. `mobile_sa_71_inventory_fefo_reports`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_71_inventory_fefo_reports/code.html`
- **Document title:** Inventory & FEFO Reports — Pharmacy Fantasy
- **Headings:** Inventory & FEFO Reports
- **Opening content/context:** Inventory & FEFO Reports — Pharmacy Fantasy | ₹4.12Cr Stock Value | 2.1% Near Expiry | Inventory & FEFO Reports | Stock valuation & expiry exposure
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,854 bytes.

### 442. `mobile_sa_72_warehouse_performance_report`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_72_warehouse_performance_report/code.html`
- **Document title:** Warehouse Performance — Pharmacy Fantasy
- **Headings:** Warehouse Performance
- **Opening content/context:** Warehouse Performance — Pharmacy Fantasy | 98.6% Fill Rate | 22m Avg Pick | Warehouse Performance | Pick accuracy, SLA & fill rate
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,343 bytes.

### 443. `mobile_sa_73_collections_aging_report`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_73_collections_aging_report/code.html`
- **Document title:** Collections & Aging — Pharmacy Fantasy
- **Headings:** Collections & Aging
- **Opening content/context:** Collections & Aging — Pharmacy Fantasy | DSO 14.2 Days | 94.6% Collected | Collections & Aging | Receivables aging & DSO trend
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,725 bytes.

### 444. `mobile_sa_74_margin_profitability_report`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_74_margin_profitability_report/code.html`
- **Document title:** Margin & Profitability — Pharmacy Fantasy
- **Headings:** Margin & Profitability
- **Opening content/context:** Margin & Profitability — Pharmacy Fantasy | 8.4% Net Margin | +0.6% MoM | Margin & Profitability | Net wholesale margin by division
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,266 bytes.

### 445. `mobile_sa_75_super_admin_notifications`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_75_super_admin_notifications/code.html`
- **Document title:** Super Admin Notifications — Pharmacy Fantasy
- **Headings:** Super Admin Notifications
- **Opening content/context:** Super Admin Notifications — Pharmacy Fantasy | 4 Unread Alerts | Live Stream | Super Admin Notifications | System alerts & escalations
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,315 bytes.

### 446. `mobile_sa_76_platform_announcements`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_76_platform_announcements/code.html`
- **Document title:** Platform Announcements — Pharmacy Fantasy
- **Headings:** Platform Announcements · New Broadcast
- **Opening content/context:** Platform Announcements — Pharmacy Fantasy | 2 Active Banners | All Roles | Platform Announcements | Broadcasts to chemists & staff
- **Button labels (sample):** Toggle dark mode · Dismiss · Publish Announcement
- **Field descriptors (sample):** Announcement headline
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,193 bytes.

### 447. `mobile_sa_77_company_legal_profile`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_77_company_legal_profile/code.html`
- **Document title:** Company & Legal Profile — Pharmacy Fantasy
- **Headings:** Company & Legal Profile
- **Opening content/context:** Company & Legal Profile — Pharmacy Fantasy | DL & GST Active | WB State | Company & Legal Profile | GSTIN, Drug License & entity info
- **Button labels (sample):** Toggle dark mode · Dismiss · Save Legal Profile
- **Field descriptors (sample):** text · text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,757 bytes.

### 448. `mobile_sa_78_credit_policy_settings`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_78_credit_policy_settings/code.html`
- **Document title:** Credit Policy Settings — Pharmacy Fantasy
- **Headings:** Credit Policy Settings
- **Opening content/context:** Credit Policy Settings — Pharmacy Fantasy | 15-Day Default | Auto-Hold On | Credit Policy Settings | Default terms & auto-hold rules
- **Button labels (sample):** Toggle dark mode · Dismiss · Update Credit Policy
- **Field descriptors (sample):** text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,611 bytes.

### 449. `mobile_sa_79_delivery_sla_settings`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_79_delivery_sla_settings/code.html`
- **Document title:** Delivery & SLA Settings — Pharmacy Fantasy
- **Headings:** Delivery & SLA Settings
- **Opening content/context:** Delivery & SLA Settings — Pharmacy Fantasy | 4:00 PM Cut-Off | Same-Day Kol | Delivery & SLA Settings | Cut-off times & same-day zones
- **Button labels (sample):** Toggle dark mode · Dismiss · Save SLA Targets
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,251 bytes.

### 450. `mobile_sa_80_super_admin_profile`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_80_super_admin_profile/code.html`
- **Document title:** Super Admin Profile — Pharmacy Fantasy
- **Headings:** Super Admin Profile
- **Opening content/context:** Super Admin Profile — Pharmacy Fantasy | 2FA Active | Root Access | Super Admin Profile | Anirban Sen · Managing Director
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,728 bytes.

### 451. `mobile_sa_81_super_admin_help_runbooks`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sa_81_super_admin_help_runbooks/code.html`
- **Document title:** Super Admin Help & Runbooks — Pharmacy Fantasy
- **Headings:** Super Admin Help & Runbooks
- **Opening content/context:** Super Admin Help & Runbooks — Pharmacy Fantasy | 24/7 Ops Desk | v2.4 Runbooks | Super Admin Help & Runbooks | Incident playbooks & support
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 11,879 bytes.

### 452. `mobile_sup_01_help_centre`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sup_01_help_centre/code.html`
- **Document title:** Mobile SUP-01 Help Centre — Pharmacy Fantasy
- **Headings:** Help Centre · Help Centre · FEFO Stock Allocation · Delivery Challans & GST Invoices · Delivery Runs & POD Capture · Chemist Credit & Ledger · Offline Mode & Sync Queue
- **Opening content/context:** Mobile SUP-01 Help Centre — Pharmacy Fantasy | Help Centre | Help Centre | Guides for FEFO batch allocation, GST invoicing, chemist credit limits, and delivery POD capture. | Search help topics
- **Field descriptors (sample):** Search guides (e.g., FEFO, GST invoice, credit override…
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 17,419 bytes.

### 453. `mobile_sup_02_contact_support`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sup_02_contact_support/code.html`
- **Document title:** Mobile SUP-02 Contact Support — Pharmacy Fantasy
- **Headings:** Contact Support · Contact Support
- **Opening content/context:** Mobile SUP-02 Contact Support — Pharmacy Fantasy | Contact Support | Contact Support | Submit an operational or technical ticket to the Pharmacy Fantasy support desk. | Support ticket
- **Button labels (sample):** Submit Support Ticket
- **Field descriptors (sample):** select · e.g. ORD-WB-2026-0842 · Brief summary of the issue · Describe what happened, expected behaviour, and any err… · file
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 11,804 bytes.

### 454. `mobile_sup_03_support_ticket`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sup_03_support_ticket/code.html`
- **Document title:** Mobile SUP-03 Support Ticket — Pharmacy Fantasy
- **Headings:** Raise Support Ticket · HSN 3004 GST rate split mismatch on Challan CHL-WB-0312
- **Opening content/context:** Mobile SUP-03 Support Ticket — Pharmacy Fantasy | Raise Support Ticket | SUP-WB-2026-0194 | In Progress | Opened 14 Dec 2026, 09:30 AM IST
- **Button labels (sample):** Send Reply · Submit Ticket
- **Field descriptors (sample):** Write a follow-up message or attach additional batch/ch…
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 14,749 bytes.

### 455. `mobile_sys_01_maintenance`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sys_01_maintenance/code.html`
- **Document title:** Mobile SYS-01 Scheduled Maintenance — Pharmacy Fantasy
- **Headings:** Scheduled System Maintenance
- **Opening content/context:** Mobile SYS-01 Scheduled Maintenance — Pharmacy Fantasy | Pharmacy Fantasy | Maintenance | Scheduled System Maintenance | We are upgrading GST billing and batch ledger indexes for Kolkata Central Hub. Your existing orders and stock records remain safe.
- **Button labels (sample):** Check Availability
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,588 bytes.

### 456. `mobile_sys_02_offline`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sys_02_offline/code.html`
- **Document title:** Mobile SYS-02 Offline & Sync Status — Pharmacy Fantasy
- **Headings:** You are currently offline · Sync Queue Status
- **Opening content/context:** Mobile SYS-02 Offline & Sync Status — Pharmacy Fantasy | Pharmacy Fantasy | Offline Mode | You are currently offline | Last server sync:
- **Button labels (sample):** Retry Sync
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 15,617 bytes.

### 457. `mobile_sys_03_update_required`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_sys_03_update_required/code.html`
- **Document title:** Mobile SYS-03 Update Required — Pharmacy Fantasy
- **Headings:** Update Required
- **Opening content/context:** Mobile SYS-03 Update Required — Pharmacy Fantasy | Pharmacy Fantasy | Version Update | Update Required | A required Pharmacy Fantasy update is available with updated GST HSN validation and FEFO batch locking. Please update to continue.
- **Button labels (sample):** Update & Reload App
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 10,572 bytes.

### 458. `mobile_wh_01_warehouse_dashboard`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_01_warehouse_dashboard/code.html`
- **Document title:** Warehouse Dashboard — Pharmacy Fantasy
- **Headings:** Warehouse Dashboard · Fulfilment Queue
- **Opening content/context:** Warehouse Dashboard — Pharmacy Fantasy | WH-01 Dankuni Hub | FEFO Active | Warehouse Dashboard | Fulfilment, FEFO & Inward GRNs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,787 bytes.

### 459. `mobile_wh_02_product_catalogue`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_02_product_catalogue/code.html`
- **Document title:** Product Catalogue — Pharmacy Fantasy
- **Headings:** Product Catalogue
- **Opening content/context:** Product Catalogue — Pharmacy Fantasy | WH-01 SKU Master | HSN 3004 | Product Catalogue | Salt, HSN, MRP & Trade Rates
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Search brand, salt, or manufacturer...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,966 bytes.

### 460. `mobile_wh_03_product_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_03_product_details/code.html`
- **Document title:** Product Details — Pharmacy Fantasy
- **Headings:** Augmentin 625 Duo · Active Batches (FEFO)
- **Opening content/context:** Product Details — Pharmacy Fantasy | SKU-GSK-0412 | Active | Augmentin 625 Duo | Amoxycillin 500mg + Clavulanic 125mg
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,876 bytes.

### 461. `mobile_wh_06_categories`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_06_categories/code.html`
- **Document title:** Categories — Pharmacy Fantasy
- **Headings:** Categories
- **Opening content/context:** Categories — Pharmacy Fantasy | Therapeutic Classes | Zone Mapping | Categories | Storage Zones & Active SKUs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,081 bytes.

### 462. `mobile_wh_07_manufacturers`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_07_manufacturers/code.html`
- **Document title:** Manufacturers — Pharmacy Fantasy
- **Headings:** Manufacturers
- **Opening content/context:** Manufacturers — Pharmacy Fantasy | Approved Pharma | C&F Depots | Manufacturers | Companies & Regional C&F Sources
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,171 bytes.

### 463. `mobile_wh_08_inventory_dashboard`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_08_inventory_dashboard/code.html`
- **Document title:** Inventory Dashboard — Pharmacy Fantasy
- **Headings:** Inventory Dashboard · Expiry Buckets · SKU Stock Watchlist
- **Opening content/context:** Inventory Dashboard — Pharmacy Fantasy | WH-01 Dankuni Hub | FEFO Active | Inventory Dashboard | Live stock, expiry buckets & alerts
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 21,574 bytes.

### 464. `mobile_wh_09_batch_inventory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_09_batch_inventory/code.html`
- **Document title:** Batch Inventory — Pharmacy Fantasy
- **Headings:** Batch Inventory
- **Opening content/context:** Batch Inventory — Pharmacy Fantasy | WH-01 Dankuni Hub | FEFO Sorted | Batch Inventory | Active lots by earliest expiry
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Search batches
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 18,186 bytes.

### 465. `mobile_wh_10_batch_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_10_batch_details/code.html`
- **Document title:** Batch Details — Pharmacy Fantasy
- **Headings:** BCH-AUG-8812 · FEFO Reservation History
- **Opening content/context:** Batch Details — Pharmacy Fantasy | WH-01 Dankuni Hub | Rack R-04-B2 | BCH-AUG-8812 | Augmentin 625 Duo · GSK
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,372 bytes.

### 466. `mobile_wh_12_barcode_scanner`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_12_barcode_scanner/code.html`
- **Document title:** Barcode Scanner — Pharmacy Fantasy
- **Headings:** Barcode Scanner
- **Opening content/context:** Barcode Scanner — Pharmacy Fantasy | WH-01 Dankuni Hub | GS1 / Batch Lookup | Barcode Scanner | Camera or manual GTIN / batch entry
- **Button labels (sample):** Toggle dark mode · Lookup
- **Field descriptors (sample):** Enter GTIN or Batch No.
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,350 bytes.

### 467. `mobile_wh_13_stock_inward`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_13_stock_inward/code.html`
- **Document title:** Stock Inward (GRN) — Pharmacy Fantasy
- **Headings:** Stock Inward (GRN) · Recent Goods Receipts
- **Opening content/context:** Stock Inward (GRN) — Pharmacy Fantasy | WH-01 Dankuni Hub | Receiving Dock | Stock Inward (GRN) | Goods receipt notes & supplier intake
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,645 bytes.

### 468. `mobile_wh_14_supplier_purchase_entry`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_14_supplier_purchase_entry/code.html`
- **Document title:** Supplier Purchase Entry — Pharmacy Fantasy
- **Headings:** Supplier Purchase Entry · Inward Line Items (2)
- **Opening content/context:** Supplier Purchase Entry — Pharmacy Fantasy | WH-01 Dankuni Hub | New GRN Draft | Supplier Purchase Entry | Post supplier invoice to batch stock
- **Button labels (sample):** Toggle dark mode · Confirm & Post GRN
- **Field descriptors (sample):** select · text · date
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,157 bytes.

### 469. `mobile_wh_15_supplier_directory`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_15_supplier_directory/code.html`
- **Document title:** Supplier Directory — Pharmacy Fantasy
- **Headings:** Supplier Directory
- **Opening content/context:** Supplier Directory — Pharmacy Fantasy | WH-01 Dankuni Hub | Verified C&F Partners | Supplier Directory | GSTIN, drug licences & recent GRNs
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,507 bytes.

### 470. `mobile_wh_18_stock_audit`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_18_stock_audit/code.html`
- **Document title:** Stock Audit — Pharmacy Fantasy
- **Headings:** Stock Audit · Batch Variance Lines
- **Opening content/context:** Stock Audit — Pharmacy Fantasy | WH-01 Dankuni Hub | AUD-2026-042 | Stock Audit | Zone A & B Cycle Count
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 15,573 bytes.

### 471. `mobile_wh_19_expiry_management`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_19_expiry_management/code.html`
- **Document title:** Expiry Management — Pharmacy Fantasy
- **Headings:** Expiry Management · Flagged Batches
- **Opening content/context:** Expiry Management — Pharmacy Fantasy | WH-01 Expiry Watch | FEFO Quarantine | Expiry Management | Near-expiry & quarantined batches
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,995 bytes.

### 472. `mobile_wh_20_low_stock`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_20_low_stock/code.html`
- **Document title:** Low Stock Alerts — Pharmacy Fantasy
- **Headings:** Low Stock Alerts
- **Opening content/context:** Low Stock Alerts — Pharmacy Fantasy | WH-01 Reorder Queue | 2 Critical SKUs | Low Stock Alerts | SKUs below warehouse reorder threshold
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,937 bytes.

### 473. `mobile_wh_21_stock_movement`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_21_stock_movement/code.html`
- **Document title:** Stock Movement Ledger — Pharmacy Fantasy
- **Headings:** Stock Movement
- **Opening content/context:** Stock Movement Ledger — Pharmacy Fantasy | WH-01 Dankuni Hub | Immutable Ledger | Stock Movement | Batch inward, reservation & dispatch log
- **Button labels (sample):** Toggle dark mode · All · Inward · Reservation · Dispatch · Return · Adjustment
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,987 bytes.

### 474. `mobile_wh_22_new_orders_queue`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_22_new_orders_queue/code.html`
- **Document title:** New Orders Queue — Pharmacy Fantasy
- **Headings:** New Orders Queue
- **Opening content/context:** New Orders Queue — Pharmacy Fantasy | WH-01 Dankuni Hub | 18 Orders Ready | New Orders Queue | Allocate FEFO batches & release to pick
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 16,048 bytes.

### 475. `mobile_wh_24_fefo_allocation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_24_fefo_allocation/code.html`
- **Document title:** FEFO Allocation — Pharmacy Fantasy
- **Headings:** FEFO Allocation · Selected FEFO Lots · Excluded by FEFO Rules
- **Opening content/context:** FEFO Allocation — Pharmacy Fantasy | ORD-2026-4918 | FEFO Engine Active | FEFO Allocation | Augmentin 625 Duo · 55/55 strips
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,437 bytes.

### 476. `mobile_wh_25_picking_list`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_25_picking_list/code.html`
- **Document title:** Picking List — Pharmacy Fantasy
- **Headings:** Picking List
- **Opening content/context:** Picking List — Pharmacy Fantasy | ORD-2026-4918 | 2/4 Picked (50%) | Picking List | Maa Tara Medical · Rack-by-rack route
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,928 bytes.

### 477. `mobile_wh_26_picking_verification`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_26_picking_verification/code.html`
- **Document title:** Picking Verification — Pharmacy Fantasy
- **Headings:** Picking Verification
- **Opening content/context:** Picking Verification — Pharmacy Fantasy | ORD-2026-4918 | 2 Exceptions Flagged | Picking Verification | Scan & reconcile picked batches
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,276 bytes.

### 478. `mobile_wh_27_packing`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_27_packing/code.html`
- **Document title:** Packing Station — Pharmacy Fantasy
- **Headings:** Packing Station · Cartons (2)
- **Opening content/context:** Packing Station — Pharmacy Fantasy | ORD-2026-4918 | 179 Strips Verified | Packing Station | Maa Tara Medical · Carton assignment
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,014 bytes.

### 479. `mobile_wh_28_packed_orders`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_28_packed_orders/code.html`
- **Document title:** Packed Orders — Pharmacy Fantasy
- **Headings:** Packed Orders
- **Opening content/context:** Packed Orders — Pharmacy Fantasy | Staging Bay B-2 | 4 Orders Packed | Packed Orders | Ready for driver assignment & challan
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,946 bytes.

### 480. `mobile_wh_29_delivery_assignment`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_29_delivery_assignment/code.html`
- **Document title:** Delivery Assignment — Pharmacy Fantasy
- **Headings:** Delivery Assignment · Assigned Stops (3)
- **Opening content/context:** Delivery Assignment — Pharmacy Fantasy | RUN-2026-084 | 3 Stops · 5 Cartons | Delivery Assignment | Assign driver & vehicle for dispatch
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,540 bytes.

### 481. `mobile_wh_30_delivery_challan`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_30_delivery_challan/code.html`
- **Document title:** Delivery Challan — Pharmacy Fantasy
- **Headings:** Delivery Challan · Challan Batch Lines
- **Opening content/context:** Delivery Challan — Pharmacy Fantasy | CHL-2026-1209 | Pre-Invoice Transit | Delivery Challan | ORD-2026-4918 · Maa Tara Medical
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,630 bytes.

### 482. `mobile_wh_31_challan_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_31_challan_details/code.html`
- **Document title:** Challan Details — Pharmacy Fantasy
- **Headings:** Challan Details · In-Transit Batch Lines (4)
- **Opening content/context:** Challan Details — Pharmacy Fantasy | CHL-2026-1209 | Out for Delivery | Challan Details | Maa Tara Medical · 4 In-Transit Lines
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,930 bytes.

### 483. `mobile_wh_32_challan_returns`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_32_challan_returns/code.html`
- **Document title:** Challan Returns — Pharmacy Fantasy
- **Headings:** Challan Returns
- **Opening content/context:** Challan Returns — Pharmacy Fantasy | CHL-2026-1209 | Pre-Invoice (No GST CN) | Challan Returns | Pre-invoice return to batch stock
- **Button labels (sample):** Toggle dark mode · Record Challan Return
- **Field descriptors (sample):** select · number · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,876 bytes.

### 484. `mobile_wh_33_gst_invoice_generation`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_33_gst_invoice_generation/code.html`
- **Document title:** GST Invoice Generation — Pharmacy Fantasy
- **Headings:** GST Invoice Generation · GST Summary (12% Slab)
- **Opening content/context:** GST Invoice Generation — Pharmacy Fantasy | CHL-2026-1209 → INV-2026-8841 | Demo Figures | GST Invoice Generation | Convert challan to GST tax invoice
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 14,101 bytes.

### 485. `mobile_wh_34_invoice_details`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_34_invoice_details/code.html`
- **Document title:** Invoice Details — Pharmacy Fantasy
- **Headings:** Invoice Details
- **Opening content/context:** Invoice Details — Pharmacy Fantasy | INV-2026-8841 (Demo) | Unpaid · Due 28 Dec 2026 | Invoice Details | Maa Tara Medical · Tax Invoice
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,295 bytes.

### 486. `mobile_wh_35_invoice_pdf_preview`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_35_invoice_pdf_preview/code.html`
- **Document title:** Invoice PDF Preview — Pharmacy Fantasy
- **Headings:** Invoice PDF Preview
- **Opening content/context:** Invoice PDF Preview — Pharmacy Fantasy | A4 Printable Layout Preview | Demo | Invoice PDF Preview | INV-2026-8841 · Tax Invoice
- **Button labels (sample):** Toggle dark mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,168 bytes.

### 487. `mobile_wh_36_invoice_returns`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_36_invoice_returns/code.html`
- **Document title:** Invoice Returns & Credit Note — Pharmacy Fantasy
- **Headings:** Invoice Returns
- **Opening content/context:** Invoice Returns & Credit Note — Pharmacy Fantasy | CN-2026-0312 (Demo) | Post-Invoice Credit Note | Invoice Returns | Issues GST Credit Note & disposition
- **Button labels (sample):** Toggle dark mode · Issue GST Credit Note CN-2026-0312
- **Field descriptors (sample):** select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 12,870 bytes.

### 488. `mobile_wh_37_credit_note`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_37_credit_note/code.html`
- **Document title:** Mobile WH-37 Credit Note — Pharmacy Fantasy
- **Headings:** CN-2026-0315 · Credit Note CN-2026-0312 · Returned Items · Tax Reversal Summary (Demo) · Retailer Ledger Credit Preview (Demo) · Add Product SKU · 1. Medicine Identity & Pack
- **Opening content/context:** Mobile WH-37 Credit Note — Pharmacy Fantasy | CN-2026-0315 | Linked: INV-2026-8812 | Credit Note | Credit Note CN-2026-0312
- **Button labels (sample):** Issue Credit Note · Issue Credit Note · Close add product panel · Cancel · Save Product SKU · Close edit product panel · Cancel · Update Product · Close add batch panel · Cancel · Record Inward Batch · Close purchase details panel
- **Field descriptors (sample):** e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select · 119.50 · 88.40
- **Structure:** 4 form(s), 0 table(s), 6 dialog semantics, 7 section(s), 6 nav/aside element(s), 0 SVG/canvas element(s), 73,221 bytes.

### 489. `mobile_wh_38_advance_payment_entry`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_38_advance_payment_entry/code.html`
- **Document title:** Mobile WH-38 Advance Payment Entry — Pharmacy Fantasy
- **Headings:** Advance Payment Entry · Advance Payment Entry · ADV-2026-0411 · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** Mobile WH-38 Advance Payment Entry — Pharmacy Fantasy | Advance Payment Entry | Advance Payment Entry | Record advance deposits from retailers prior to invoicing and preview the receipt (Demo). | Advance Receipt ADV-2026-0411 recorded for ₹15,000.00 (Demo).
- **Button labels (sample):** Record Advance Payment · Confirm Advance Payment · Close add product panel · Cancel · Save Product SKU · Close edit product panel · Cancel · Update Product · Close add batch panel · Cancel · Record Inward Batch · Close purchase details panel
- **Field descriptors (sample):** select · number · select · text · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select
- **Structure:** 5 form(s), 0 table(s), 6 dialog semantics, 4 section(s), 7 nav/aside element(s), 0 SVG/canvas element(s), 74,243 bytes.

### 490. `mobile_wh_39_payment_collection`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_39_payment_collection/code.html`
- **Document title:** Mobile WH-39 Payment Collection — Pharmacy Fantasy
- **Headings:** Payment Collection · Payment Collection · Payment Details · Invoice Allocation Preview (Demo) · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** Mobile WH-39 Payment Collection — Pharmacy Fantasy | Payment Collection | ← Back to Outstanding Payments | Payment Collection | Record payment against open invoices for Maa Tara Medical Store and review FIFO allocation (Demo).
- **Button labels (sample):** Confirm Collection · Confirm Payment · Close add product panel · Cancel · Save Product SKU · Close edit product panel · Cancel · Update Product · Close add batch panel · Cancel · Record Inward Batch · Close purchase details panel
- **Field descriptors (sample):** number · select · text · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text
- **Structure:** 5 form(s), 0 table(s), 6 dialog semantics, 6 section(s), 6 nav/aside element(s), 0 SVG/canvas element(s), 77,096 bytes.

### 491. `mobile_wh_40_retailer_ledger`
- **Family:** Mobile / Shared
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/mobile_wh_40_retailer_ledger/code.html`
- **Document title:** Mobile WH-40 Retailer Ledger — Pharmacy Fantasy
- **Headings:** Retailer Ledger · Retailer Ledger · Ledger Entries (Demo) · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** Mobile WH-40 Retailer Ledger — Pharmacy Fantasy | Retailer Ledger | Maa Kali Medical Hall | + Advance | All
- **Button labels (sample):** All · Invoices · Payments · Advances · Credit Notes · More · Close navigation menu · Close add product panel · Cancel · Save Product SKU · Close edit product panel · Cancel
- **Field descriptors (sample):** e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select · 119.50 · 88.40
- **Structure:** 4 form(s), 0 table(s), 6 dialog semantics, 5 section(s), 9 nav/aside element(s), 0 SVG/canvas element(s), 91,284 bytes.

### 492. `multi_warehouse_api_flow`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/multi_warehouse_api_flow/code.html`
- **Document title:** FLOW-05 — Multi-Warehouse API Flow | Pharmacy Fantasy
- **Headings:** Multi-Warehouse API Flow · Scoped Database Operations · Warehouse Scope State · Transfer & Variance Ledger
- **Opening content/context:** FLOW-05 — Multi-Warehouse API Flow | Pharmacy Fantasy | WH | Multi-Warehouse API Flow | warehouse_id: WH-KOL-01 → WH-SLG-01 | 7 PROPOSED APIs
- **Button labels (sample):** Reset · Execute Step 2
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 6 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 28,419 bytes.

### 493. `nas_01..08_notifications_audit_settings_suite_5_tables`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/nas_01..08_notifications_audit_settings_suite_5_tables/code.html`
- **Document title:** NAS-01..08 Notifications, Audit & Settings Suite — Pharmacy Fantasy
- **Headings:** Notification Center
- **Opening content/context:** NAS-01..08 Notifications, Audit & Settings Suite — Pharmacy Fantasy | PF | Notifications & Audit | NAS-01..08 · 5 Tables | API Contract Legend
- **Button labels (sample):** Mark All Read
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 29,870 bytes.

### 494. `oa_01_operations_dashboard`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_01_operations_dashboard/code.html`
- **Document title:** OA-01 Operations Admin Dashboard — Pharmacy Fantasy
- **Headings:** Operations Desk · Priority Task Inbox · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-01 Operations Admin Dashboard — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 164,840 bytes.

### 495. `oa_02_order_management`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_02_order_management/code.html`
- **Document title:** OA-02 Order Management — Pharmacy Fantasy
- **Headings:** Order Management · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-02 Order Management — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 158,077 bytes.

### 496. `oa_04_pending_orders`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_04_pending_orders/code.html`
- **Document title:** OA-04 Pending Orders — Pharmacy Fantasy
- **Headings:** Pending Orders · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-04 Pending Orders — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 2 table(s), 7 dialog semantics, 12 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,620 bytes.

### 497. `oa_05_retailer_directory`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_05_retailer_directory/code.html`
- **Document title:** OA-05 Retailer Directory — Pharmacy Fantasy
- **Headings:** Retailer Directory · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-05 Retailer Directory — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,083 bytes.

### 498. `oa_07_retailer_verification`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_07_retailer_verification/code.html`
- **Document title:** OA-07 Retailer Verification — Pharmacy Fantasy
- **Headings:** Retailer Verification · Verification Queue · North Point Pharmacy · Submitted Documents (3 of 3) · Notifications · ORD-WB-2026-0842 · Order Lifecycle
- **Opening content/context:** OA-07 Retailer Verification — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Optional note for audit trail or reason if requesting d… · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX
- **Structure:** 4 form(s), 2 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 160,866 bytes.

### 499. `oa_08_retailer_details`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_08_retailer_details/code.html`
- **Document title:** OA-08 Retailer Details — Pharmacy Fantasy
- **Headings:** New Bengal Medical Hall · Recent Wholesale Orders · Compliance & Activity · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts
- **Opening content/context:** OA-08 Retailer Details — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 15 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 158,988 bytes.

### 500. `oa_09_credit_limit_management`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_09_credit_limit_management/code.html`
- **Document title:** OA-09 Credit Limit Management — Pharmacy Fantasy
- **Headings:** Credit Limit Management · Retailer Credit Accounts · Maa Tara Pharmacy · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts
- **Opening content/context:** OA-09 Credit Limit Management — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · number · e.g., Consistent 90-day on-time settlement; seasonal wi… · checkbox · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark
- **Structure:** 5 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 157,055 bytes.

### 501. `oa_10_outstanding_payments`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_10_outstanding_payments/code.html`
- **Document title:** OA-10 Outstanding Payments — Pharmacy Fantasy
- **Headings:** Outstanding Payments · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-10 Outstanding Payments — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 157,039 bytes.

### 502. `oa_11_staff_directory`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_11_staff_directory/code.html`
- **Document title:** OA-11 Staff Directory — Pharmacy Fantasy
- **Headings:** Staff Directory · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-11 Staff Directory — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Search by name, staff ID, or phone... · Filter by role · Filter by status · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 15 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 161,916 bytes.

### 503. `oa_14_delivery_assignment`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_14_delivery_assignment/code.html`
- **Document title:** OA-14 Delivery Assignment — Pharmacy Fantasy
- **Headings:** Delivery Assignment · Packed Orders Awaiting Dispatch (4) · Delivery Staff Availability · Assignment Review · Notifications · ORD-WB-2026-0842 · Order Lifecycle
- **Opening content/context:** OA-14 Delivery Assignment — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Select ORD-2026-8835 · Select ORD-2026-8832 · Select ORD-2026-8829 · driver · driver · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 158,316 bytes.

### 504. `oa_15_delivery_tracking`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_15_delivery_tracking/code.html`
- **Document title:** OA-15 Delivery Tracking — Pharmacy Fantasy
- **Headings:** Delivery Tracking · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-15 Delivery Tracking — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,493 bytes.

### 505. `oa_16_delivery_history`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_16_delivery_history/code.html`
- **Document title:** OA-16 Delivery History — Pharmacy Fantasy
- **Headings:** Delivery History · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-16 Delivery History — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,535 bytes.

### 506. `oa_17_product_catalogue`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_17_product_catalogue/code.html`
- **Document title:** OA-17 Product Catalogue — Pharmacy Fantasy
- **Headings:** Product Catalogue · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-17 Product Catalogue — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Search medicine name, salt composition, HSN, or manufac… · Filter by category · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 158,557 bytes.

### 507. `oa_18_inventory_overview`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_18_inventory_overview/code.html`
- **Document title:** OA-18 Inventory Overview — Pharmacy Fantasy
- **Headings:** Inventory Overview · Critical & Low-Stock SKUs · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-18 Inventory Overview — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,028 bytes.

### 508. `oa_19_expiry_monitoring`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_19_expiry_monitoring/code.html`
- **Document title:** OA-19 Expiry Monitoring — Pharmacy Fantasy
- **Headings:** Expiry Monitoring · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-19 Expiry Monitoring — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,627 bytes.

### 509. `oa_20_payment_collection_overview`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_20_payment_collection_overview/code.html`
- **Document title:** OA-20 Payment Collection Overview — Pharmacy Fantasy
- **Headings:** Payment Collection Overview · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-20 Payment Collection Overview — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 155,114 bytes.

### 510. `oa_21_sales_reports`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_21_sales_reports/code.html`
- **Document title:** OA-21 Sales Reports — Pharmacy Fantasy
- **Headings:** Sales Reports · Net Sales by Delivery Beat (01–14 Dec 2026) · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-21 Sales Reports — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Start date · End date · Filter by beat · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 15 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,895 bytes.

### 511. `oa_22_purchase_reports`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_22_purchase_reports/code.html`
- **Document title:** OA-22 Purchase Reports — Pharmacy Fantasy
- **Headings:** Purchase Reports · Supplier Spend Share (01–14 Dec 2026) · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-22 Purchase Reports — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Start date · End date · Filter by supplier · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 15 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,260 bytes.

### 512. `oa_23_stock_reports`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_23_stock_reports/code.html`
- **Document title:** OA-23 Stock Reports — Pharmacy Fantasy
- **Headings:** Stock Reports · Closing Stock Value by Category · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-23 Stock Reports — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Start date · End date · Filter by warehouse · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 15 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,140 bytes.

### 513. `oa_24_gst_reports`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_24_gst_reports/code.html`
- **Document title:** OA-24 GST Reports — Pharmacy Fantasy
- **Headings:** GST Reports · Output Tax by GST Slab · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-24 GST Reports — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Start date · End date · Filter by GST slab · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 15 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,513 bytes.

### 514. `oa_26_chemist_verification_detail`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_26_chemist_verification_detail/code.html`
- **Document title:** OA-26 Chemist Verification Detail — Pharmacy Fantasy
- **Headings:** Shibpur Care Pharmacy · Document Preview & Drug License Checklist · Verification History · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts
- **Opening content/context:** OA-26 Chemist Verification Detail — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Specify missing Drug License renewal page, blurred stam… · checkbox · checkbox · checkbox · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in
- **Structure:** 4 form(s), 2 table(s), 7 dialog semantics, 14 section(s), 11 nav/aside element(s), 0 SVG/canvas element(s), 157,959 bytes.

### 515. `oa_27_chemist_ledger`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_27_chemist_ledger/code.html`
- **Document title:** OA-27 Chemist Ledger — Pharmacy Fantasy
- **Headings:** Seva Kendra Chemists — Ledger · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-27 Chemist Ledger — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,437 bytes.

### 516. `oa_28_chemist_orders`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_28_chemist_orders/code.html`
- **Document title:** OA-28 Chemist Orders — Pharmacy Fantasy
- **Headings:** Seva Kendra Chemists — Orders · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-28 Chemist Orders — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,822 bytes.

### 517. `oa_29_verification_case_detail`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_29_verification_case_detail/code.html`
- **Document title:** OA-29 Verification Case Detail — Pharmacy Fantasy
- **Headings:** KYC-2026-192 · Chemist Account States · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-29 Verification Case Detail — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 2 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,027 bytes.

### 518. `oa_30_warehouse_staff_directory`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_30_warehouse_staff_directory/code.html`
- **Document title:** OA-30 Warehouse Staff Directory — Pharmacy Fantasy
- **Headings:** Warehouse Staff Directory · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-30 Warehouse Staff Directory — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Search by name, staff ID, or shift... · Filter by warehouse · Filter by account status · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 15 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 165,034 bytes.

### 519. `oa_31_delivery_staff_beat_areas`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_31_delivery_staff_beat_areas/code.html`
- **Document title:** OA-31 Delivery Staff & Beat Areas — Pharmacy Fantasy
- **Headings:** Delivery Staff & Beat Areas · Delivery Personnel & Area Mapping · Assign Delivery Area — · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts
- **Opening content/context:** OA-31 Delivery Staff & Beat Areas — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Filter by rider, beat, or PIN code... · text · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 160,538 bytes.

### 520. `oa_32_warehouses_overview`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_32_warehouses_overview/code.html`
- **Document title:** OA-32 Warehouses Overview — Pharmacy Fantasy
- **Headings:** Operational Warehouses · Dankuni Central Hub · Howrah Metro Depot · Siliguri Cold-Chain Hub · Notifications · ORD-WB-2026-0842 · Order Lifecycle
- **Opening content/context:** OA-32 Warehouses Overview — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 2 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 157,878 bytes.

### 521. `oa_34_warehouse_staff_assignment`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_34_warehouse_staff_assignment/code.html`
- **Document title:** OA-34 Warehouse Staff Assignment — Pharmacy Fantasy
- **Headings:** Dankuni Central Hub — Staff Scope · Assign Staff Member to WH-WB-01 · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-34 Warehouse Staff Assignment — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Select staff member · Select permitted role · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 155,842 bytes.

### 522. `oa_35_suppliers_directory_internal`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_35_suppliers_directory_internal/code.html`
- **Document title:** OA-35 Suppliers Directory (Internal) — Pharmacy Fantasy
- **Headings:** Internal Supplier Records · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-35 Suppliers Directory (Internal) — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 157,064 bytes.

### 523. `oa_37_supplier_details_quotations`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_37_supplier_details_quotations/code.html`
- **Document title:** OA-37 Supplier Details & Quotations — Pharmacy Fantasy
- **Headings:** Bengal Pharma Distributors Pvt Ltd · External Contacts & Settlement Terms · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-37 Supplier Details & Quotations — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 4 table(s), 7 dialog semantics, 16 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 159,521 bytes.

### 524. `oa_38_supplier_purchase_history`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_38_supplier_purchase_history/code.html`
- **Document title:** OA-38 Supplier Purchase History — Pharmacy Fantasy
- **Headings:** Bengal Pharma Distributors — Purchase History · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-38 Supplier Purchase History — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 155,281 bytes.

### 525. `oa_39_distributors_directory`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_39_distributors_directory/code.html`
- **Document title:** OA-39 Distributors Directory — Pharmacy Fantasy
- **Headings:** Authorized Distributors Directory · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-39 Distributors Directory — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,116 bytes.

### 526. `oa_40_manufacturers_directory`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_40_manufacturers_directory/code.html`
- **Document title:** OA-40 Manufacturers Directory — Pharmacy Fantasy
- **Headings:** Pharmaceutical Manufacturers · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-40 Manufacturers Directory — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,023 bytes.

### 527. `oa_41_purchase_orders`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_41_purchase_orders/code.html`
- **Document title:** OA-41 Purchase Orders — Pharmacy Fantasy
- **Headings:** Purchase Orders & Inward Tracking · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-41 Purchase Orders — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Search PO number, supplier, or invoice... · Filter by inward stage · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 15 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 160,970 bytes.

### 528. `oa_42_create_purchase_order`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_42_create_purchase_order/code.html`
- **Document title:** OA-42 Create Purchase Order & Quotations — Pharmacy Fantasy
- **Headings:** Create Purchase Order & Price Review · Line Items & Purchase Price Review · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-42 Create Purchase Order & Quotations — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · select · select · text · date · number · number · number · number
- **Structure:** 5 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 157,613 bytes.

### 529. `oa_43_purchase_order_details_grn_timeline`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_43_purchase_order_details_grn_timeline/code.html`
- **Document title:** OA-43 Purchase Order Details & GRN Timeline — Pharmacy Fantasy
- **Headings:** PO-2026-1908 — Bengal Pharma Distributors · PO Creation to Final Goods Receipt Timeline · Partial Receipt & Item-Level Inward · Discrepancy Resolution · Notifications · ORD-WB-2026-0842 · Order Lifecycle
- **Opening content/context:** OA-43 Purchase Order Details & GRN Timeline — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 158,716 bytes.

### 530. `oa_44_product_details_warehouse_stock`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_44_product_details_warehouse_stock/code.html`
- **Document title:** OA-44 Product Details & Warehouse Stock — Pharmacy Fantasy
- **Headings:** Augmentin 625 Duo Tablet · Stock Availability Across Warehouses (FEFO Batches) · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-44 Product Details & Warehouse Stock — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,052 bytes.

### 531. `oa_45_inter_warehouse_transfers`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_45_inter_warehouse_transfers/code.html`
- **Document title:** OA-45 Inter-Warehouse Transfers — Pharmacy Fantasy
- **Headings:** Inter-Warehouse Transfer Approvals · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-45 Inter-Warehouse Transfers — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,666 bytes.

### 532. `oa_46_low_stock_reorder_alerts`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_46_low_stock_reorder_alerts/code.html`
- **Document title:** OA-46 Low-Stock & Reorder Alerts — Pharmacy Fantasy
- **Headings:** Low-Stock & Reorder Alerts · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-46 Low-Stock & Reorder Alerts — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,315 bytes.

### 533. `oa_47_order_exception_review_queue`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_47_order_exception_review_queue/code.html`
- **Document title:** OA-47 Order Exception & Review Queue — Pharmacy Fantasy
- **Headings:** Order Exception & Review Queue · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-47 Order Exception & Review Queue — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Allocate warehouse for ORD-2026-9412 · Allocate warehouse for ORD-2026-9419 · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 159,535 bytes.

### 534. `oa_48_orders_in_picking`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_48_orders_in_picking/code.html`
- **Document title:** OA-48 Orders in Picking — Pharmacy Fantasy
- **Headings:** Orders in Warehouse Picking · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-48 Orders in Picking — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 155,567 bytes.

### 535. `oa_49_packed_orders_trip_planning`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_49_packed_orders_trip_planning/code.html`
- **Document title:** OA-49 Packed Orders & Trip Planning — Pharmacy Fantasy
- **Headings:** Packed Orders & Multi-Order Trip Planning · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-49 Packed Orders & Trip Planning — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · Select delivery personnel · Include ORD-2026-9388 · Include ORD-2026-9382 · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,082 bytes.

### 536. `oa_50_deliveries_pod_settlement`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_50_deliveries_pod_settlement/code.html`
- **Document title:** OA-50 Deliveries, POD & Settlement — Pharmacy Fantasy
- **Headings:** Deliveries, POD & Rider Settlement · Live Fleet Route Map — Greater Kolkata & Howrah · POD Preview & Settlement · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts
- **Opening content/context:** OA-50 Deliveries, POD & Settlement — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 158,336 bytes.

### 537. `oa_51_failed_deliveries_exceptions`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_51_failed_deliveries_exceptions/code.html`
- **Document title:** OA-51 Failed Deliveries & Exceptions — Pharmacy Fantasy
- **Headings:** Failed Deliveries & Route Exceptions · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-51 Failed Deliveries & Exceptions — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,082 bytes.

### 538. `oa_52_gst_invoice_management`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_52_gst_invoice_management/code.html`
- **Document title:** OA-52 GST Invoice Management — Pharmacy Fantasy
- **Headings:** GST Invoice Management · GST Tax Invoice Preview · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-52 GST Invoice Management — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,210 bytes.

### 539. `oa_53_delivery_challans`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_53_delivery_challans/code.html`
- **Document title:** OA-53 Delivery Challans — Pharmacy Fantasy
- **Headings:** Delivery Challans · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-53 Delivery Challans — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,297 bytes.

### 540. `oa_54_returns_credit_notes`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_54_returns_credit_notes/code.html`
- **Document title:** OA-54 Returns & Credit Notes — Pharmacy Fantasy
- **Headings:** Returns Inspection & Credit Notes · Credit Note Financial Audit History · Confirm Financial Credit Note · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts
- **Opening content/context:** OA-54 Returns & Credit Notes — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · text · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,563 bytes.

### 541. `oa_55_payment_verification_reconciliation`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_55_payment_verification_reconciliation/code.html`
- **Document title:** OA-55 Payment Verification & Reconciliation — Pharmacy Fantasy
- **Headings:** Payment Verification & Cash / UPI Reconciliation · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-55 Payment Verification & Reconciliation — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 14 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 155,745 bytes.

### 542. `oa_56_chemist_advance_payments`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_56_chemist_advance_payments/code.html`
- **Document title:** OA-56 Chemist Advance Payments — Pharmacy Fantasy
- **Headings:** Chemist Advance Payments · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-56 Chemist Advance Payments — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 152,988 bytes.

### 543. `oa_57_customer_statements_ledger`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_57_customer_statements_ledger/code.html`
- **Document title:** OA-57 Customer Statements & Ledger — Pharmacy Fantasy
- **Headings:** Customer Statements & Ledger · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-57 Customer Statements & Ledger — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,218 bytes.

### 544. `oa_58_reports_export_hub`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_58_reports_export_hub/code.html`
- **Document title:** OA-58 Reports & Export Hub — Pharmacy Fantasy
- **Headings:** Operational Reports & Export Hub · Sales & Order Velocity · Inventory & Batch Valuation · Collections & Aging · Tax & GSTR-1 / 2B Summary · Warehouse SLA Performance · Support Tickets & Escalations
- **Opening content/context:** OA-58 Reports & Export Hub — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 2 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,158 bytes.

### 545. `oa_59_collections_aging_report`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_59_collections_aging_report/code.html`
- **Document title:** OA-59 Collections & Aging Report — Pharmacy Fantasy
- **Headings:** Collections & Receivables Aging · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-59 Collections & Aging Report — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 2 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,325 bytes.

### 546. `oa_60_warehouse_performance_report`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_60_warehouse_performance_report/code.html`
- **Document title:** OA-60 Warehouse Performance Report — Pharmacy Fantasy
- **Headings:** Warehouse Performance & SLA Report · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice · Add Retail Chemist
- **Opening content/context:** OA-60 Warehouse Performance Report — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select · DL-WB-HOW-XXXXX · date
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 13 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,186 bytes.

### 547. `oa_61_announcements_broadcasts`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_61_announcements_broadcasts/code.html`
- **Document title:** OA-61 Announcements & Broadcasts — Pharmacy Fantasy
- **Headings:** Operational Announcements · New Broadcast · Notifications · ORD-WB-2026-0842 · Order Lifecycle · Order Items & Amounts · Related Delivery & Invoice
- **Opening content/context:** OA-61 Announcements & Broadcasts — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · select · text · e.g., Sree Maa Medical Stores · e.g., Subhajit Chatterjee · +91 98300 00000 · orders@shopdomain.in · Building, Street, Landmark · select
- **Structure:** 5 form(s), 2 table(s), 7 dialog semantics, 12 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 152,782 bytes.

### 548. `oa_62_bank_utr_reconciliation_workbench`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_62_bank_utr_reconciliation_workbench/code.html`
- **Document title:** OA-62 Bank & UTR Reconciliation Workbench — Pharmacy Fantasy
- **Headings:** Bank & Gateway UTR Reconciliation · All Pending UTRs Reconciled · Gateway Settlement Feed Unavailable · Permission Denied (AUTH-10) · Notifications · ORD-WB-2026-0842 · Order Lifecycle
- **Opening content/context:** OA-62 Bank & UTR Reconciliation Workbench — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Filter Operations Admin pages | Operations Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Notifications · Order Details · Add Retailer · Add Staff · Staff Details · Warehouse Details · Add Supplier · AK Anirban Kar Operations Admin · Open navigation menu
- **Field descriptors (sample):** Jump to page... · Search order #, chemist, delivery run or invoice... · file · Search UTR or Chemist · Filter by match status · Select all exact matches · Select PAY-9912 · Select RCP-9041 · Variance row cannot auto-settle · Duplicate UTR blocked
- **Structure:** 4 form(s), 3 table(s), 7 dialog semantics, 20 section(s), 11 nav/aside element(s), 0 SVG/canvas element(s), 178,320 bytes.

### 549. `oa_app_operations_admin_complete_application_13_modules`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_app_operations_admin_complete_application_13_modules/code.html`
- **Document title:** OA-APP — Operations Admin Complete Application | Pharmacy Fantasy
- **Headings:** Operations Dashboard · Record Details
- **Opening content/context:** OA-APP — Operations Admin Complete Application | Pharmacy Fantasy | PF | Pharmacy Fantasy | OPS_ADMIN | Rituparna Das · Ops Lead
- **Button labels (sample):** Toggle Dark Mode · Confirm Pending
- **Field descriptors (sample):** Jump to module...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 70,881 bytes.

### 550. `oa_business_management_17_routes`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_business_management_17_routes/code.html`
- **Document title:** Operations Admin Business Management — Pharmacy Fantasy
- **Headings:** Action
- **Opening content/context:** Operations Admin Business Management — Pharmacy Fantasy | BM | Pharmacy Fantasy | Operations Business | 17 Business Management Views
- **Button labels (sample):** Expiry Alerts (12) · Order Exceptions (5) · Close
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 80,266 bytes.

### 551. `oa_finance_reporting_17_routes`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_finance_reporting_17_routes/code.html`
- **Document title:** Operations Admin Finance & Reporting — Pharmacy Fantasy
- **Headings:** Summary
- **Opening content/context:** Operations Admin Finance & Reporting — Pharmacy Fantasy | FR | Pharmacy Fantasy | Finance & Reporting | 17 Finance & Reporting Views
- **Button labels (sample):** Notifications (8) · Collections Queue · Close
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 79,433 bytes.

### 552. `oa_operations_dashboard_people_15_routes`
- **Family:** Operations Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/oa_operations_dashboard_people_15_routes/code.html`
- **Document title:** Operations Admin Dashboard & People — Pharmacy Fantasy
- **Headings:** Details
- **Opening content/context:** Operations Admin Dashboard & People — Pharmacy Fantasy | OA | Pharmacy Fantasy | Operations Admin | 15 Operations & People Views
- **Button labels (sample):** Alerts (6) · Verify Chemists (14) · Close
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 83,943 bytes.

### 553. `ord_01..13_orders_fulfillment_domain_suite_5_tables`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ord_01..13_orders_fulfillment_domain_suite_5_tables/code.html`
- **Document title:** ORD-01..13 Orders & Fulfillment Domain Suite — Pharmacy Fantasy
- **Headings:** Order Directory
- **Opening content/context:** ORD-01..13 Orders & Fulfillment Domain Suite — Pharmacy Fantasy | PF | Orders & Fulfillment | ORD-01..13 · 5 Tables | API Contract Legend
- **Field descriptors (sample):** select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 59,409 bytes.

### 554. `order_to_delivery_api_flow`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/order_to_delivery_api_flow/code.html`
- **Document title:** FLOW-03 — Order to Delivery API Flow | Pharmacy Fantasy
- **Headings:** placeOrder · Table Records Involved · Linked Record Chain
- **Opening content/context:** FLOW-03 — Order to Delivery API Flow | Pharmacy Fantasy | O2D | Order → Delivery Flow | 14 Connected Stages | STEP 3 / 14
- **Button labels (sample):** Reset · Execute Step 4
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 5 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 32,523 bytes.

### 555. `org_01..09_organization_warehouse_domain_suite_5_tables`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/org_01..09_organization_warehouse_domain_suite_5_tables/code.html`
- **Document title:** Pharmacy Fantasy — Organization & Warehouse Domain Suite
- **Headings:** Organization Directory
- **Opening content/context:** Pharmacy Fantasy — Organization & Warehouse Domain Suite | PF | Org & Warehouse | 5 Tables • 9 Screens | POST /graphql
- **Button labels (sample):** Dark Mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 29,346 bytes.

### 556. `pharmacy_fantasy_5_role_api_permission_scope_matrix`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_5_role_api_permission_scope_matrix/code.html`
- **Document title:** Pharmacy Fantasy — 5-Role API Permission Matrix
- **Headings:** API Permission & Scope Matrix
- **Opening content/context:** Pharmacy Fantasy — 5-Role API Permission Matrix | PF | API Permission & Scope Matrix | 5-Role RBAC + Record Scope | READ, CREATE, UPDATE, APPROVE, DELETE & EXPORT permissions with warehouse-level and owner-level isolation
- **Button labels (sample):** Dark Mode
- **Field descriptors (sample):** Search operation or domain... · select
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 20,455 bytes.

### 557. `pharmacy_fantasy_api_coverage_gap_analysis`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_api_coverage_gap_analysis/code.html`
- **Document title:** Pharmacy Fantasy — API Coverage & Gap Analysis
- **Headings:** API Coverage & Gap Analysis
- **Opening content/context:** Pharmacy Fantasy — API Coverage & Gap Analysis | PF | API Coverage & Gap Analysis | Proposed Operations Kept Separate (Not Complete) | Quantitative audit of GraphQL coverage across PostgreSQL tables, application screens, 5-role rules, and test suites
- **Button labels (sample):** Dark Mode · Missing & Proposed API Queue (9) · Tables Without APIs (3) · Screens Without APIs (5) · APIs Without Screens / Tests (6)
- **Field descriptors (sample):** select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 20,105 bytes.

### 558. `pharmacy_fantasy_api_operation_detail_screen`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_api_operation_detail_screen/code.html`
- **Document title:** Pharmacy Fantasy — API Operation Detail
- **Headings:** API Operation Detail
- **Opening content/context:** Pharmacy Fantasy — API Operation Detail | PF | API Operation Detail | Complete GraphQL contract, schema, database mapping, permissions, and test coverage | Operation:
- **Button labels (sample):** Dark Mode · Overview · Schema · Request · Response · Database Mapping · Screens · Permissions · Tests · History
- **Field descriptors (sample):** select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 25,659 bytes.

### 559. `pharmacy_fantasy_api_request_response_library`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_api_request_response_library/code.html`
- **Document title:** Pharmacy Fantasy — API Request & Response Library
- **Headings:** API Request & Response Library
- **Opening content/context:** Pharmacy Fantasy — API Request & Response Library | PF | API Request & Response Library | Safe Synthetic Examples Only | POST /graphql
- **Button labels (sample):** Dark Mode
- **Field descriptors (sample):** Filter saved examples...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 19,558 bytes.

### 560. `pharmacy_fantasy_api_to_database_traceability`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_api_to_database_traceability/code.html`
- **Document title:** Pharmacy Fantasy — API to Database Traceability
- **Headings:** API-to-Database Traceability · operationName
- **Opening content/context:** Pharmacy Fantasy — API to Database Traceability | PF | API-to-Database Traceability | Read / Write / TX Boundary Audit | Column-level usage, FK dependencies, service handlers, validations, transaction boundaries & schema integrity gaps
- **Button labels (sample):** API Operation Trace · Table Impact Matrix · Integrity & Gap Alerts · Dark Mode · Tables w/ No Read API 0 · Tables w/ No Write API 0 · Undefined Table Refs 0 · Incomplete Schemas 0 · Missing Validation 0 · Missing Authorization 0 · Reset · Close (Esc)
- **Field descriptors (sample):** e.g. placeOrder, batches, retailer_id, OrderFulfillment… · select · select · select · select
- **Structure:** 0 form(s), 2 table(s), 1 dialog semantics, 5 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 50,112 bytes.

### 561. `pharmacy_fantasy_cards_dashboard_components`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_cards_dashboard_components/code.html`
- **Document title:** Pharmacy Fantasy — Cards & Dashboard Components
- **Headings:** Cards & Dashboard Components (15 / 15 Types) · GST Settlement · Augmentin 625 Duo · ORD-9041 · PF-B26-8841 · Mumbai Hub A · TRP-704
- **Opening content/context:** Pharmacy Fantasy — Cards & Dashboard Components | Design System • Cards & Dashboard Primitives | Cards & Dashboard Components (15 / 15 Types) | Tokenized Semantic CSS card architecture defining visual hierarchy, 4px-grid spacing, tabular-numeral typography, and responsive grid collap… | 15 Card Types
- **Button labels (sample):** Add to Order · Inspect · Quarantine
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 70,136 bytes.

### 562. `pharmacy_fantasy_charts_analytics_components`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_charts_analytics_components/code.html`
- **Document title:** Pharmacy Fantasy — Charts & Analytics Components
- **Headings:** Charts & Analytics Components (10 / 10 Types) · 1. Line Chart • Daily Wholesale Sales (INR) · 2. Bar Chart • Weekly Orders by Volume · 3. Stacked Bar • Stock Health by Warehouse · 4. Area Chart • Payment Collections (NEFT + UPI) · 5. Donut • Batch Expiry Risk · 6. Pie • Outstanding Credit Aging
- **Opening content/context:** Pharmacy Fantasy — Charts & Analytics Components | Charts & Analytics Components (10 / 10 Types) | 10 Chart Types | 8 Domain Datasets | Tokenized SVG & CSS analytics covering Line, Bar, Stacked Bar, Area, Donut, Pie, Funnel, Heatmap, Trend Comparison, and SLA Progress charts …
- **Button labels (sample):** Switch to Dark Mode · Last 30 Days · Q4 2026 · FY 2026–27
- **Field descriptors (sample):** Warehouse hub filter
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 5 section(s), 0 nav/aside element(s), 4 SVG/canvas element(s), 44,656 bytes.

### 563. `pharmacy_fantasy_complete_color_token_system_emerald_slate`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_complete_color_token_system_emerald_slate/code.html`
- **Document title:** Pharmacy Fantasy — Complete Color Token System
- **Headings:** Pharmacy Fantasy — Complete Color Token System · 1. Primary Emerald Scale (50–950) · 2. Secondary Clinical Teal Scale (50–950) · 3. Slate Neutral Scale (50–950) · 4. Semantic Tokens (Theme-Aware Light & Dark) · 5. Correct Usage vs. Incorrect Usage
- **Opening content/context:** Pharmacy Fantasy — Complete Color Token System | Pharmacy Fantasy — Complete Color Token System | Exact HEX scales (Emerald 50–950, Clinical Teal 50–950, Slate 50–950), Light & Dark semantic roles, and WCAG AA usage rules. | Toggle Light / Dark | 1. Primary Emerald Scale (50–950)
- **Button labels (sample):** Toggle Light / Dark · Confirm FEFO
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 5 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 29,957 bytes.

### 564. `pharmacy_fantasy_complete_design_system_board`
- **Family:** Design System / Direction
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_complete_design_system_board/code.html`
- **Document title:** Pharmacy Fantasy — Complete Design System Board
- **Headings:** Pharmacy Fantasy — Design System Board · 01–02. Brand Color Palette & Theme Surfaces · 03. Typography Scale · 04–05. 4px Spacing, Radii & Elevation · 06–07. Responsive Breakpoints & Stroke-Based Iconography · 08 & 10. Buttons (Variants, Sizes, States) & Status Badges · 09. Form Controls (All 11 Field Types & States)
- **Opening content/context:** Pharmacy Fantasy — Complete Design System Board | Pharmacy Fantasy — Design System Board | v1.0 · West Bengal B2B | Token-driven enterprise UI foundations, 5-role responsive patterns, and pharmaceutical domain components (Demo Data) | Switch to Dark Mode
- **Button labels (sample):** Switch to Dark Mode · Primary (md) · Primary (sm) · Primary Touch (lg 44px) · Secondary · Tertiary · Destructive · Print GST Invoice · Loading · Disabled · Overview · FEFO Batches
- **Field descriptors (sample):** text · tel · email · password · select · Search chemist or GSTIN... · date · Describe damaged carton or cold-chain discrepancy... · checkbox · pay
- **Structure:** 0 form(s), 2 table(s), 0 dialog semantics, 7 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 57,779 bytes.

### 565. `pharmacy_fantasy_complete_erd_relationship_graph`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_complete_erd_relationship_graph/code.html`
- **Document title:** Pharmacy Fantasy — Complete ERD & Relationship Graph
- **Headings:** Complete ERD & Relationship Graph · orders · Columns (PK & FK Indicators) · Related Tables (Parent / Child) · API Operations (POST /graphql) · Connected Screens · Routes
- **Opening content/context:** Pharmacy Fantasy — Complete ERD & Relationship Graph | Complete ERD & Relationship Graph | 12 Domain Diagrams · 1:1 / 1:N / M:N | Interactive PostgreSQL entity-relationship graph with PK/FK indicators, cardinality, dependency highlighting, zoom/pan & table inspector. | Highlight Dependencies
- **Button labels (sample):** Highlight Dependencies · Zoom out · Zoom in · Reset · Toggle theme
- **Field descriptors (sample):** Search table in ERD
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 2 nav/aside element(s), 1 SVG/canvas element(s), 41,748 bytes.

### 566. `pharmacy_fantasy_complete_typography_system`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_complete_typography_system/code.html`
- **Document title:** Pharmacy Fantasy — Complete Typography System
- **Headings:** Pharmacy Fantasy — Complete Typography System · 1. Complete 12-Role Typography Scale · 2. Pharmaceutical Domain Examples (Tabular Numerals & Monospace IDs) · Financial Summary & Tabular Alignment · Table Typography Specimen · Form Typography Specimen
- **Opening content/context:** Pharmacy Fantasy — Complete Typography System | Pharmacy Fantasy — Complete Typography System | Inter (UI & Financial Tabular Numerals) · Noto Sans Bengali (বাংলা Product & Chemist Support) · Source Code Pro (Batch, HSN, GSTIN, Invoice … | Toggle Light / Dark | 1. Complete 12-Role Typography Scale
- **Button labels (sample):** Toggle Light / Dark
- **Field descriptors (sample):** text · text · text · text
- **Structure:** 0 form(s), 2 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 27,362 bytes.

### 567. `pharmacy_fantasy_component_library_board`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_component_library_board/code.html`
- **Document title:** Pharmacy Fantasy — Component Library Board
- **Headings:** Pharmacy Fantasy — Production Component Library · A. Application Shell, Headers & Role Navigation · B. Search, Filters, Data Tables, Mobile Record Cards & KPI Cards · New Bengal Medical Hall · C. Stepper, Timeline, SideDrawer, Dialogs, Feedback & File Upload · Stock Adjustment · Cancel Order ORD-WB-0842?
- **Opening content/context:** Pharmacy Fantasy — Component Library Board | Pharmacy Fantasy — Production Component Library | 24+ Reusable Modules | Token-driven UI primitives, feedback states, and pharmaceutical B2B domain components (Demo Data) | Switch to Dark Mode
- **Button labels (sample):** Switch to Dark Mode · EN / বাংলা · 4 · Back · Notifications · Menu · Today · Pickup · Route · Collect · Profile · Home
- **Field descriptors (sample):** Search SKU, batch, order # or chemist... · text · text · Select all · Select ORD-0842 · Select ORD-0841 · select
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 4 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 59,378 bytes.

### 568. `pharmacy_fantasy_desktop_application_shell_1440px`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_desktop_application_shell_1440px/code.html`
- **Document title:** Pharmacy Fantasy — Desktop Application Shell (1440px)
- **Headings:** Warehouse FEFO & Order Queue · Responsive Shell Adaptation Matrix · FEFO Allocation Preview · Notifications
- **Opening content/context:** Pharmacy Fantasy — Desktop Application Shell (1440px) | Pharmacy Fantasy | Kolkata Central Hub | Help & Support | Global search
- **Button labels (sample):** Collapse sidebar · Close navigation · Open navigation menu · EN / বাংলা · Toggle light or dark theme · 3 · AR Anirban Roy Warehouse Staff · Super Admin · Operations Admin · Warehouse Staff · Delivery Boy · Retail Shopkeeper
- **Field descriptors (sample):** Search medicine SKU, batch, order # or chemist...
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 2 section(s), 5 nav/aside element(s), 0 SVG/canvas element(s), 52,939 bytes.

### 569. `pharmacy_fantasy_drawer_modal_popup_library`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_drawer_modal_popup_library/code.html`
- **Document title:** Pharmacy Fantasy — Drawer, Modal & Popup Library
- **Headings:** Drawer, Modal & Popup Library (14 / 14 Surfaces) · 1. Drawers & Mobile Bottom Sheet (1–5) · ORD-9041 · Inward New Batch · Wellness Forever #08 · Bulk SKU & GST Slab Editor (100vw × 100vh) · TRP-704 • Stop #14
- **Opening content/context:** Pharmacy Fantasy — Drawer, Modal & Popup Library | Design System • Overlays & Transient Surfaces | Drawer, Modal & Popup Library (14 / 14 Surfaces) | Tokenized Semantic CSS overlay primitives for B2B pharmacy workflows—covering detail, full-screen, creation, and edit drawers, mobile bottom… | 14 Surfaces
- **Button labels (sample):** × · Print Picklist · Assign Driver · × · Cancel · Save Batch · × · Discard · Update Terms · Cancel · Publish Changes · Capture POD
- **Field descriptors (sample):** text · date · text · select · text · text · text · checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 72,202 bytes.

### 570. `pharmacy_fantasy_enterprise_data_table_library`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_enterprise_data_table_library/code.html`
- **Document title:** Pharmacy Fantasy — Enterprise Data Table Library
- **Headings:** Enterprise Data Table Library (20 Features • 11 Templates) · 1. Enterprise Table Workbench & Detail Drawer · 2. Table System States (Loading, Empty & Error) · 3. Domain Table Templates (11 / 11 Entities) · 1. Products · 2. Orders · 3. Batches
- **Opening content/context:** Pharmacy Fantasy — Enterprise Data Table Library | Component Kit • Part 4 of 4 | Enterprise Data Table Library (20 Features • 11 Templates) | Complete reusable Semantic CSS table architecture with search, quick & advanced filters, saved views, sorting, pagination, column visibility… | 20 Capabilities
- **Button labels (sample):** Advanced Filters (2) · Columns (7/9) · Import CSV · Export XLSX · Clear All · Assign Bin · Quarantine · Export Selected · ▾ · … · ▸ · …
- **Field descriptors (sample):** Search table · Warehouse filter · Select all rows · Select PF-B26-8841 · Select PF-B26-8902 · Select PF-B26-9014 · checkbox · checkbox · checkbox
- **Structure:** 0 form(s), 12 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 3 SVG/canvas element(s), 78,896 bytes.

### 571. `pharmacy_fantasy_form_component_library`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_form_component_library/code.html`
- **Document title:** Pharmacy Fantasy — Form Component Library
- **Headings:** Form Component Library (22 / 22 Controls) · 1. Universal 6-State Input Matrix · 1. Text & 2. Email Input · 3. Password & 4. Phone · 5. Number & 6. Currency · 7. Search & 8. Textarea · 9. Select & 10. Multi-select
- **Opening content/context:** Pharmacy Fantasy — Form Component Library | Component Kit • Part 3 of 4 | Form Component Library (22 / 22 Controls) | Tokenized Semantic CSS form controls for B2B pharmaceutical onboarding, GST billing, batch inwarding, and inventory workflows. Covers all 22… | 22 Controls • 6 States
- **Button labels (sample):** Toggle password visibility · Cancel · Save Draft · Approve & Inward Batch
- **Field descriptors (sample):** Enter GSTIN · text · text · text · text · text · accounts@pharmacy.in · password · tel · number
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 4 SVG/canvas element(s), 73,801 bytes.

### 572. `pharmacy_fantasy_foundation_components`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_foundation_components/code.html`
- **Document title:** Pharmacy Fantasy — Foundation Components
- **Headings:** Foundation Components (14 / 14 Primitives) · 1. Button · 2. Icon Button · 3. Link & 4. Badge · 5. Avatar & 6. Divider · 7. Tooltip & 8. Skeleton · 9. Spinner, 10. Progress & 11. Loading
- **Opening content/context:** Pharmacy Fantasy — Foundation Components | Component Kit • Part 1 of 4 | Foundation Components (14 / 14 Primitives) | Production-ready Semantic CSS primitives for Button, Icon Button, Link, Badge, Avatar, Divider, Tooltip, Skeleton, Spinner, Progress Bar, Lo… | 14 Components • Zero Tailwind
- **Button labels (sample):** Approve Order · Export CSV · View Audit · Reject KYC · Verify Batch · Small · 48dp Touch · Focus · Disabled · Loading · Filter small · Notifications default
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 8 section(s), 0 nav/aside element(s), 6 SVG/canvas element(s), 61,591 bytes.

### 573. `pharmacy_fantasy_global_navigation_information_architecture_map`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_global_navigation_information_architecture_map/code.html`
- **Document title:** Pharmacy Fantasy — Global Navigation & Information Architecture Map
- **Headings:** Pharmacy Fantasy — Global Navigation & Information Architecture Map · 1. Interactive Role-Scoped Navigation & Shell Architecture · Contextual Right Panel · 2. Complete Information Architecture Map (Public → Role Workspaces → Shared)
- **Opening content/context:** Pharmacy Fantasy — Global Navigation & Information Architecture Map | Pharmacy Fantasy — Global Navigation & Information Architecture Map | 7 isolated route namespaces · Role-scoped menus · Nested groups · Breadcrumbs · Warehouse selector · Contextual right panel | 336 Defined Routes | Strict RBAC Isolation
- **Button labels (sample):** Theme
- **Field descriptors (sample):** search
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 38,386 bytes.

### 574. `pharmacy_fantasy_graphql_api_explorer_demo_mode`
- **Family:** QA / Prototype / Domain
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_graphql_api_explorer_demo_mode/code.html`
- **Document title:** Pharmacy Fantasy — GraphQL API Explorer (Demo Mode)
- **Headings:** GraphQL API Explorer · Operation Detail
- **Opening content/context:** Pharmacy Fantasy — GraphQL API Explorer (Demo Mode) | PF | GraphQL API Explorer | DEMO MODE (Simulated) | Endpoint: POST /graphql
- **Button labels (sample):** ▶ Simulate Request (Demo) · Simulate Error · Dark Mode · All · Query · Mutation · Sub · Open Operation Detail → · Response · Variables · Headers · Input/Return Schema
- **Field descriptors (sample):** Search operations... · textarea
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 32,260 bytes.

### 575. `pharmacy_fantasy_iconography_visual_assets`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_iconography_visual_assets/code.html`
- **Document title:** Pharmacy Fantasy — Iconography & Visual Asset System
- **Headings:** Iconography & Clinical Illustration System · 1. Lucide-Style SVG Icon Categories (15 / 15) · 2. Tokenized State Illustrations (7 / 7) · 1. Empty State · 2. Onboarding · 3. No Search Results · 4. Verification Pending
- **Opening content/context:** Pharmacy Fantasy — Iconography & Visual Asset System | Design System • Visual Assets | Iconography & Clinical Illustration System | Unified Lucide-style 24px vector icon library across 15 domain categories and 7 semantic SVG state illustrations. All icons inherit | currentColor
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 52 SVG/canvas element(s), 79,956 bytes.

### 576. `pharmacy_fantasy_light_dark_theme_system`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_light_dark_theme_system/code.html`
- **Document title:** Pharmacy Fantasy — Light & Dark Theme + 10-State System
- **Headings:** Light & Dark Theme + 10-State Component Matrix · 1. Complete 10-State Component Matrix · Light Theme — Clinical Daylight · Dark Theme — Night Shift Warehouse
- **Opening content/context:** Pharmacy Fantasy — Light & Dark Theme + 10-State System | Design System • Theme Architecture | Light & Dark Theme + 10-State Component Matrix | Every Pharmacy Fantasy component resolves purely through CSS custom properties in | styles/tokens.css
- **Button labels (sample):** Light Theme · Dark Theme · Approve Order · Approve Order · Approve Order · Focus Ring · Pressed Action · Batch #B-409 · Dispatch Locked · Reject Claim · KYC Verified · Syncing...
- **Field descriptors (sample):** Light default input · Dark default input · Hover input · Focus input · Disabled input · Error input · Success input · text · text · text
- **Structure:** 0 form(s), 2 table(s), 2 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 80,502 bytes.

### 577. `pharmacy_fantasy_master_database_catalogue`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_master_database_catalogue/code.html`
- **Document title:** Pharmacy Fantasy — Master Database Catalogue
- **Headings:** Pharmacy Fantasy — Master Database Catalogue · users
- **Opening content/context:** Pharmacy Fantasy — Master Database Catalogue | Pharmacy Fantasy — Master Database Catalogue | PostgreSQL 16 · SQLAlchemy Async | 15 domains · Documented baseline separated from Proposed additions · Complete column, constraint, index, API & screen traceability + Sample … | Total Tables
- **Button labels (sample):** Toggle theme
- **Field descriptors (sample):** Search database catalogue · Filter by domain · Filter by implementation status · Filter by owning role
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 1 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 60,541 bytes.

### 578. `pharmacy_fantasy_master_design_kit_overview`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_master_design_kit_overview/code.html`
- **Document title:** Pharmacy Fantasy — Master Design Kit Overview
- **Headings:** Pharmacy Fantasy — Master Design Kit · 1. Emerald & Slate Color Tokens (Light & Dark) · 2. Typography, Tabular INR & 4px Spatial System · Core Component Primitives (Zero Tailwind) · 3. Unified Visual Language Across All 6 Application Surfaces · 1. Public Website · 2. Super Admin
- **Opening content/context:** Pharmacy Fantasy — Master Design Kit Overview | Official Brand & Design Foundation | Pharmacy Fantasy — Master Design Kit | Unified Semantic CSS & CSS Custom Properties visual language for B2B pharmaceutical wholesale distribution across West Bengal—engineered for… | Professional
- **Button labels (sample):** Toggle Dark Mode · Allocate FEFO · Export Ledger · Quarantine Batch · Cancel
- **Field descriptors (sample):** text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 30,902 bytes.

### 579. `pharmacy_fantasy_master_graphql_api_catalogue`
- **Family:** QA / Prototype / Domain
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_master_graphql_api_catalogue/code.html`
- **Document title:** Pharmacy Fantasy — Master GraphQL API Catalogue
- **Headings:** Master GraphQL API Catalogue · Operation
- **Opening content/context:** Pharmacy Fantasy — Master GraphQL API Catalogue | PF | Master GraphQL API Catalogue | POST /graphql · Strawberry | Complete 28-domain API directory mapping Queries, Mutations & Subscriptions to PostgreSQL tables, roles, routes & screens
- **Button labels (sample):** Dark Mode · Show All · Esc
- **Field descriptors (sample):** Search operation, table, route, screen... · select · select · select
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 39,948 bytes.

### 580. `pharmacy_fantasy_master_system_architecture`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_master_system_architecture/code.html`
- **Document title:** Pharmacy Fantasy — Master System Architecture
- **Headings:** Pharmacy Fantasy — Master System Architecture · Layered System Architecture Diagram · GraphQL API (POST /graphql) · Application Surface Boundaries & Contracts · Public Website · Super Admin Web · Operations Admin Web
- **Opening content/context:** Pharmacy Fantasy — Master System Architecture | Pharmacy Fantasy — Master System Architecture | 5 Roles · 6 Surfaces · POST /graphql | End-to-end blueprint connecting Next.js / Apollo Client & Android Delivery to FastAPI, Strawberry GraphQL, SQLAlchemy Async, PostgreSQL, Red… | Bearer JWT + RBAC
- **Button labels (sample):** Toggle theme · Connected Architecture · Frontend Surfaces (6) · Backend & GraphQL · Database & Models · Infrastructure & Workers · Public Web / · /login · Super Admin SUPER_ADMIN · Ops Admin ADMIN · Warehouse WAREHOUSE · Shopkeeper PWA SHOPKEEPER · Delivery Android DELIVERY
- **Structure:** 0 form(s), 2 table(s), 0 dialog semantics, 5 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 62,298 bytes.

### 581. `pharmacy_fantasy_multi_user_business_workflow_hub`
- **Family:** QA / Prototype / Domain
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_multi_user_business_workflow_hub/code.html`
- **Document title:** Pharmacy Fantasy — Multi-User Business Workflow Hub
- **Headings:** Pharmacy Fantasy — Multi-User Business Workflow Hub
- **Opening content/context:** Pharmacy Fantasy — Multi-User Business Workflow Hub | 12 End-to-End Workflows | Permission-Aware Transitions | Pharmacy Fantasy — Multi-User Business Workflow Hub | Interactive prototype transitions linking Retail Chemist, Operations Admin, Warehouse Manager, Delivery Boy, and Super Admin with consistent…
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 29,132 bytes.

### 582. `pharmacy_fantasy_navigation_architecture`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_navigation_architecture/code.html`
- **Document title:** Pharmacy Fantasy — Navigation & Information Architecture
- **Headings:** Navigation System & Role-Scoped IA Trees · 1. Core Navigation Primitives (12 / 12) · 1. Left Sidebar & 5. Nested Nav 256px · 2. Top Nav, 3. Breadcrumbs & 12. Back 64px · 4. Tabs & 6. Bottom Nav PWA · 7. Context Menu z-80 · 8. Workspace & 9. Warehouse Switcher Scoped
- **Opening content/context:** Pharmacy Fantasy — Navigation & Information Architecture | Information Architecture • RBAC Navigation | Navigation System & Role-Scoped IA Trees | Complete specification for all 12 navigation primitives and 6 role-isolated navigation trees. Routes are filtered on the server and Apollo s… | 12 Primitives • 6 Role Trees
- **Button labels (sample):** ← Back
- **Field descriptors (sample):** select · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 66,522 bytes.

### 583. `pharmacy_fantasy_navigation_components`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_navigation_components/code.html`
- **Document title:** Pharmacy Fantasy — Navigation Components
- **Headings:** Navigation Components (15 / 15 Primitives) · 1–3. Sidebar, Group & Item · 4. Topbar & 5. Breadcrumb · 6. Tabs & 7. Pagination · 8. Bottom Navigation · 9. Stepper (Partner KYC & Order Flow) · 10. Dropdown & 11. Context Menu
- **Opening content/context:** Pharmacy Fantasy — Navigation Components | Navigation Components (15 / 15 Primitives) | 15 Components • Zero Emoji | Component Kit • Part 2 of 4 | Tokenized navigation building blocks: Sidebar, Sidebar Group, Sidebar Item, Topbar, Breadcrumb, Tabs, Pagination, Bottom Navigation, Stepper…
- **Button labels (sample):** Switch to Dark Mode · All Batches · Near Expiry (18) · Quarantined · Previous page · 1 · 2 · 3 · Next page
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 8 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 35,483 bytes.

### 584. `pharmacy_fantasy_page_template_state_library`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_page_template_state_library/code.html`
- **Document title:** Pharmacy Fantasy — Page Template & State Library
- **Headings:** Page Template & State Library (20 Templates • 10 States) · 1. Reusable Page Templates (20 / 20 Blueprints) · 2. Standard System & Workflow States (10 / 10 States) · 3. Final Component Index & Template Index · Component Library Index · Page Template & Shell Index
- **Opening content/context:** Pharmacy Fantasy — Page Template & State Library | Page Template & State Library (20 Templates • 10 States) | 20 Page Templates | 10 Standard States | Reusable page blueprints across all 6 Pharmacy Fantasy shells, 10 standardized system & workflow states, and the complete Component & Templa…
- **Button labels (sample):** Switch to Dark Mode · Reset Filters · Retry · Continue · Request Access · Retry Sync · Re-upload · Sign In Again
- **Structure:** 0 form(s), 2 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 56,999 bytes.

### 585. `pharmacy_fantasy_pharmaceutical_domain_components`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_pharmaceutical_domain_components/code.html`
- **Document title:** Pharmacy Fantasy — Pharmaceutical Domain Components
- **Headings:** Pharmaceutical Domain Components (46 / 46 Primitives) · 1. Product Components (12 / 12 Primitives) · Medicine Identity · Pricing & Tax Metadata · Trade Scheme & Availability · 2. Inventory & FEFO Components (10 / 10 Primitives) · Batch & Dates
- **Opening content/context:** Pharmacy Fantasy — Pharmaceutical Domain Components | Domain Kit • Medicine & Distribution | Pharmaceutical Domain Components (46 / 46 Primitives) | Reusable B2B pharmaceutical primitives across Product (12), Inventory & FEFO (10), Order Fulfillment (7), GST Finance & Credit (8), and Last… | 5 Domain Modules
- **Button labels (sample):** Reschedule Stop
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 5 section(s), 0 nav/aside element(s), 2 SVG/canvas element(s), 68,935 bytes.

### 586. `pharmacy_fantasy_responsive_design_system`
- **Family:** Design System / Direction
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_responsive_design_system/code.html`
- **Document title:** Pharmacy Fantasy — Responsive Design System (360px–1920px)
- **Headings:** Responsive Design System (360px – 1920px) · 1. Complete 9-Breakpoint Layout Specification · 2. Adaptive Shell Architecture (Not Shrunk Desktop) · 3. Component-Level Responsive Rules (All 13 Required Patterns) · 1. Desktop Sidebar ≥1280px · 2. Collapsed Sidebar 768–1279px · 3. Mobile Drawer Nav <768px
- **Opening content/context:** Pharmacy Fantasy — Responsive Design System (360px–1920px) | Design System • Adaptive Architecture | Responsive Design System (360px – 1920px) | True layout adaptation across all 9 target viewports and 6 Pharmacy Fantasy surfaces. Tables convert to thumb-zone cards, sidebars collapse … | 9 Viewports • 13 Rules
- **Button labels (sample):** Export · + Order · Assign Route · + Order · Filter · Dispatch Crate (48dp) · Checkout
- **Structure:** 0 form(s), 3 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 77,703 bytes.

### 587. `pharmacy_fantasy_route_to_api_registry`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_route_to_api_registry/code.html`
- **Document title:** Pharmacy Fantasy — Route to API Registry
- **Headings:** Route-to-API Registry · /route
- **Opening content/context:** Pharmacy Fantasy — Route to API Registry | PF | Route-to-API Registry | 7 Route Surfaces • 12 Fields | Approved Pharmacy Fantasy route hierarchy with APIs, tables, permissions, parent/child nav, direct-link & mobile support
- **Button labels (sample):** Dark Mode · Total Routes 0 · Orphan Routes 0 · Duplicate Routes 0 · Screens w/ No API 0 · Reset · Close (Esc)
- **Field descriptors (sample):** e.g. /oa/orders, SA-01, listOrders, batches, orders:rea… · select · select · select · select
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 38,584 bytes.

### 588. `pharmacy_fantasy_screen_to_api_traceability_dashboard`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_screen_to_api_traceability_dashboard/code.html`
- **Document title:** Pharmacy Fantasy — Screen to API Traceability Dashboard
- **Headings:** Screen-to-API Traceability · Screens Directory
- **Opening content/context:** Pharmacy Fantasy — Screen to API Traceability Dashboard | PF | Screen-to-API Traceability | Bidirectional Screen ↔ API Map | Routes, surfaces, roles, components, Query/Mutation/Subscription bindings, 4 UI states, data tables & permissions
- **Button labels (sample):** By Screen (Screen → APIs) · By API (API → Screens) · Dark Mode · Reset
- **Field descriptors (sample):** e.g. OA-02, /oa/orders, placeOrder, batches, orders:app… · select · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 41,078 bytes.

### 589. `pharmacy_fantasy_shared_interaction_component_library`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_shared_interaction_component_library/code.html`
- **Document title:** Pharmacy Fantasy — Shared Interaction Component Library
- **Headings:** Pharmacy Fantasy — Shared Interaction Component Library
- **Opening content/context:** Pharmacy Fantasy — Shared Interaction Component Library | 51 Prototypes · 10 Domains | Shared Design System | Pharmacy Fantasy — Shared Interaction Component Library | Reusable modals, drawers, inline forms, and confirmation prototypes across Auth, Users, Verification, Products, Inventory, Procurement, Orde…
- **Button labels (sample):** Default · Validation · Loading · Success · Failure
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 32,915 bytes.

### 590. `pharmacy_fantasy_spacing_grid_layout_tokens`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_spacing_grid_layout_tokens/code.html`
- **Document title:** Pharmacy Fantasy — Spacing, Grid & Layout Tokens
- **Headings:** Pharmacy Fantasy — Spacing, Grid & Layout Tokens · 1. 4px Base Spacing Scale · 2. Shell, Container, Sidebar & Card Dimensions · 3. Responsive Grid Columns (12 Desktop · 8 Tablet · 4 Mobile) & 7 Breakpoints · 4. Border Radii · 5. Shadows & Elevation · 6. Z-Index & Transitions
- **Opening content/context:** Pharmacy Fantasy — Spacing, Grid & Layout Tokens | Pharmacy Fantasy — Spacing, Grid & Layout Tokens | 4px spatial scale, padding/margin/gap conventions, container & sidebar dimensions, 12/8/4-col grids, radii, elevation, z-index, motion & 7 b… | Toggle Light / Dark | 1. 4px Base Spacing Scale
- **Button labels (sample):** Toggle Light / Dark
- **Structure:** 0 form(s), 3 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 24,080 bytes.

### 591. `pharmacy_fantasy_table_detail_data_explorer`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_table_detail_data_explorer/code.html`
- **Document title:** Pharmacy Fantasy — Table Detail & Data Explorer
- **Headings:** Table Detail & Data Explorer · Record Detail · Create Record · Import CSV & Schema Validation
- **Opening content/context:** Pharmacy Fantasy — Table Detail & Data Explorer | PF | Table Detail & Data Explorer | PostgreSQL + SQLAlchemy Async | Reusable schema inspector, GraphQL operation map, and server-paginated synthetic data explorer
- **Button labels (sample):** Dark Mode · 1. Overview · 2. Columns · 3. Data rows · 4. Relationships · 5. API operations · 6. Connected screens · 7. Constraints and indexes · 8. Audit history · Esc · Formatted · JSON Preview
- **Field descriptors (sample):** select · file · Paste CSV rows with header line...
- **Structure:** 1 form(s), 0 table(s), 3 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 115,400 bytes.

### 592. `pharmacy_fantasy_table_to_api_to_screen_mapping_matrix`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_table_to_api_to_screen_mapping_matrix/code.html`
- **Document title:** Pharmacy Fantasy — Table to API to Screen Mapping Matrix
- **Headings:** Table → API → Screen Mapping Matrix · table_name
- **Opening content/context:** Pharmacy Fantasy — Table to API to Screen Mapping Matrix | PF | Table → API → Screen Mapping Matrix | End-to-End Lineage | Master relational trace:
- **Button labels (sample):** Visual Relationship Matrix · Searchable Data Grid (12 Fields) · Dark Mode · Reset Filters · Close (Esc)
- **Field descriptors (sample):** Search table, PK/FK, API operation, service, route, scr… · select · select · select · select · select · select · select
- **Structure:** 0 form(s), 1 table(s), 1 dialog semantics, 4 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 54,793 bytes.

### 593. `pharmacy_fantasy_wcag_2.1_aa_accessibility_usability_audit`
- **Family:** Design System / QA
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pharmacy_fantasy_wcag_2.1_aa_accessibility_usability_audit/code.html`
- **Document title:** Accessibility & Interaction Audit — Pharmacy Fantasy
- **Headings:** Accessibility & Interaction Audit
- **Opening content/context:** Accessibility & Interaction Audit — Pharmacy Fantasy | WCAG 2.1 AA Verified | 0 Dead Links / Controls | Accessibility & Interaction Audit | Verified across all 13 accessibility and interaction dimensions with global focus-visible and prefers-reduced-motion support.
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 55,303 bytes.

### 594. `proc_01..10_supplier_procurement_domain_suite_7_tables`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/proc_01..10_supplier_procurement_domain_suite_7_tables/code.html`
- **Document title:** Pharmacy Fantasy — Supplier & Procurement Domain Suite
- **Headings:** Supplier Directory
- **Opening content/context:** Pharmacy Fantasy — Supplier & Procurement Domain Suite | PF | Procurement | 7 Tables • 10 Screens | Internal Ops Only
- **Button labels (sample):** Dark Mode
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 27,220 bytes.

### 595. `procurement_to_inventory_api_flow`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/procurement_to_inventory_api_flow/code.html`
- **Document title:** FLOW-02 — Procurement to Inventory API Flow | Pharmacy Fantasy
- **Headings:** Procurement to Inventory API Flow · Database Tables & Transactional Writes · Live Linked Procurement State
- **Opening content/context:** FLOW-02 — Procurement to Inventory API Flow | Pharmacy Fantasy | PO | Procurement to Inventory API Flow | recordPurchaseEntry DOCUMENTED | 5 PROPOSED
- **Button labels (sample):** Reset · Execute Step 2
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 7 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 30,903 bytes.

### 596. `pub_01_landing_page`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_01_landing_page/code.html`
- **Document title:** PUB-01 Landing Page — Pharmacy Fantasy
- **Headings:** Digital medicine wholesale built for licensed retail pharmacies. · Verified Batch Traceability · Tracked Last-Mile Delivery · Flexible Pharmacy Credit · Medicine Catalog Preview · Augmentin 625 Duo · Pan-D Capsule SR
- **Opening content/context:** PUB-01 Landing Page — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 2 SVG/canvas element(s), 68,415 bytes.

### 597. `pub_02_about_pharmacy_fantasy`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_02_about_pharmacy_fantasy/code.html`
- **Document title:** PUB-02 About Pharmacy Fantasy — Pharmacy Fantasy
- **Headings:** Building India’s compliant digital backbone for pharmaceutical wholesale. · Why We Built Pharmacy Fantasy · KYC-Gated Network · Multi-Branch Warehousing · Governance & Quality Standards · Ready to streamline your pharmacy procurement?
- **Opening content/context:** PUB-02 About Pharmacy Fantasy — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 20,569 bytes.

### 598. `pub_03_how_ordering_works`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_03_how_ordering_works/code.html`
- **Document title:** PUB-03 How Ordering Works — Pharmacy Fantasy
- **Headings:** From KYC verification to FEFO doorstep delivery in four structured stages. · 1. Pharmacy KYC & Credit · 2. 24/7 Trade Ordering · 3. FEFO Pick & GST Billing · 4. Tracked Delivery & POD · Connected Operations Ecosystem
- **Opening content/context:** PUB-03 How Ordering Works — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 20,106 bytes.

### 599. `pub_04_public_products_catalogue`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_04_public_products_catalogue/code.html`
- **Document title:** PUB-04 Public Products Catalogue — Pharmacy Fantasy
- **Headings:** Public Pharmaceutical Catalogue · Augmed 625 Duo Tablet · Glycomet-GP 1 SR Tablet · Basalog 100 IU/ml Cartridge · Bro-Zedex LS Oral Syrup · Pantocid D SR Capsule · Telma 40 Tablet
- **Opening content/context:** PUB-04 Public Products Catalogue — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Field descriptors (sample):** e.g. Amoxicillin, Metformin, Insulin... · select · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 28,894 bytes.

### 600. `pub_05_public_product_detail`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_05_public_product_detail/code.html`
- **Document title:** PUB-05 Public Product Detail — Pharmacy Fantasy
- **Headings:** Augmed 625 Duo Tablet · Protected B2B Wholesale Purchasing
- **Opening content/context:** PUB-05 Public Product Detail — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 19,195 bytes.

### 601. `pub_06_product_categories`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_06_product_categories/code.html`
- **Document title:** PUB-06 Product Categories — Pharmacy Fantasy
- **Headings:** Pharmaceutical Product Categories · Tablets & Capsules · Syrups & Suspensions · Injections & Cold Chain · Surgical & Consumables · Ayurvedic & OTC Wellness · Chronic & Specialty Care
- **Opening content/context:** PUB-06 Product Categories — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Field descriptors (sample):** Search tablets, cold chain, surgical... · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 24,739 bytes.

### 602. `pub_07_category_detail`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_07_category_detail/code.html`
- **Document title:** PUB-07 Category Detail — Pharmacy Fantasy
- **Headings:** Tablets & Capsules · Augmed 625 Duo Tablet · Pantocid D SR Capsule · Dolo 650 Tablet
- **Opening content/context:** PUB-07 Category Detail — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Field descriptors (sample):** Search brand or molecule... · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 20,828 bytes.

### 603. `pub_08_pharmaceutical_brands`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_08_pharmaceutical_brands/code.html`
- **Document title:** PUB-08 Pharmaceutical Brands — Pharmacy Fantasy
- **Headings:** Pharmaceutical Brands · Cipla · Sun Pharma · Dr. Reddy's · Lupin · Mankind Pharma · Alkem Laboratories
- **Opening content/context:** PUB-08 Pharmaceutical Brands — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Field descriptors (sample):** Search Cipla, Sun Pharma, Lupin... · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 21,172 bytes.

### 604. `pub_09_brand_detail`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_09_brand_detail/code.html`
- **Document title:** PUB-09 Brand Detail — Pharmacy Fantasy
- **Headings:** Cipla — Public SKU Directory · Augmed 625 Duo Tablet · Telma 40 Tablet · Asthalin 100mcg Inhaler
- **Opening content/context:** PUB-09 Brand Detail — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 17,728 bytes.

### 605. `pub_10_manufacturers`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_10_manufacturers/code.html`
- **Document title:** PUB-10 Manufacturers — Pharmacy Fantasy
- **Headings:** Pharmaceutical Manufacturers · Cipla Limited · Sun Pharmaceutical Industries · Dr. Reddy's Laboratories · Lupin Limited · Torrent Pharmaceuticals · Abbott India
- **Opening content/context:** PUB-10 Manufacturers — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 16,035 bytes.

### 606. `pub_11_manufacturer_detail`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_11_manufacturer_detail/code.html`
- **Document title:** PUB-11 Manufacturer Detail — Pharmacy Fantasy
- **Headings:** Cipla Limited · Augmed 625 Duo Tablet · Telma 40 Tablet · Montair LC Tablet
- **Opening content/context:** PUB-11 Manufacturer Detail — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 14,653 bytes.

### 607. `pub_12_for_retail_pharmacies`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_12_for_retail_pharmacies/code.html`
- **Document title:** PUB-12 For Retail Pharmacies — Pharmacy Fantasy
- **Headings:** Built for retail chemists who need 24/7 wholesale reliability. · Mobile-First Chemist PWA · Credit & Live Ledger · FEFO Shelf-Life Guarantee · 1-Click GST Invoices
- **Opening content/context:** PUB-12 For Retail Pharmacies — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 15,545 bytes.

### 608. `pub_13_for_distributors_stockists`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_13_for_distributors_stockists/code.html`
- **Document title:** PUB-13 For Distributors & Stockists — Pharmacy Fantasy
- **Headings:** Supply verified retail chemists through our managed procurement desk. · Managed Supplier Workflows · Predictable Offtake · GST & Settlement Clarity
- **Opening content/context:** PUB-13 For Distributors & Stockists — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 15,022 bytes.

### 609. `pub_14_delivery_tracking`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_14_delivery_tracking/code.html`
- **Document title:** PUB-14 Delivery & Tracking — Pharmacy Fantasy
- **Headings:** Cold-chain & doorstep pharmaceutical delivery with digital POD. · 2°C–8°C Cold-Chain Boxes · Live Milestone Tracking · Signature & Stamp POD
- **Opening content/context:** PUB-14 Delivery & Tracking — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 15,371 bytes.

### 610. `pub_15_become_a_partner`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_15_become_a_partner/code.html`
- **Document title:** PUB-15 Become a Partner — Pharmacy Fantasy
- **Headings:** Partner with Pharmacy Fantasy · Retail Pharmacy? · Supplier & Stockist Onboarding · Partnership Application
- **Opening content/context:** PUB-15 Become a Partner — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu · Submit Partner Application
- **Field descriptors (sample):** e.g. Eastern Medico Distributors · select · 9830012345 · e.g. Kolkata, West Bengal · List major divisions, GSTIN status, or warehouse covera…
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 17,456 bytes.

### 611. `pub_16_contact_enquiry`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_16_contact_enquiry/code.html`
- **Document title:** PUB-16 Contact & Enquiry — Pharmacy Fantasy
- **Headings:** Contact & Wholesale Enquiry · Operations & Onboarding Desk · Send an Enquiry
- **Opening content/context:** PUB-16 Contact & Enquiry — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu · Send Enquiry
- **Field descriptors (sample):** e.g. Banerjee Medical Hall · 9830012345 · chemist@example.in · Tell us about your pharmacy location, KYC status, or wh…
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 17,274 bytes.

### 612. `pub_17_public_support`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_17_public_support/code.html`
- **Document title:** PUB-17 Public Support — Pharmacy Fantasy
- **Headings:** Public Support & Help Resources · Frequently Asked Questions · General & Onboarding Enquiry · Partner Help Centre
- **Opening content/context:** PUB-17 Public Support — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 14,204 bytes.

### 613. `pub_18_frequently_asked_questions`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_18_frequently_asked_questions/code.html`
- **Document title:** PUB-18 Frequently Asked Questions — Pharmacy Fantasy
- **Headings:** Frequently Asked Questions
- **Opening content/context:** PUB-18 Frequently Asked Questions — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu · All · Onboarding & KYC · Ordering & Pricing · Delivery & Returns
- **Field descriptors (sample):** Search questions (e.g. Drug License, FEFO, GST, credit)…
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 17,161 bytes.

### 614. `pub_19_privacy_policy`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_19_privacy_policy/code.html`
- **Document title:** PUB-19 Privacy Policy — Pharmacy Fantasy
- **Headings:** Privacy Policy · 1. Information We Collect · 2. Data Protection & Access Controls · 3. Contact for Privacy Requests
- **Opening content/context:** PUB-19 Privacy Policy — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,665 bytes.

### 615. `pub_20_terms_conditions`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_20_terms_conditions/code.html`
- **Document title:** PUB-20 Terms & Conditions — Pharmacy Fantasy
- **Headings:** Terms & Conditions · 1. B2B Eligibility & Drug License Compliance · 2. Wholesale Pricing, Credit & Invoicing · 3. Related Policies
- **Opening content/context:** PUB-20 Terms & Conditions — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,666 bytes.

### 616. `pub_21_refund_return_policy`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_21_refund_return_policy/code.html`
- **Document title:** PUB-21 Refund & Return Policy — Pharmacy Fantasy
- **Headings:** Refund & Return Policy · 1. Eligible Returns & Credit Notes · 2. Cold-Chain Non-Returnable Items
- **Opening content/context:** PUB-21 Refund & Return Policy — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,202 bytes.

### 617. `pub_22_shipping_cold_chain_policy`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_22_shipping_cold_chain_policy/code.html`
- **Document title:** PUB-22 Shipping & Cold-Chain Policy — Pharmacy Fantasy
- **Headings:** Shipping & Cold-Chain Policy · 1. Dispatch Cut-Offs & Regional Routes · 2. Cold-Chain & Proof of Delivery
- **Opening content/context:** PUB-22 Shipping & Cold-Chain Policy — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Toggle menu
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 13,180 bytes.

### 618. `pub_23_404_page_not_found`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_23_404_page_not_found/code.html`
- **Document title:** PUB-23 404 Page Not Found — Pharmacy Fantasy
- **Headings:** Page Not Found
- **Opening content/context:** PUB-23 404 Page Not Found — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Login | Register Your Pharmacy
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,418 bytes.

### 619. `pub_24_500_server_error`
- **Family:** Public Website
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/pub_24_500_server_error/code.html`
- **Document title:** PUB-24 500 Server Error — Pharmacy Fantasy
- **Headings:** Something Went Wrong
- **Opening content/context:** PUB-24 500 Server Error — Pharmacy Fantasy | Pharmacy Fantasy | B2B Pharma Distribution | Login | Register Your Pharmacy
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,449 bytes.

### 620. `public_website_22_routes_desktop`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/public_website_22_routes_desktop/code.html`
- **Document title:** Pharmacy Fantasy — Public Website (22 Routes)
- **Opening content/context:** Pharmacy Fantasy — Public Website (22 Routes) | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Products · Categories · Brands · Manufacturers · For Pharmacies · Delivery · Partner KYC · Menu · Products · Categories · Brands · Manufacturers
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 1 SVG/canvas element(s), 85,358 bytes.

### 621. `public_website_22_routes_mobile`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/public_website_22_routes_mobile/code.html`
- **Document title:** Pharmacy Fantasy — Public Website (22 Routes)
- **Opening content/context:** Pharmacy Fantasy — Public Website (22 Routes) | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Products · Categories · Brands · Manufacturers · For Pharmacies · Delivery · Partner KYC · Menu · Products · Categories · Brands · Manufacturers
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 1 SVG/canvas element(s), 85,356 bytes.

### 622. `public_website_22_routes_tablet`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/public_website_22_routes_tablet/code.html`
- **Document title:** Pharmacy Fantasy — Public Website (22 Routes)
- **Opening content/context:** Pharmacy Fantasy — Public Website (22 Routes) | Pharmacy Fantasy | B2B Pharma Distribution | Products | Categories
- **Button labels (sample):** Products · Categories · Brands · Manufacturers · For Pharmacies · Delivery · Partner KYC · Menu · Products · Categories · Brands · Manufacturers
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 1 SVG/canvas element(s), 85,358 bytes.

### 623. `qa_01_complete_screen_coverage_checklist`
- **Family:** QA / Prototype / Domain
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/qa_01_complete_screen_coverage_checklist/code.html`
- **Document title:** QA-01 Complete Screen Coverage Checklist — Pharmacy Fantasy
- **Headings:** Pharmacy Fantasy — Complete Screen Coverage Checklist · V1 Pages, Routes & Screens Todo Checklist · Final Handoff Verification (1–12) · Known Gaps & Non-Production Caveats
- **Opening content/context:** QA-01 Complete Screen Coverage Checklist — Pharmacy Fantasy | Pharmacy Fantasy — Complete Screen Coverage Checklist | QA-01 · Inventory & Handoff Verification across 8 Screen Sections (753 Screens) | QA-02 Index | Theme
- **Button labels (sample):** Theme · Check All Built · Reset to Built
- **Field descriptors (sample):** Search screen ID or name... · Search route, page title, or screen...
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 4 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 138,174 bytes.

### 624. `qa_02_canvas_items_index_tracker`
- **Family:** QA / Prototype / Domain
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/qa_02_canvas_items_index_tracker/code.html`
- **Document title:** QA-02 Canvas Items Index — Pharmacy Fantasy
- **Headings:** QA-02 Canvas Items Index · Canvas Section Index
- **Opening content/context:** QA-02 Canvas Items Index — Pharmacy Fantasy | QA-02 Canvas Items Index | 911 live canvas items registry across 12 vertical section columns | QA-01 Checklist | Total Canvas Items
- **Button labels (sample):** Toggle theme · Show All (911) · 01 · Design UI/UX Kit 29 · 02 · Docs & References 26 · 03 · Architecture, API & QA Boards 65 · 04 · Public / Guest 51 · 05 · Guest / Chemist (Auth & Onboarding) 27 · 06 · Shared Account, Support & System 40 · 07 · Super Admin 148 · 08 · Operations Admin 112 · 09 · Warehouse Operator 132 · 10 · Shopkeeper (Chemist) 168
- **Field descriptors (sample):** Search canvas items · Filter by node type · Filter by device or variant
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 4 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 283,881 bytes.

### 625. `rel_01_end_to_end_relational_data_scenarios_scenarios_a_l`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/rel_01_end_to_end_relational_data_scenarios_scenarios_a_l/code.html`
- **Document title:** REL-01 — End-to-End Relational Data Scenarios | Pharmacy Fantasy
- **Headings:** Chemist Onboarding
- **Opening content/context:** REL-01 — End-to-End Relational Data Scenarios | Pharmacy Fantasy | REL | Relational Scenarios | 12 End-to-End Flows (A–L) | Single Source of Truth
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 29,779 bytes.

### 626. `responsive_screen_audit_360px_to_1920px`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/responsive_screen_audit_360px_to_1920px/code.html`
- **Document title:** Responsive Screen Audit (360px–1920px) — Pharmacy Fantasy
- **Headings:** Responsive Screen Audit (360px–1920px)
- **Opening content/context:** Responsive Screen Audit (360px–1920px) — Pharmacy Fantasy | 0 Rendered Errors | 9 Breakpoints Audited | Responsive Screen Audit (360px–1920px) | Automated headless-browser audit across overflow, navigation, tables, cards, forms, drawers, modals, charts, text wrapping, sticky actions, …
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 57,172 bytes.

### 627. `responsive_variant_1024px_small_laptop`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/responsive_variant_1024px_small_laptop/code.html`
- **Document title:** Responsive Variant 1024px — Pharmacy Fantasy
- **Headings:** Order Management (1024px) · Quick Order Entry (2-Column) · Wholesale Orders
- **Opening content/context:** Responsive Variant 1024px — Pharmacy Fantasy | Pharmacy Fantasy | Dashboard | Order Management | Chemists
- **Button labels (sample):** + New Wholesale Order · Approve
- **Field descriptors (sample):** Chemist · Medicine
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 14,061 bytes.

### 628. `responsive_variant_1280px_laptop`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/responsive_variant_1280px_laptop/code.html`
- **Document title:** Responsive Variant 1280px — Pharmacy Fantasy
- **Headings:** Order Management (1280px Laptop) · Quick Order Entry (3-Column) · Wholesale Orders
- **Opening content/context:** Responsive Variant 1280px — Pharmacy Fantasy | Pharmacy Fantasy | Operations Admin | Dashboard | Order Management
- **Button labels (sample):** + New Wholesale Order · Add to Order · Approve
- **Field descriptors (sample):** Chemist · Medicine
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 14,479 bytes.

### 629. `responsive_variant_1440px_desktop`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/responsive_variant_1440px_desktop/code.html`
- **Document title:** Responsive Variant 1440px — Pharmacy Fantasy
- **Headings:** Order Management (1440px Desktop) · Wholesale Orders · Quick Order Entry
- **Opening content/context:** Responsive Variant 1440px — Pharmacy Fantasy | Pharmacy Fantasy | Kolkata Central Hub | Dashboard | Order Management
- **Button labels (sample):** + New Wholesale Order · Approve · Create Order
- **Field descriptors (sample):** Chemist · Medicine
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 14,384 bytes.

### 630. `responsive_variant_1920px_large_desktop_centered`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/responsive_variant_1920px_large_desktop_centered/code.html`
- **Document title:** Responsive Variant 1920px — Pharmacy Fantasy
- **Headings:** Order Management (1920px · Centered Workspace) · Wholesale Orders · Quick Order Entry
- **Opening content/context:** Responsive Variant 1920px — Pharmacy Fantasy | Pharmacy Fantasy | Centered 1440px Workspace | Dashboard | Order Management
- **Button labels (sample):** + New Wholesale Order · Approve · Create Order
- **Field descriptors (sample):** Chemist · Medicine
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 4 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 14,734 bytes.

### 631. `responsive_variant_320px_compact_mobile`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/responsive_variant_320px_compact_mobile/code.html`
- **Document title:** Responsive Variant 320px — Pharmacy Fantasy
- **Headings:** Orders (320px) · Quick Order (1-Col) · Stacked Order Cards
- **Opening content/context:** Responsive Variant 320px — Pharmacy Fantasy | Pharmacy Fantasy | Dashboard | Orders | Chemists
- **Button labels (sample):** Close menu · Open navigation drawer · Create Order · Approve
- **Field descriptors (sample):** Chemist · Medicine
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 15,953 bytes.

### 632. `responsive_variant_375px_standard_mobile`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/responsive_variant_375px_standard_mobile/code.html`
- **Document title:** Responsive Variant 375px — Pharmacy Fantasy
- **Headings:** Orders (375px) · Quick Order Entry (1-Column) · Order Queue (Stacked Cards)
- **Opening content/context:** Responsive Variant 375px — Pharmacy Fantasy | Pharmacy Fantasy | Dashboard | Orders | Chemists
- **Button labels (sample):** Close menu · Open navigation drawer · Submit Order · Approve
- **Field descriptors (sample):** Chemist · Medicine
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 15,937 bytes.

### 633. `responsive_variant_390px_target_mobile`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/responsive_variant_390px_target_mobile/code.html`
- **Document title:** Responsive Variant 390px — Pharmacy Fantasy
- **Headings:** Operations Orders (390px) · Quick Order Form (1-Column) · Orders (Stacked Cards)
- **Opening content/context:** Responsive Variant 390px — Pharmacy Fantasy | Pharmacy Fantasy | Dashboard | Orders | Chemists
- **Button labels (sample):** Close menu · Open navigation drawer · Submit Wholesale Order · Approve
- **Field descriptors (sample):** Chemist · Medicine
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 16,117 bytes.

### 634. `responsive_variant_768px_tablet`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/responsive_variant_768px_tablet/code.html`
- **Document title:** Responsive Variant 768px — Pharmacy Fantasy
- **Headings:** Order Management (768px Tablet) · Quick Order Form (2-Column Tablet) · Wholesale Orders
- **Opening content/context:** Responsive Variant 768px — Pharmacy Fantasy | Pharmacy Fantasy | Dashboard | Order Management | Chemists
- **Button labels (sample):** + New Order · Approve
- **Field descriptors (sample):** Chemist · Medicine
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 3 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 13,786 bytes.

### 635. `ret_01..09_returns_credit_notes_domain_suite_5_tables`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_01..09_returns_credit_notes_domain_suite_5_tables/code.html`
- **Document title:** RET-01..09 Returns & Credit Notes Domain Suite — Pharmacy Fantasy
- **Headings:** Challan Return Workflow
- **Opening content/context:** RET-01..09 Returns & Credit Notes Domain Suite — Pharmacy Fantasy | PF | Returns & Credit Notes | RET-01..09 · 5 Tables | API Contract Legend
- **Button labels (sample):** Credit-Note Register · + New Invoice Return
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 42,692 bytes.

### 636. `ret_01_retail_chemist_home_retail`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_01_retail_chemist_home_retail/code.html`
- **Document title:** RET-01 Retail Chemist Home — Pharmacy Fantasy
- **Headings:** Fast Reorder · Approved Trade PTR
- **Opening content/context:** RET-01 Retail Chemist Home — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 62,542 bytes.

### 637. `ret_02_medicine_catalog_retail_catalog`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_02_medicine_catalog_retail_catalog/code.html`
- **Document title:** RET-02 Medicine Catalog — Pharmacy Fantasy
- **Opening content/context:** RET-02 Medicine Catalog — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Preview Unverified State · All SKUs · Antibiotics · Gastro · Cardiac · Cold Chain · + Add
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 66,983 bytes.

### 638. `ret_03_medicine_scheme_detail_retail_catalog_id`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_03_medicine_scheme_detail_retail_catalog_id/code.html`
- **Document title:** RET-03 Medicine & Scheme Detail — Pharmacy Fantasy
- **Headings:** Augmentin 625 Duo Tablet · Active Trade Schemes & Discounts
- **Opening content/context:** RET-03 Medicine & Scheme Detail — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Select 50 · - · +
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 60,432 bytes.

### 639. `ret_04_cart_b2b_checkout_retail_cart`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_04_cart_b2b_checkout_retail_cart/code.html`
- **Document title:** RET-04 Cart & B2B Checkout — Pharmacy Fantasy
- **Headings:** Wholesale Order Summary · B2B Payment Terms
- **Opening content/context:** RET-04 Cart & B2B Checkout — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Place Wholesale Order · ₹7,406.56
- **Field descriptors (sample):** Jump to page... · pay · pay
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 59,345 bytes.

### 640. `ret_05_orders_list_retail_orders`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_05_orders_list_retail_orders/code.html`
- **Document title:** RET-05 Orders List — Pharmacy Fantasy
- **Opening content/context:** RET-05 Orders List — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,885 bytes.

### 641. `ret_06_order_tracking_retail_orders_id`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_06_order_tracking_retail_orders_id/code.html`
- **Document title:** RET-06 Order Tracking — Pharmacy Fantasy
- **Headings:** ORD-2026-8841 · Fulfillment & Dispatch Timeline
- **Opening content/context:** RET-06 Order Tracking — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,405 bytes.

### 642. `ret_07_invoices_ledger_retail_ledger`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_07_invoices_ledger_retail_ledger/code.html`
- **Document title:** RET-07 Invoices & Ledger — Pharmacy Fantasy
- **Headings:** GST Invoices & Ledger Entries
- **Opening content/context:** RET-07 Invoices & Ledger — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 59,201 bytes.

### 643. `ret_08_gst_invoice_detail_retail_ledger_invoice_id`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_08_gst_invoice_detail_retail_ledger_invoice_id/code.html`
- **Document title:** RET-08 GST Invoice Detail — Pharmacy Fantasy
- **Headings:** GST Tax Invoice
- **Opening content/context:** RET-08 GST Invoice Detail — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,184 bytes.

### 644. `ret_09_chemist_account_retail_account`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_09_chemist_account_retail_account/code.html`
- **Document title:** RET-09 Chemist Account — Pharmacy Fantasy
- **Headings:** Maa Kali Medical Hall
- **Opening content/context:** RET-09 Chemist Account — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,603 bytes.

### 645. `ret_10_notifications_offline_state_retail_notifications`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_10_notifications_offline_state_retail_notifications/code.html`
- **Document title:** RET-10 Notifications & Offline State — Pharmacy Fantasy
- **Headings:** PWA Network & Offline Sync
- **Opening content/context:** RET-10 Notifications & Offline State — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Toggle Offline
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,454 bytes.

### 646. `ret_acc_01_notifications_detail_retail_notifications`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_01_notifications_detail_retail_notifications/code.html`
- **Document title:** RET-ACC-01 Notifications — Pharmacy Fantasy
- **Headings:** GST Invoice INV-90412 generated · Drug License Form 21B renewal reminder · Credit Note CN-2026-0418 issued (₹1,420.00)
- **Opening content/context:** RET-ACC-01 Notifications — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,135 bytes.

### 647. `ret_acc_02_support_hub_retail_support`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_02_support_hub_retail_support/code.html`
- **Document title:** RET-ACC-02 Support Hub — Pharmacy Fantasy
- **Headings:** Active Support Tickets · Priority Wholesale Desk
- **Opening content/context:** RET-ACC-02 Support Hub — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,854 bytes.

### 648. `ret_acc_03_support_tickets_retail_support_tickets`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_03_support_tickets_retail_support_tickets/code.html`
- **Document title:** RET-ACC-03 Support Tickets — Pharmacy Fantasy
- **Opening content/context:** RET-ACC-03 Support Tickets — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,426 bytes.

### 649. `ret_acc_04_create_support_ticket_retail_support_tickets_create`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_04_create_support_ticket_retail_support_tickets_create/code.html`
- **Document title:** RET-ACC-04 Create Support Ticket — Pharmacy Fantasy
- **Opening content/context:** RET-ACC-04 Create Support Ticket — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · select · e.g., ORD-2026-8841 or INV-90412 · Brief summary of the issue · Include UTR number, batch code, or carton count if appl…
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,782 bytes.

### 650. `ret_acc_05_ticket_conversation_retail_support_tickets_id`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_05_ticket_conversation_retail_support_tickets_id/code.html`
- **Document title:** RET-ACC-05 Ticket Conversation — Pharmacy Fantasy
- **Opening content/context:** RET-ACC-05 Ticket Conversation — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Send
- **Field descriptors (sample):** Jump to page... · Write a reply...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 60,152 bytes.

### 651. `ret_acc_06_account_profile_hub_retail_profile`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_06_account_profile_hub_retail_profile/code.html`
- **Document title:** RET-ACC-06 Account & Profile Hub — Pharmacy Fantasy
- **Opening content/context:** RET-ACC-06 Account & Profile Hub — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 59,830 bytes.

### 652. `ret_acc_07_shop_profile_retail_profile_shop_profile`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_07_shop_profile_retail_profile_shop_profile/code.html`
- **Document title:** RET-ACC-07 Shop Profile — Pharmacy Fantasy
- **Opening content/context:** RET-ACC-07 Shop Profile — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · text · text · text · tel · email
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,512 bytes.

### 653. `ret_acc_08_drug_licenses_retail_profile_licenses`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_08_drug_licenses_retail_profile_licenses/code.html`
- **Document title:** RET-ACC-08 Drug Licenses — Pharmacy Fantasy
- **Headings:** Form 20B (Non-Schedule C & C1) · Form 21B (Schedule C & C1)
- **Opening content/context:** RET-ACC-08 Drug Licenses — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,476 bytes.

### 654. `ret_acc_09_gst_information_retail_profile_gst`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_09_gst_information_retail_profile_gst/code.html`
- **Document title:** RET-ACC-09 GST Information — Pharmacy Fantasy
- **Opening content/context:** RET-ACC-09 GST Information — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · text · text · text · text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,591 bytes.

### 655. `ret_acc_10_delivery_addresses_retail_profile_addresses`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_10_delivery_addresses_retail_profile_addresses/code.html`
- **Document title:** RET-ACC-10 Delivery Addresses — Pharmacy Fantasy
- **Opening content/context:** RET-ACC-10 Delivery Addresses — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 56,700 bytes.

### 656. `ret_acc_11_authorized_team_retail_profile_team`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_11_authorized_team_retail_profile_team/code.html`
- **Document title:** RET-ACC-11 Authorized Team — Pharmacy Fantasy
- **Opening content/context:** RET-ACC-11 Authorized Team — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 59,986 bytes.

### 657. `ret_acc_12_security_language_theme_retail_settings`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_12_security_language_theme_retail_settings/code.html`
- **Document title:** RET-ACC-12 Account Settings — Pharmacy Fantasy
- **Headings:** Password & Account Security · Language & Appearance
- **Opening content/context:** RET-ACC-12 Account Settings — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Toggle Theme
- **Field descriptors (sample):** Jump to page... · password · Minimum 8 characters · checkbox · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,906 bytes.

### 658. `ret_acc_13_help_center_retail_help`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_acc_13_help_center_retail_help/code.html`
- **Document title:** RET-ACC-13 Help Center — Pharmacy Fantasy
- **Opening content/context:** RET-ACC-13 Help Center — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 60,371 bytes.

### 659. `ret_cat_01_chemist_dashboard_retail_dashboard`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_cat_01_chemist_dashboard_retail_dashboard/code.html`
- **Document title:** RET-CAT-01 Chemist Dashboard — Pharmacy Fantasy
- **Headings:** Frequently Purchased Medicines · Recent Orders
- **Opening content/context:** RET-CAT-01 Chemist Dashboard — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 5 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 65,050 bytes.

### 660. `ret_cat_02_medicine_search_suggestions_retail_catalog_search`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_cat_02_medicine_search_suggestions_retail_catalog_search/code.html`
- **Document title:** RET-CAT-02 Medicine Search & Suggestions — Pharmacy Fantasy
- **Opening content/context:** RET-CAT-02 Medicine Search & Suggestions — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Toggle favourite · Toggle favourite · Toggle favourite · Previous · Next
- **Field descriptors (sample):** Jump to page... · Sort results
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 5 nav/aside element(s), 0 SVG/canvas element(s), 66,055 bytes.

### 661. `ret_cat_03_medicine_categories_retail_catalog_categories`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_cat_03_medicine_categories_retail_catalog_categories/code.html`
- **Document title:** RET-CAT-03 Medicine Categories — Pharmacy Fantasy
- **Headings:** Antibiotics · Cardiac & BP · Cold Chain (2–8°C) · Gastro & PPI · Respiratory · Pediatric Care · Top Manufacturers
- **Opening content/context:** RET-CAT-03 Medicine Categories — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 59,263 bytes.

### 662. `ret_cat_04_brand_catalog_gsk_retail_catalog_brands_id`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_cat_04_brand_catalog_gsk_retail_catalog_brands_id/code.html`
- **Document title:** RET-CAT-04 Brand Catalog: GSK — Pharmacy Fantasy
- **Headings:** GlaxoSmithKline (GSK)
- **Opening content/context:** RET-CAT-04 Brand Catalog: GSK — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,446 bytes.

### 663. `ret_cat_05_trade_offers_retail_catalog_offers`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_cat_05_trade_offers_retail_catalog_offers/code.html`
- **Document title:** RET-CAT-05 Trade Offers — Pharmacy Fantasy
- **Headings:** Alkem Gastro Range · Min Order ₹5,000 · Instant UPI / NEFT Checkout Rebate
- **Opening content/context:** RET-CAT-05 Trade Offers — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,169 bytes.

### 664. `ret_cat_06_bonus_schemes_retail_catalog_schemes`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_cat_06_bonus_schemes_retail_catalog_schemes/code.html`
- **Document title:** RET-CAT-06 Bonus Schemes — Pharmacy Fantasy
- **Opening content/context:** RET-CAT-06 Bonus Schemes — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,997 bytes.

### 665. `ret_cat_07_favourites_retail_favourites`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_cat_07_favourites_retail_favourites/code.html`
- **Document title:** RET-CAT-07 Favourites — Pharmacy Fantasy
- **Opening content/context:** RET-CAT-07 Favourites — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Remove from favourites · Remove from favourites
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,638 bytes.

### 666. `ret_cat_08_recently_viewed_retail_recently_viewed`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_cat_08_recently_viewed_retail_recently_viewed/code.html`
- **Document title:** RET-CAT-08 Recently Viewed — Pharmacy Fantasy
- **Opening content/context:** RET-CAT-08 Recently Viewed — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,996 bytes.

### 667. `ret_fin_01_invoices_list_retail_invoices`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_01_invoices_list_retail_invoices/code.html`
- **Document title:** RET-FIN-01 Invoices List — Pharmacy Fantasy
- **Opening content/context:** RET-FIN-01 Invoices List — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 62,587 bytes.

### 668. `ret_fin_02_invoice_detail_pdf_retail_invoices_id`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_02_invoice_detail_pdf_retail_invoices_id/code.html`
- **Document title:** RET-FIN-02 Invoice Detail & PDF — Pharmacy Fantasy
- **Opening content/context:** RET-FIN-02 Invoice Detail & PDF — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 59,245 bytes.

### 669. `ret_fin_03_delivery_challans_retail_challans`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_03_delivery_challans_retail_challans/code.html`
- **Document title:** RET-FIN-03 Delivery Challans — Pharmacy Fantasy
- **Opening content/context:** RET-FIN-03 Delivery Challans — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,422 bytes.

### 670. `ret_fin_04_payments_history_retail_payments`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_04_payments_history_retail_payments/code.html`
- **Document title:** RET-FIN-04 Payments History — Pharmacy Fantasy
- **Opening content/context:** RET-FIN-04 Payments History — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,935 bytes.

### 671. `ret_fin_05_make_payment_retail_payments_make`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_05_make_payment_retail_payments_make/code.html`
- **Document title:** RET-FIN-05 Make Payment — Pharmacy Fantasy
- **Headings:** Select Invoice or Advance · Payment Channel & Reference
- **Opening content/context:** RET-FIN-05 Make Payment — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · UPI Instant · NEFT / RTGS
- **Field descriptors (sample):** Jump to page... · inv · inv · text
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 61,317 bytes.

### 672. `ret_fin_06_payment_receipt_retail_payments_id`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_06_payment_receipt_retail_payments_id/code.html`
- **Document title:** RET-FIN-06 Payment Receipt — Pharmacy Fantasy
- **Opening content/context:** RET-FIN-06 Payment Receipt — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,154 bytes.

### 673. `ret_fin_07_chemist_ledger_retail_ledger`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_07_chemist_ledger_retail_ledger/code.html`
- **Document title:** RET-FIN-07 Chemist Ledger — Pharmacy Fantasy
- **Headings:** Recent Debit & Credit Entries
- **Opening content/context:** RET-FIN-07 Chemist Ledger — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 60,875 bytes.

### 674. `ret_fin_08_ledger_statement_retail_ledger_statement`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_08_ledger_statement_retail_ledger_statement/code.html`
- **Document title:** RET-FIN-08 Ledger Statement — Pharmacy Fantasy
- **Headings:** Itemized Statement
- **Opening content/context:** RET-FIN-08 Ledger Statement — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,107 bytes.

### 675. `ret_fin_09_credit_utilization_retail_credit`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_09_credit_utilization_retail_credit/code.html`
- **Document title:** RET-FIN-09 Credit & Utilization — Pharmacy Fantasy
- **Headings:** Credit Terms
- **Opening content/context:** RET-FIN-09 Credit & Utilization — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,807 bytes.

### 676. `ret_fin_10_advance_balance_retail_advances`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_10_advance_balance_retail_advances/code.html`
- **Document title:** RET-FIN-10 Advance Balance — Pharmacy Fantasy
- **Headings:** Advance Receipts & Adjustments
- **Opening content/context:** RET-FIN-10 Advance Balance — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,259 bytes.

### 677. `ret_fin_11_returns_credit_notes_retail_returns`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_11_returns_credit_notes_retail_returns/code.html`
- **Document title:** RET-FIN-11 Returns & Credit Notes — Pharmacy Fantasy
- **Opening content/context:** RET-FIN-11 Returns & Credit Notes — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,545 bytes.

### 678. `ret_fin_12_create_return_request_retail_returns_create`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_12_create_return_request_retail_returns_create/code.html`
- **Document title:** RET-FIN-12 Create Return Request — Pharmacy Fantasy
- **Opening content/context:** RET-FIN-12 Create Return Request — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · select · select · number · select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,954 bytes.

### 679. `ret_fin_13_return_detail_credit_note_retail_returns_id`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_fin_13_return_detail_credit_note_retail_returns_id/code.html`
- **Document title:** RET-FIN-13 Return Detail & Credit Note — Pharmacy Fantasy
- **Headings:** Return Status Timeline
- **Opening content/context:** RET-FIN-13 Return Detail & Credit Note — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,249 bytes.

### 680. `ret_ob_01_chemist_onboarding_retail_onboarding`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ob_01_chemist_onboarding_retail_onboarding/code.html`
- **Document title:** RET-OB-01 Chemist Onboarding — Pharmacy Fantasy
- **Headings:** Verify Your Pharmacy · Protected Purchasing Locked Until Approval · Registration Checklist
- **Opening content/context:** RET-OB-01 Chemist Onboarding — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 61,559 bytes.

### 681. `ret_ob_02_shop_owner_details_retail_onboarding_business`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ob_02_shop_owner_details_retail_onboarding_business/code.html`
- **Document title:** RET-OB-02 Shop & Owner Details — Pharmacy Fantasy
- **Headings:** Shop & Owner Details
- **Opening content/context:** RET-OB-02 Shop & Owner Details — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Save Draft
- **Field descriptors (sample):** Jump to page... · text · select · text · tel · e.g. WB-PH-44821
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,717 bytes.

### 682. `ret_ob_03_drug_license_20b_21b_retail_onboarding_licenses`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ob_03_drug_license_20b_21b_retail_onboarding_licenses/code.html`
- **Document title:** RET-OB-03 Drug License 20B/21B — Pharmacy Fantasy
- **Headings:** Drug License Details (20B / 21B)
- **Opening content/context:** RET-OB-03 Drug License 20B/21B — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Save Draft
- **Field descriptors (sample):** Jump to page... · text · text · text · date
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 61,895 bytes.

### 683. `ret_ob_04_gstin_tax_details_retail_onboarding_gst`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ob_04_gstin_tax_details_retail_onboarding_gst/code.html`
- **Document title:** RET-OB-04 GSTIN & Tax Details — Pharmacy Fantasy
- **Headings:** GSTIN & Tax Registration
- **Opening content/context:** RET-OB-04 GSTIN & Tax Details — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Save Draft
- **Field descriptors (sample):** Jump to page... · text · text · select
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 61,446 bytes.

### 684. `ret_ob_05_business_address_retail_onboarding_address`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ob_05_business_address_retail_onboarding_address/code.html`
- **Document title:** RET-OB-05 Business Address — Pharmacy Fantasy
- **Headings:** Business & Delivery Address
- **Opening content/context:** RET-OB-05 Business Address — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Save Draft
- **Field descriptors (sample):** Jump to page... · text · text · text · select
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 61,367 bytes.

### 685. `ret_ob_06_document_upload_preview_retail_onboarding_documents`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ob_06_document_upload_preview_retail_onboarding_documents/code.html`
- **Document title:** RET-OB-06 Document Upload & Preview — Pharmacy Fantasy
- **Headings:** Upload & Preview Documents · 1. Drug License (Form 20B & 21B) * · 2. GST Registration Certificate * · 3. Pharmacy Storefront Photo *
- **Opening content/context:** RET-OB-06 Document Upload & Preview — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Preview
- **Field descriptors (sample):** Jump to page... · file · file · file · file · file · file
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 65,265 bytes.

### 686. `ret_ob_07_application_submitted_retail_onboarding_submitted`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ob_07_application_submitted_retail_onboarding_submitted/code.html`
- **Document title:** RET-OB-07 Application Submitted — Pharmacy Fantasy
- **Headings:** Application Submitted for Review · Why Purchasing Is Still Locked
- **Opening content/context:** RET-OB-07 Application Submitted — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 56,988 bytes.

### 687. `ret_ob_08_verification_status_retail_verification`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ob_08_verification_status_retail_verification/code.html`
- **Document title:** RET-OB-08 Verification Status — Pharmacy Fantasy
- **Headings:** Maa Kali Medical Hall · Correction Needed on Drug License · Wholesale Purchasing Unlocked
- **Opening content/context:** RET-OB-08 Verification Status — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Pending Review · Correction Needed · Approved
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 59,891 bytes.

### 688. `ret_ob_09_verification_rejected_retail_verification_rejected`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ob_09_verification_rejected_retail_verification_rejected/code.html`
- **Document title:** RET-OB-09 Verification Rejected — Pharmacy Fantasy
- **Headings:** Verification Rejected · Compliance Rejection Reasons
- **Opening content/context:** RET-OB-09 Verification Rejected — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 56,715 bytes.

### 689. `ret_ord_01_retail_cart_retail_cart`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_01_retail_cart_retail_cart/code.html`
- **Document title:** RET-ORD-01 Retail Cart — Pharmacy Fantasy
- **Headings:** Price & Tax Breakdown
- **Opening content/context:** RET-ORD-01 Retail Cart — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · − · + · − · + · − · +
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 66,898 bytes.

### 690. `ret_ord_02_cart_review_retail_cart_review`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_02_cart_review_retail_cart_review/code.html`
- **Document title:** RET-ORD-02 Cart Review — Pharmacy Fantasy
- **Headings:** Items & Locked Schemes (3 SKUs) · GST & Payable Summary
- **Opening content/context:** RET-ORD-02 Cart Review — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 60,890 bytes.

### 691. `ret_ord_03_checkout_retail_checkout`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_03_checkout_retail_checkout/code.html`
- **Document title:** RET-ORD-03 Checkout — Pharmacy Fantasy
- **Headings:** Delivery Address · Fulfilling Warehouse · Payment Method · Order Summary
- **Opening content/context:** RET-ORD-03 Checkout — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 59,594 bytes.

### 692. `ret_ord_04_delivery_address_retail_checkout_address`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_04_delivery_address_retail_checkout_address/code.html`
- **Document title:** RET-ORD-04 Delivery Address — Pharmacy Fantasy
- **Opening content/context:** RET-ORD-04 Delivery Address — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · addr · addr · e.g., Deliver at rear counter between 14:00 and 19:00 I…
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,527 bytes.

### 693. `ret_ord_05_warehouse_selection_retail_checkout_warehouse`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_05_warehouse_selection_retail_checkout_warehouse/code.html`
- **Document title:** RET-ORD-05 Warehouse Selection — Pharmacy Fantasy
- **Opening content/context:** RET-ORD-05 Warehouse Selection — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · wh · wh
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 57,631 bytes.

### 694. `ret_ord_06_payment_credit_retail_checkout_payment`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_06_payment_credit_retail_checkout_payment/code.html`
- **Document title:** RET-ORD-06 Payment & Credit — Pharmacy Fantasy
- **Opening content/context:** RET-ORD-06 Payment & Credit — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · pay · pay · pay · pay
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 60,459 bytes.

### 695. `ret_ord_07_order_confirmation_retail_checkout_confirmation`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_07_order_confirmation_retail_checkout_confirmation/code.html`
- **Document title:** RET-ORD-07 Order Confirmation — Pharmacy Fantasy
- **Headings:** Purchase Order Placed
- **Opening content/context:** RET-ORD-07 Order Confirmation — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Open navigation menu
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,479 bytes.

### 696. `ret_ord_08_orders_hub_retail_orders`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_08_orders_hub_retail_orders/code.html`
- **Document title:** RET-ORD-08 Orders Hub — Pharmacy Fantasy
- **Headings:** Recent Purchase Orders
- **Opening content/context:** RET-ORD-08 Orders Hub — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 61,035 bytes.

### 697. `ret_ord_09_active_orders_retail_orders_active`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_09_active_orders_retail_orders_active/code.html`
- **Document title:** RET-ORD-09 Active Orders — Pharmacy Fantasy
- **Opening content/context:** RET-ORD-09 Active Orders — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,357 bytes.

### 698. `ret_ord_10_order_detail_retail_orders_id`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_10_order_detail_retail_orders_id/code.html`
- **Document title:** RET-ORD-10 Order Detail — Pharmacy Fantasy
- **Headings:** Order Status & Cancellation · Ordered Medicines (3 SKUs)
- **Opening content/context:** RET-ORD-10 Order Detail — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme · Confirm Cancel · Keep Order · Cancel Order
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 60,734 bytes.

### 699. `ret_ord_11_order_tracking_retail_orders_id_tracking`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_11_order_tracking_retail_orders_id_tracking/code.html`
- **Document title:** RET-ORD-11 Order Tracking — Pharmacy Fantasy
- **Headings:** Fulfillment & Dispatch Timeline
- **Opening content/context:** RET-ORD-11 Order Tracking — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,239 bytes.

### 700. `ret_ord_12_order_invoice_retail_orders_id_invoice`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_12_order_invoice_retail_orders_id_invoice/code.html`
- **Document title:** RET-ORD-12 Order Invoice — Pharmacy Fantasy
- **Headings:** Batch & HSN Line Items
- **Opening content/context:** RET-ORD-12 Order Invoice — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,792 bytes.

### 701. `ret_ord_13_order_history_retail_orders_history`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_13_order_history_retail_orders_history/code.html`
- **Document title:** RET-ORD-13 Order History — Pharmacy Fantasy
- **Opening content/context:** RET-ORD-13 Order History — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 59,031 bytes.

### 702. `ret_ord_14_quick_reorder_retail_orders_reorder`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_ord_14_quick_reorder_retail_orders_reorder/code.html`
- **Document title:** RET-ORD-14 Quick Reorder — Pharmacy Fantasy
- **Opening content/context:** RET-ORD-14 Quick Reorder — Pharmacy Fantasy | Pharmacy Fantasy | Shopkeeper (Chemist) | Filter Shopkeeper (Chemist) pages | Home & Discovery
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 4 nav/aside element(s), 0 SVG/canvas element(s), 58,127 bytes.

### 703. `ret_pwa_chemist_shopkeeper_complete_pwa_21_modules`
- **Family:** Retail Chemist
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/ret_pwa_chemist_shopkeeper_complete_pwa_21_modules/code.html`
- **Document title:** RET-PWA — Chemist Shopkeeper PWA | Pharmacy Fantasy
- **Headings:** Detail
- **Opening content/context:** RET-PWA — Chemist Shopkeeper PWA | Pharmacy Fantasy | Salt Lake Health Mart | Scope: chemist_id = RET-879 | Verified | 2
- **Button labels (sample):** All 21 PWA Modules · Verified · 2 · Home · Catalogue · Cart · Orders · Ledger
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 44,833 bytes.

### 704. `returns_and_finance_api_flow`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/returns_and_finance_api_flow/code.html`
- **Document title:** FLOW-04 — Returns and Finance API Flow | Pharmacy Fantasy
- **Headings:** Returns and Finance API Flow · Database Records & Financial Mutations · API Contract Boundaries · Live Linked Financial State
- **Opening content/context:** FLOW-04 — Returns and Finance API Flow | Pharmacy Fantasy | R&F | Returns and Finance API Flow | DOCUMENTED BOUNDARY | PROPOSED BOUNDARY
- **Button labels (sample):** Reset · Execute Step 2 · Account Credit · Bank Refund
- **Structure:** 0 form(s), 1 table(s), 0 dialog semantics, 7 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 30,821 bytes.

### 705. `sa_01_super_admin_dashboard`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_01_super_admin_dashboard/code.html`
- **Document title:** SA-01 Super Admin Dashboard — Pharmacy Fantasy
- **Headings:** Super Admin Governance Dashboard · Business Performance Trend · Business Alerts · Procurement Performance · Delivery Performance · Financial Overview · Expiry Alerts by Window
- **Opening content/context:** SA-01 Super Admin Dashboard — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Global Date Filter · Branch Filter · Warehouse Filter · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 38 section(s), 17 nav/aside element(s), 1 SVG/canvas element(s), 269,108 bytes.

### 706. `sa_02_business_overview`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_02_business_overview/code.html`
- **Document title:** SA-02 Business Overview — Pharmacy Fantasy
- **Headings:** Business Overview · Branch & Warehouse Operational Summary · User Role Distribution · Retailer Onboarding & Credit Health · Notifications · Create User Account · ORD-WB-0842
- **Opening content/context:** SA-02 Business Overview — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 31 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 237,195 bytes.

### 707. `sa_03_sales_analytics`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_03_sales_analytics/code.html`
- **Document title:** SA-03 Sales Analytics — Pharmacy Fantasy
- **Headings:** Sales Analytics · Monthly Wholesale Revenue Trend (₹ Lakhs) · Top Products by Revenue · Top Retailer Performance · Create User Account · ORD-WB-0842 · FEFO Batch Allocation
- **Opening content/context:** SA-03 Sales Analytics — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Date range · Warehouse filter · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox
- **Structure:** 9 form(s), 2 table(s), 13 dialog semantics, 31 section(s), 16 nav/aside element(s), 1 SVG/canvas element(s), 233,591 bytes.

### 708. `sa_04_purchase_analytics`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_04_purchase_analytics/code.html`
- **Document title:** SA-04 Purchase Analytics — Pharmacy Fantasy
- **Headings:** Purchase Analytics · Monthly Purchase Trend (₹ Lakhs) · Top Supplier Spend (30 Days) · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary
- **Opening content/context:** SA-04 Purchase Analytics — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Date range · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 31 section(s), 16 nav/aside element(s), 1 SVG/canvas element(s), 232,308 bytes.

### 709. `sa_05_inventory_overview`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_05_inventory_overview/code.html`
- **Document title:** SA-05 Inventory Overview — Pharmacy Fantasy
- **Headings:** Inventory Overview · SKU Stock Health & Reorder Watchlist · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-05 Inventory Overview — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 232,431 bytes.

### 710. `sa_06_expiry_overview`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_06_expiry_overview/code.html`
- **Document title:** SA-06 Expiry Overview — Pharmacy Fantasy
- **Headings:** Expiry Overview · Batch-Level Expiry Register · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-06 Expiry Overview — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 232,463 bytes.

### 711. `sa_07_order_monitoring`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_07_order_monitoring/code.html`
- **Document title:** SA-07 Order Monitoring — Pharmacy Fantasy
- **Headings:** Order Monitoring · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-07 Order Monitoring — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Filter by status · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 231,883 bytes.

### 712. `sa_08_delivery_monitoring`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_08_delivery_monitoring/code.html`
- **Document title:** SA-08 Delivery Monitoring — Pharmacy Fantasy
- **Headings:** Delivery Monitoring · Active Delivery Runs & Exceptions · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-08 Delivery Monitoring — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 232,952 bytes.

### 713. `sa_09_retailer_directory`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_09_retailer_directory/code.html`
- **Document title:** SA-09 Retailer Directory — Pharmacy Fantasy
- **Headings:** Retailer Directory · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-09 Retailer Directory — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Search shop name, GSTIN, Drug License, or city... · Filter by status · District filter · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 238,759 bytes.

### 714. `sa_11_staff_directory`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_11_staff_directory/code.html`
- **Document title:** SA-11 Staff Directory — Pharmacy Fantasy
- **Headings:** User Directory · Confirm Account Action · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-11 Staff Directory — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Search name, phone, email, or warehouse... · Filter by role · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 239,926 bytes.

### 715. `sa_14_role_management`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_14_role_management/code.html`
- **Document title:** SA-14 Role Management — Pharmacy Fantasy
- **Headings:** Role Management · Role Change History · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-14 Role Management — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 2 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 233,111 bytes.

### 716. `sa_15_permission_management`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_15_permission_management/code.html`
- **Document title:** SA-15 Permission Management — Pharmacy Fantasy
- **Headings:** Permission Management · Confirm Permission Matrix Update · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-15 Permission Management — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 233,233 bytes.

### 717. `sa_16_financial_overview`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_16_financial_overview/code.html`
- **Document title:** SA-16 Financial Overview — Pharmacy Fantasy
- **Headings:** Financial Overview · Receivables Aging Breakdown · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-16 Financial Overview — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 232,206 bytes.

### 718. `sa_17_ledger_overview`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_17_ledger_overview/code.html`
- **Document title:** SA-17 Ledger Overview — Pharmacy Fantasy
- **Headings:** Ledger Overview · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-17 Ledger Overview — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 232,853 bytes.

### 719. `sa_18_gst_reports`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_18_gst_reports/code.html`
- **Document title:** SA-18 GST Reports — Pharmacy Fantasy
- **Headings:** GST Reports · HSN-Wise GST Summary · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-18 GST Reports — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Return period · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 233,605 bytes.

### 720. `sa_19_audit_logs`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_19_audit_logs/code.html`
- **Document title:** SA-19 Audit Logs — Pharmacy Fantasy
- **Headings:** Audit Logs · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-19 Audit Logs — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 230,205 bytes.

### 721. `sa_20_system_settings`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_20_system_settings/code.html`
- **Document title:** SA-20 System Settings — Pharmacy Fantasy
- **Headings:** System Settings · Organization & Legal Identity · FEFO & Credit Policy Defaults · Restricted Maintenance Actions · Create User Account · ORD-WB-0842 · FEFO Batch Allocation
- **Opening content/context:** SA-20 System Settings — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · text · text · number · number · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 31 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 230,243 bytes.

### 722. `sa_21_warehouse_branch_management`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_21_warehouse_branch_management/code.html`
- **Document title:** SA-21 Warehouse / Branch Management — Pharmacy Fantasy
- **Headings:** Warehouses Directory · WH-01 · Dankuni Central Hub · WH-02 · Siliguri North Hub · WH-03 · Durgapur Depot · WH-04 · Barasat Depot · Create User Account · ORD-WB-0842
- **Opening content/context:** SA-21 Warehouse / Branch Management — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Filter by branch · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 233,543 bytes.

### 723. `sa_22_tax_settings`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_22_tax_settings/code.html`
- **Document title:** SA-22 Tax Settings — Pharmacy Fantasy
- **Headings:** Tax Settings · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-22 Tax Settings — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 229,668 bytes.

### 724. `sa_23_notification_settings`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_23_notification_settings/code.html`
- **Document title:** SA-23 Notification Settings — Pharmacy Fantasy
- **Headings:** Notification Settings · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-23 Notification Settings — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · checkbox · checkbox · checkbox · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,496 bytes.

### 725. `sa_24_integrations`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_24_integrations/code.html`
- **Document title:** SA-24 Integrations — Pharmacy Fantasy
- **Headings:** Integrations · NIC GST e-Invoice & e-Way Bill · UPI & Payment Reconciliation · MSG91 DLT SMS Gateway · TallyPrime / Accounting Sync · Create User Account · ORD-WB-0842
- **Opening content/context:** SA-24 Integrations — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 232,762 bytes.

### 726. `sa_25_system_health`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_25_system_health/code.html`
- **Document title:** SA-25 System Health — Pharmacy Fantasy
- **Headings:** System Health · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-25 System Health — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,790 bytes.

### 727. `sa_26_backup_management`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_26_backup_management/code.html`
- **Document title:** SA-26 Backup Management — Pharmacy Fantasy
- **Headings:** Backup Management · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-26 Backup Management — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 229,086 bytes.

### 728. `sa_27_security_management`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_27_security_management/code.html`
- **Document title:** SA-27 Security Management — Pharmacy Fantasy
- **Headings:** Security Management · Authentication & Session Controls · Security Events & Quarterly Access Review · Emergency Session Revocation · Create User Account · ORD-WB-0842 · FEFO Batch Allocation
- **Opening content/context:** SA-27 Security Management — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · checkbox · number · Type REVOKE-ALL · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 31 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 231,417 bytes.

### 729. `sa_28_live_operations_monitor`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_28_live_operations_monitor/code.html`
- **Document title:** SA-28 Live Operations Monitor — Pharmacy Fantasy
- **Headings:** Live Operations Monitor · Live Warehouse Fulfillment Queue · Active Route Exceptions · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary
- **Opening content/context:** SA-28 Live Operations Monitor — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Branch filter · Warehouse filter · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 31 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 239,233 bytes.

### 730. `sa_29_super_admin_analytics_hub`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_29_super_admin_analytics_hub/code.html`
- **Document title:** SA-29 Super Admin Analytics Hub — Pharmacy Fantasy
- **Headings:** Super Admin Analytics Hub · Sales & Category Performance · Procurement & Supplier Analytics · Inventory Valuation & Expiry Risk · Financial, Credit & GST Analytics · Create User Account · ORD-WB-0842
- **Opening content/context:** SA-29 Super Admin Analytics Hub — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Date range · Warehouse filter · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 30 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 238,313 bytes.

### 731. `sa_30_organizations_directory`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_30_organizations_directory/code.html`
- **Document title:** SA-30 Organizations Directory — Pharmacy Fantasy
- **Headings:** Organizations Directory · Registered Wholesale Organizations · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-30 Organizations Directory — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 237,234 bytes.

### 732. `sa_33_branches_directory`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_33_branches_directory/code.html`
- **Document title:** SA-33 Branches Directory — Pharmacy Fantasy
- **Headings:** Branches Directory · Kolkata Metro Branch (BR-01) · North Bengal Branch (BR-02) · Paschim Bardhaman Branch (BR-03) · North 24 Parganas Branch (BR-04) · Create User Account · ORD-WB-0842
- **Opening content/context:** SA-33 Branches Directory — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 230,283 bytes.

### 733. `sa_35_branch_details`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_35_branch_details/code.html`
- **Document title:** SA-35 Branch Details — Pharmacy Fantasy
- **Headings:** Kolkata Metro Branch (BR-01) · Branch Warehouses · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-35 Branch Details — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 229,241 bytes.

### 734. `sa_37_warehouse_overview_config`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_37_warehouse_overview_config/code.html`
- **Document title:** SA-37 Warehouse Overview & Config — Pharmacy Fantasy
- **Headings:** WH-01 · Dankuni Central Hub · Location & Contact Details · Operating Configuration · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary
- **Opening content/context:** SA-37 Warehouse Overview & Config — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 31 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 233,534 bytes.

### 735. `sa_38_warehouse_staff_assignment`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_38_warehouse_staff_assignment/code.html`
- **Document title:** SA-38 Warehouse Staff Assignment — Pharmacy Fantasy
- **Headings:** WH-01 · Staff Assignment · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-38 Warehouse Staff Assignment — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 229,214 bytes.

### 736. `sa_39_warehouse_inventory_overview`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_39_warehouse_inventory_overview/code.html`
- **Document title:** SA-39 Warehouse Inventory Overview — Pharmacy Fantasy
- **Headings:** WH-01 · Inventory Overview · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-39 Warehouse Inventory Overview — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 229,984 bytes.

### 737. `sa_40_warehouse_orders_overview`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_40_warehouse_orders_overview/code.html`
- **Document title:** SA-40 Warehouse Orders Overview — Pharmacy Fantasy
- **Headings:** WH-01 · Orders Overview · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-40 Warehouse Orders Overview — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 229,731 bytes.

### 738. `sa_41_user_permissions_scope`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_41_user_permissions_scope/code.html`
- **Document title:** SA-41 User Permissions & Scope — Pharmacy Fantasy
- **Headings:** User Permissions: Anirban Roy · Warehouse Scope Assignment · Granular Capability Overrides · User Role & Permission Change History · Confirm Permission Override · Create User Account · ORD-WB-0842
- **Opening content/context:** SA-41 User Permissions & Scope — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 2 table(s), 13 dialog semantics, 31 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 238,552 bytes.

### 739. `sa_42_teams_staff_groups`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_42_teams_staff_groups/code.html`
- **Document title:** SA-42 Teams & Staff Groups — Pharmacy Fantasy
- **Headings:** Teams & Staff Groups · Dankuni Central Hub Operations · North Bengal Cold-Chain & Siliguri Hub · Kolkata & Howrah Express Delivery Fleet · Global Super Admin Governance · Create Operational Team · Create User Account
- **Opening content/context:** SA-42 Teams & Staff Groups — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · e.g. Durgapur Night Shift Pickers · select · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 29 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 233,393 bytes.

### 740. `sa_43_staff_activity_alerts`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_43_staff_activity_alerts/code.html`
- **Document title:** SA-43 Staff Activity & Alerts — Pharmacy Fantasy
- **Headings:** Staff Activity & Anomaly Feed · Live Staff Activity Stream · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-43 Staff Activity & Alerts — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Filter by role · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 232,498 bytes.

### 741. `sa_44_active_sessions_management`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_44_active_sessions_management/code.html`
- **Document title:** SA-44 Active Sessions Management — Pharmacy Fantasy
- **Headings:** Active Sessions · Confirm Session Revocation · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-44 Active Sessions Management — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 232,667 bytes.

### 742. `sa_45_pharmaceutical_product_master`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_45_pharmaceutical_product_master/code.html`
- **Document title:** SA-45 Pharmaceutical Product Master — Pharmacy Fantasy
- **Headings:** Pharmaceutical Product Master · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-45 Pharmaceutical Product Master — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Search brand, generic composition, SKU, barcode, or HSN… · Filter by warehouse · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 236,425 bytes.

### 743. `sa_47_product_details_batches`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_47_product_details_batches/code.html`
- **Document title:** SA-47 Product Details & Batches — Pharmacy Fantasy
- **Headings:** Augmentin 625 Duo Tablet · Warehouse Batch & FEFO Stock Breakdown · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-47 Product Details & Batches — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 31 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 230,891 bytes.

### 744. `sa_48_categories_master`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_48_categories_master/code.html`
- **Document title:** SA-48 Categories Master — Pharmacy Fantasy
- **Headings:** Categories Master · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-48 Categories Master — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 231,963 bytes.

### 745. `sa_49_brands_master`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_49_brands_master/code.html`
- **Document title:** SA-49 Brands Master — Pharmacy Fantasy
- **Headings:** Brands Master · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-49 Brands Master — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 231,861 bytes.

### 746. `sa_50_manufacturers_master`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_50_manufacturers_master/code.html`
- **Document title:** SA-50 Manufacturers Master — Pharmacy Fantasy
- **Headings:** Manufacturers Master · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-50 Manufacturers Master — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 231,728 bytes.

### 747. `sa_51_internal_suppliers_directory`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_51_internal_suppliers_directory/code.html`
- **Document title:** SA-51 Internal Suppliers Directory — Pharmacy Fantasy
- **Headings:** Internal Suppliers Directory · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-51 Internal Suppliers Directory — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 229,696 bytes.

### 748. `sa_53_supplier_details_product_mapping`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_53_supplier_details_product_mapping/code.html`
- **Document title:** SA-53 Supplier Details & Product Mapping — Pharmacy Fantasy
- **Headings:** Bengal Pharma Agencies Pvt. Ltd. · Supplier Product Mapping · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-53 Supplier Details & Product Mapping — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 232,209 bytes.

### 749. `sa_54_distributors_directory`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_54_distributors_directory/code.html`
- **Document title:** SA-54 Distributors Directory — Pharmacy Fantasy
- **Headings:** Distributors Directory · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-54 Distributors Directory — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,037 bytes.

### 750. `sa_55_batches_fefo_master`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_55_batches_fefo_master/code.html`
- **Document title:** SA-55 Batches & FEFO Master — Pharmacy Fantasy
- **Headings:** Batches & FEFO Master · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-55 Batches & FEFO Master — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 229,218 bytes.

### 751. `sa_56_low_stock_alerts`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_56_low_stock_alerts/code.html`
- **Document title:** SA-56 Low-Stock Alerts — Pharmacy Fantasy
- **Headings:** Low-Stock Alerts · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-56 Low-Stock Alerts — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,622 bytes.

### 752. `sa_57_stock_adjustments`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_57_stock_adjustments/code.html`
- **Document title:** SA-57 Stock Adjustments — Pharmacy Fantasy
- **Headings:** Stock Adjustments · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-57 Stock Adjustments — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,633 bytes.

### 753. `sa_58_inter_warehouse_transfers`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_58_inter_warehouse_transfers/code.html`
- **Document title:** SA-58 Inter-Warehouse Transfers — Pharmacy Fantasy
- **Headings:** Inter-Warehouse Transfers · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-58 Inter-Warehouse Transfers — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,428 bytes.

### 754. `sa_59_inventory_audits`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_59_inventory_audits/code.html`
- **Document title:** SA-59 Inventory Audits — Pharmacy Fantasy
- **Headings:** Inventory Audits · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-59 Inventory Audits — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,303 bytes.

### 755. `sa_60_order_details_timeline`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_60_order_details_timeline/code.html`
- **Document title:** SA-60 Order Details & Timeline — Pharmacy Fantasy
- **Headings:** ORD-2026-88412 · Warehouse Allocation & Picking Progress · Order Event Timeline · GST Financial Summary · Permission & Audit Gate · Create User Account · ORD-WB-0842
- **Opening content/context:** SA-60 Order Details & Timeline — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 32 section(s), 17 nav/aside element(s), 0 SVG/canvas element(s), 235,330 bytes.

### 756. `sa_61_delivery_tracking_pod`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_61_delivery_tracking_pod/code.html`
- **Document title:** SA-61 Delivery Tracking & POD — Pharmacy Fantasy
- **Headings:** Delivery Tracking & POD Viewer · Route Run: RUN-WH01-17DEC-04 · Transit Milestones · POD Viewer — ORD-88412 · Create User Account · ORD-WB-0842 · FEFO Batch Allocation
- **Opening content/context:** SA-61 Delivery Tracking & POD — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 230,493 bytes.

### 757. `sa_62_delivery_assignments`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_62_delivery_assignments/code.html`
- **Document title:** SA-62 Delivery Assignments — Pharmacy Fantasy
- **Headings:** Delivery Assignments · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-62 Delivery Assignments — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,970 bytes.

### 758. `sa_63_gst_invoices_preview`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_63_gst_invoices_preview/code.html`
- **Document title:** SA-63 GST Invoices & Preview — Pharmacy Fantasy
- **Headings:** GST Tax Invoice Preview · PF/WB/26-27/09412 · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-63 GST Invoices & Preview — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 232,467 bytes.

### 759. `sa_64_delivery_challans_preview`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_64_delivery_challans_preview/code.html`
- **Document title:** SA-64 Delivery Challans & Preview — Pharmacy Fantasy
- **Headings:** Delivery Challan Preview · CHN-2026-4418 · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-64 Delivery Challans & Preview — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 229,335 bytes.

### 760. `sa_65_return_approval_inspection`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_65_return_approval_inspection/code.html`
- **Document title:** SA-65 Return Approval & Inspection — Pharmacy Fantasy
- **Headings:** Return Approval & Inspection · RET-2026-1194 · Maa Tara Medical Hall · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-65 Return Approval & Inspection — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 229,790 bytes.

### 761. `sa_66_credit_notes`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_66_credit_notes/code.html`
- **Document title:** SA-66 Credit Notes — Pharmacy Fantasy
- **Headings:** Credit Notes · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-66 Credit Notes — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 229,091 bytes.

### 762. `sa_67_payment_verification`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_67_payment_verification/code.html`
- **Document title:** SA-67 Payment Verification — Pharmacy Fantasy
- **Headings:** Payment Verification · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-67 Payment Verification — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 229,369 bytes.

### 763. `sa_68_advance_payments`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_68_advance_payments/code.html`
- **Document title:** SA-68 Advance Payments — Pharmacy Fantasy
- **Headings:** Advance Payments · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-68 Advance Payments — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,646 bytes.

### 764. `sa_69_credit_exposure_financial_audit`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_69_credit_exposure_financial_audit/code.html`
- **Document title:** SA-69 Credit Exposure & Financial Audit — Pharmacy Fantasy
- **Headings:** Credit Exposure & Financial Audit · Financial Audit History · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-69 Credit Exposure & Financial Audit — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 30 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 230,528 bytes.

### 765. `sa_70_reports_analytics_hub`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_70_reports_analytics_hub/code.html`
- **Document title:** SA-70 Reports & Analytics Hub — Pharmacy Fantasy
- **Headings:** Reports & Analytics Hub · Report Directory & Underlying Record Links · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-70 Reports & Analytics Hub — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · Date comparison · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 231,283 bytes.

### 766. `sa_71_inventory_fefo_reports`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_71_inventory_fefo_reports/code.html`
- **Document title:** SA-71 Inventory & FEFO Reports — Pharmacy Fantasy
- **Headings:** Inventory & FEFO Reports · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-71 Inventory & FEFO Reports — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,800 bytes.

### 767. `sa_72_warehouse_performance_report`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_72_warehouse_performance_report/code.html`
- **Document title:** SA-72 Warehouse Performance Report — Pharmacy Fantasy
- **Headings:** Warehouse Performance Report · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-72 Warehouse Performance Report — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,459 bytes.

### 768. `sa_73_collections_aging_report`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_73_collections_aging_report/code.html`
- **Document title:** SA-73 Collections & Aging Report — Pharmacy Fantasy
- **Headings:** Collections & Aging Report · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-73 Collections & Aging Report — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,162 bytes.

### 769. `sa_74_margin_profitability_report`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_74_margin_profitability_report/code.html`
- **Document title:** SA-74 Margin & Profitability Report — Pharmacy Fantasy
- **Headings:** Margin & Profitability Report · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-74 Margin & Profitability Report — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 1 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,282 bytes.

### 770. `sa_75_super_admin_notifications`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_75_super_admin_notifications/code.html`
- **Document title:** SA-75 Super Admin Notifications — Pharmacy Fantasy
- **Headings:** Super Admin Notifications · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-75 Super Admin Notifications — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 28 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 227,833 bytes.

### 771. `sa_76_platform_announcements`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_76_platform_announcements/code.html`
- **Document title:** SA-76 Platform Announcements — Pharmacy Fantasy
- **Headings:** Platform Announcements · Active Broadcasts · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product
- **Opening content/context:** SA-76 Platform Announcements — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 29 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 227,986 bytes.

### 772. `sa_78_credit_policy_settings`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_78_credit_policy_settings/code.html`
- **Document title:** SA-78 Credit Policy Settings — Pharmacy Fantasy
- **Headings:** Credit Policy Settings · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-78 Credit Policy Settings — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · text · text · text · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox
- **Structure:** 10 form(s), 0 table(s), 13 dialog semantics, 28 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 228,415 bytes.

### 773. `sa_79_delivery_sla_settings`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_79_delivery_sla_settings/code.html`
- **Document title:** SA-79 Delivery & SLA Settings — Pharmacy Fantasy
- **Headings:** Delivery & SLA Settings · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary · Create Pharmaceutical Product · 1. Product Identity & Formulation
- **Opening content/context:** SA-79 Delivery & SLA Settings — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · text · text · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox
- **Structure:** 10 form(s), 0 table(s), 13 dialog semantics, 28 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 227,973 bytes.

### 774. `sa_81_super_admin_help_runbooks`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_81_super_admin_help_runbooks/code.html`
- **Document title:** SA-81 Super Admin Help & Runbooks — Pharmacy Fantasy
- **Headings:** Super Admin Help & Runbooks · GSTR-1 & Credit Note Reconciliation · Database Backup & Failover · Create User Account · ORD-WB-0842 · FEFO Batch Allocation · GST & Credit Summary
- **Opening content/context:** SA-81 Super Admin Help & Runbooks — Pharmacy Fantasy | Pharmacy Fantasy | Super Admin | Filter Super Admin pages | Command Center
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Create Product · Retailer Details · Create Supplier · Create Organization · Organization Details · Create Branch · Create Warehouse · Staff Details · Create User
- **Field descriptors (sample):** Jump to page... · Search chemist, warehouse, order #, batch or challan... · select · e.g. Subhankar Pal · +91 98XXX XXXXX · name@pharmacyfantasy.in · checkbox · checkbox · checkbox · checkbox
- **Structure:** 9 form(s), 0 table(s), 13 dialog semantics, 28 section(s), 16 nav/aside element(s), 0 SVG/canvas element(s), 227,426 bytes.

### 775. `sa_app_super_admin_complete_application_13_modules`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_app_super_admin_complete_application_13_modules/code.html`
- **Document title:** SA-APP — Super Admin Complete Application | Pharmacy Fantasy
- **Headings:** Global Analytics · Record Details
- **Opening content/context:** SA-APP — Super Admin Complete Application | Pharmacy Fantasy | PF | Pharmacy Fantasy | SUPER_ADMIN | Arjun Sen · Root Admin
- **Button labels (sample):** Toggle Dark Mode · Export Snapshot
- **Field descriptors (sample):** Jump to module...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 70,992 bytes.

### 776. `sa_orders_delivery_finance_19_routes`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_orders_delivery_finance_19_routes/code.html`
- **Document title:** Super Admin Orders, Delivery & Finance — Pharmacy Fantasy
- **Headings:** Record Summary
- **Opening content/context:** Super Admin Orders, Delivery & Finance — Pharmacy Fantasy | OF | Pharmacy Fantasy | Orders & Finance | 19 Order & Finance Views
- **Button labels (sample):** Printable GST Invoice · Exceptions (5) · Close
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 95,937 bytes.

### 777. `sa_super_admin_business_operations_23_routes`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_super_admin_business_operations_23_routes/code.html`
- **Document title:** Super Admin Business Operations — Pharmacy Fantasy
- **Headings:** Operation Detail
- **Opening content/context:** Super Admin Business Operations — Pharmacy Fantasy | BO | Pharmacy Fantasy | Business Operations | 23 Business Ops Views
- **Button labels (sample):** KYC Oversight (14) · Credit Queue (6) · Close
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 94,605 bytes.

### 778. `sa_super_admin_dashboard_governance_18_routes`
- **Family:** Super Admin
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sa_super_admin_dashboard_governance_18_routes/code.html`
- **Document title:** Super Admin Dashboard & Governance — Pharmacy Fantasy
- **Headings:** Record Detail
- **Opening content/context:** Super Admin Dashboard & Governance — Pharmacy Fantasy | SA | Pharmacy Fantasy | Super Admin Governance | System Healthy • 99.98%
- **Button labels (sample):** Audit Logs · Review Approvals (20) · Close
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 98,358 bytes.

### 779. `semantic_css_token_component_foundation_no_tailwind`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/semantic_css_token_component_foundation_no_tailwind/code.html`
- **Document title:** Pharmacy Fantasy — Semantic CSS Token & Component Foundation
- **Headings:** Semantic CSS Token & Component Foundation · 1. Semantic CSS Custom Properties (Light & Dark) · 2. Required Standard UI States (Every Data Route) · 3. Core B2B Pharmaceutical Components
- **Opening content/context:** Pharmacy Fantasy — Semantic CSS Token & Component Foundation | Semantic CSS Token & Component Foundation | Pure CSS Custom Properties (No Tailwind CSS) · Light & Dark Theme · Standard V1 State Templates | Zero Tailwind | Toggle Dark Mode
- **Button labels (sample):** Toggle Dark Mode · Reset Filters · Retry
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 18,489 bytes.

### 780. `shell_delivery_android`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/shell_delivery_android/code.html`
- **Document title:** Pharmacy Fantasy — Delivery Android Shell
- **Opening content/context:** Pharmacy Fantasy — Delivery Android Shell | Delivery Android • Surface 06 | Route R-04 • 8 Stops Left | DELIVERY | Offline Queue Active • 2 PODs pending sync
- **Button labels (sample):** Navigate · Verify OTP & POD
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 54,377 bytes.

### 781. `shell_operations_admin`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/shell_operations_admin/code.html`
- **Document title:** Pharmacy Fantasy — Operations Admin Shell
- **Headings:** Operations Admin Shell
- **Opening content/context:** Pharmacy Fantasy — Operations Admin Shell | Operations Admin | ADMIN | Ops Desk | 14
- **Button labels (sample):** Verify KYC · Assign Route · + Create Order
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 55,436 bytes.

### 782. `shell_public_website`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/shell_public_website/code.html`
- **Document title:** Pharmacy Fantasy — Public Website Shell
- **Headings:** Licensed B2B Pharmaceutical Distribution
- **Opening content/context:** Pharmacy Fantasy — Public Website Shell | Pharmacy Fantasy | Catalog | Cold-Chain | For Pharmacies
- **Button labels (sample):** Menu
- **Field descriptors (sample):** Public catalog search · Mobile search
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 2 nav/aside element(s), 2 SVG/canvas element(s), 60,813 bytes.

### 783. `shell_shopkeeper_pwa`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/shell_shopkeeper_pwa/code.html`
- **Document title:** Pharmacy Fantasy — Shopkeeper PWA Shell
- **Opening content/context:** Pharmacy Fantasy — Shopkeeper PWA Shell | Shopkeeper PWA • Surface 05 | MedPlus Central Pharmacy | Cart (4) | Acct
- **Button labels (sample):** Add 10 Strips to Cart
- **Field descriptors (sample):** Product search
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 5 SVG/canvas element(s), 55,972 bytes.

### 784. `shell_super_admin`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/shell_super_admin/code.html`
- **Document title:** Pharmacy Fantasy — Super Admin Shell
- **Headings:** Super Admin Shell
- **Opening content/context:** Pharmacy Fantasy — Super Admin Shell | Super Admin | Executive | Control Tower | Live
- **Button labels (sample):** Notifications
- **Field descriptors (sample):** Organization selector · Global search
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 5 nav/aside element(s), 2 SVG/canvas element(s), 60,706 bytes.

### 785. `shell_warehouse_operations`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/shell_warehouse_operations/code.html`
- **Document title:** Pharmacy Fantasy — Warehouse Shell
- **Headings:** Warehouse Shell
- **Opening content/context:** Pharmacy Fantasy — Warehouse Shell | Active Warehouse | WH-MUM-01 • Bhiwandi | WH-BLR-02 • Peenya | WH-DEL-03 • Okhla
- **Button labels (sample):** Open Barcode Scanner
- **Field descriptors (sample):** select
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 53,522 bytes.

### 786. `shopkeeper_pwa_33_views`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/shopkeeper_pwa_33_views/code.html`
- **Document title:** Shopkeeper PWA — Pharmacy Fantasy
- **Opening content/context:** Shopkeeper PWA — Pharmacy Fantasy | Menu (33) | Sri Ram Medical Hall | Shopkeeper PWA | Search
- **Button labels (sample):** Menu (33) · Search · Cart (2) · Home · Catalogue · Cart · Orders · Credit · Close
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 85,657 bytes.

### 787. `sup_01_help_centre`
- **Family:** Support
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sup_01_help_centre/code.html`
- **Document title:** SUP-01 Help Centre — Pharmacy Fantasy
- **Headings:** Help Centre · FEFO Stock Allocation · Delivery Challans & GST Invoices · Delivery Runs & POD Capture · Chemist Credit & Ledger · Offline Mode & Sync Queue · Drug License & Account Verification
- **Opening content/context:** SUP-01 Help Centre — Pharmacy Fantasy | Pharmacy Fantasy | Help & Support | Operations Home | Help Centre
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Search guides (e.g., FEFO, GST invoice, credit override…
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 19,037 bytes.

### 788. `sup_02_contact_support`
- **Family:** Support
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sup_02_contact_support/code.html`
- **Document title:** SUP-02 Contact Support — Pharmacy Fantasy
- **Headings:** Contact Support
- **Opening content/context:** SUP-02 Contact Support — Pharmacy Fantasy | Pharmacy Fantasy | Help & Support | Help Centre | Contact Support
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme · Submit Support Ticket
- **Field descriptors (sample):** select · e.g. ORD-WB-2026-0842 · Brief summary of the issue · Describe what happened, expected behaviour, and any err… · file
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 0 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 16,181 bytes.

### 789. `sup_03_support_ticket_detail`
- **Family:** Support
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sup_03_support_ticket_detail/code.html`
- **Document title:** SUP-03 Support Ticket Detail — Pharmacy Fantasy
- **Headings:** HSN 3004 GST rate split mismatch on Challan CHL-WB-0312
- **Opening content/context:** SUP-03 Support Ticket Detail — Pharmacy Fantasy | Pharmacy Fantasy | Help & Support | Help Centre | Contact Support
- **Button labels (sample):** Close navigation · Open navigation menu · Toggle theme · Send Reply
- **Field descriptors (sample):** Write a follow-up message or attach additional batch/ch…
- **Structure:** 1 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 2 nav/aside element(s), 0 SVG/canvas element(s), 16,460 bytes.

### 790. `superadmindashboard.html`
- **Family:** Other / inspect naming
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/superadmindashboard.html/code.html`
- **Document title:** Super Admin Dashboard — Pharmacy Fantasy
- **Headings:** Governance Dashboard · Governance Modules
- **Opening content/context:** Super Admin Dashboard — Pharmacy Fantasy | Super Admin · All Branches | Last 30 Days | Governance Dashboard | West Bengal Wholesale Network
- **Button labels (sample):** Toggle dark mode
- **Field descriptors (sample):** Branch Filter · Warehouse Filter
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 3 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 17,957 bytes.

### 791. `sys_01_maintenance`
- **Family:** System States
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sys_01_maintenance/code.html`
- **Document title:** SYS-01 Scheduled Maintenance — Pharmacy Fantasy
- **Headings:** Scheduled System Maintenance
- **Opening content/context:** SYS-01 Scheduled Maintenance — Pharmacy Fantasy | Pharmacy Fantasy | Maintenance Window | Scheduled System Maintenance | We are upgrading GST billing and batch ledger indexes for Kolkata Central Hub. Your existing orders and stock records remain safe.
- **Button labels (sample):** Check Availability
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,397 bytes.

### 792. `sys_02_offline`
- **Family:** System States
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sys_02_offline/code.html`
- **Document title:** SYS-02 Offline & Sync Status — Pharmacy Fantasy
- **Headings:** You are currently offline · Sync Queue Status
- **Opening content/context:** SYS-02 Offline & Sync Status — Pharmacy Fantasy | Pharmacy Fantasy | Offline Mode | You are currently offline | Last server sync:
- **Button labels (sample):** Retry Sync
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 2 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 13,463 bytes.

### 793. `sys_03_update_required`
- **Family:** System States
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/sys_03_update_required/code.html`
- **Document title:** SYS-03 Update Required — Pharmacy Fantasy
- **Headings:** Update Required
- **Opening content/context:** SYS-03 Update Required — Pharmacy Fantasy | Pharmacy Fantasy | Version Update | Update Required | A required Pharmacy Fantasy update is available with updated GST HSN validation and FEFO batch locking. Please update to continue.
- **Button labels (sample):** Update & Reload App
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 1 section(s), 0 nav/aside element(s), 0 SVG/canvas element(s), 9,355 bytes.

### 794. `wh_01_warehouse_dashboard`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_01_warehouse_dashboard/code.html`
- **Document title:** WH-01 Warehouse Dashboard — Pharmacy Fantasy
- **Headings:** Warehouse Dashboard · Fulfilment Queue (New, Picking & Packing) · Expiry Warnings (30 / 60 / 90 Days) · Low Stock Alerts · Notifications · Add Product SKU · 1. Medicine Identity & Pack
- **Opening content/context:** WH-01 Warehouse Dashboard — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 7 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,761 bytes.

### 795. `wh_02_product_catalogue`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_02_product_catalogue/code.html`
- **Document title:** WH-02 Product Catalogue — Pharmacy Fantasy
- **Headings:** Product Catalogue · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-02 Product Catalogue — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,596 bytes.

### 796. `wh_03_product_details`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_03_product_details/code.html`
- **Document title:** WH-03 Product Details — Pharmacy Fantasy
- **Headings:** Augmentin 625 Duo · Active Warehouse Batches (FEFO Order) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-03 Product Details — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,653 bytes.

### 797. `wh_06_categories`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_06_categories/code.html`
- **Document title:** WH-06 Categories — Pharmacy Fantasy
- **Headings:** Categories · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-06 Categories — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,585 bytes.

### 798. `wh_07_manufacturers`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_07_manufacturers/code.html`
- **Document title:** WH-07 Manufacturers — Pharmacy Fantasy
- **Headings:** Manufacturers · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-07 Manufacturers — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,634 bytes.

### 799. `wh_08_inventory_dashboard`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_08_inventory_dashboard/code.html`
- **Document title:** WH-08 Inventory Dashboard — Pharmacy Fantasy
- **Headings:** Inventory Dashboard · SKU Stock Breakdown · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-08 Inventory Dashboard — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,060 bytes.

### 800. `wh_09_batch_inventory`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_09_batch_inventory/code.html`
- **Document title:** WH-09 Batch Inventory — Pharmacy Fantasy
- **Headings:** Batch Inventory · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-09 Batch Inventory — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,328 bytes.

### 801. `wh_10_batch_details`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_10_batch_details/code.html`
- **Document title:** WH-10 Batch Details — Pharmacy Fantasy
- **Headings:** Batch BCH-AUG-8812 · FEFO Allocation History · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-10 Batch Details — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,075 bytes.

### 802. `wh_12_barcode_scanner`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_12_barcode_scanner/code.html`
- **Document title:** WH-12 Barcode Scanner — Pharmacy Fantasy
- **Headings:** Barcode Scanner · Camera Scanner · Manual Entry Fallback · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-12 Barcode Scanner — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · text · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text
- **Structure:** 5 form(s), 0 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,140 bytes.

### 803. `wh_13_stock_inward`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_13_stock_inward/code.html`
- **Document title:** WH-13 Stock Inward — Pharmacy Fantasy
- **Headings:** Stock Inward · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-13 Stock Inward — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,185 bytes.

### 804. `wh_14_supplier_purchase_entry`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_14_supplier_purchase_entry/code.html`
- **Document title:** WH-14 Supplier Purchase Entry — Pharmacy Fantasy
- **Headings:** Supplier Purchase Entry · 1. Supplier & Invoice Header · 2. Product Line Items · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-14 Supplier Purchase Entry — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · select · text · date · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select
- **Structure:** 5 form(s), 1 table(s), 7 dialog semantics, 7 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 152,216 bytes.

### 805. `wh_15_supplier_directory`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_15_supplier_directory/code.html`
- **Document title:** WH-15 Supplier Directory — Pharmacy Fantasy
- **Headings:** Supplier Directory · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-15 Supplier Directory — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,249 bytes.

### 806. `wh_17_expected_purchase_deliveries`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_17_expected_purchase_deliveries/code.html`
- **Document title:** WH-17 Expected Purchase Deliveries — Pharmacy Fantasy
- **Headings:** Expected Purchase Deliveries · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-17 Expected Purchase Deliveries — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · Search purchase deliveries · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 7 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 163,506 bytes.

### 807. `wh_18_purchase_receiving_grn_stepper`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_18_purchase_receiving_grn_stepper/code.html`
- **Document title:** WH-18 Purchase Receiving & GRN Stepper — Pharmacy Fantasy
- **Headings:** Purchase Receiving & GRN Stepper · Product Line Matching & Batch Entry · Discrepancy & Partial Receiving · Goods Receipt Summary · Notifications · Add Product SKU · 1. Medicine Identity & Pack
- **Opening content/context:** WH-18 Purchase Receiving & GRN Stepper — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · text · date · text · 8901234567892 · Augmentin batch · Augmentin expiry · Augmentin received · Augmentin damaged
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 9 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 167,420 bytes.

### 808. `wh_18_stock_audit`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_18_stock_audit/code.html`
- **Document title:** WH-18 Stock Audit — Pharmacy Fantasy
- **Headings:** Stock Audit · Expected vs Counted Batches · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-18 Stock Audit — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · Physical counted Augmentin · Physical counted Pan-D · Physical counted Azithral · Physical counted Calpol · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 155,252 bytes.

### 809. `wh_19_expiry_management`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_19_expiry_management/code.html`
- **Document title:** WH-19 Expiry Management — Pharmacy Fantasy
- **Headings:** Expiry Management · Batch Expiry Queue · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-19 Expiry Management — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 152,214 bytes.

### 810. `wh_19_import_supplier_invoice_csv`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_19_import_supplier_invoice_csv/code.html`
- **Document title:** WH-19 Import Supplier Invoice / CSV — Pharmacy Fantasy
- **Headings:** Import Supplier Invoice / CSV · Line-Item SKU Mapping & Validation · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-19 Import Supplier Invoice / CSV — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · file · select · text · Map Azithral SKU · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 155,109 bytes.

### 811. `wh_20_low_stock`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_20_low_stock/code.html`
- **Document title:** WH-20 Low Stock — Pharmacy Fantasy
- **Headings:** Low Stock Alerts · Replenishment Queue (4 SKUs) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-20 Low Stock — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,591 bytes.

### 812. `wh_20_warehouse_supplier_details`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_20_warehouse_supplier_details/code.html`
- **Document title:** WH-20 Warehouse Supplier Details — Pharmacy Fantasy
- **Headings:** Eastern Pharma C&F · Expected & Recent Inward Deliveries · Dispatch & Billing Contact · Recent Variance Notes · Notifications · Add Product SKU · 1. Medicine Identity & Pack
- **Opening content/context:** WH-20 Warehouse Supplier Details — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 8 section(s), 11 nav/aside element(s), 0 SVG/canvas element(s), 155,437 bytes.

### 813. `wh_21_near_expiry_fefo_queue`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_21_near_expiry_fefo_queue/code.html`
- **Document title:** WH-21 Near-Expiry & FEFO Queue — Pharmacy Fantasy
- **Headings:** Near-Expiry & FEFO Priority Queue · FEFO Active Batches · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-21 Near-Expiry & FEFO Queue — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,408 bytes.

### 814. `wh_21_stock_movement`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_21_stock_movement/code.html`
- **Document title:** WH-21 Stock Movement — Pharmacy Fantasy
- **Headings:** Stock Movement · Movement Timeline · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-21 Stock Movement — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,139 bytes.

### 815. `wh_22_expired_stock_quarantine`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_22_expired_stock_quarantine/code.html`
- **Document title:** WH-22 Expired Stock Quarantine — Pharmacy Fantasy
- **Headings:** Expired Stock Quarantine · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-22 Expired Stock Quarantine — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,409 bytes.

### 816. `wh_22_new_orders_queue`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_22_new_orders_queue/code.html`
- **Document title:** WH-22 New Orders Queue — Pharmacy Fantasy
- **Headings:** New Orders Queue · Fulfilment Queue · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-22 New Orders Queue — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · Search orders · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 156,760 bytes.

### 817. `wh_23_low_stock_reorder_floor`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_23_low_stock_reorder_floor/code.html`
- **Document title:** WH-23 Low Stock & Reorder Floor — Pharmacy Fantasy
- **Headings:** Low Stock & Reorder Floor · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-23 Low Stock & Reorder Floor — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,166 bytes.

### 818. `wh_24_damaged_quarantine_stock`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_24_damaged_quarantine_stock/code.html`
- **Document title:** WH-24 Damaged & Quarantine Stock — Pharmacy Fantasy
- **Headings:** Damaged & Quarantine Stock · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-24 Damaged & Quarantine Stock — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,923 bytes.

### 819. `wh_24_fefo_allocation`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_24_fefo_allocation/code.html`
- **Document title:** WH-24 FEFO Allocation — Pharmacy Fantasy
- **Headings:** FEFO Allocation — ORD-2026-4918 · Augmentin 625 Duo — Required: 55 Strips (50 Paid + 5 Free) · Excluded / Ineligible Batches (Never Allocated) · Allocation Preview Summary (All Order Lines) · Notifications · Add Product SKU · 1. Medicine Identity & Pack
- **Opening content/context:** WH-24 FEFO Allocation — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 7 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 152,159 bytes.

### 820. `wh_25_picking_list`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_25_picking_list/code.html`
- **Document title:** WH-25 Picking List — Pharmacy Fantasy
- **Headings:** Picking List — ORD-2026-4918 · Bay A — Rack A-02 · Bay C — Rack C-01 · Bay R — Rack R-04 · Notifications · Add Product SKU · 1. Medicine Identity & Pack
- **Opening content/context:** WH-25 Picking List — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · checkbox · checkbox · checkbox · checkbox · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets
- **Structure:** 4 form(s), 0 table(s), 7 dialog semantics, 7 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,958 bytes.

### 821. `wh_25_stock_adjustments_reason_codes`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_25_stock_adjustments_reason_codes/code.html`
- **Document title:** WH-25 Stock Adjustments & Reason Codes — Pharmacy Fantasy
- **Headings:** Stock Adjustments & Reason Codes · New Stock Adjustment · Recent Stock Movement & Adjustment Timeline · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-25 Stock Adjustments & Reason Codes — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · text · select · number · text · textarea · e.g., Azithral 500 · e.g., Azithromycin 500mg · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,638 bytes.

### 822. `wh_26_physical_stock_audit_cycle_count`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_26_physical_stock_audit_cycle_count/code.html`
- **Document title:** WH-26 Physical Stock Audit & Cycle Count — Pharmacy Fantasy
- **Headings:** Physical Stock Audit & Cycle Count · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-26 Physical Stock Audit & Cycle Count — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · Augmentin physical count · Telma physical count · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,838 bytes.

### 823. `wh_26_picking_verification`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_26_picking_verification/code.html`
- **Document title:** WH-26 Picking Verification — Pharmacy Fantasy
- **Headings:** Picking Verification — ORD-2026-4918 · Scan or Manual Batch Entry · Verification Checklist · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-26 Picking Verification — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · text · number · checkbox · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select
- **Structure:** 5 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,046 bytes.

### 824. `wh_27_packing`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_27_packing/code.html`
- **Document title:** WH-27 Packing — Pharmacy Fantasy
- **Headings:** Packing — ORD-2026-4918 · Picked Item & Carton Grouping · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-27 Packing — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · Carton for Augmentin 8740 · Carton for Augmentin 8812 · Carton for Pan-D · Carton for Azithral · number · text · checkbox · e.g., Azithral 500
- **Structure:** 5 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,874 bytes.

### 825. `wh_27_warehouse_orders_overview`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_27_warehouse_orders_overview/code.html`
- **Document title:** WH-27 Warehouse Orders Overview — Pharmacy Fantasy
- **Headings:** Warehouse Order Fulfillment · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-27 Warehouse Orders Overview — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,003 bytes.

### 826. `wh_28_packed_orders`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_28_packed_orders/code.html`
- **Document title:** WH-28 Packed Orders — Pharmacy Fantasy
- **Headings:** Packed Orders · Ready-to-Dispatch Queue (4 Orders · 7 Cartons) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-28 Packed Orders — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,588 bytes.

### 827. `wh_28_warehouse_picking_queue`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_28_warehouse_picking_queue/code.html`
- **Document title:** WH-28 Warehouse Picking Queue — Pharmacy Fantasy
- **Headings:** Warehouse Picking Queue · Saha Medical Hall · New Life Pharmacy · Metro Health Clinic · Notifications · Add Product SKU · 1. Medicine Identity & Pack
- **Opening content/context:** WH-28 Warehouse Picking Queue — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 0 table(s), 7 dialog semantics, 4 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,697 bytes.

### 828. `wh_29_delivery_assignment`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_29_delivery_assignment/code.html`
- **Document title:** WH-29 Delivery Assignment — Pharmacy Fantasy
- **Headings:** Delivery Assignment · Available Delivery Staff · Assigned Orders & Stops Review · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-29 Delivery Assignment — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · driver · driver · driver · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,547 bytes.

### 829. `wh_29_warehouse_order_detail`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_29_warehouse_order_detail/code.html`
- **Document title:** WH-29 Warehouse Order Detail — Pharmacy Fantasy
- **Headings:** Saha Medical Hall · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-29 Warehouse Order Detail — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,153 bytes.

### 830. `wh_30_delivery_challan`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_30_delivery_challan/code.html`
- **Document title:** WH-30 Delivery Challan — Pharmacy Fantasy
- **Headings:** Delivery Challan · CHL-2026-1209 · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-30 Delivery Challan — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 4 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 152,043 bytes.

### 831. `wh_30_fefo_batch_allocation`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_30_fefo_batch_allocation/code.html`
- **Document title:** WH-30 FEFO Batch Allocation — Pharmacy Fantasy
- **Headings:** FEFO Batch Allocation & Stock Check · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-30 FEFO Batch Allocation — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,778 bytes.

### 832. `wh_31_challan_details`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_31_challan_details/code.html`
- **Document title:** WH-31 Challan Details — Pharmacy Fantasy
- **Headings:** Challan CHL-2026-1209 · Dispatched Batch Lines · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-31 Challan Details — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,683 bytes.

### 833. `wh_31_tablet_desktop_order_picking`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_31_tablet_desktop_order_picking/code.html`
- **Document title:** WH-31 Tablet & Desktop Order Picking — Pharmacy Fantasy
- **Headings:** Order Picking — Saha Medical Hall · Shortage Report (1 Line with Discrepancy) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-31 Tablet & Desktop Order Picking — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · Augmentin picked · Pan-D picked · Telma picked · Dolo picked · select · select · e.g., Azithral 500 · e.g., Azithromycin 500mg
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,443 bytes.

### 834. `wh_32_challan_returns`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_32_challan_returns/code.html`
- **Document title:** WH-32 Challan Returns — Pharmacy Fantasy
- **Headings:** Challan Returns · Rejected Items & Return Reason · Stock Reconciliation Preview · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-32 Challan Returns — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · text · select · number · select · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets
- **Structure:** 5 form(s), 0 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,557 bytes.

### 835. `wh_32_order_packing_quality_check`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_32_order_packing_quality_check/code.html`
- **Document title:** WH-32 Order Packing & Quality Check — Pharmacy Fantasy
- **Headings:** Order Packing & Final Quality Check · Packing & Final QC Checklist · Packaging Label Preview · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-32 Order Packing & Quality Check — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · checkbox · checkbox · checkbox · number · text · text · e.g., Azithral 500 · e.g., Azithromycin 500mg
- **Structure:** 4 form(s), 0 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,191 bytes.

### 836. `wh_33_gst_invoice_generation`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_33_gst_invoice_generation/code.html`
- **Document title:** WH-33 GST Invoice Generation — Pharmacy Fantasy
- **Headings:** GST Invoice Generation · Invoice Line Items (Demo Calculation) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-33 GST Invoice Generation — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 154,098 bytes.

### 837. `wh_33_packed_dispatch_ready_orders`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_33_packed_dispatch_ready_orders/code.html`
- **Document title:** WH-33 Packed & Dispatch-Ready Orders — Pharmacy Fantasy
- **Headings:** Packed & Dispatch-Ready Orders · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-33 Packed & Dispatch-Ready Orders — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,343 bytes.

### 838. `wh_34_cancelled_shortage_orders`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_34_cancelled_shortage_orders/code.html`
- **Document title:** WH-34 Cancelled & Shortage Orders — Pharmacy Fantasy
- **Headings:** Cancelled & Shortage Orders · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-34 Cancelled & Shortage Orders — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,963 bytes.

### 839. `wh_34_invoice_details`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_34_invoice_details/code.html`
- **Document title:** WH-34 Invoice Details — Pharmacy Fantasy
- **Headings:** Invoice INV-2026-8841 · Billed Items & Tax Breakdown (Demo) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-34 Invoice Details — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 152,258 bytes.

### 840. `wh_35_invoice_pdf_preview`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_35_invoice_pdf_preview/code.html`
- **Document title:** WH-35 Invoice PDF Preview — Pharmacy Fantasy
- **Headings:** Invoice PDF Preview · Pharmacy Fantasy Distributors Pvt Ltd · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-35 Invoice PDF Preview — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 4 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,770 bytes.

### 841. `wh_35_warehouse_delivery_challans`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_35_warehouse_delivery_challans/code.html`
- **Document title:** WH-35 Warehouse Delivery Challans — Pharmacy Fantasy
- **Headings:** Delivery Challans · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-35 Warehouse Delivery Challans — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,472 bytes.

### 842. `wh_36_generate_delivery_challan`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_36_generate_delivery_challan/code.html`
- **Document title:** WH-36 Generate Delivery Challan — Pharmacy Fantasy
- **Headings:** Generate Delivery Challan · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-36 Generate Delivery Challan — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · select · text · text · text · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets
- **Structure:** 4 form(s), 0 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,703 bytes.

### 843. `wh_36_invoice_returns`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_36_invoice_returns/code.html`
- **Document title:** WH-36 Invoice Returns — Pharmacy Fantasy
- **Headings:** Invoice Returns · Returned Item & Batch · Tax Reversal & Disposition Preview (Demo) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-36 Invoice Returns — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · select · select · number · select · select · e.g., Azithral 500 · e.g., Azithromycin 500mg · select
- **Structure:** 5 form(s), 0 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,877 bytes.

### 844. `wh_37_challan_print_pdf_preview`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_37_challan_print_pdf_preview/code.html`
- **Document title:** WH-37 Challan Print & PDF Preview — Pharmacy Fantasy
- **Headings:** Challan Preview — DC-2026-1184 · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-37 Challan Print & PDF Preview — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 4 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,539 bytes.

### 845. `wh_37_credit_note`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_37_credit_note/code.html`
- **Document title:** WH-37 Credit Note — Pharmacy Fantasy
- **Headings:** Credit Note CN-2026-0312 · Returned Items · Tax Reversal Summary (Demo) · Retailer Ledger Credit Preview (Demo) · Notifications · Add Product SKU · 1. Medicine Identity & Pack
- **Opening content/context:** WH-37 Credit Note — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 7 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,031 bytes.

### 846. `wh_38_advance_payment_entry`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_38_advance_payment_entry/code.html`
- **Document title:** WH-38 Advance Payment Entry — Pharmacy Fantasy
- **Headings:** Advance Payment Entry · ADV-2026-0411 · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-38 Advance Payment Entry — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · select · number · select · text · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets
- **Structure:** 5 form(s), 0 table(s), 7 dialog semantics, 4 section(s), 11 nav/aside element(s), 0 SVG/canvas element(s), 149,901 bytes.

### 847. `wh_38_warehouse_tax_invoices`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_38_warehouse_tax_invoices/code.html`
- **Document title:** WH-38 Warehouse Tax Invoices — Pharmacy Fantasy
- **Headings:** GST Tax Invoices · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-38 Warehouse Tax Invoices — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,844 bytes.

### 848. `wh_39_generate_gst_tax_invoice`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_39_generate_gst_tax_invoice/code.html`
- **Document title:** WH-39 Generate GST Tax Invoice — Pharmacy Fantasy
- **Headings:** Generate GST Tax Invoice · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-39 Generate GST Tax Invoice — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · select · text · text · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select
- **Structure:** 4 form(s), 0 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,170 bytes.

### 849. `wh_39_payment_collection`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_39_payment_collection/code.html`
- **Document title:** WH-39 Payment Collection — Pharmacy Fantasy
- **Headings:** Payment Collection · Payment Details · Invoice Allocation Preview (Demo) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-39 Payment Collection — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · number · select · text · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select
- **Structure:** 5 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,988 bytes.

### 850. `wh_40_gst_invoice_print_pdf_preview`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_40_gst_invoice_print_pdf_preview/code.html`
- **Document title:** WH-40 GST Invoice Print & PDF Preview — Pharmacy Fantasy
- **Headings:** Tax Invoice — INV-PF-26-2941 · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-40 GST Invoice Print & PDF Preview — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 4 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,095 bytes.

### 851. `wh_40_retailer_ledger`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_40_retailer_ledger/code.html`
- **Document title:** WH-40 Retailer Ledger — Pharmacy Fantasy
- **Headings:** Retailer Ledger · Ledger Entries (Demo) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-40 Retailer Ledger — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,801 bytes.

### 852. `wh_41_pre_invoice_challan_returns`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_41_pre_invoice_challan_returns/code.html`
- **Document title:** WH-41 Pre-Invoice Challan Returns — Pharmacy Fantasy
- **Headings:** Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-41 Pre-Invoice Challan Returns — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,041 bytes.

### 853. `wh_42_post_invoice_sales_returns`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_42_post_invoice_sales_returns/code.html`
- **Document title:** WH-42 Post-Invoice Sales Returns — Pharmacy Fantasy
- **Headings:** Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-42 Post-Invoice Sales Returns — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,146 bytes.

### 854. `wh_43_warehouse_credit_notes`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_43_warehouse_credit_notes/code.html`
- **Document title:** WH-43 Warehouse Credit Notes — Pharmacy Fantasy
- **Headings:** Credit Notes (Post-Invoice Returns) · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-43 Warehouse Credit Notes — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,396 bytes.

### 855. `wh_44_payment_collection_records`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_44_payment_collection_records/code.html`
- **Document title:** WH-44 Payment Collection Records — Pharmacy Fantasy
- **Headings:** Payment Collection Records · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-44 Payment Collection Records — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,842 bytes.

### 856. `wh_45_advance_receipts`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_45_advance_receipts/code.html`
- **Document title:** WH-45 Advance Receipts — Pharmacy Fantasy
- **Headings:** Advance Receipts · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-45 Advance Receipts — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,133 bytes.

### 857. `wh_46_customer_ledger_view`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_46_customer_ledger_view/code.html`
- **Document title:** WH-46 Customer Ledger View — Pharmacy Fantasy
- **Headings:** Customer Ledger — Saha Medical Hall · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-46 Customer Ledger View — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,464 bytes.

### 858. `wh_47_warehouse_stock_transfers`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_47_warehouse_stock_transfers/code.html`
- **Document title:** WH-47 Warehouse Stock Transfers — Pharmacy Fantasy
- **Headings:** Warehouse Stock Transfers · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-47 Warehouse Stock Transfers — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 150,213 bytes.

### 859. `wh_48_transfer_detail_transit_tracking`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_48_transfer_detail_transit_tracking/code.html`
- **Document title:** WH-48 Transfer Detail & Transit Tracking — Pharmacy Fantasy
- **Headings:** Kolkata Central → Siliguri Depot · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-48 Transfer Detail & Transit Tracking — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,868 bytes.

### 860. `wh_49_destination_transfer_receipt`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_49_destination_transfer_receipt/code.html`
- **Document title:** WH-49 Destination Transfer Receipt — Pharmacy Fantasy
- **Headings:** Receive Inter-Warehouse Transfer · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-49 Destination Transfer Receipt — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · Dolo verified received · Dolo damaged · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 149,121 bytes.

### 861. `wh_50_warehouse_deliveries_dispatch`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_50_warehouse_deliveries_dispatch/code.html`
- **Document title:** WH-50 Warehouse Deliveries & Dispatch — Pharmacy Fantasy
- **Headings:** Warehouse Deliveries & Dispatch · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-50 Warehouse Deliveries & Dispatch — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 148,707 bytes.

### 862. `wh_51_dispatch_ready_staging`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_51_dispatch_ready_staging/code.html`
- **Document title:** WH-51 Dispatch-Ready Staging — Pharmacy Fantasy
- **Headings:** Dispatch-Ready Staging · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-51 Dispatch-Ready Staging — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 7 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 157,945 bytes.

### 863. `wh_52_delivery_staff_handover`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_52_delivery_staff_handover/code.html`
- **Document title:** WH-52 Delivery Staff Handover — Pharmacy Fantasy
- **Headings:** Delivery Staff Handover · 1. Select Dispatch-Ready Orders & Scan Cartons · 2. Driver & Custody Handover · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-52 Delivery Staff Handover — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · Include ORD-2026-8841 · Include ORD-2026-8845 · Include ORD-2026-8854 · select · password · e.g., Azithral 500 · e.g., Azithromycin 500mg · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 152,908 bytes.

### 864. `wh_53_delivery_handover_detail`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_53_delivery_handover_detail/code.html`
- **Document title:** WH-53 Delivery Handover Detail — Pharmacy Fantasy
- **Headings:** TRIP-KOL-14 · Order & Carton Manifest · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo
- **Opening content/context:** WH-53 Delivery Handover Detail — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,658 bytes.

### 865. `wh_54_warehouse_operational_reports`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_54_warehouse_operational_reports/code.html`
- **Document title:** WH-54 Warehouse Operational Reports — Pharmacy Fantasy
- **Headings:** Warehouse Operational Reports · Stock Movement Report · Expiry & Quarantine Report · Picking Productivity Report · Transfer Discrepancy Report · Notifications · Add Product SKU
- **Opening content/context:** WH-54 Warehouse Operational Reports — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 0 table(s), 7 dialog semantics, 5 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,257 bytes.

### 866. `wh_55_stock_movement_report`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_55_stock_movement_report/code.html`
- **Document title:** WH-55 Stock Movement Report — Pharmacy Fantasy
- **Headings:** Stock Movement Report · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-55 Stock Movement Report — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 153,437 bytes.

### 867. `wh_56_expiry_quarantine_report`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_56_expiry_quarantine_report/code.html`
- **Document title:** WH-56 Expiry & Quarantine Report — Pharmacy Fantasy
- **Headings:** Expiry & Quarantine Report · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-56 Expiry & Quarantine Report — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,702 bytes.

### 868. `wh_57_picking_productivity_report`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_57_picking_productivity_report/code.html`
- **Document title:** WH-57 Picking Productivity Report — Pharmacy Fantasy
- **Headings:** Picking Productivity Report · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-57 Picking Productivity Report — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 151,228 bytes.

### 869. `wh_58_transfer_discrepancy_report`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_58_transfer_discrepancy_report/code.html`
- **Document title:** WH-58 Transfer Discrepancy Report — Pharmacy Fantasy
- **Headings:** Transfer Discrepancy Report · Notifications · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack
- **Opening content/context:** WH-58 Transfer Discrepancy Report — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select
- **Structure:** 4 form(s), 1 table(s), 7 dialog semantics, 6 section(s), 10 nav/aside element(s), 0 SVG/canvas element(s), 152,560 bytes.

### 870. `wh_59_create_stock_transfer`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_59_create_stock_transfer/code.html`
- **Document title:** WH-59 Create Inter-Warehouse Stock Transfer — Pharmacy Fantasy
- **Headings:** Create Inter-Warehouse Stock Transfer · No Transferable Batches Selected · Unable to Load Hub Inventory · Permission Denied (AUTH-10) · Transfer Request TRF-2026-0415 Created · 1. Source & Destination Hubs · 2. FEFO Batch Line Items
- **Opening content/context:** WH-59 Create Inter-Warehouse Stock Transfer — Pharmacy Fantasy | Pharmacy Fantasy | Warehouse Operator | Filter Warehouse Operator pages | Warehouse Hub
- **Button labels (sample):** Expand sidebar · Collapse sidebar · Close navigation · Order Details · Add Batch · Purchase Details · Stock Adjustment · Add Product · Edit Product · SB Suman Biswas Warehouse Operator · Open navigation menu · Toggle theme
- **Field descriptors (sample):** Jump to page... · Search SKU, batch #, rack, order or challan... · select · select · select · text · Transfer quantity for Augmentin 625 Duo · Transfer quantity for Pan-D Capsules · e.g., Azithral 500 · e.g., Azithromycin 500mg
- **Structure:** 5 form(s), 1 table(s), 7 dialog semantics, 11 section(s), 11 nav/aside element(s), 0 SVG/canvas element(s), 166,136 bytes.

### 871. `wh_app_warehouse_complete_workspace_14_modules`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_app_warehouse_complete_workspace_14_modules/code.html`
- **Document title:** WH-APP — Warehouse Complete Workspace | Pharmacy Fantasy
- **Headings:** Warehouse Dashboard · Record Details
- **Opening content/context:** WH-APP — Warehouse Complete Workspace | Pharmacy Fantasy | PF | Pharmacy Fantasy | WAREHOUSE_MGR | Debashis Bose · WH-KOL-01
- **Button labels (sample):** Toggle Dark Mode · Start Next Pick
- **Field descriptors (sample):** Jump to module...
- **Structure:** 0 form(s), 0 table(s), 0 dialog semantics, 4 section(s), 3 nav/aside element(s), 0 SVG/canvas element(s), 67,773 bytes.

### 872. `wh_select_warehouse_selection`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_select_warehouse_selection/code.html`
- **Document title:** WH-SELECT Warehouse Selection — Pharmacy Fantasy
- **Headings:** Select Active Warehouse · Add Product SKU · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing · Edit Product — Augmentin 625 Duo · 1. Medicine Identity & Pack · 2. HSN, GST & Trade Pricing
- **Opening content/context:** WH-SELECT Warehouse Selection — Pharmacy Fantasy | Pharmacy Fantasy · Warehouse Workspace | Route: | /warehouse/select | · Role: WAREHOUSE
- **Button labels (sample):** Toggle dark theme · All Hubs (4) · Assigned to Me (3) · Cold-Chain Enabled (2) · Reset Filters · Close add product panel · Cancel · Save Product SKU · Close edit product panel · Cancel · Update Product · Close add batch panel
- **Field descriptors (sample):** Search warehouses · e.g., Azithral 500 · e.g., Azithromycin 500mg · select · e.g., Strip of 5 Tablets · select · select · text · select · 119.50
- **Structure:** 4 form(s), 0 table(s), 6 dialog semantics, 9 section(s), 6 nav/aside element(s), 0 SVG/canvas element(s), 88,824 bytes.

### 873. `wh_warehouse_application_32_routes`
- **Family:** Warehouse
- **HTML file:** `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/wh_warehouse_application_32_routes/code.html`
- **Document title:** Warehouse Operations — Pharmacy Fantasy
- **Headings:** Warehouse Record
- **Opening content/context:** Warehouse Operations — Pharmacy Fantasy | WH | Pharmacy Fantasy | Warehouse Operations | Active Scope:
- **Button labels (sample):** Switch Warehouse · FEFO Allocation · Close
- **Field descriptors (sample):** Select Authorized Warehouse
- **Structure:** 0 form(s), 0 table(s), 1 dialog semantics, 0 section(s), 1 nav/aside element(s), 0 SVG/canvas element(s), 106,203 bytes.

## 14. Duplicate files detected

Exact normalized HTML duplicate detection found the following groups. These should be treated as duplicates or intentionally equivalent variants until the canonical route manifest proves otherwise.

- `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/public_website_22_routes_desktop/code.html` ; `stitch_remix_of_remix_of_remix_of_remix_of_pharma_b2b_distribution_platform/public_website_22_routes_tablet/code.html`

## 15. Final recommendation

Build **one Pharmacy Fantasy Design System v2** with shared foundations and domain-specific component libraries. Do not create five disconnected kits or individually redesign 873 files. The correct structure is:

1. **Foundation layer:** tokens, typography, spacing, breakpoints, elevation, motion, iconography, localization and accessibility.
2. **Core component layer:** shell, navigation, buttons, fields, cards, tables, filters, overlays, feedback, charts, files and status components.
3. **Pharmacy domain layer:** medicine, batch/FEFO, stock, procurement, orders, fulfilment, delivery/POD, GST/finance, credit/ledger, chemist KYC and governance.
4. **Role composition layer:** Super Admin, Operations Admin, Warehouse, Delivery and Retail Chemist templates.
5. **Page templates layer:** dashboard, list, detail, create/edit, wizard, workbench, report, settings, auth, mobile task flow and system-state templates.
6. **Quality layer:** accessibility, responsive, interaction, visual regression, localization, route coverage and permission tests.

Only after the canonical route/variant manifest is agreed should individual screens be migrated to the new kit.



---

# Appendix A — Existing UI kits used vs missing UI/UX kits

## A1. What the current Stitch export actually uses

This section distinguishes **libraries/frameworks detected in the HTML source** from **design-system capabilities visible in the screens**. A CDN dependency is not, by itself, proof that a complete component kit exists.

| Existing kit / dependency | Evidence in the 873 HTML files | Current use | Assessment |
|---|---:|---|---|
| Tailwind CSS CDN | 828 files | Utility classes for layout, spacing, color, typography, responsive behavior, borders, shadows and dark mode | **Used extensively; needs consolidation** into semantic, versioned project components and tokens |
| Lucide icons CDN | 812 files | Iconography, commonly via Lucide scripts/attributes | **Used extensively; standardize** icon names, sizes, stroke, accessibility and package version |
| Google Fonts | 873 files | Web font loading; mostly Inter, Noto Sans Bengali and Source Code Pro, with some alternate font combinations | **Used; needs a single approved typography specification** and production font-loading strategy |
| Custom HTML/CSS/JavaScript | Present across the export | Screen markup, page-specific styles and prototype interactions | **Used; not yet a governed component architecture** |
| Responsive utility patterns | 873 files contain layout utility patterns; `grid` in 768, `flex` in 873 | Grid/flex layouts, breakpoints and responsive utility classes | **Partially used; needs breakpoint and layout standards** |
| Dark-mode utility patterns | 802 files | `dark:` class variants | **Used in many screens; needs token-based parity and systematic QA** |
| Hover/focus patterns | Hover in 546 files; focus in 366 files | Interaction styling and some focus treatment | **Partially used; keyboard and focus behavior need a full standard** |
| Screen-reader utility patterns | `sr-only` in 312 files | Some visually hidden accessibility labels/content | **Partially used; does not establish WCAG conformance** |
| Disabled-state utility patterns | `disabled:` in 51 files | Disabled styling in a subset of screens | **Partial; disabled/read-only states need consistent coverage** |
| Animation utility patterns | `animate-` in 7 files; transition patterns in 870 | Basic transition and a small amount of animation | **Partial; define motion tokens and reduced-motion behavior** |

### Dependencies not detected as an established shared framework

The following names/patterns were not detected in the HTML export scan. This means they are **not evidenced in the supplied HTML**, not that they are prohibited or unavailable elsewhere in the project.

| Kit / library | Detection result | Recommendation |
|---|---|---|
| React | Not detected | Optional implementation choice; not required to define the design system |
| Vue | Not detected | Not needed unless the frontend architecture selects Vue |
| Material UI / MUI | Not detected | Do not add solely for visual styling; it would introduce a second component language |
| Radix UI | Not detected | Consider accessible primitives if the production frontend uses React |
| shadcn/ui | Not detected | Optional starting point for React components; adapt to Pharmacy Fantasy tokens rather than adopting its defaults unchanged |
| Bootstrap / Bootstrap Icons | Not detected | Do not introduce alongside Tailwind without a clear migration decision |
| Font Awesome | Not detected | Avoid a second icon system; standardize on Lucide unless a documented gap exists |
| Chart.js / ApexCharts | Not detected | Chart implementation is not established by this scan; choose one charting approach after defining dashboard/report requirements |
| Leaflet / Google Maps JS | Not detected | Map/navigation screens need a separately selected mapping integration if live maps are required |
| DataTables | Not detected | Build a project-owned data-table pattern or select a table engine in the implementation architecture |
| Alpine.js / HTMX | Not detected | No evidence that these are part of the current screen implementation |

## A2. Current UI/UX kit coverage matrix

**Legend:** Used = visible source evidence exists; Partial = some screens or primitives show the pattern, but consistency/coverage is not established; Missing / not evidenced = no reliable reusable implementation was found in this export, or the capability is not demonstrated by the HTML source.

| UI/UX kit category | Current status | Evidence / gap | Required kit work |
|---|---|---|---|
| Brand color and surface styling | Partial | Utility classes and per-screen colors exist; one enforced semantic palette is not established | Create semantic color tokens for brand, text, surface, border, focus, success, warning, danger, info and domain statuses |
| Typography system | Partial | Fonts load across all 873 files, but font combinations and weights vary | Approve type scale, weights, line heights, Bengali fallback and numeric typography |
| Spacing and sizing tokens | Partial | Tailwind spacing utilities are widespread | Define semantic spacing, control heights, card padding, page gutters and density modes |
| Radius, border and elevation | Partial | Rounded, border and shadow utilities are widespread | Standardize radius, border, shadow and overlay tokens |
| Responsive grid and flex layouts | Used | Responsive utility patterns are widespread | Define canonical breakpoints and role-specific responsive layout rules |
| App shells by role | Partial | Role-specific screen families exist | Create reusable Super Admin, Operations Admin, Warehouse, Delivery and Chemist shells |
| Sidebar, topbar and bottom navigation | Partial | Navigation elements exist in screen markup | Standardize active, collapsed, mobile, permission-hidden and contextual states |
| Buttons | Partial | Many button elements exist; labels and interaction handlers vary | Define variants, sizes, icons, loading, disabled, focus and destructive states |
| Form fields | Partial | Inputs, selects and textareas are widespread | Define field primitives, labels, help/error text, validation, async states and compound pharmacy fields |
| Form wizard / stepper | Partial | Multi-step onboarding/workflows appear in screen families | Standardize stepper, save/resume, validation, review and completion patterns |
| Data tables | Partial | Tables and rows are present | Add sortable/filterable/virtualized behavior, bulk actions, column settings, empty/loading/error states and mobile fallback |
| Cards and KPI components | Partial | Cards and dashboard structures appear | Standardize stat, metric, product, batch, order, retailer, delivery and finance cards |
| Charts and report visualizations | Partial / unverified | SVG/canvas elements exist, but a charting library and common chart contract were not detected | Define chart types, legends, units, tooltips, accessible summaries, empty states and tabular alternatives |
| Search and filters | Partial | Search/filter patterns exist in selected screens | Create global search, page search, advanced filters, saved views, filter chips and reset behavior |
| Dialogs and confirmation modals | Partial | Dialog-like markup and overlay examples exist | Standardize accessible modal, destructive confirmation, financial confirmation and unsaved-change dialog |
| Drawers and bottom sheets | Partial | Panel/overlay examples exist in the export | Standardize detail drawer, create/edit drawer, mobile bottom sheet and focus behavior |
| Toasts, alerts and banners | Partial | Feedback patterns occur across screens | Define severity, duration, dismissal, action links and announcement accessibility |
| Loading states and skeletons | Partial / gap | Some loading patterns exist; complete coverage is not established | Create page, table, card, form, chart, upload and background-job skeletons |
| Empty and no-results states | Partial / gap | Some examples exist; not proven across all routes | Create first-use, no-data, no-results, filtered-empty and no-permission variants |
| Error and recovery states | Partial / gap | Error/state screens exist in the export | Standardize field, page, API, network, timeout, partial-failure and retry patterns |
| Offline and sync states | Partial / unverified | Delivery/mobile contexts imply offline needs; full sync-state kit is not established | Create offline banner, queued mutation, sync progress, conflict resolution and retry states |
| Notification and activity system | Partial | Inbox, detail and timeline screens exist | Standardize notification types, unread/read, grouping, filters, preferences and realtime updates |
| Medicine/product components | Partial | Catalogue/product screens and domain suites exist | Standardize molecule, brand, strength, form, pack, manufacturer, SKU, barcode, HSN, tax and price presentation |
| Batch and expiry components | Partial | Inventory/batch/expiry concepts appear | Create batch selector, expiry badge, FEFO marker, ageing, quarantine and recall states |
| Stock and warehouse components | Partial | Stock, inventory and warehouse screens exist | Standardize stock breakdown, bin/rack, stock movement, transfer, adjustment and cycle-count components |
| Procurement and GRN components | Partial | Purchase and receiving workflows exist | Standardize supplier, PO, GRN, invoice match, discrepancy and supplier-payment components |
| Order lifecycle components | Partial | Order queues, details and statuses exist | Standardize order line, status stepper, reservation, shortage, cancellation, return and reorder |
| Picking, packing and dispatch components | Partial | Warehouse fulfilment screens exist | Create scan-first pick, verification, packing, dispatch checklist and manifest components |
| Delivery and POD components | Partial | Delivery workflows exist | Standardize assignment, route, stop, pickup, recipient verification, signature/photo, failed delivery and POD |
| Finance and GST components | Partial | Invoices, challans, payments and ledger screens exist | Standardize tax breakdown, UTR, payment allocation, reconciliation, credit, ageing, refund and credit note |
| Chemist KYC and compliance components | Partial | Onboarding/verification screens exist | Create document upload/review, licence expiry, GSTIN validation, approval/rejection and audit patterns |
| Role and permission management | Partial | Admin and role-related screens exist | Create permission matrix, role editor, scoped access, access-denied and approval patterns |
| Audit and governance components | Partial | Audit/governance screens exist | Standardize immutable event display, actor, timestamp, source, reason and before/after values |
| File/document components | Partial | Uploads and document-related screens appear | Create file picker, preview, download, version, validation, rejection and retention states |
| Print/export templates | Partial / unverified | Invoice/challan/report screens are present | Establish print-safe layouts, PDF export, CSV export, page-break rules and document numbering |
| Localization kit | Partial | Bengali and English screen variants are present | Add translation keys, number/date/currency formats, text expansion rules and language QA |
| Accessibility kit | Partial | ARIA and screen-reader utility evidence exists | Define WCAG 2.2 AA target, keyboard patterns, contrast, focus, labels, error association and screen-reader announcements |
| Motion and reduced-motion kit | Partial | Transitions are common; explicit animation/reduced-motion system is not established | Define motion tokens, progress behavior and reduced-motion alternatives |
| Permission-aware component states | Missing / not evidenced as a shared kit | Role-specific screens do not prove consistent component-level authorization states | Define hidden, disabled, read-only, request-access and forbidden states |
| Real-time freshness and stale-data states | Missing / not evidenced as a shared kit | HTML cannot establish live backend refresh behavior | Define last-updated, stale indicator, refresh, reconnect and conflict behavior |
| Destructive and financial action safety | Missing / not evidenced as a complete shared kit | Individual buttons do not prove impact preview or safe confirmation | Define confirmation summaries, amount/stock impact, reason capture and audit trail |
| Design tokens as a single source of truth | Missing / not evidenced as a governed token package | Utility classes exist, but shared token governance is not proven | Create token source and map it to CSS variables and component themes |
| Component documentation and Storybook-style catalogue | Missing / not evidenced | No complete, versioned component documentation catalogue is demonstrated | Document anatomy, variants, props, states, usage, accessibility and examples |
| Automated visual regression | Missing / not evidenced | HTML export alone cannot prove screenshot QA | Add screenshot baselines for canonical routes and viewport/theme/language variants |
| Interaction and accessibility test suite | Missing / not evidenced | Inline handlers are prototype evidence, not test coverage | Add keyboard, focus, form, permission, responsive and workflow tests |
| Component ownership and versioning | Missing / not evidenced | No governed ownership/deprecation model is established | Assign component owners, versioning, changelog, migration and deprecation policy |

## A3. Recommended kit stack — what to keep, what to add, what not to duplicate

| Layer | Recommended decision | Reason |
|---|---|---|
| CSS and styling | Keep Tailwind as the utility foundation, but pin its version and build semantic component classes/tokens | The export already uses Tailwind heavily; replacing it with another styling system would create unnecessary migration work |
| Icons | Keep Lucide; pin a release and define a controlled icon registry | It is already present in most screens; avoid mixing Lucide, Font Awesome and Bootstrap Icons |
| Typography | Keep Inter + Noto Sans Bengali + a monospace family such as Source Code Pro; approve one exact stack and weights | Existing screens already load these families; normalize the variations |
| Component architecture | Build a Pharmacy Fantasy-owned component library | The HTML export shows repeated markup, not proof of a governed shared component package |
| Accessible primitives | If the production frontend uses React, evaluate Radix UI primitives for dialogs, dropdowns, popovers, tabs and menus | Provides accessible behavior without forcing a complete visual design system |
| Component styling reference | Optionally use shadcn/ui patterns as implementation references, not as a second branded design system | Useful for composable React patterns, but Pharmacy Fantasy must own tokens, variants and domain components |
| Tables | Select one production table engine only after confirming data volume, server pagination, bulk editing and mobile requirements | Do not introduce DataTables by default; the domain needs controlled, role-aware data operations |
| Charts | Select one chart library after the report inventory is finalized | The export does not establish a common chart implementation |
| Maps | Select a map provider/SDK for live delivery tracking only when the backend and licensing requirements are defined | The HTML scan does not show a map SDK |
| Documentation | Maintain a component catalogue with usage, variants, states, responsive behavior, accessibility and ownership | This is missing from the evidence and is essential for consistency |
| QA | Add screenshot, interaction, accessibility, localization and route-coverage testing | A visual prototype is not a production QA result |

## A4. Prioritized missing-kit backlog

### P0 — Build before large-scale screen migration
1. Semantic design tokens and theme variables (light/dark).
2. Five role-aware application shells and responsive navigation.
3. Canonical button, form-field, validation and form-layout kit.
4. Data table, filter, pagination, record-card and detail-panel kit.
5. Modal, drawer, bottom-sheet and confirmation kit.
6. Loading, empty, error, success, offline and permission-denied state kit.
7. Pharmacy product, batch/expiry/FEFO, stock, order and fulfilment components.
8. Accessibility and keyboard interaction standards.
9. Canonical screen/route/variant registry.

### P1 — Build for complete business workflows
1. Procurement, supplier, PO and GRN components.
2. Delivery, route, stop, POD and collection components.
3. GST invoice, challan, payment, UTR reconciliation, credit and ledger components.
4. Chemist KYC, document review and licence-expiry components.
5. Notification, activity, audit and approval components.
6. Charts, reports, print and export components.
7. Bengali localization and number/date/currency formatting.

### P2 — Build for scale and maintainability
1. Component documentation and visual examples.
2. Component ownership, versioning and deprecation policy.
3. Visual regression screenshot suite.
4. Accessibility automation and manual keyboard/screen-reader QA.
5. Real-time/stale-data and offline conflict-resolution patterns.
6. Performance patterns for large tables, search and catalogue lists.

## A5. Final used-vs-missing conclusion

The current Stitch export already has a substantial **visual prototype kit**: Tailwind utility styling, Lucide icons, web fonts, responsive layout patterns, many buttons and forms, tables, role-specific screen families, dark-mode variants, and domain-specific pharmacy workflows.

What is not yet demonstrated is a complete **production-grade design system**: governed tokens, canonical shared components, consistent interaction/state coverage, accessible overlay behavior, component documentation, permission-aware states, real-time/offline behavior, and automated QA.

Therefore, the recommended direction is **not to replace the existing visual language**. Keep and normalize Tailwind, Lucide and the existing typography direction; then build the missing Pharmacy Fantasy-owned design-system layer on top of them.

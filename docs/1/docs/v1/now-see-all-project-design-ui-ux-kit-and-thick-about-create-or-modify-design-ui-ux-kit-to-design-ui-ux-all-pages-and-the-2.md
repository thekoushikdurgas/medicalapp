# Pharmacy Fantasy — Complete Stitch UI/UX Design Kit and All-Screen Redesign Prompt List

I checked the available project documentation again, particularly `frontend.md`, `ui_ux_audit.md` and `TODO.md`.

There is an important distinction: **the existing frontend foundation is not yet a complete implementation of the intended Pharmacy Fantasy product.** The audit describes 14 existing pages and only a very small reusable component library. It also identifies serious responsiveness, accessibility, form-feedback, dark-mode and component-reuse problems. <FileCite ref_id="turn22file0"/> <FileCite ref_id="turn22file1"/> <FileCite ref_id="turn22file10"/>

The existing system already has useful foundations worth preserving:
- Emerald/Slate CSS tokens and light/dark theme concepts.
- Role-aware navigation and authentication guards.
- A SideDrawer pattern.
- Dashboard and data-table foundations.
- Delivery signature/POD concepts. <FileCite ref_id="turn22file6"/>

My recommendation is to **audit and upgrade the existing design kit, not discard it and start an unrelated design system**.

The work should have four major outcomes:

1. A complete master Design Kit.
2. A complete library of reusable components and page templates.
3. Every required screen redesigned for its role and workflow.
4. A verified screen-to-screen navigation and interaction system.

The prompts below are designed to be executed sequentially in your existing Google Stitch Pharmacy Fantasy project.

## 1. Complete execution plan

### Stitch project roadmap

- **Phase A — Existing project audit**

**Prompts 01–04**

Inspect existing frames, pages, components, routes, styles and missing requirements.

- **Phase B — Master Design Kit**

**Prompts 05–13**

Brand, tokens, typography, themes, layouts, navigation and responsive rules.

- **Phase C — Component and template library**

**Prompts 14–22**

Every reusable component, domain component, form, table, overlay and page template.

- **Phase D — Complete screen redesign**

**Prompts 23–32**

Public, authentication, Super Admin, Operations Admin, Warehouse, Shopkeeper and Delivery.

- **Phase E — Connect every screen**

**Prompts 33–36**

Navigation, panels, workflows, database/API mappings and role permissions.

- **Phase F — Final QA and handoff**

**Prompts 37–40**

Responsive, accessibility, interaction, duplicate and coverage audits.

## 2. The complete 40-prompt Stitch pack

<WritingBlock id="73519" variant="document"># PHARMACY FANTASY
# COMPLETE GOOGLE STITCH UI/UX DESIGN KIT + FULL PROJECT REDESIGN

## PROJECT-WIDE INSTRUCTIONS

You are designing Pharmacy Fantasy, a complete pharmaceutical B2B wholesale distribution and pharmacy ordering platform.

Your job is to inspect the existing Stitch project, upgrade its design system, create every missing component, and redesign every required application screen.

Do not create a separate unrelated project. Work inside the existing Pharmacy Fantasy Stitch project.

### Application surfaces

1. Public Website.
2. Super Admin.
3. Operations Admin.
4. Warehouse.
5. Shopkeeper PWA.
6. Delivery Android.

### Authenticated roles

- SUPER_ADMIN
- ADMIN
- WAREHOUSE
- SHOPKEEPER
- DELIVERY

Supplier is not a V1 authenticated role.

### Technical design constraints

- Next.js and TypeScript.
- Semantic CSS and CSS custom properties.
- No Tailwind CSS.
- FastAPI and Strawberry GraphQL.
- Apollo Client.
- PostgreSQL.
- Native Android delivery interface.
- Responsive web applications.

### Core business constraints

- Chemist verification and credit approval are separate processes.
- Unverified chemists cannot access protected trade prices, ordering or financial information.
- Warehouse users only access assigned warehouses.
- Multiple warehouse assignments require warehouse selection.
- Inventory is batch-based and uses FEFO allocation.
- Orders must validate stock and approved credit.
- Delivery completion requires valid proof of delivery.
- Pre-invoice challan returns and post-invoice sales returns are separate processes.
- Financial and stock histories must remain traceable.
- UI permission restrictions must match server-side authorization.
- Supplier management is internal in V1.

### Global Stitch rules

1. Inspect before creating.
2. Reuse existing approved components when suitable.
3. Improve existing screens instead of blindly duplicating them.
4. Create missing screens only when required.
5. Use consistent naming and identifiers.
6. Do not create duplicate routes or duplicate screens.
7. Do not invent backend functionality.
8. Mark proposed API operations as PROPOSED.
9. Do not invent sample operational metrics and present them as live data.
10. Every screen must have meaningful interactions.
11. Every screen must have responsive layouts.
12. All application surfaces must use the same design system.
13. Role-specific applications must have different information hierarchies.
14. Keep a master screen registry.
15. Update coverage after each batch.

---

# PHASE A — EXISTING PROJECT AUDIT

## PROMPT 01 — COMPLETE STITCH PROJECT INVENTORY

Inspect the entire existing Pharmacy Fantasy Stitch project.

Identify all:

- Pages.
- Screens.
- Frames.
- Artboards.
- Components.
- Variants.
- Navigation structures.
- Drawers.
- Modals.
- Popups.
- Forms.
- Tables.
- Charts.
- Icons.
- Design tokens.
- Themes.
- Prototypes.
- Interactive elements.

Create an inventory with:

- Existing screen name.
- Existing screen ID.
- Route.
- Application surface.
- User role.
- Main purpose.
- Components used.
- Responsive variants.
- Design status.
- Redesign requirement.

Do not create new screens yet.

## PROMPT 02 — EXISTING DESIGN KIT AUDIT

Inspect the existing Pharmacy Fantasy UI/UX design system.

Audit:

- Brand identity.
- Color tokens.
- Typography.
- Spacing.
- Grid.
- Layout.
- Icons.
- Buttons.
- Cards.
- Forms.
- Tables.
- Navigation.
- Drawers.
- Modals.
- Notifications.
- Charts.
- Responsive rules.
- Dark mode.
- Accessibility.

Classify every item as:

- KEEP.
- IMPROVE.
- REPLACE.
- CREATE.
- REMOVE.

Preserve good existing foundations.

Do not remove useful Emerald/Slate design tokens without a clear reason.

## PROMPT 03 — COMPLETE SCREEN AND ROUTE GAP ANALYSIS

Compare the existing Stitch project with the complete Pharmacy Fantasy application requirements.

Identify:

- Missing routes.
- Missing screens.
- Missing page variants.
- Missing role-specific pages.
- Missing detail pages.
- Missing creation/edit screens.
- Missing approval screens.
- Missing operational states.
- Missing mobile screens.
- Missing overlays.
- Missing interactions.

Create a gap matrix:

| Application | Required screens | Existing screens | Missing screens | Redesign required |
|---|---:|---:|---:|---:|

Do not assume every planned route already exists.

## PROMPT 04 — MASTER REDESIGN REGISTRY

Create a master registry for every required Pharmacy Fantasy screen.

Each screen must have:

- Unique screen ID.
- Screen name.
- Route.
- Role.
- Application surface.
- Page category.
- Business purpose.
- Parent screen.
- Child screens.
- Required components.
- Database entities.
- API operations.
- Navigation connections.
- Responsive requirements.
- Design status.
- QA status.

Maintain this registry throughout the project.

---

# PHASE B — MASTER DESIGN KIT

## PROMPT 05 — MASTER BRAND AND DESIGN FOUNDATION

Create the official Pharmacy Fantasy design foundation.

Brand personality:

- Professional.
- Trustworthy.
- Clinical.
- Modern.
- Enterprise-grade.
- Efficient.
- Reliable.

Use the existing Emerald and Slate brand direction.

Create a consistent visual language across all six application surfaces.

Design a master Design Kit overview page.

## PROMPT 06 — COMPLETE COLOR TOKEN SYSTEM

Create all color tokens.

Include:

- Primary Emerald 50–950.
- Secondary colors.
- Slate neutral 50–950.
- Background colors.
- Surface colors.
- Elevated surfaces.
- Border colors.
- Primary and secondary text.
- Muted text.
- Focus colors.
- Success.
- Warning.
- Danger.
- Information.
- Disabled.
- Overlay.

Define exact HEX values.

Show color usage examples and incorrect usage.

All semantic colors must remain readable in both themes.

## PROMPT 07 — TYPOGRAPHY SYSTEM

Create the full typography scale.

Include:

- Display.
- H1.
- H2.
- H3.
- H4.
- Body large.
- Body.
- Body small.
- Caption.
- Label.
- Overline.
- Monospace.

Define font sizes, weights, line heights and letter spacing.

Create typography examples for:

- Product names.
- Medicine composition.
- Batch numbers.
- Expiry dates.
- Quantities.
- GST.
- INR currency.
- Invoice numbers.
- Order numbers.
- Financial summaries.
- Tables.
- Forms.

Use tabular numerals for financial values.

## PROMPT 08 — SPACING, GRID AND LAYOUT TOKENS

Create the full spacing and layout system.

Include:

- 4px base spacing.
- Padding.
- Margins.
- Gaps.
- Page containers.
- Content widths.
- Sidebar dimensions.
- Header heights.
- Card dimensions.
- Grid columns.
- Border radii.
- Shadows.
- Elevation.
- Z-index.
- Transitions.
- Breakpoints.

Create a visual reference page.

## PROMPT 09 — LIGHT AND DARK THEME

Create complete light and dark theme variants.

Every component must support:

- Light.
- Dark.
- Hover.
- Focus.
- Active.
- Selected.
- Disabled.
- Error.
- Success.
- Loading.

Include theme examples for:

- Dashboard.
- Tables.
- Forms.
- Drawers.
- Modals.
- Product cards.
- Charts.
- Notifications.
- Navigation.

No component may depend on hardcoded theme-specific colors.

## PROMPT 10 — RESPONSIVE DESIGN SYSTEM

Define layouts for:

- 360px.
- 375px.
- 390px.
- 430px.
- 768px.
- 1024px.
- 1280px.
- 1440px.
- 1920px.

Create rules for:

- Desktop sidebar.
- Collapsed sidebar.
- Mobile drawer navigation.
- Responsive header.
- Content columns.
- Responsive tables.
- Mobile cards.
- Forms.
- Drawers.
- Modals.
- Charts.
- Sticky actions.
- Mobile bottom navigation.

Do not simply shrink desktop screens.

## PROMPT 11 — ICONOGRAPHY AND VISUAL ASSET SYSTEM

Create a consistent SVG icon system using Lucide-style icons.

Create categories for:

- Dashboard.
- Medicine.
- Products.
- Inventory.
- Warehouse.
- Orders.
- Procurement.
- Delivery.
- Payments.
- Finance.
- Users.
- Security.
- Notifications.
- Settings.
- Reports.

Create consistent illustrations for:

- Empty states.
- Onboarding.
- No search results.
- Verification pending.
- Verification rejected.
- Delivery success.
- Network errors.

Do not use emoji as structural navigation icons.

## PROMPT 12 — SIX APPLICATION SHELLS

Create six independent application shells using one design language.

### Public website shell
- Public header.
- Main navigation.
- Search.
- Footer.
- Responsive mobile menu.

### Super Admin shell
- Global sidebar.
- Topbar.
- Global search.
- Organization selector.
- Notifications.
- Profile.
- Breadcrumb.
- Main content.
- Context panel.

### Operations Admin shell
- Operations navigation.
- Operational notifications.
- Quick actions.
- Main content.
- Context panel.

### Warehouse shell
- Warehouse selector.
- Warehouse navigation.
- Order queue indicators.
- Inventory alerts.
- Main content.

### Shopkeeper PWA shell
- Mobile header.
- Product search.
- Cart.
- Product navigation.
- Bottom navigation.
- Account.

### Delivery Android shell
- Mobile toolbar.
- Assignment navigation.
- Route/task workspace.
- Persistent task actions.
- Offline indicator.

## PROMPT 13 — NAVIGATION AND INFORMATION ARCHITECTURE

Create the complete navigation design.

Define:

- Left sidebar.
- Top navigation.
- Breadcrumbs.
- Tabs.
- Nested navigation.
- Bottom navigation.
- Context menu.
- Workspace switcher.
- Warehouse switcher.
- Global search.
- Command palette.
- Back navigation.

Create a separate navigation tree for each role.

Ensure inaccessible routes do not appear in unauthorized navigation.

---

# PHASE C — COMPONENT LIBRARY

## PROMPT 14 — FOUNDATION COMPONENTS

Create reusable:

- Button.
- Icon button.
- Link.
- Badge.
- Avatar.
- Divider.
- Tooltip.
- Skeleton.
- Spinner.
- Progress bar.
- Loading indicator.
- Status indicator.
- Tag.
- Chip.

Create all required variants and states.

## PROMPT 15 — NAVIGATION COMPONENTS

Create:

- Sidebar.
- Sidebar group.
- Sidebar item.
- Topbar.
- Breadcrumb.
- Tabs.
- Pagination.
- Bottom navigation.
- Stepper.
- Dropdown menu.
- Context menu.
- Command palette.
- Search navigation.
- Notification menu.
- Profile menu.

## PROMPT 16 — FORM COMPONENT LIBRARY

Create:

- Text input.
- Email input.
- Password input.
- Phone input.
- Number input.
- Currency input.
- Search input.
- Textarea.
- Select.
- Multi-select.
- Checkbox.
- Radio.
- Switch.
- Date picker.
- Date range.
- Time picker.
- File upload.
- Image upload.
- Document upload.
- Validation message.
- Form section.
- Form actions.

Create default, focus, filled, error, disabled and loading states.

## PROMPT 17 — ENTERPRISE DATA TABLE LIBRARY

Create a complete reusable table system.

Include:

- Search.
- Filters.
- Advanced filters.
- Saved filters.
- Sorting.
- Pagination.
- Column visibility.
- Column resizing.
- Row selection.
- Bulk actions.
- Expandable rows.
- Row menus.
- Detail drawer.
- Export.
- Import.
- Sticky headers.
- Horizontal scroll.
- Loading skeleton.
- Empty state.
- Error state.

Create templates for products, orders, batches, inventory, shopkeepers, users, suppliers, invoices, payments, returns and deliveries.

## PROMPT 18 — CARDS AND DASHBOARD COMPONENTS

Create:

- KPI card.
- Stat card.
- Trend card.
- Chart card.
- Summary card.
- Product card.
- Order card.
- Batch card.
- Warehouse card.
- Delivery card.
- Payment card.
- Credit card.
- Activity card.
- Alert card.
- Quick action card.

Define hierarchy, spacing, typography and responsive behavior.

## PROMPT 19 — DRAWER, MODAL AND POPUP LIBRARY

Create:

- Right-side detail drawer.
- Full-screen drawer.
- Creation drawer.
- Edit drawer.
- Bottom sheet.
- Confirmation modal.
- Delete confirmation.
- Success modal.
- Error modal.
- Filter popover.
- Date popover.
- Context menu.
- Notification popover.
- Command palette.

Create examples for products, orders, batches, users, payments, shopkeepers and delivery records.

Define close behavior, keyboard behavior, stacking and mobile conversion.

## PROMPT 20 — PHARMACEUTICAL DOMAIN COMPONENTS

Create reusable medicine and distribution components.

### Product
- Medicine image.
- Brand.
- Generic composition.
- Strength.
- Dosage form.
- Pack size.
- MRP.
- Trade price.
- GST.
- HSN.
- Scheme.
- Availability.

### Inventory
- Batch.
- Batch number.
- Manufacturing date.
- Expiry date.
- FEFO priority.
- Available quantity.
- Reserved quantity.
- Damaged quantity.
- Rack location.
- Stock movement.

### Order
- Order number.
- Order status.
- Order item.
- Picking progress.
- Packing progress.
- Shortage indicator.
- Allocation summary.

### Finance
- Invoice.
- GST breakdown.
- Credit limit.
- Outstanding balance.
- Ledger entry.
- Payment allocation.
- Advance payment.
- Credit note.

### Delivery
- Assignment.
- Trip.
- Stop.
- Route.
- Recipient verification.
- Signature.
- POD.
- Collection.
- Failed delivery.

## PROMPT 21 — CHARTS AND ANALYTICS COMPONENTS

Create:

- Line chart.
- Bar chart.
- Stacked bar.
- Area chart.
- Donut.
- Pie.
- Funnel.
- Heatmap.
- Trend comparison.
- Progress chart.

Provide examples for sales, orders, stock, expiry, collections, outstanding credit, warehouse performance and delivery performance.

Include tooltips, legends, filters and responsive states.

## PROMPT 22 — PAGE TEMPLATE AND STATE LIBRARY

Create reusable templates:

- Dashboard.
- Listing.
- Detail.
- Create.
- Edit.
- Approval queue.
- Verification.
- Product catalogue.
- Order management.
- Inventory.
- Procurement.
- Finance.
- Invoice preview.
- Delivery.
- Analytics.
- Settings.
- Profile.
- Notification center.
- Authentication.
- Public landing page.

Create standard:

- Loading.
- Empty.
- Error.
- Success.
- No permission.
- Offline.
- Pending.
- Rejected.
- Disabled.
- Expired session.

Create a final component index and template index.

---

# PHASE D — REDESIGN ALL APPLICATION SCREENS

## PROMPT 23 — PUBLIC WEBSITE REDESIGN

Redesign all public pages:

- /
- /about
- /how-it-works
- /products
- /products/[slug]
- /categories
- /categories/[slug]
- /brands
- /brands/[slug]
- /manufacturers
- /manufacturers/[slug]
- /for-pharmacies
- /for-distributors
- /delivery
- /become-a-partner
- /contact
- /support
- /faq
- /privacy-policy
- /terms
- /refund-policy
- /shipping-policy

Include desktop, tablet and mobile screens.

Protect confidential trade prices and stock data.

## PROMPT 24 — AUTHENTICATION AND CHEMIST ONBOARDING

Redesign:

- Login.
- Registration.
- Forgot password.
- Reset password.
- Phone verification.
- Email verification.
- Registration success.
- Account pending.
- Access denied.
- Session expired.
- Chemist onboarding.
- Business details.
- GST details.
- License upload.
- Document upload.
- Address management.
- Verification status.
- Verification rejected.
- Credit review status.

Separate account verification from credit approval.

## PROMPT 25 — SUPER ADMIN DASHBOARD AND GOVERNANCE

Redesign:

- Super Admin dashboard.
- Global analytics.
- Live operations.
- Organizations.
- Branches.
- Warehouses.
- Warehouse detail.
- Warehouse staff.
- Users.
- User detail.
- Roles.
- Permissions.
- Teams.
- Staff activity.
- Security.
- Sessions.
- Audit logs.
- Global settings.

Include list, detail, edit, history and relevant approval states.

## PROMPT 26 — SUPER ADMIN BUSINESS OPERATIONS

Redesign:

- Shopkeepers.
- Shopkeeper detail.
- Verification oversight.
- Credit management.
- Suppliers.
- Supplier detail.
- Distributors.
- Manufacturers.
- Products.
- Product detail.
- Categories.
- Brands.
- Pricing.
- Schemes.
- Procurement.
- Purchase records.
- Inventory.
- Batches.
- Expiry.
- Low stock.
- Adjustments.
- Transfers.
- Inventory audits.

## PROMPT 27 — SUPER ADMIN ORDERS, DELIVERY AND FINANCE

Redesign:

- Orders.
- Order details.
- Order exceptions.
- Picking oversight.
- Packing oversight.
- Delivery assignments.
- Delivery tracking.
- Delivery exceptions.
- Invoices.
- Challans.
- Returns.
- Credit notes.
- Payments.
- Advances.
- Ledger.
- Collections.
- Financial reports.
- Tax reports.
- Profitability reports.

Create detailed record views and printable financial layouts.

## PROMPT 28 — OPERATIONS ADMIN DASHBOARD AND PEOPLE

Redesign:

- Operations dashboard.
- Order queue.
- Operational alerts.
- Shopkeepers.
- Shopkeeper details.
- Chemist verification.
- Document review.
- Credit review.
- Users.
- Warehouse staff.
- Delivery staff.
- Suppliers.
- Supplier details.
- Manufacturers.
- Distributors.

Do not allow Operations Admin to create or promote Super Admin.

## PROMPT 29 — OPERATIONS ADMIN BUSINESS MANAGEMENT

Redesign:

- Products.
- Categories.
- Brands.
- Pricing.
- Schemes.
- Inventory monitoring.
- Stock transfers.
- Expiry monitoring.
- Purchases.
- Purchase detail.
- Supplier purchase history.
- Orders.
- Order detail.
- Order exceptions.
- Delivery assignments.
- Delivery tracking.
- Delivery exceptions.

## PROMPT 30 — OPERATIONS ADMIN FINANCE AND REPORTING

Redesign:

- Invoices.
- Challans.
- Returns.
- Payments.
- Payment details.
- Advances.
- Ledger.
- Credit management.
- Collections.
- Sales reports.
- Inventory reports.
- Tax reports.
- Warehouse performance.
- Activity.
- Notifications.
- Announcements.
- Settings.

## PROMPT 31 — WAREHOUSE APPLICATION REDESIGN

Redesign:

- Warehouse selection.
- Warehouse dashboard.
- Order queue.
- Order detail.
- Allocation.
- FEFO batch selection.
- Picking.
- Packing.
- Packed orders.
- Products.
- Product detail.
- Batch register.
- Batch detail.
- Goods receiving.
- Purchase entry.
- Inventory.
- Expiry.
- Expired stock.
- Low stock.
- Damaged stock.
- Stock adjustment.
- Stock audit.
- Transfers.
- Transfer detail.
- Dispatch transfer.
- Receive transfer.
- Invoice creation.
- Challan creation.
- Challan returns.
- Invoice returns.
- Credit notes.
- Warehouse reports.

All screens must be scoped to the selected authorized warehouse.

## PROMPT 32 — SHOPKEEPER PWA AND DELIVERY ANDROID

### Shopkeeper PWA

Redesign:

- Dashboard.
- Catalogue.
- Search.
- Categories.
- Brands.
- Product detail.
- Trade pricing.
- Schemes.
- Favourites.
- Recently viewed.
- Cart.
- Cart review.
- Checkout.
- Address selection.
- Warehouse selection.
- Payment.
- Order confirmation.
- Active orders.
- Tracking.
- Order history.
- Reorder.
- Invoices.
- Challans.
- Payments.
- Ledger.
- Statements.
- Credit.
- Advances.
- Returns.
- Notifications.
- Support.
- Profile.
- Settings.

Create mobile-first layouts.

### Delivery Android

Redesign:

- Splash.
- Login.
- Verification.
- Dashboard.
- Availability.
- Assignments.
- Assignment detail.
- Trip detail.
- Route.
- Navigation.
- Pickup.
- Delivery stops.
- Recipient verification.
- Signature capture.
- Camera capture.
- POD.
- Payment collection.
- Failed delivery.
- Returns.
- History.
- Cash settlement.
- Notifications.
- Profile.
- Vehicle.
- Offline mode.
- Sync queue.
- Sync conflicts.

Use task-first mobile design and large touch targets.

---

# PHASE E — SCREEN CONNECTIONS AND WORKFLOWS

## PROMPT 33 — COMPLETE LEFT, CENTER, RIGHT, TOP AND BOTTOM PANELS

Inspect every application screen.

Document and design all:

- Left navigation panels.
- Topbars.
- Breadcrumb regions.
- Main center content.
- Right contextual panels.
- Bottom action bars.
- Sticky footers.
- Detail drawers.
- Filter panels.
- Notification panels.
- Mobile bottom navigation.

Create a panel coverage matrix for every screen.

Do not invent a right panel where it would reduce usable space or create unnecessary complexity.

## PROMPT 34 — ALL MODALS, POPUPS AND OVERLAYS

Create an overlay registry.

Include:

- Create dialogs.
- Edit dialogs.
- Delete confirmations.
- Approval confirmations.
- Rejection dialogs.
- Payment confirmations.
- Order cancellation.
- Stock adjustment confirmation.
- Return approval.
- Delivery failure.
- Document preview.
- Image preview.
- Search overlays.
- Notification popups.
- Context menus.
- Filter popovers.
- Date selectors.
- Upload progress.

Connect each overlay to its correct parent screen.

## PROMPT 35 — COMPLETE ROLE-BASED USER JOURNEYS

Create connected prototypes for these workflows.

### Chemist onboarding
Registration → Business details → License upload → Verification → Approval → Credit review → Catalogue access.

### Procurement
Supplier record → Purchase order/entry → Goods receiving → Batch creation → Warehouse inventory.

### Order
Catalogue → Product detail → Cart → Checkout → Order placement → Validation → FEFO allocation → Picking → Packing.

### Delivery
Invoice/challan → Delivery assignment → Pickup → Route → Recipient verification → POD → Completion.

### Finance
Payment → Allocation → Ledger → Outstanding balance → Reconciliation.

### Returns
Return request → Original document → Inspection → Approval → Credit note → Ledger update.

### Multi-warehouse
Warehouse selection → Stock allocation → Transfer dispatch → Transfer receipt → Discrepancy reconciliation.

Show each user's view and the corresponding next user's view.

## PROMPT 36 — DATABASE, API, ROUTE AND SCREEN MAPPING

For every screen, create a technical mapping.

Include:

- Screen ID.
- Route.
- Role.
- Database tables.
- GraphQL queries.
- GraphQL mutations.
- Documented subscriptions, if available.
- Form inputs.
- Validation rules.
- Permission rules.
- Warehouse scope.
- Loading state.
- Error state.
- Empty state.
- Success state.

Use API.md as the documented API source.

Classify operations as:

- DOCUMENTED.
- PROPOSED.
- FUTURE.
- MISSING.

Never show a proposed operation as implemented.

---

# PHASE F — FINAL DESIGN QUALITY AND HANDOFF

## PROMPT 37 — RESPONSIVE SCREEN AUDIT

Inspect every screen at:

- 360px.
- 375px.
- 390px.
- 430px.
- 768px.
- 1024px.
- 1280px.
- 1440px.
- 1920px.

Check:

- Overflow.
- Navigation.
- Tables.
- Cards.
- Forms.
- Drawers.
- Modals.
- Charts.
- Text wrapping.
- Sticky actions.
- Touch targets.

Redesign broken layouts.

Do not mark desktop-only designs as complete.

## PROMPT 38 — ACCESSIBILITY AND INTERACTION AUDIT

Check:

- Keyboard navigation.
- Visible focus.
- Accessible names.
- Screen reader labels.
- Color contrast.
- Semantic tables.
- Form labels.
- Validation feedback.
- Modal focus.
- Drawer focus.
- Reduced motion.
- Touch targets.
- Status indicators.

Test every interactive element.

No dead buttons, broken links or meaningless controls.

## PROMPT 39 — COMPLETE SCREEN COVERAGE AND DUPLICATE AUDIT

Inspect the full Stitch project.

Verify:

- Every required route.
- Every required screen.
- Every role.
- Every component.
- Every template.
- Every modal.
- Every drawer.
- Every responsive variant.
- Every workflow.
- Every screen connection.

Find and resolve:

- Duplicate pages.
- Duplicate components.
- Inconsistent naming.
- Inconsistent spacing.
- Inconsistent status colors.
- Broken navigation.
- Missing states.
- Missing mobile layouts.
- Missing role permissions.

Create a final coverage dashboard.

## PROMPT 40 — FINAL PHARMACY FANTASY DESIGN HANDOFF

Create the final handoff index containing:

1. Design Kit overview.
2. Brand identity.
3. Color tokens.
4. Typography.
5. Spacing and grid.
6. Theme system.
7. Responsive system.
8. Six application shells.
9. Navigation system.
10. Complete component library.
11. Domain component library.
12. Page template library.
13. Public screens.
14. Super Admin screens.
15. Operations Admin screens.
16. Warehouse screens.
17. Shopkeeper screens.
18. Delivery screens.
19. Shared screens.
20. Panel and popup registry.
21. Screen-route registry.
22. Database mapping.
23. API mapping.
24. Workflow prototypes.
25. Responsive audit.
26. Accessibility audit.
27. Interaction audit.
28. Final coverage report.

A screen is COMPLETE only when it has an approved design, correct route, role permissions, required components, all necessary states, responsive behavior, connected navigation and QA approval.

Do not claim completion without verifying the actual Stitch project.

---

# EXECUTION ORDER

Stage 1: Prompts 01–04.
Stage 2: Prompts 05–13.
Stage 3: Prompts 14–22.
Stage 4: Prompts 23–32.
Stage 5: Prompts 33–36.
Stage 6: Prompts 37–40.

Complete each stage and update the registry before moving to the next.

FINAL PRINCIPLE:

First create and approve the complete Pharmacy Fantasy Design Kit.

Then redesign every required screen.

Then connect all screens, panels, components and workflows.

Finally audit and verify the entire project.

The approved Design Kit is the single source of truth for all Pharmacy Fantasy UI/UX.</WritingBlock>

## 3. Complete screen coverage: what Stitch must produce

Use this as the expected coverage, not as an assumption that all screens already exist.

| Application | Main screen families |
|---|---|
| Public website | Landing, product discovery, categories, brands, manufacturers, business information, support, legal |
| Authentication | Login, registration, verification, password reset, onboarding |
| Super Admin | Governance, organizations, users, permissions, warehouses, products, inventory, finance, analytics, security |
| Operations Admin | Chemists, verification, credit, suppliers, procurement, orders, delivery, finance, reports |
| Warehouse | Receiving, stock, batches, expiry, FEFO, picking, packing, transfers, dispatch |
| Shopkeeper | Catalogue, search, products, cart, checkout, orders, tracking, invoices, payments, ledger, returns |
| Delivery | Assignments, trips, navigation, pickup, POD, collection, failure, returns, offline sync |
| Shared | Notifications, profile, settings, help, support, sessions, access denied |

## 4. Important additional instructions for Stitch

After each phase, send this short control prompt before continuing:

<WritingBlock id="73520" variant="standard">Before proceeding to the next Pharmacy Fantasy design phase, inspect the actual Stitch project and verify the work from the previous phase.

Do not assume that every requested screen or component was successfully created.

Report:
1. Screens created.
2. Screens updated.
3. Existing screens preserved.
4. Components created.
5. Components reused.
6. Missing work.
7. Duplicate work.
8. Naming inconsistencies.
9. Broken connections.
10. Design-system violations.

Update the master design and screen registries.

Fix the identified problems before moving forward. Preserve the existing approved screens and design decisions.</WritingBlock>

**One important scope decision:** The existing frontend audit describes a relatively small implemented application, whereas the full product plan contains many more routes and workflows. Do not force an arbitrary page count. The final number of Stitch screens should be determined by the verified route inventory, required workflow states and genuinely distinct mobile/desktop experiences—not by duplicating screens just to reach a target.

## 5. What I would approve before redesign starts

My acceptance criteria for Phase 1 would be:

- [ ] All six application shells approved.
- [ ] Emerald/Slate tokens and themes approved.
- [ ] Typography, spacing and responsive rules approved.
- [ ] All shared components and variants created.
- [ ] Pharmaceutical-specific components created.
- [ ] Forms, tables, drawers and modals standardized.
- [ ] All 24 page templates reviewed.
- [ ] Light and dark examples validated.
- [ ] Component index and screen registry updated.

Only after these are complete should Stitch begin redesigning the application screens.

**The most important instruction:** do not let Stitch create 200 or 300 individual pages first and attempt to standardize them afterwards. Establish the Design Kit, build the reusable components, and then redesign the screens in role-specific batches. This is the more reliable way to get a consistent, implementable Pharmacy Fantasy product.

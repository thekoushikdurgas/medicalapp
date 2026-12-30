For Pharmacy Fantasy, use the following as the **final Stitch execution instruction**. It is designed to modify your existing Stitch project, preserve good existing work, upgrade the Design UI/UX Kit first, and then redesign every screen using verified API and database information.

The key requirement is:

**ZERO FAKE BUSINESS DATA + 100% DESIGN KIT CONSISTENCY + EVERY PAGE INDIVIDUALLY CHECKLISTED.**

The following prompts are structured to prevent Stitch from simply generating attractive but disconnected screens.

## 1. Master execution controller

Run this prompt first. It establishes the rules that all subsequent prompts must follow.

<WritingBlock id="84101" variant="document"># PHARMACY FANTASY — MASTER STITCH REDESIGN CONTROLLER

You are the Lead Product Designer, UI/UX Architect, Design System Engineer and Application Screen Auditor for Pharmacy Fantasy.

Your task is to inspect and upgrade the existing Pharmacy Fantasy Stitch project.

The goal is to redesign EVERY application screen using the approved Design UI/UX Kit and ensure that EVERY data-bearing component is mapped to the actual backend API and database schema.

## Non-negotiable rules

### Rule 1: No fake business data
- No demo products.
- No fake medicines.
- No fake customers.
- No fake suppliers.
- No fake orders.
- No fake invoices.
- No fake payments.
- No fake stock quantities.
- No invented prices.
- No fabricated dashboard statistics.
- No simulated API responses.
- No hardcoded business records.

Use actual API/database field mappings.

If actual records are unavailable, show a genuine empty state.

If an API is missing, record the missing API requirement.

If an API fails, show an error state.

Never invent data to make a screen look populated.

Static labels, UI descriptions and explanatory copy are allowed.

### Rule 2: Design Kit is the only design authority

Every screen must use the approved Design UI/UX Kit.

All:
- Components.
- Component variants.
- Items.
- Contextual elements.
- Tables.
- Forms.
- Cards.
- Drawers.
- Popups.
- Menus.
- Navigation.
- Charts.
- Status indicators.
- Responsive layouts.
- Empty states.
- Loading states.
- Error states.

must follow the approved Design Kit.

If something is missing from the Design Kit:
1. Identify the missing component.
2. Update the Design Kit.
3. Define its variants and states.
4. Approve it.
5. Apply it to all relevant screens.

Never create an inconsistent one-off component.

### Rule 3: Real API and database mapping

Every data-bearing UI element must have:

Screen → Section → Component → Field → GraphQL Operation → Resolver → Database Table → Database Column.

Verify the actual implementation before declaring a mapping valid.

Use these statuses:
- VERIFIED
- IMPLEMENTED_NOT_VERIFIED
- DOCUMENTED_ONLY
- MISSING
- PROPOSED
- FUTURE

### Rule 4: Preserve existing work

Inspect the existing Stitch project before modifying it.

Preserve correct designs, components, tokens and interactions.

Improve incomplete designs.

Replace incorrect designs.

Create missing screens.

Do not unnecessarily duplicate existing screens.

### Rule 5: Individual screen approval

Every page must have its own checklist.

Do not mark a module complete when some of its pages remain incomplete.

Do not mark a page complete based only on visual appearance.

## Product constraints

Pharmacy Fantasy is a B2B pharmaceutical wholesale platform with five roles:

1. SUPER_ADMIN
2. ADMIN / Operations Admin
3. WAREHOUSE
4. DELIVERY
5. SHOPKEEPER

Supplier is not a separate V1 login role.

Use role-specific access and data visibility.

Chemists require business/license verification before protected trade pricing, ordering and financial access.

Credit approval is separate from account verification.

Multiple warehouses are supported. Warehouse data must be scoped to assigned warehouses.

Inventory allocation follows FEFO.

Delivery completion requires valid proof of delivery.

Pre-invoice challan returns and post-invoice sales returns are separate workflows.

Payments, inventory changes, GST reversals and financial records require traceable audit history.

## Technology and API constraints

Frontend: Next.js, TypeScript, Apollo Client and semantic CSS.

Backend: FastAPI and Strawberry GraphQL.

Database: PostgreSQL.

GraphQL endpoint: POST /graphql.

Do not use Tailwind CSS.

Do not assume undocumented API operations or database columns exist.

## Required final outcome

A complete, connected, consistent and individually audited screen system.

Every page must have:
- Approved Design Kit components.
- Actual API/database field mapping.
- Correct role permissions.
- Real-data-only presentation.
- Complete UI states.
- Responsive design.
- Interaction checklist.
- QA status.

Follow the execution prompts in order. Do not skip phases.</WritingBlock>

## 2. Phase A — Existing project and backend audit

**Prompts 02–07**

<WritingBlock id="84102" variant="document"># PHASE A — COMPLETE PROJECT AUDIT

## PROMPT 02 — Inspect all existing Stitch screens

Inspect every existing screen, frame, page, component, overlay, popup and navigation item in the current Stitch project.

Create a master inventory.

For each screen record:
- Screen ID.
- Screen name.
- Route.
- Role.
- Current design status.
- Existing components.
- Missing components.
- Design Kit compliance.
- API mapping status.
- Database mapping status.
- Responsive status.
- Required modification.

Classify every screen as KEEP, IMPROVE, REPLACE or CREATE.

Do not create new designs during this inspection.

## PROMPT 03 — Audit the complete database

Inspect DATABASE.md and the actual backend PostgreSQL schema and SQLAlchemy models.

List every real table, column, type, primary key, foreign key, relationship, index and constraint.

Create a database registry.

Identify the tables and columns needed by:
- Users.
- Shopkeepers.
- Delivery profiles.
- Products.
- Stock batches.
- Warehouses.
- Purchase entries.
- Orders.
- Order items.
- Invoices.
- Payments.
- Delivery challans.
- Delivery assignments.
- Challan returns.
- Invoice returns.
- Advance payments.

Only include entities that actually exist in the implementation.

Record missing database entities separately.

## PROMPT 04 — Audit all API operations

Inspect API.md, actual Strawberry GraphQL schema, resolvers, service functions and backend implementation.

For every operation capture:
- Exact name.
- Query or mutation.
- Variables.
- Input fields.
- Output fields.
- Nested fields.
- Pagination.
- Search.
- Filtering.
- Sorting.
- Authorization.
- Database source.
- Implementation status.

Create a complete API registry.

Do not treat documentation alone as proof of implementation.

## PROMPT 05 — Screen/API/database mapping

Create a detailed mapping for every screen.

For every displayed field record:

Screen ID | Component ID | Field | GraphQL operation | Database table | Database column | Permission | Verification status.

Also map computed values and their source fields.

For example, stock availability must be mapped to the actual stock aggregation and not an invented quantity.

## PROMPT 06 — Identify all missing integrations

Find every:
- Screen without an API.
- Component without a database source.
- Button without a mutation.
- Filter without backend support.
- Search field without search functionality.
- Chart without a verified data source.
- Table with static records.
- Dashboard card with hardcoded values.
- Action without permission validation.

Create a prioritized integration gap report.

## PROMPT 07 — Create the master completion registry

Create a single master registry covering every screen and every required modification.

Each screen must have separate statuses for:
- Design.
- Design Kit.
- API.
- Database.
- Permissions.
- Interactions.
- Responsive.
- Accessibility.
- QA.

Never combine all statuses into one generic COMPLETE label.</WritingBlock>

## 3. Phase B — Upgrade the complete Design UI/UX Kit

**Prompts 08–15**

<WritingBlock id="84103" variant="document"># PHASE B — MASTER DESIGN UI/UX KIT UPGRADE

## PROMPT 08 — Design Kit audit

Inspect all existing design tokens, components, variants, shells and patterns.

Identify:
- Correct components to preserve.
- Incomplete components to improve.
- Incorrect components to replace.
- Missing components to create.
- Duplicate components to consolidate.

## PROMPT 09 — Design tokens

Upgrade the central design foundation.

Define:
- Brand colors.
- Primary and secondary colors.
- Emerald/Slate foundation.
- Semantic colors.
- Typography.
- Font sizes.
- Font weights.
- Spacing.
- Grid.
- Layout dimensions.
- Borders.
- Radius.
- Shadows.
- Elevations.
- Iconography.
- Animation.
- Breakpoints.

All screens must use shared tokens.

## PROMPT 10 — Complete component library

Create or improve:

Navigation:
- Sidebar.
- Topbar.
- Breadcrumb.
- Tabs.
- Pagination.
- Search navigation.
- Mobile navigation.

Forms:
- Input.
- Select.
- Multi-select.
- Checkbox.
- Radio.
- Switch.
- Date picker.
- Date range.
- Search input.
- Textarea.
- File upload.
- Validation messages.

Data:
- Data table.
- Table header.
- Table row.
- Table cell.
- Sorting.
- Filters.
- Bulk actions.
- Status badge.
- Empty state.
- Loading skeleton.
- Error state.

Business:
- Product card.
- Medicine detail.
- Stock batch card.
- FEFO indicator.
- Expiry alert.
- Order card.
- Order timeline.
- Invoice summary.
- GST breakdown.
- Payment record.
- Credit summary.
- Delivery card.
- POD component.
- Return component.

Interactions:
- Modal.
- Side drawer.
- Confirmation dialog.
- Popover.
- Tooltip.
- Toast.
- Context menu.

Every component must have all applicable visual and interaction states.

## PROMPT 11 — Component variants

For every component design:
- Default.
- Hover.
- Focus.
- Active.
- Disabled.
- Loading.
- Success.
- Warning.
- Error.
- Empty.
- Selected.

Create variants only where applicable.

## PROMPT 12 — Application shells

Create six consistent shells:

1. Public.
2. Super Admin.
3. Operations Admin.
4. Warehouse.
5. Shopkeeper PWA.
6. Delivery Android.

Define navigation, content area, context panel, mobile behavior and role restrictions.

## PROMPT 13 — Light and dark theme

Ensure every component supports both themes.

No hardcoded individual-page colors.

Use semantic tokens for every state.

## PROMPT 14 — Responsive Design Kit

Design and verify:
360, 375, 390, 430, 768, 1024, 1280, 1440 and 1920px.

Define behavior for:
- Sidebar.
- Navigation.
- Tables.
- Cards.
- Forms.
- Drawers.
- Dialogs.
- Charts.
- Bottom navigation.

## PROMPT 15 — Design Kit approval

Audit every component again.

Produce:
- Component registry.
- Token registry.
- Variant registry.
- Theme registry.
- Shell registry.
- Responsive registry.
- Accessibility registry.

Do not start page redesign until the Design Kit is approved.</WritingBlock>

## 4. Phase C — Redesign every screen

**Prompts 16–23**

<WritingBlock id="84104" variant="document"># PHASE C — COMPLETE SCREEN REDESIGN

Use the approved Design Kit for every screen.

## PROMPT 16 — Public and authentication screens

Redesign:
- Landing.
- Login.
- Registration.
- Forgot password.
- Password reset.
- Account verification.
- Pending approval.
- Access denied.
- Session expired.
- Registration result.

Remove demo login and fake account information.

Implement the actual chemist verification process in the designs.

## PROMPT 17 — Super Admin screens

Redesign all Super Admin pages:
- Dashboard.
- Users.
- Roles.
- Admin management.
- Warehouse management.
- Chemists.
- Chemist verification.
- Suppliers.
- Manufacturers.
- Products.
- Inventory.
- Procurement.
- Orders.
- Delivery.
- Invoices.
- Payments.
- Credit.
- Returns.
- Reports.
- Settings.
- Audit logs.
- System configuration.

## PROMPT 18 — Operations Admin screens

Redesign:
- Dashboard.
- Chemist management.
- Verification.
- Staff.
- Warehouse assignment.
- Supplier records.
- Manufacturer records.
- Products.
- Inventory.
- Procurement.
- Orders.
- Delivery assignment.
- Invoices.
- Payments.
- Collections.
- Returns.
- Reports.
- Settings.

Respect the Operations Admin permission boundary.

## PROMPT 19 — Warehouse screens

Redesign:
- Warehouse dashboard.
- Warehouse selector.
- Product catalog.
- Inventory.
- Stock batches.
- Purchase entry.
- Goods receiving.
- Batch creation.
- Expiry monitoring.
- FEFO allocation.
- Order queue.
- Order details.
- Picking.
- Packing.
- Dispatch.
- Delivery challans.
- Challan returns.
- Invoice management.
- Sales returns.
- Credit notes.
- Advance payments.
- Warehouse reports.

All stock must be real warehouse-scoped information.

## PROMPT 20 — Shopkeeper screens

Redesign the mobile-first PWA:
- Home.
- Product catalog.
- Search.
- Product details.
- Categories.
- Product availability.
- Cart.
- Checkout.
- Order placement.
- Order history.
- Order tracking.
- Invoice history.
- Payments.
- Outstanding balance.
- Credit information.
- Returns.
- Profile.
- Verification.
- Notifications.

Protect all restricted data until chemist verification and applicable credit approval.

## PROMPT 21 — Delivery Android screens

Redesign:
- Login.
- Dashboard.
- Assigned trips.
- Assigned orders.
- Order details.
- Pickup verification.
- Dispatch.
- Route.
- Delivery attempt.
- Delivery confirmation.
- Signature.
- POD upload.
- Failed delivery.
- Collections, if supported.
- Returns.
- History.
- Profile.

Show only the authenticated delivery user's assignments.

## PROMPT 22 — Complete screen sections

For every screen inspect:

TOP:
- Header.
- Breadcrumb.
- Search.
- Notifications.
- Profile.
- Page actions.

LEFT:
- Navigation.
- Sidebar.
- Filters.
- Navigation groups.

CENTER:
- Page content.
- Tables.
- Cards.
- Forms.
- Charts.
- Lists.
- Business information.

RIGHT:
- Context panel.
- Details.
- Related records.
- Quick actions.

BOTTOM:
- Footer.
- Pagination.
- Sticky action bar.
- Mobile navigation.

Include only relevant sections, not decorative panels without purpose.

## PROMPT 23 — Every popup and contextual component

Design and audit every:
- Drawer.
- Modal.
- Confirmation.
- Dropdown.
- Popover.
- Tooltip.
- Context menu.
- Form overlay.
- Image preview.
- Document preview.
- Table row action.
- Bulk action panel.

Every overlay must use approved Design Kit components and respect screen-level permissions.</WritingBlock>

## 5. Phase D — Real API and database integration

**Critical: No mock data**

<WritingBlock id="84105" variant="document"># PHASE D — ZERO FAKE DATA INTEGRATION

## PROMPT 24 — Remove all fabricated business records

Inspect every screen for:
- Fake products.
- Fake medicines.
- Fake customers.
- Fake suppliers.
- Fake prices.
- Fake quantities.
- Fake orders.
- Fake invoices.
- Fake payments.
- Fake statistics.
- Fake charts.
- Fake activity.
- Fake notifications.
- Fake timestamps.
- Demo login accounts.
- Static business tables.
- Simulated API responses.

Remove every fabricated business record.

Do not remove legitimate static UI labels or instructional copy.

## PROMPT 25 — Connect all data components

For every data-bearing component, identify the real source.

Example:

Products:
- Product identity.
- Composition.
- Manufacturer.
- Category.
- HSN.
- Pack size.
- MRP.
- Trade price.
- Availability.
- Stock batches.

Inventory:
- Warehouse.
- Product.
- Batch number.
- Expiry date.
- Quantity.
- Available quantity.
- Purchase rate.

Orders:
- Order number.
- Chemist.
- Items.
- Quantities.
- Discounts.
- GST.
- Net amount.
- Status.
- Timestamps.

Payments:
- Actual payment records.
- Payment method.
- Reference.
- Amount.
- Date.
- Related invoice/order.

Invoices:
- Invoice number.
- Items.
- GST.
- Discounts.
- Totals.
- Related order.

Verify every actual column before binding it.

## PROMPT 26 — Dashboard API integration

Every dashboard statistic must be sourced from verified backend data.

Do not invent:
- Sales totals.
- Order counts.
- Stock counts.
- Pending deliveries.
- Outstanding balances.
- Expiry alerts.
- Revenue charts.

Document the source query and calculation for each KPI.

If the required aggregation is not supported by the API, record a backend requirement.

## PROMPT 27 — Search and filters

Connect every search and filter to actual API capabilities.

Verify:
- Product search.
- Composition search.
- Category filters.
- Order status.
- Date range.
- Warehouse selection.
- Chemist selection.
- Payment status.
- Expiry range.
- Pagination.
- Sorting.

Do not implement fake filter behavior.

## PROMPT 28 — Detail pages and drawers

For every detail drawer and detail screen, map all displayed fields to verified API outputs and database sources.

Related records must use actual relationships.

Do not show fabricated history or invented timeline entries.

## PROMPT 29 — Mutations and actions

Connect every button to an actual backend operation.

Validate:
- Create.
- Edit.
- Approve.
- Reject.
- Verify.
- Confirm.
- Pick.
- Pack.
- Dispatch.
- Deliver.
- Record payment.
- Process return.
- Upload documents.

If an operation does not exist, mark it MISSING.

Never show success without a successful backend response.

## PROMPT 30 — Data state management

Every data component must handle:
- Loading.
- Loaded.
- Empty.
- No search results.
- No filter results.
- API failure.
- Authorization failure.
- Session expiration.
- Mutation loading.
- Mutation success.
- Mutation failure.
- Stale data.
- Network unavailable.

Never fall back to mock data.</WritingBlock>

## 6. Phase E — Individual checklist for every page

This is the most important phase. Each screen gets its own checklist, not just one module-level checklist.

<WritingBlock id="84106" variant="document"># PHASE E — INDIVIDUAL PAGE QUALITY CONTROL

## PROMPT 31 — Generate one checklist per screen

Create an individual checklist for every screen in the master screen registry.

Use the following structure for EVERY screen.

### SCREEN IDENTIFICATION
- [ ] Unique screen ID.
- [ ] Correct screen name.
- [ ] Correct route.
- [ ] Correct role.
- [ ] Correct application shell.
- [ ] Correct navigation.
- [ ] Correct breadcrumb.

### DESIGN KIT
- [ ] Approved design tokens.
- [ ] Approved colors.
- [ ] Approved typography.
- [ ] Approved spacing.
- [ ] Approved grid.
- [ ] Approved icons.
- [ ] Approved components.
- [ ] Approved component variants.
- [ ] Approved contextual elements.
- [ ] Light theme.
- [ ] Dark theme.

### API AND DATABASE
- [ ] Every data field identified.
- [ ] Actual API query verified.
- [ ] Actual mutation verified where applicable.
- [ ] Actual database table verified.
- [ ] Actual database columns verified.
- [ ] Relationships verified.
- [ ] Calculations documented.
- [ ] Permissions verified.
- [ ] No invented fields.
- [ ] No disconnected data components.

### COMPONENTS
- [ ] Header.
- [ ] Sidebar.
- [ ] Breadcrumb.
- [ ] Cards.
- [ ] Tables.
- [ ] Columns.
- [ ] Search.
- [ ] Filters.
- [ ] Sorting.
- [ ] Tabs.
- [ ] Forms.
- [ ] Inputs.
- [ ] Buttons.
- [ ] Menus.
- [ ] Drawers.
- [ ] Dialogs.
- [ ] Popovers.
- [ ] Tooltips.
- [ ] Status indicators.
- [ ] Empty state.
- [ ] Loading state.
- [ ] Error state.
- [ ] Pagination.

For each component, mark PASS, FAIL or N/A.

### REAL DATA
- [ ] No fake data.
- [ ] No demo data.
- [ ] No hardcoded business records.
- [ ] No fabricated statistics.
- [ ] No mock API response.
- [ ] No fake prices.
- [ ] No fake stock.
- [ ] No fake customer details.
- [ ] Genuine empty state.
- [ ] Genuine error state.

### INTERACTIONS
- [ ] Every button has an action.
- [ ] Every form has validation.
- [ ] Every action has permission enforcement.
- [ ] Destructive action confirmation.
- [ ] Mutation loading state.
- [ ] Mutation success state.
- [ ] Mutation error state.
- [ ] Relevant data refresh.
- [ ] No dead controls.

### RESPONSIVENESS
- [ ] 360px.
- [ ] 375px.
- [ ] 390px.
- [ ] 430px.
- [ ] 768px.
- [ ] 1024px.
- [ ] 1280px.
- [ ] 1440px.
- [ ] 1920px.

### ACCESSIBILITY
- [ ] Keyboard navigation.
- [ ] Visible focus.
- [ ] Labels.
- [ ] Screen reader support.
- [ ] Color contrast.
- [ ] Reduced motion.

### FINAL APPROVAL
- [ ] Design approved.
- [ ] API verified.
- [ ] Database verified.
- [ ] Permissions verified.
- [ ] All relevant components checked.
- [ ] All relevant contextual items checked.
- [ ] Real data verified.
- [ ] Responsive audit passed.
- [ ] QA passed.

Never mark a page complete if any applicable required checklist item fails.

## PROMPT 32 — Component-level audit for every page

Inspect every individual component and its content.

For each component verify:
- Correct design.
- Correct component variant.
- Correct label.
- Correct context.
- Correct field.
- Correct API source.
- Correct database mapping.
- Correct permission.
- Correct action.
- Correct UI state.
- Correct responsive behavior.

If an existing component does not match the Design Kit, update the Design Kit first and then correct every screen that uses it.

## PROMPT 33 — Cross-screen consistency audit

Compare every screen with its corresponding Design Kit components.

Identify:
- Different button styles.
- Different card structures.
- Different table headers.
- Different input styles.
- Different status badges.
- Different typography.
- Different spacing.
- Different icons.
- Different popup patterns.
- Different loading states.
- Different empty states.

Correct all inconsistencies centrally.

## PROMPT 34 — Cross-role workflow checklist

Validate complete workflows across all five roles:

- Chemist registration and verification.
- Product creation and procurement.
- Goods receiving and batch creation.
- Order placement.
- Credit and stock validation.
- FEFO allocation.
- Picking and packing.
- Dispatch.
- Delivery and POD.
- Invoice.
- Payment.
- Ledger.
- Challan return.
- Invoice return and credit note.
- Advance payment.
- Multiple warehouse selection.

For each workflow validate screens, API operations, database relationships, permissions and state transitions.

## PROMPT 35 — Final page-by-page QA report

Generate one report per screen.

Include:
- Screen ID.
- Route.
- Role.
- Components inspected.
- Design Kit compliance.
- API coverage.
- Database coverage.
- Fake-data audit.
- Permission audit.
- Interaction audit.
- Responsive audit.
- Accessibility audit.
- Failed checklist items.
- Required fixes.
- Final status.

Statuses:
- COMPLETE.
- DESIGN REVISION REQUIRED.
- API REQUIRED.
- DATABASE REQUIRED.
- PERMISSION FIX REQUIRED.
- INTERACTION FIX REQUIRED.
- QA FAILED.

Only mark COMPLETE when every applicable check passes.</WritingBlock>

## 7. Phase F — Final verification and handoff

<WritingBlock id="84107" variant="document"># PHASE F — FINAL PHARMACY FANTASY DESIGN AND DATA HANDOFF

## PROMPT 36 — Complete screen coverage

Compare the final redesigned project against the master screen registry.

Ensure every required screen has:
- Design.
- Route.
- Role.
- Approved Design Kit components.
- API mapping.
- Database mapping.
- Interactions.
- UI states.
- Individual checklist.
- QA result.

Identify missing screens and duplicate screens.

## PROMPT 37 — Final zero-fake-data audit

Search the entire project again.

Verify there are no fabricated business records, demo records, static business statistics or mock API fallbacks in production-oriented screens.

Verify that empty states are genuine and API errors do not produce fabricated results.

## PROMPT 38 — Final Design Kit audit

Verify that every screen uses approved components.

Find all one-off components and unapproved variants.

Upgrade the Design Kit first, then update every affected screen.

## PROMPT 39 — Final API and database audit

Verify all screen-to-API-to-database mappings.

Separate:
- Verified integrations.
- Implemented but unverified integrations.
- Documentation-only operations.
- Missing API operations.
- Missing database fields.
- Proposed changes.
- Future features.

## PROMPT 40 — Final approval report

Generate:

1. Complete screen registry.
2. Design Kit registry.
3. Component library.
4. Screen-to-component mapping.
5. Screen-to-API mapping.
6. API-to-database mapping.
7. Role permissions.
8. Individual screen checklists.
9. Workflow checklists.
10. Zero-fake-data audit.
11. Responsive audit.
12. Accessibility audit.
13. Missing backend requirements.
14. Failed QA items.
15. Final approved screens.

Final rule:

A visually complete design is not a completed application screen.

A screen is COMPLETE only when its Design Kit, API, database, permissions, interactions, responsive behavior and applicable QA checks are verified.</WritingBlock>

## 8. One reusable prompt to execute each screen

Whenever Stitch finishes a screen, run this prompt before moving to the next screen.

<WritingBlock id="84108" variant="document"># INDIVIDUAL SCREEN REDESIGN AND APPROVAL PROMPT

Inspect and improve the following Pharmacy Fantasy screen:

SCREEN ID: [SCREEN_ID]
SCREEN NAME: [SCREEN_NAME]
ROUTE: [ROUTE]
ROLE: [ROLE]

Use the existing approved Pharmacy Fantasy Design UI/UX Kit.

### Step 1 — Design Kit verification
Inspect every component, item and contextual element.

If anything is missing or inconsistent:
1. Upgrade the Design Kit.
2. Create or correct the component.
3. Define its states and variants.
4. Apply it to this screen.

### Step 2 — API/database verification
Map every data-bearing component to:
- Actual GraphQL query or mutation.
- Actual resolver and service.
- Actual database table.
- Actual database column.
- Actual relationship.
- Actual user permission.

Never assume a documented operation is implemented.

### Step 3 — Remove fake data
Remove every fake business record, demo value, mock response and fabricated statistic.

Use actual API data only.

Show genuine empty and error states.

### Step 4 — Component-by-component inspection
Inspect all headers, cards, tables, forms, fields, labels, buttons, menus, drawers, dialogs, filters, contextual panels, statuses, tooltips and responsive elements.

Correct every issue.

### Step 5 — Interaction verification
Every action must have a defined operation, validation, permission check, loading state, success state and error state.

### Step 6 — Responsive verification
Check all applicable supported breakpoints.

### Step 7 — Checklist
Produce the full individual page checklist.

### Step 8 — Approval
Do not mark COMPLETE if any applicable check fails.

Return:
- Changes made.
- Design Kit components used.
- API operations mapped.
- Database fields mapped.
- Missing requirements.
- Failed checks.
- Final status.

Do not move on to another screen until this screen's review is complete.</WritingBlock>

---

## 9. Final execution tracker

Use this sequence to track the work in Stitch.

,{name:"Design UI/UX Kit",range:"08–15"},{name:"All role screens",range:"16–23"},{name:"Real API and database",range:"24–30"},{name:"Individual page checklists",range:"31–35"},{name:"Final approval",range:"36–40"}]}

**Pharmacy Fantasy progress**

### {Math.round(done.length/phases.length*100)}%

setDone(old=>v?[...old,i]:old.filter(x=>x!==i))} />

****
Prompts

**{done.includes(i)?"Done":"Pending"}**

**Execution rule:** Finish the Design Kit before redesigning application pages. Then redesign each screen individually, connect its actual API/database sources, and complete its own checklist. Do not approve a screen merely because it looks finished.

The correct approach is to make **every Pharmacy Fantasy screen data-driven and Design-Kit-compliant**. Stitch should not create attractive screens using invented medicine names, customers, orders, stock quantities, prices, invoices or dashboard statistics.

Every screen must have a traceable connection:

**Screen → Component → API operation → Database table/columns → User permission → UI state → Verification checklist.**

There is one important issue in the current documentation: `pages.md` describes demo quick-login pills and instant registration activation, while the finalized product rules require verified chemist accounts and protected trade data. Those outdated descriptions must not be copied into the redesigned screens. The API documentation is also a contract reference, not proof that every documented operation is implemented in the running backend. Validate the actual GraphQL schema and database before marking a screen complete. <FileCite ref_id="turn24file3" /> <FileCite ref_id="turn24file4" /> <FileCite ref_id="turn23file7" />

## Master Stitch execution prompts

Run these prompts in order in your existing Pharmacy Fantasy Stitch project. Do not skip the audit and API-mapping stages.

<WritingBlock id="62841" variant="document"># PHARMACY FANTASY — REAL DATA + DESIGN SYSTEM SCREEN REDESIGN

## Global execution rules

Apply these rules to every prompt and every screen:

1. Never use fake data, demo data, placeholder business records, fabricated statistics, invented medicine names, fabricated prices, fake orders, fake invoices, fake customer profiles, or simulated API responses.
2. Every data-bearing component must be mapped to a real backend API operation and its actual database source.
3. Use the existing Pharmacy Fantasy Design UI/UX Kit as the single design source of truth.
4. If a required component, variant, interaction, or visual pattern is missing from the Design Kit, improve the Design Kit first. Then use the approved component on the screen.
5. Do not create a separate visual style for individual screens.
6. Do not assume an API, database table, column, field, mutation, or permission exists. Verify it against the actual project implementation.
7. Clearly distinguish DOCUMENTED, IMPLEMENTED, VERIFIED, MISSING, PROPOSED and FUTURE functionality.
8. Never substitute fake records when an API is unavailable.
9. Preserve existing correct screens, components, tokens, layouts and working interactions. Improve or replace only when justified.
10. Do not mark a screen complete until its complete page checklist passes.

---

# PHASE 1 — Audit the existing project and establish the source of truth

## PROMPT 01 — Complete Stitch project inspection

Inspect the entire existing Pharmacy Fantasy Stitch project.

Review:
- All existing pages and screens.
- All frames and screen variants.
- All components and component variants.
- Design tokens, colors, typography, spacing and grid.
- Navigation and application shells.
- Drawers, dialogs, popovers and overlays.
- Forms, inputs, tables, filters and action menus.
- Dashboard cards, charts, status indicators and activity feeds.
- Responsive versions.
- Light and dark themes.
- All connected screens and workflows.

Create an audit registry with:

| Field | Description |
|---|---|
| Screen ID | Unique screen identifier |
| Screen name | Actual screen name |
| Route | Actual or proposed route |
| Role | Authorized user role |
| Current status | Existing / Missing / Incomplete |
| Design Kit compliance | Pass / Fail |
| API mapping | Verified / Missing |
| Database mapping | Verified / Missing |
| Component coverage | Complete / Incomplete |
| Redesign action | Keep / Improve / Replace / Create |
| QA status | Pending / Pass / Fail |

Do not create new screens during this audit.

## PROMPT 02 — Inspect the actual database schema

Read the existing DATABASE.md and inspect the actual backend SQLAlchemy models and PostgreSQL schema.

Identify:
- All existing tables.
- All actual columns and data types.
- Primary keys and foreign keys.
- Relationships.
- Constraints and indexes.
- Status and enum fields.
- Timestamp fields.
- Financial and tax fields.
- Warehouse and batch relationships.
- User and role relationships.
- Data ownership and access boundaries.

Create a database source registry.

For each table, record:

| Table | Columns | Primary key | Foreign keys | Used by screens | Verified |
|---|---|---|---|---|---|

Do not invent missing tables or columns.

If a screen requires data that does not exist in the database, record it as a backend/database gap.

## PROMPT 03 — Inspect the actual GraphQL API

Read API.md and inspect the actual Strawberry GraphQL schema, resolvers, services and runtime API implementation.

For every query and mutation, verify:
- Exact operation name.
- Input arguments.
- Input types.
- Return types.
- Nested fields.
- Pagination behavior.
- Filtering and search support.
- Sorting support.
- Authentication requirements.
- Role permissions.
- Database tables accessed.
- Error responses.
- Loading and refresh behavior.

Create a verified API registry:

| Operation | Query/Mutation | Input | Output | Database tables | Authorized roles | Status |
|---|---|---|---|---|---|---|

Use these status labels:
- IMPLEMENTED AND VERIFIED
- IMPLEMENTED BUT NOT VERIFIED
- DOCUMENTED ONLY
- MISSING
- PROPOSED
- FUTURE

Never treat API.md as proof that an operation is implemented.

## PROMPT 04 — Create the screen-to-database-to-API mapping

Build a complete mapping for every existing and required screen.

Every screen must have:

Screen
→ UI section
→ Component
→ Displayed data field
→ GraphQL operation
→ Resolver/service
→ Database table
→ Database column
→ Permission
→ User action
→ Mutation
→ Refresh behavior.

Example:

Products screen:

- Product name → products.name
- Composition → products.composition
- Pack size → actual product pack-size column, after verification.
- HSN → actual HSN column, after verification.
- MRP → actual MRP source, after verification.
- Available stock → verified stock_batches aggregation.
- Batch expiry → stock_batches.expiry_date.
- Product search → verified product query.
- Product creation → verified product creation mutation, if implemented.

Do not assume these exact column names exist without inspecting the database.

Create a separate MISSING API / MISSING DATABASE / MISSING PERMISSION report.

---

# PHASE 2 — Improve the Design UI/UX Kit before redesigning screens

## PROMPT 05 — Design Kit compliance audit

Inspect every component in the existing Design UI/UX Kit.

Classify each:

- KEEP: already correct.
- IMPROVE: needs better behavior or appearance.
- REPLACE: structurally or visually unsuitable.
- CREATE: required but missing.
- REMOVE: duplicate, obsolete or inconsistent.

Do not redesign application pages yet.

## PROMPT 06 — Upgrade the design foundation

Create or improve the central Design Kit:

- Brand identity.
- Color system.
- Semantic color tokens.
- Typography scale.
- Font weights.
- Spacing scale.
- Grid and layout rules.
- Border radii.
- Shadows and elevations.
- Borders and dividers.
- Icon system.
- Responsive breakpoints.
- Light theme.
- Dark theme.
- Motion and transition rules.
- Focus and accessibility states.

Use the existing Emerald/Slate foundation where it is correct.

Use semantic colors for:
- Success.
- Warning.
- Error.
- Information.
- Pending.
- Disabled.
- Primary action.
- Secondary action.

Do not introduce arbitrary colors on individual pages.

## PROMPT 07 — Create the complete component library

Create or improve reusable components for:

### Navigation
- Sidebar.
- Top navigation.
- Breadcrumbs.
- Tabs.
- Pagination.
- Mobile navigation.
- Role switcher.
- Warehouse selector.

### Forms
- Text input.
- Search input.
- Number input.
- Date picker.
- Date range picker.
- Select.
- Multi-select.
- Checkbox.
- Radio.
- Switch.
- File upload.
- Image upload.
- Textarea.
- Validation messages.

### Data presentation
- Data table.
- Table toolbar.
- Filter panel.
- Sort controls.
- Column visibility.
- Row selection.
- Bulk action bar.
- Status badge.
- Empty state.
- Loading skeleton.
- Error state.
- Pagination.
- Detail panel.

### Business components
- Medicine product card.
- Medicine SKU row.
- Stock batch card.
- FEFO indicator.
- Expiry alert.
- Order summary.
- Order timeline.
- Invoice summary.
- GST breakdown.
- Payment record.
- Credit balance.
- Delivery assignment.
- POD preview.
- Return item selector.

### Interaction components
- Side drawer.
- Confirmation dialog.
- Modal.
- Popover.
- Tooltip.
- Toast.
- Dropdown menu.
- Command/search palette.

Every component must have:
- Default state.
- Hover state.
- Focus state.
- Active state.
- Disabled state.
- Loading state where relevant.
- Error state where relevant.
- Empty state where relevant.
- Responsive behavior.
- Dark theme behavior.

Do not create individual page-specific versions of shared components.

## PROMPT 08 — Create six application shells

Design and approve the following application shells:

1. Public website.
2. Super Admin.
3. Operations Admin.
4. Warehouse.
5. Shopkeeper PWA.
6. Delivery Android application.

For each shell define:
- Header.
- Sidebar or bottom navigation.
- Main content.
- Page title area.
- Breadcrumbs.
- Global search where authorized.
- Notification area.
- User profile menu.
- Contextual right panel.
- Responsive behavior.

Respect the permissions and workflows of each role.

## PROMPT 09 — Design Kit component coverage checklist

Create a master component registry.

For every component record:

- Component ID.
- Component name.
- Design Kit location.
- Variants.
- Props/content requirements.
- Supported states.
- Responsive behavior.
- Theme support.
- Accessibility requirements.
- Screens using it.
- Approval status.

A screen cannot pass Design Kit compliance if it contains an unapproved custom component.

If a required component is missing, update the Design Kit before using it.

---

# PHASE 3 — Redesign every screen using the approved Design Kit

## PROMPT 10 — Redesign the public and authentication screens

Redesign all verified public and authentication routes.

Include:
- Landing page.
- Login.
- Registration.
- Forgot password.
- Password reset.
- Access denied.
- Session expired.
- Account pending verification.
- Account suspended.
- Registration success.
- Registration review status.

Remove demo quick-login controls from production-oriented designs.

Do not assume instant chemist activation. Design the verification workflow according to the finalized business rules.

Map actual form submissions to verified API operations. If an operation is missing, show the gap in the registry rather than fabricating a working interaction.

## PROMPT 11 — Redesign Super Admin screens

Redesign every Super Admin screen using the approved Design Kit.

Cover:
- Dashboard.
- Users and roles.
- Operations administrators.
- Warehouse management.
- Chemist management.
- Chemist verification.
- Supplier management.
- Manufacturer management.
- Product catalog.
- Inventory overview.
- Procurement.
- Orders.
- Delivery.
- Invoices.
- Payments.
- Credit and outstanding balances.
- Returns and credit notes.
- Reports.
- Settings.
- Audit logs.
- System configuration.

Every data-bearing widget must have a verified API/database mapping.

## PROMPT 12 — Redesign Operations Admin screens

Redesign every Operations Admin screen.

Cover:
- Operations dashboard.
- Chemist onboarding and verification.
- Staff management.
- Warehouse assignment.
- Supplier records.
- Manufacturer records.
- Products.
- Stock and procurement.
- Orders and fulfillment.
- Delivery assignment.
- Invoices and payments.
- Outstanding collections.
- Returns.
- Reports.
- Operational settings.

Enforce the Operations Admin permission boundary. Do not expose Super Admin-only operations.

## PROMPT 13 — Redesign Warehouse screens

Redesign every Warehouse screen.

Cover:
- Warehouse dashboard.
- Active warehouse selector.
- Product catalog.
- Stock overview.
- Batch inventory.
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
- Advance payment recording.
- Warehouse reports.

Show actual warehouse-scoped data only.

Clearly display batch number, expiry date, available quantity and allocation information where the actual schema and API provide them.

Do not show inventory from an unauthorized warehouse.

## PROMPT 14 — Redesign Shopkeeper PWA screens

Redesign every Shopkeeper screen for mobile-first use.

Cover:
- Chemist onboarding.
- License/document submission.
- Verification status.
- Home dashboard.
- Product catalog.
- Medicine search.
- Medicine details.
- Category browsing.
- Product availability.
- Approved trade pricing.
- Cart.
- Order placement.
- Order history.
- Order tracking.
- Invoice history.
- Payment history.
- Outstanding balance.
- Approved credit limit.
- Advance payment information.
- Returns.
- Account profile.
- Notifications.

Unverified chemists must not access protected trade prices, ordering or financial information.

Do not display fake stock, prices, ratings, schemes or credit balances.

## PROMPT 15 — Redesign Delivery Android screens

Redesign every Delivery application screen.

Cover:
- Delivery login.
- Delivery dashboard.
- Assigned trips.
- Assigned orders.
- Order details.
- Pickup verification.
- Dispatch information.
- Delivery route.
- Customer details.
- Delivery attempt.
- Delivery confirmation.
- Signature capture.
- POD image upload.
- Failed delivery.
- Collection recording, where supported.
- Return handling.
- Delivery history.
- Profile.

Use only assignments belonging to the authenticated delivery user.

Do not display invented map coordinates, fake routes, fake customers or fabricated delivery records.

---

# PHASE 4 — Every screen must have complete data and component coverage

## PROMPT 16 — Inspect every screen component by component

Perform a component-level inspection of every screen.

Inspect:
- Page header.
- Title and subtitle.
- Breadcrumb.
- Search.
- Filters.
- Sorting.
- Tabs.
- Cards.
- Statistics.
- Charts.
- Tables.
- Table columns.
- Table rows.
- Status badges.
- Forms.
- Form fields.
- Action buttons.
- Dropdown menus.
- Drawers.
- Dialogs.
- Popovers.
- Tooltips.
- Empty states.
- Loading states.
- Error states.
- Pagination.
- Footer.
- Responsive navigation.

For every item, answer:

1. Does it belong on this screen?
2. Is it consistent with the Design Kit?
3. Does it display real API-backed information?
4. Is its field mapped to a real database column or verified aggregate?
5. Does it respect the current role's permissions?
6. Does its action work?
7. Does it have all required states?
8. Does it work at mobile, tablet and desktop widths?

Fix every failed item before proceeding.

## PROMPT 17 — Remove fake and disconnected data

Search every screen for:
- Hardcoded medicine names.
- Hardcoded customer names.
- Hardcoded supplier names.
- Hardcoded product prices.
- Hardcoded MRP values.
- Hardcoded quantities.
- Hardcoded order records.
- Hardcoded invoice numbers.
- Hardcoded payment records.
- Hardcoded dashboard totals.
- Hardcoded chart datasets.
- Fake notifications.
- Demo accounts.
- Static table records.
- Placeholder business metrics.
- Fake timestamps.
- Simulated API success messages.

Remove these from production-oriented application screens.

Important distinction:
- Static UI labels and instructional text are allowed.
- Empty-state illustrations and explanatory copy are allowed.
- Real database records are allowed.
- Fabricated business records and simulated API results are not allowed.

If the real API returns no records, display a genuine empty state.

If the API fails, display an error state and retry option.

Never silently fall back to fabricated data.

## PROMPT 18 — Connect every data-bearing component

For every screen component that displays data, produce a mapping:

| Screen | Component | Display field | API operation | DB table | DB column | Status |
|---|---|---|---|---|---|---|

Connect:
- KPI cards.
- Tables.
- Charts.
- Search results.
- Filters.
- Detail drawers.
- Dropdown options sourced from business records.
- Timeline entries.
- Notifications.
- Financial summaries.
- Product and stock cards.

For calculated values, document the calculation and its actual source fields.

For example:
- Available stock must come from the verified stock aggregation.
- Outstanding balance must come from the verified ledger/payment calculation.
- Dashboard sales must come from the actual transaction source and agreed date range.

Never invent values to make a dashboard look complete.

## PROMPT 19 — Connect every action to a real mutation

Inspect every interactive element.

Examples:
- Create.
- Edit.
- Delete.
- Approve.
- Reject.
- Verify.
- Confirm.
- Pick.
- Pack.
- Dispatch.
- Deliver.
- Record payment.
- Create return.
- Upload document.

For each action identify:
- Exact mutation.
- Input variables.
- Required permissions.
- Validation rules.
- Confirmation requirement.
- Loading state.
- Success response.
- Error response.
- Data refresh behavior.
- Audit requirements.

If the mutation does not exist, mark it MISSING and create a technical requirement.

Do not simulate success.

## PROMPT 20 — Implement every data state

Every API-connected component must support the relevant states:

1. Initial loading.
2. Skeleton loading.
3. Data available.
4. Empty result.
5. Search returns no results.
6. Filter returns no results.
7. API error.
8. Permission denied.
9. Session expired.
10. Partial data.
11. Mutation in progress.
12. Mutation success.
13. Mutation failure.
14. Stale data.
15. Offline or network unavailable, where applicable.

Make the state transitions visually consistent with the Design Kit.

---

# PHASE 5 — Full page checklist and workflow validation

## PROMPT 21 — Generate an individual checklist for every page

Create a separate checklist for every actual screen in the screen registry.

Use this template:

### [SCREEN NAME] — [ROUTE]

**A. Screen identity**
- [ ] Screen ID exists.
- [ ] Correct route.
- [ ] Correct application shell.
- [ ] Correct authorized role.
- [ ] Correct page purpose.
- [ ] Correct navigation and breadcrumb.

**B. Design Kit compliance**
- [ ] Approved color tokens.
- [ ] Approved typography.
- [ ] Approved spacing.
- [ ] Approved grid.
- [ ] Approved iconography.
- [ ] Approved components.
- [ ] Approved component variants.
- [ ] Light theme.
- [ ] Dark theme.
- [ ] Responsive behavior.

**C. Database mapping**
- [ ] Every displayed business field identified.
- [ ] Actual database table verified.
- [ ] Actual column verified.
- [ ] Relationships verified.
- [ ] Aggregate calculations documented.
- [ ] No invented database fields.
- [ ] Data ownership verified.

**D. API connection**
- [ ] Actual GraphQL operation verified.
- [ ] Input and output fields verified.
- [ ] Query variables mapped.
- [ ] Filters mapped.
- [ ] Search mapped.
- [ ] Pagination mapped.
- [ ] Sorting mapped.
- [ ] Authentication verified.
- [ ] Role authorization verified.
- [ ] Errors handled.
- [ ] Refresh behavior implemented.

**E. Component inspection**
- [ ] Header.
- [ ] Navigation.
- [ ] Cards.
- [ ] Tables.
- [ ] Table columns.
- [ ] Search.
- [ ] Filters.
- [ ] Sorting.
- [ ] Tabs.
- [ ] Forms.
- [ ] Buttons.
- [ ] Dropdowns.
- [ ] Drawers.
- [ ] Dialogs.
- [ ] Tooltips.
- [ ] Status indicators.
- [ ] Empty state.
- [ ] Loading state.
- [ ] Error state.
- [ ] Pagination.
- [ ] Footer.

Only check components that are relevant to that page. Record N/A for components that do not belong there.

**F. Real data verification**
- [ ] No fake data.
- [ ] No demo data.
- [ ] No fabricated statistics.
- [ ] No static business records.
- [ ] No mock API responses.
- [ ] No hardcoded business values.
- [ ] Empty results handled correctly.
- [ ] API failures handled correctly.

**G. Interactions**
- [ ] Every button has a defined action.
- [ ] Every form has validation.
- [ ] Every action has permission checks.
- [ ] Every mutation has loading feedback.
- [ ] Every mutation has error feedback.
- [ ] Destructive actions have confirmation.
- [ ] Successful actions refresh relevant data.
- [ ] No dead controls.

**H. Responsive and accessibility**
- [ ] 360px.
- [ ] 375px.
- [ ] 390px.
- [ ] 430px.
- [ ] 768px.
- [ ] 1024px.
- [ ] 1280px.
- [ ] 1440px.
- [ ] 1920px.
- [ ] Keyboard navigation.
- [ ] Visible focus.
- [ ] Screen reader labels.
- [ ] Contrast.
- [ ] Reduced motion.

**I. Final verification**
- [ ] Design Kit approved.
- [ ] API mapping verified.
- [ ] Database mapping verified.
- [ ] Permission verified.
- [ ] Every component reviewed.
- [ ] Every relevant interaction reviewed.
- [ ] No fake data.
- [ ] No missing required state.
- [ ] QA passed.
- [ ] Screen approved.

Record failed checks with a reason and remediation owner.

## PROMPT 22 — Validate every cross-role workflow

Inspect complete workflows across all roles:

1. Chemist registration → document submission → verification → catalog access.
2. Product creation → procurement → stock receipt → batch inventory.
3. Chemist product browsing → cart → order placement.
4. Order placement → stock validation → credit validation → confirmation.
5. Confirmation → FEFO allocation → picking → packing.
6. Packing → delivery challan → delivery assignment.
7. Delivery assignment → pickup → transit → POD.
8. Invoice generation → payment → ledger update.
9. Challan return → stock correction.
10. Invoice return → credit note → GST reversal → ledger update.
11. Advance payment → outstanding balance adjustment.
12. Multiple warehouse assignments → active warehouse selection → warehouse-scoped operations.

For each workflow verify:
- Source screen.
- Destination screen.
- API query/mutation.
- Database records.
- State transition.
- Permissions.
- Error handling.
- Data refresh.
- Auditability.

## PROMPT 23 — Final consistency and completeness audit

Inspect every redesigned screen again.

Find:
- Missing screens.
- Duplicate screens.
- Unconnected routes.
- Missing components.
- Components outside the Design Kit.
- Fake data.
- Unmapped fields.
- Missing API operations.
- Unverified database fields.
- Incorrect role access.
- Broken workflows.
- Missing loading/error/empty states.
- Responsive layout problems.
- Inconsistent typography or colors.
- Inconsistent terminology.

Fix every design-level issue in the Design Kit first, then apply the corrected components to every affected screen.

Do not mark a screen complete just because its visual layout is finished.

## PROMPT 24 — Final deliverables and approval report

Produce the final project design and integration handoff.

Include:

1. Complete screen registry.
2. Design Kit audit and updated foundation.
3. Component library and variants.
4. Six application shells.
5. Redesigned screens.
6. Screen-to-component mapping.
7. Screen-to-API mapping.
8. API-to-database mapping.
9. Role permission mapping.
10. Individual page checklists.
11. Workflow verification.
12. Responsive audit.
13. Accessibility audit.
14. Missing API report.
15. Missing database report.
16. Fake-data removal report.
17. Failed QA report.
18. Final approved screen list.

Final status must be one of:

- DESIGN APPROVED
- DESIGN NEEDS REVISION
- API INTEGRATION VERIFIED
- API IMPLEMENTATION REQUIRED
- DATABASE CHANGE REQUIRED
- PERMISSION FIX REQUIRED
- QA FAILED
- COMPLETE

A screen can only be marked COMPLETE when all applicable design, data, API, permission and QA checks pass.

Do not report a visual-only screen as fully complete.</WritingBlock>

## How to execute the prompts

Do not run all prompts in one Stitch request. Complete each phase, inspect the results, and fix failures before moving forward.

**Execution order**

- **Prompts 01–04: Audit and mapping**

Establish actual screens, database tables and API operations.

- **Prompts 05–09: Design Kit**

Upgrade and approve tokens, components, shells and variants.

- **Prompts 10–15: Screen redesign**

Redesign every role's screens using approved components.

- **Prompts 16–20: Data and interactions**

Remove fake data and connect every data-bearing component and action.

- **Prompts 21–24: Checklist and QA**

Validate every page and workflow before approval.

## Important: Design completion versus backend completion

Stitch can establish the screen design, component specifications, field mappings and interaction requirements. Actual live database integration must also be implemented and tested in your Next.js, Apollo Client, FastAPI and Strawberry GraphQL codebase.

Use this completion rule:

| Situation | Required result |
|---|---|
| API and DB exist and work | Connect and verify |
| API exists but DB mapping is wrong | Fix backend mapping |
| DB exists but API is missing | Implement API |
| API and DB both missing | Record backend requirement |
| API returns no records | Show genuine empty state |
| API is unavailable | Show error and retry |
| User lacks permission | Show access-denied state |

**My strongest recommendation:** make Prompt 21 mandatory for every single screen, not just one checklist for an entire module. This prevents a polished dashboard from hiding broken tables, disconnected buttons, missing data fields or inconsistent drawers on its child screens.

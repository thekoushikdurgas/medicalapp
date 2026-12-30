# Pharmacy Fantasy — Complete UI/UX Design System and Full-Screen Redesign Plan

The correct approach is to **build and approve the complete UI/UX Design Kit first, then use that approved kit to redesign every application screen**. Do not start redesigning individual pages before the design system, shared components, layouts, role-specific patterns and interaction rules are established.

I reviewed the available Pharmacy Fantasy project documentation, including `frontend.md`, `pages.md`, `ROLES.md`, `DATABASE.md` and `ui_ux_audit.md`, alongside the previous Stitch prompt work.

## 1. What needs to change

The existing frontend has a useful starting foundation: Emerald/Slate design tokens, light/dark themes, role-aware navigation, scrollable tables and a SideDrawer pattern. However, the UI/UX audit identifies substantial gaps: responsiveness, accessibility, reusable components, form validation, loading/error states and visual hierarchy. <FileCite ref_id="turn19file0"/> <FileCite ref_id="turn19file3"/>

| Area | Existing situation | Required direction |
|---|---|---|
| Design system | Partial CSS tokens | Complete, documented design system |
| Components | Very limited reusable library | Full shared component library |
| Navigation | Existing role-aware navigation | Separate, consistent navigation per role |
| Tables | Basic scrollable tables | Enterprise data-table system |
| Forms | Inconsistent validation | Standardized forms and workflows |
| Drawers/popups | SideDrawer foundation | Complete overlay and contextual panel system |
| Responsive design | Major gaps identified | Desktop, tablet and mobile layouts |
| Accessibility | Audit identified missing support | WCAG 2.1 AA-oriented design |
| Page consistency | Repeated page-specific patterns | Shared templates and page families |
| Interactions | Incomplete feedback states | Complete interaction and state library |

The existing `pages.md` and parts of the older API/database design documentation contain earlier assumptions. For the new designs, use the latest approved product rules: five roles, separate chemist verification and credit approval, no supplier login in V1, warehouse-scoped operations and protected retailer pricing.

**Important:** Do not simply apply a new visual theme to old screens. Redesign their information architecture, page structure, workflow, components and responsive behavior as well.

## 2. Design direction

**Brand foundation**
**Preserve and improve**

*Emerald 500*

#10B981

*Emerald 600*

#059669

*Slate 900*

#0F172A

*Slate 50*

#F8FAFC

**Design characteristics**
- Professional pharmaceutical distribution platform.
- Clean, clinical, trustworthy and operationally efficient.
- Information-dense where required, but with clear hierarchy.
- Consistent Emerald/Slate identity and accessible status colors.
- Consistent typography, spacing, borders, shadows and iconography.
- Light and dark themes.
- No emoji as structural interface icons; use a consistent SVG icon system.

**Application experiences must remain distinct:** public website, Super Admin, Operations Admin, Warehouse, Shopkeeper PWA and Delivery Android. They share the design language, not necessarily the same layout.

## 3. Google Stitch master prompt pack

Use these prompts in the **same Pharmacy Fantasy Stitch project**. Complete Phase 1 before starting Phase 2.

<WritingBlock id="62841" variant="document"># PHARMACY FANTASY — MASTER UI/UX DESIGN KIT AND COMPLETE REDESIGN PROMPTS

## MASTER EXECUTION INSTRUCTION

You are the Principal Product Designer, Design System Architect, UX Researcher and Enterprise Application Designer for Pharmacy Fantasy.

Your task is to create a complete, production-oriented UI/UX Design Kit and subsequently redesign every application screen using that design system.

This is one connected pharmaceutical B2B wholesale and distribution product.

### Application surfaces

1. Public Website.
2. Super Admin.
3. Operations Admin.
4. Warehouse.
5. Shopkeeper PWA.
6. Delivery Android.

### Product roles

- SUPER_ADMIN
- ADMIN
- WAREHOUSE
- SHOPKEEPER
- DELIVERY

Supplier is not an authenticated V1 role. Supplier records and procurement operations are managed internally.

### Technology and implementation constraints

- Next.js and TypeScript.
- Semantic CSS and CSS custom properties.
- No Tailwind CSS.
- FastAPI and Strawberry GraphQL.
- Apollo Client.
- PostgreSQL.
- Responsive web interfaces and a dedicated native Android delivery experience.

### Non-negotiable execution rules

1. First create the entire UI/UX Design Kit.
2. Do not redesign application screens during Phase 1.
3. Create a complete component inventory before page generation.
4. Establish all design tokens and interaction standards.
5. Design role-specific application shells.
6. Design every required page and its components in Phase 2.
7. Reuse approved components instead of inventing different versions.
8. Maintain consistent route names, terminology and role permissions.
9. Do not create duplicate screens.
10. Preserve existing business workflows and approved product decisions.
11. Distinguish documented features from proposed and future features.
12. Never imply that a visual prototype proves a backend API exists.
13. Update the design inventory and coverage report after every batch.
14. Keep all screens connected through meaningful navigation and actions.

---

# PHASE 1 — COMPLETE UI/UX DESIGN KIT

## PROMPT 01 — MASTER DESIGN KIT FOUNDATION

Create the master Pharmacy Fantasy UI/UX Design Kit.

This is the source of truth for every application screen.

Create dedicated sections for:

- Product design principles.
- Brand identity.
- Design philosophy.
- Visual direction.
- Design tokens.
- Typography.
- Color system.
- Spacing system.
- Grid system.
- Layout system.
- Responsive rules.
- Iconography.
- Illustrations.
- Photography.
- Motion.
- Accessibility.
- Component library.
- Navigation patterns.
- Page templates.
- Form standards.
- Data visualization.
- Interaction standards.
- Empty/loading/error states.
- Responsive behavior.
- Design handoff specifications.

Create a clear design-system overview screen.

Do not generate the individual business application pages yet.

## PROMPT 02 — BRAND IDENTITY AND VISUAL LANGUAGE

Establish the visual identity of Pharmacy Fantasy.

Brand attributes:

- Trustworthy.
- Professional.
- Clinical.
- Modern.
- Reliable.
- Efficient.
- Enterprise-grade.

Use Emerald and Slate as the primary visual foundation.

Create:

- Primary brand palette.
- Secondary palette.
- Neutral palette.
- Semantic status palette.
- Light theme.
- Dark theme.
- Brand background treatments.
- Logo placement rules.
- Wordmark usage.
- Icon rules.
- Image treatment.
- Illustration style.
- Data visualization palette.

Provide examples of correct and incorrect brand usage.

Do not introduce unrelated brand colors or different visual identities for different roles.

## PROMPT 03 — COMPLETE DESIGN TOKEN SYSTEM

Create all design tokens.

### Color tokens

- Primary 50–950.
- Secondary 50–950.
- Neutral 50–950.
- Background.
- Surface.
- Elevated surface.
- Border.
- Text primary.
- Text secondary.
- Text muted.
- Focus.
- Success.
- Warning.
- Danger.
- Information.
- Disabled.
- Overlay.

### Typography tokens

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
- Font weights.
- Line heights.
- Letter spacing.

### Layout tokens

- Spacing.
- Container widths.
- Page gutters.
- Content widths.
- Sidebar widths.
- Header heights.
- Grid columns.
- Breakpoints.
- Border radii.
- Shadows.
- Elevations.
- Z-index layers.
- Transition durations.
- Animation easing.

Use a consistent 4px spacing foundation.

Define token names and actual values.

Create a visual token reference page.

## PROMPT 04 — LIGHT AND DARK THEME SYSTEM

Create a complete theme preview.

Include:

- Light mode.
- Dark mode.
- System preference.
- Theme switch.
- Persistent theme selection.
- Form controls.
- Data tables.
- Charts.
- Drawers.
- Dialogs.
- Dropdowns.
- Toasts.
- Status badges.
- Notifications.
- Empty states.
- Loading states.

Every component must work in both themes.

Avoid hardcoded colors in component designs.

Ensure readable contrast in both themes.

## PROMPT 05 — TYPOGRAPHY AND CONTENT DESIGN SYSTEM

Create a complete typography specimen page.

Define:

- Font family.
- Heading scale.
- Paragraph styles.
- Table typography.
- Financial number typography.
- Medicine name typography.
- Form label typography.
- Error message typography.
- Metadata typography.
- Button typography.
- Navigation typography.

Establish rules for:

- INR currency.
- Decimal precision.
- GST percentages.
- Product quantities.
- Batch numbers.
- Expiry dates.
- Invoice numbers.
- Order numbers.
- Phone numbers.
- Address wrapping.
- Long product names.

Use tabular numerals for financial and quantity data.

## PROMPT 06 — ICONOGRAPHY AND ILLUSTRATION SYSTEM

Create a unified icon system using Lucide-style SVG icons.

Define icon sizes:

- 12px.
- 16px.
- 20px.
- 24px.
- 32px.
- 48px.

Create categories:

- Dashboard.
- Products.
- Medicine.
- Inventory.
- Orders.
- Warehouse.
- Procurement.
- Delivery.
- Finance.
- Payments.
- Returns.
- Users.
- Security.
- Notifications.
- Settings.
- Analytics.

Create consistent empty-state illustrations and onboarding illustrations.

Do not use emoji as structural navigation or action icons.

## PROMPT 07 — RESPONSIVE GRID AND LAYOUT SYSTEM

Create responsive layout specifications.

Support:

- 360px mobile.
- 375px mobile.
- 390px mobile.
- 430px mobile.
- 768px tablet.
- 1024px tablet/laptop.
- 1280px desktop.
- 1440px desktop.
- 1920px wide desktop.

Define:

- Page containers.
- Responsive columns.
- Sidebars.
- Headers.
- Content gutters.
- Fixed action areas.
- Scroll regions.
- Sticky headers.
- Responsive cards.
- Responsive tables.
- Mobile navigation.
- Drawer behavior.

Do not simply shrink desktop layouts to fit mobile.

Create independent mobile compositions where appropriate.

## PROMPT 08 — APPLICATION SHELL DESIGN SYSTEM

Create separate shell designs for:

1. Public website.
2. Super Admin.
3. Operations Admin.
4. Warehouse.
5. Shopkeeper PWA.
6. Delivery Android.

For administrative shells, define:

- Left sidebar.
- Collapsed sidebar.
- Top navigation.
- Global search.
- Breadcrumbs.
- Page title.
- Page actions.
- Right contextual panel.
- Main content.
- Bottom action region.
- Notification center.
- Profile menu.
- Help menu.
- Workspace selector.
- Warehouse selector.

For the Shopkeeper PWA, define:

- Mobile header.
- Search.
- Product navigation.
- Cart access.
- Bottom navigation.
- Account area.

For Delivery Android, define:

- Mobile toolbar.
- Task navigation.
- Assignment cards.
- Map area.
- Persistent delivery actions.
- Offline status.
- Synchronization indicator.

## PROMPT 09 — COMPLETE REUSABLE COMPONENT LIBRARY

Create a complete component library with variants.

### Foundation

- Button.
- Icon button.
- Link.
- Badge.
- Avatar.
- Divider.
- Tooltip.
- Skeleton.
- Spinner.
- Progress indicator.

### Navigation

- Sidebar.
- Sidebar item.
- Topbar.
- Breadcrumb.
- Tabs.
- Pagination.
- Bottom navigation.
- Stepper.
- Menu.
- Dropdown menu.

### Data display

- Data table.
- Compact table.
- Responsive table.
- Data card.
- Stat card.
- KPI card.
- Chart card.
- Timeline.
- Activity feed.
- Status badge.
- Empty state.
- Error state.
- Loading state.
- Record detail panel.

### Forms

- Text input.
- Password input.
- Phone input.
- Email input.
- Number input.
- Currency input.
- Search input.
- Textarea.
- Select.
- Multi-select.
- Checkbox.
- Radio group.
- Switch.
- Date picker.
- Date range.
- File upload.
- Image upload.
- Document upload.
- Form validation.
- Field error.
- Form section.

### Feedback

- Toast.
- Alert.
- Inline message.
- Confirmation dialog.
- Success dialog.
- Error dialog.
- Notification item.
- Progress notification.

### Overlays

- Side drawer.
- Full-screen drawer.
- Modal.
- Confirmation modal.
- Popover.
- Context menu.
- Command palette.
- Bottom sheet.

For every component create:

- Default.
- Hover.
- Focus.
- Active.
- Selected.
- Disabled.
- Loading.
- Error.
- Success.
- Light theme.
- Dark theme.
- Mobile behavior.

## PROMPT 10 — TABLE AND DATA EXPLORER DESIGN SYSTEM

Create the enterprise data table system.

Include:

- Table toolbar.
- Search.
- Filters.
- Saved filters.
- Sort.
- Column visibility.
- Column resizing.
- Column pinning.
- Pagination.
- Row selection.
- Bulk actions.
- Row menu.
- Expandable rows.
- Detail drawer.
- Export.
- Import.
- Empty results.
- Loading skeleton.
- Error and retry.
- Sticky headers.
- Horizontal scroll.
- Responsive card conversion.

Create reusable table templates for:

- Products.
- Orders.
- Users.
- Shopkeepers.
- Suppliers.
- Batches.
- Inventory.
- Purchases.
- Invoices.
- Challans.
- Returns.
- Payments.
- Ledger.
- Deliveries.
- Notifications.
- Audit logs.

Every table must use consistent patterns.

## PROMPT 11 — FORMS AND WORKFLOW DESIGN SYSTEM

Create reusable form standards.

Include:

- Single-column form.
- Two-column form.
- Multi-step form.
- Drawer form.
- Full-page form.
- Searchable selection.
- Document upload.
- Dynamic line items.
- Validation.
- Autosave where appropriate.
- Unsaved-change warning.
- Submit confirmation.
- Success feedback.
- Server validation errors.

Create examples for:

- Chemist registration.
- Chemist verification.
- Product creation.
- Supplier purchase entry.
- Goods receiving.
- Stock adjustment.
- Order placement.
- Invoice creation.
- Return inspection.
- Payment recording.
- Delivery assignment.
- User creation.

Never show unauthorized fields or actions to the wrong role.

## PROMPT 12 — DRAWER, MODAL, POPUP AND PANEL SYSTEM

Create a complete overlay design catalogue.

### Right-side panels

- Product details.
- User details.
- Order details.
- Batch details.
- Supplier details.
- Shopkeeper details.
- Payment details.
- Notification details.
- Activity history.

### Creation drawers

- Add product.
- Add stock batch.
- Create purchase.
- Create order.
- Create invoice.
- Create challan.
- Record payment.
- Create user.
- Assign delivery.
- Process return.

### Dialogs

- Delete confirmation.
- Cancel order.
- Confirm order.
- Approve verification.
- Reject verification.
- Credit approval.
- Stock adjustment confirmation.
- Payment confirmation.
- Delivery failure.
- Session expiry.

### Popovers and menus

- User menu.
- Notification menu.
- Filter menu.
- Column settings.
- Quick actions.
- Context actions.
- Date selection.

### Side panels

- Activity timeline.
- Related records.
- Audit history.
- API information.
- Contextual help.

Define width, height, stacking, scroll behavior, keyboard behavior and mobile conversion for every overlay.

## PROMPT 13 — DOMAIN-SPECIFIC COMPONENT LIBRARY

Create specialized pharmaceutical distribution components.

### Product components

- Medicine product card.
- Product image.
- Brand label.
- Composition.
- Strength.
- Dosage form.
- Pack size.
- HSN.
- MRP.
- Trade price.
- GST.
- Scheme.
- Availability indicator.

### Inventory components

- Batch card.
- Batch expiry indicator.
- FEFO priority.
- Rack location.
- Stock quantity.
- Low-stock warning.
- Damaged-stock indicator.
- Stock movement timeline.
- Transfer progress.

### Order components

- Order summary.
- Order status timeline.
- Order item.
- Picking progress.
- Packing progress.
- Allocation summary.
- Shortage indicator.

### Finance components

- Invoice summary.
- GST breakdown.
- Credit limit.
- Outstanding balance.
- Ledger entry.
- Payment allocation.
- Advance receipt.
- Credit note.

### Delivery components

- Delivery assignment.
- Trip card.
- Stop card.
- Route summary.
- Recipient verification.
- Signature pad.
- POD attachment.
- Collection receipt.
- Offline sync state.

## PROMPT 14 — DATA VISUALIZATION SYSTEM

Create a consistent chart library.

Include:

- Line chart.
- Bar chart.
- Stacked bar chart.
- Area chart.
- Donut chart.
- Pie chart.
- Funnel.
- Heatmap.
- Progress chart.
- Trend indicator.
- Comparison chart.

Create examples for:

- Sales.
- Orders.
- Inventory movement.
- Expiry exposure.
- Warehouse productivity.
- Delivery performance.
- Collections.
- Outstanding credit.
- Product demand.
- Procurement.

Define legends, tooltips, date ranges, empty data and responsive behavior.

Do not fabricate live operational values.

## PROMPT 15 — ACCESSIBILITY AND INTERACTION STANDARDS

Design for WCAG 2.1 AA-oriented accessibility.

Include:

- Keyboard navigation.
- Visible focus.
- Screen reader labels.
- Semantic headings.
- Table semantics.
- Contrast.
- Error announcements.
- Focus management.
- Accessible dialogs.
- Accessible drawers.
- Reduced motion.
- Touch target sizing.
- Form instructions.
- Non-color status indicators.

Define:

- Button interaction.
- Navigation interaction.
- Table interaction.
- Form interaction.
- Confirmation interaction.
- Loading interaction.
- Search interaction.
- Notification interaction.
- Mobile gestures.

## PROMPT 16 — EMPTY, LOADING, ERROR AND SUCCESS STATE LIBRARY

Create a state catalogue for every component and page family.

Include:

- Initial loading.
- Skeleton loading.
- Empty list.
- No search results.
- No permission.
- Unauthorized.
- Network error.
- Server error.
- Validation error.
- Duplicate record.
- Expired session.
- Offline mode.
- Sync pending.
- Sync failed.
- Saved successfully.
- Submitted successfully.
- Approval pending.
- Rejected.
- Disabled account.

Use realistic messages and appropriate recovery actions.

## PROMPT 17 — PAGE TEMPLATE LIBRARY

Create reusable page templates.

1. Dashboard.
2. Data listing.
3. Detail view.
4. Create/edit form.
5. Multi-step workflow.
6. Approval queue.
7. Verification workspace.
8. Product catalogue.
9. Product detail.
10. Order management.
11. Inventory management.
12. Warehouse operations.
13. Financial register.
14. Invoice preview.
15. Delivery operations.
16. Analytics report.
17. Settings.
18. Profile.
19. Notifications.
20. Audit explorer.
21. Help center.
22. Public landing page.
23. Authentication.
24. Mobile task screen.

Every template must include desktop, tablet and mobile examples.

## PROMPT 18 — DESIGN KIT VALIDATION AND HANDOFF

Audit the complete design kit.

Verify:

- Every token is defined.
- Every component has variants.
- Every component supports both themes.
- Every form has validation states.
- Every overlay has behavior rules.
- Every page template is responsive.
- Every component has accessibility specifications.
- Every domain-specific component is included.
- All six application surfaces have shell specifications.
- No duplicate components exist.
- All naming is consistent.

Create a final Design Kit Index.

Create a component-to-template mapping.

Create a design-system coverage dashboard.

Do not begin Phase 2 until this audit is complete.

---

# PHASE 2 — COMPLETE APPLICATION SCREEN REDESIGN

## PROMPT 19 — REDESIGN EXECUTION MASTER

Use the approved Phase 1 Design Kit as the only visual source of truth.

Now inspect the existing Pharmacy Fantasy Stitch project.

Inventory all existing screens, components, routes and prototypes.

For each screen:

1. Identify its existing version.
2. Identify its current route.
3. Identify its role.
4. Identify its business purpose.
5. Identify its database entities.
6. Identify its API operations.
7. Identify its parent and child screens.
8. Identify existing components.
9. Identify UX problems.
10. Create a redesign plan.
11. Redesign the complete screen.
12. Apply all approved design tokens.
13. Use reusable components.
14. Create all necessary interaction states.
15. Check responsive layouts.
16. Connect the screen to its related workflows.

Do not redesign all screens in one uncontrolled batch.

Work by application surface and domain.

Maintain a redesign registry with:

- Screen ID.
- Route.
- Role.
- Existing screen.
- Redesigned screen.
- Components used.
- Database mapping.
- API mapping.
- Responsive variants.
- QA status.
- Completion status.

## PROMPT 20 — PUBLIC WEBSITE REDESIGN

Redesign all public website pages.

Routes:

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

Include responsive navigation, product discovery, business information, trust signals, contact forms and clear portal entry points.

Do not expose protected trade prices or confidential inventory.

## PROMPT 21 — AUTHENTICATION AND ONBOARDING REDESIGN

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
- Verification status.
- Rejected verification.
- Document upload.

Use the approved five-role model.

Chemists must complete business/license verification before accessing protected trade pricing, orders and financial records.

Credit approval is a separate process from account verification.

## PROMPT 22 — SUPER ADMIN REDESIGN

Redesign the complete Super Admin workspace.

Include:

- Dashboard.
- Global analytics.
- Live operations.
- Organizations.
- Branches.
- Warehouses.
- Warehouse staff.
- Users.
- Roles.
- Permissions.
- Shopkeepers.
- Verification oversight.
- Credit management.
- Suppliers.
- Manufacturers.
- Distributors.
- Products.
- Categories.
- Brands.
- Pricing.
- Inventory.
- Batches.
- Expiry.
- Adjustments.
- Transfers.
- Audits.
- Procurement.
- Orders.
- Picking and packing oversight.
- Invoices.
- Challans.
- Returns.
- Credit notes.
- Payments.
- Advances.
- Ledger.
- Delivery assignments.
- Delivery tracking.
- Reports.
- Notifications.
- Announcements.
- Audit logs.
- Security.
- Sessions.
- Settings.

Create list, detail, create/edit, approval and history screens wherever required.

## PROMPT 23 — OPERATIONS ADMIN REDESIGN

Redesign the entire Operations Admin workspace.

Include:

- Operations dashboard.
- Chemist directory.
- Chemist verification.
- Credit review.
- Staff directory.
- User management.
- Warehouse assignments.
- Suppliers.
- Procurement.
- Products.
- Pricing.
- Schemes.
- Inventory monitoring.
- Orders.
- Order exceptions.
- Delivery assignment.
- Delivery tracking.
- Invoice oversight.
- Returns.
- Payments.
- Collections.
- Ledger.
- Reports.
- Notifications.
- Announcements.
- Activity history.
- Settings.

Respect the restriction that Operations Admin cannot create or promote Super Admin.

## PROMPT 24 — WAREHOUSE REDESIGN

Redesign the complete Warehouse application.

Include:

- Warehouse selection.
- Warehouse dashboard.
- Order queue.
- Order detail.
- Order allocation.
- FEFO batch selection.
- Picking.
- Packing.
- Packed orders.
- Product directory.
- Product creation.
- Batch register.
- Batch detail.
- Goods receiving.
- Purchase entry.
- Stock overview.
- Expiry monitoring.
- Expired stock.
- Low stock.
- Damaged stock.
- Stock adjustment.
- Stock audit.
- Stock transfers.
- Transfer dispatch.
- Transfer receipt.
- Invoice creation.
- Challan creation.
- Challan returns.
- Invoice returns.
- Credit notes.
- Advance payments.
- Ledger views where authorized.
- Warehouse reports.

Every inventory operation must preserve batch traceability and warehouse scope.

## PROMPT 25 — SHOPKEEPER PWA REDESIGN

Redesign the complete retailer experience as a mobile-first PWA.

Include:

- Registration.
- Business profile.
- License details.
- GST details.
- Address management.
- Document upload.
- Verification status.
- Credit status.
- Dashboard.
- Product catalogue.
- Product search.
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
- Order tracking.
- Order history.
- Reorder.
- Invoice history.
- Invoice details.
- Challans.
- Payments.
- Payment receipts.
- Ledger.
- Statements.
- Credit information.
- Advances.
- Returns.
- Notifications.
- Support tickets.
- Profile.
- Settings.

Create a highly usable shopping and repeat-order experience.

Do not show exact warehouse stock quantities to chemists unless explicitly authorized. Use availability indicators where appropriate.

## PROMPT 26 — DELIVERY ANDROID REDESIGN

Redesign the native Android delivery experience.

Include:

- Splash.
- Login.
- Verification.
- Dashboard.
- Availability.
- New assignments.
- Assignment detail.
- Trip detail.
- Route.
- Navigation.
- Pickup.
- Delivery stops.
- Recipient verification.
- Signature capture.
- Camera capture.
- Proof of delivery.
- Payment collection.
- Failed delivery.
- Return pickup.
- Delivery history.
- Cash settlement.
- Notifications.
- Profile.
- Vehicle.
- Settings.
- Offline mode.
- Sync queue.
- Sync conflict.

Use large touch targets, minimal navigation depth and clear primary actions.

The delivery user must only access assigned deliveries.

Do not allow delivery completion without valid POD.

## PROMPT 27 — SHARED SCREENS REDESIGN

Redesign shared screens and reusable experiences.

Include:

- Notifications.
- Notification details.
- Profile.
- Security.
- Change password.
- Active sessions.
- Language.
- Theme.
- Help center.
- Help articles.
- Support.
- Support ticket list.
- Support ticket detail.
- Support ticket creation.
- Access denied.
- Not found.
- Server error.
- Global search.
- Command palette.
- Account menu.

Ensure all shared pages work across their authorized roles.

## PROMPT 28 — COMPLETE LIST/DETAIL/CREATE/EDIT COVERAGE

Inspect every domain and every database entity.

For each entity, determine which screens are necessary:

- List.
- Detail.
- Create.
- Edit.
- Approval.
- History.
- Audit.
- Import.
- Export.
- Bulk action.

Do not blindly create every possible CRUD page where the business process does not require it.

Create all required screens and explain any intentionally omitted screen.

Keep read-only, editable and approval states distinct.

## PROMPT 29 — COMPLETE PANEL AND POPUP REDESIGN

Inspect every redesigned screen.

Create all required:

- Left navigation panels.
- Right-side drawers.
- Context panels.
- Detail panels.
- Bottom sheets.
- Modal dialogs.
- Confirmation popups.
- Dropdowns.
- Context menus.
- Tooltips.
- Command palette.
- Notification panels.
- Filter panels.
- Search overlays.
- Date pickers.
- Upload panels.
- Preview panels.

Every panel and popup must use the approved component library.

Do not create inconsistent custom popup designs.

## PROMPT 30 — DATABASE AND API SCREEN CONNECTIONS

For every redesigned screen, document:

- Screen ID.
- Route.
- Role.
- Database tables.
- GraphQL queries.
- GraphQL mutations.
- GraphQL subscriptions if documented.
- Form fields.
- Validation.
- Permissions.
- Data scope.
- Loading state.
- Empty state.
- Error state.
- Success state.

Use existing API.md operations exactly.

Mark missing operations as PROPOSED.

Do not claim proposed APIs are implemented.

## PROMPT 31 — CROSS-ROLE WORKFLOW REDESIGN

Redesign and connect these complete workflows:

### Workflow A — Chemist onboarding

Registration → Document upload → Verification → Approval → Credit review → Catalogue access.

### Workflow B — Procurement

Supplier → Purchase entry/order → Goods receipt → Batch creation → Inventory.

### Workflow C — Wholesale order

Product discovery → Cart → Checkout → Order placement → Order confirmation → FEFO allocation → Picking → Packing.

### Workflow D — Dispatch and delivery

Invoice/challan → Delivery assignment → Pickup → Route → Recipient verification → POD → Completion.

### Workflow E — Finance

Payment → Allocation → Ledger → Outstanding balance → Reconciliation.

### Workflow F — Returns

Return request → Original challan/invoice → Inspection → Approval → Credit note → Ledger adjustment.

### Workflow G — Multi-warehouse

Warehouse selection → Stock availability → Allocation → Transfer dispatch → Transfer receipt → Discrepancy reconciliation.

Create cross-role journey maps and linked screen prototypes.

## PROMPT 32 — RESPONSIVE REDESIGN AUDIT

Inspect every redesigned page at:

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
- Forms.
- Drawers.
- Dialogs.
- Cards.
- Charts.
- Typography.
- Buttons.
- Sticky actions.
- Scroll regions.

Fix each identified issue.

Do not consider a desktop-only screen complete.

## PROMPT 33 — INTERACTION AND PROTOTYPE AUDIT

Connect every meaningful action.

Check:

- Navigation links.
- Breadcrumbs.
- Buttons.
- Tabs.
- Filters.
- Search.
- Pagination.
- Row actions.
- Bulk actions.
- Forms.
- Drawers.
- Dialogs.
- Notifications.
- Workflow transitions.
- Detail navigation.
- Back navigation.

Every action must have an appropriate result or a clearly documented backend dependency.

No dead buttons or misleading interactions.

## PROMPT 34 — ACCESSIBILITY AND DESIGN QA

Audit all redesigned screens.

Check:

- Keyboard navigation.
- Focus visibility.
- Screen reader labels.
- Color contrast.
- Status indicators.
- Table accessibility.
- Form labels.
- Error messages.
- Dialog focus.
- Drawer focus.
- Reduced motion.
- Touch target size.
- Mobile readability.

Record defects and redesign failures.

## PROMPT 35 — FINAL COMPLETE SCREEN COVERAGE AUDIT

Create the final Pharmacy Fantasy UI/UX coverage dashboard.

Show:

- Total required routes.
- Total designed screens.
- Total redesigned screens.
- Remaining screens.
- Reused components.
- Missing components.
- Responsive coverage.
- Accessibility coverage.
- Role coverage.
- Workflow coverage.
- Database mapping coverage.
- API mapping coverage.
- Duplicate screens.
- Broken navigation.
- Incomplete interactions.

Create a final screen registry.

A screen is COMPLETE only when:

1. It has an approved design.
2. It uses the approved design system.
3. It has all required components.
4. It has all required states.
5. It has responsive variants.
6. Its route is correct.
7. Its role and permissions are correct.
8. Its data/API mapping is documented.
9. Its navigation is connected.
10. Its QA review is complete.

## PROMPT 36 — FINAL DESIGN HANDOFF

Produce the complete Pharmacy Fantasy design handoff.

Include:

- Master Design Kit.
- Design token catalogue.
- Theme system.
- Component library.
- Component variants.
- Application shells.
- Page template library.
- Route inventory.
- Screen inventory.
- Redesigned screen registry.
- Panel and popup inventory.
- Responsive specifications.
- Accessibility specifications.
- Workflow prototypes.
- Database mappings.
- API mappings.
- QA report.
- Remaining gaps.
- Implementation handoff notes.

Preserve the original approved design system and all connected screen relationships.

Do not report a design or implementation as complete without verifying it in the Stitch project.

---

# EXECUTION ORDER

### Stage 1 — Design Kit

Prompts 01–18.

Do not start screen redesign before completing the design kit.

### Stage 2 — Application redesign

Prompts 19–28.

Work in controlled batches, completing one application surface at a time.

### Stage 3 — Panels, data and workflows

Prompts 29–31.

### Stage 4 — Quality and handoff

Prompts 32–36.

### FINAL RULE

The Pharmacy Fantasy UI/UX Design Kit must be the single design authority for every screen, component, panel, popup, form, table and workflow.

First establish the system. Then redesign the applications. Finally verify every screen and every connection.

Do not generate unrelated visual styles or duplicate existing screens.</WritingBlock>

## 4. Recommended execution sequence

Do not ask Stitch to generate all screens in one giant operation. Execute the batches in this order:

- **Design foundation**

Prompts 01–08. Establish the brand, tokens, typography, responsive layouts and six application shells.

- **Component system**

Prompts 09–18. Complete reusable components, pharmaceutical components, templates and design QA.

- **Public and authentication**

Prompts 19–21. Redesign the public website and onboarding.

- **Administrative applications**

Prompts 22–23. Redesign Super Admin and Operations Admin.

- **Operational applications**

Prompts 24–26. Redesign Warehouse, Shopkeeper PWA and Delivery Android.

- **Shared screens and workflows**

Prompts 27–31. Finish shared pages, CRUD coverage, overlays, API mappings and role workflows.

- **Final quality**

Prompts 32–36. Validate responsive layouts, interactions, accessibility and complete handoff.

## 5. Critical design rules for Pharmacy Fantasy

These are the rules I would enforce during the redesign:

1. **Warehouse is an operational workspace, not a generic dashboard.** Prioritize incoming goods, batch expiry, FEFO allocation, picking, packing and dispatch.
2. **Shopkeeper is a buying experience.** Prioritize medicine search, composition, pack size, trade price, schemes, cart and reorder.
3. **Delivery is a task-first mobile experience.** Prioritize assignment, navigation, recipient verification, POD and collection.
4. **Super Admin is a governance workspace.** Prioritize global oversight, security, organizations, financial controls and audit.
5. **Operations Admin is a control workspace.** Prioritize verification, credit reviews, procurement oversight, order exceptions and delivery assignments.
6. **Financial and pharmaceutical data must be readable.** Use consistent number formatting, clear status indicators, batch and expiry visibility, and printable document layouts.
7. **A shared design system must not mean identical dashboards.** Each role needs its own information hierarchy and operational priorities.
8. **Never design a button without defining its action, permission, loading state, error state and success state.**

The existing audit specifically identified mobile responsiveness, component reuse, accessibility, table consistency and missing feedback states as major remediation priorities. These should be treated as redesign requirements, not optional polish. <FileCite ref_id="turn19file3"/> <FileCite ref_id="turn19file9"/>

**My recommendation:** Finish and approve the 18-prompt Design Kit first. Once its components and six application shells are consistent, begin the screen redesign in batches. This avoids creating hundreds of visually inconsistent screens that would need another redesign later.

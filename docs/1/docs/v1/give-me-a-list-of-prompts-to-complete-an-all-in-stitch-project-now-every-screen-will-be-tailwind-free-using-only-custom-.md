# Pharmacy Fantasy — Complete Stitch Project Prompt Pack

This prompt sequence is designed to audit and complete the existing Pharmacy Fantasy Stitch project, not create a disconnected new design.

**Primary objective:** every screen must use a consistent, Tailwind-free design system built with custom CSS files and unique, reusable semantic class names. Every role must have a complete workflow, and every screen must be checked for visual consistency, navigation, interaction, permissions and data correctness.

The supplied project documentation already specifies a pure-CSS direction using `globals.css`, Emerald/Slate design tokens, role-aware navigation, responsive table containers and LinkedIn-style SideDrawers. The UI audit also identifies major gaps in responsiveness, accessibility and reusable components. The prompts below preserve those foundations while requiring a systematic migration and verification. <FileCite ref_id="turn25file1" /> <FileCite ref_id="turn25file5" />

**Important distinction:** Stitch can define and validate screen designs, component structures and interaction specifications. Actual removal of Tailwind from the Next.js codebase, GraphQL integration and backend permission enforcement must also be implemented and tested in the application source code. Do not mark those engineering tasks complete based only on a Stitch visual.

## Execution rules

- Run the prompts in order. Do not redesign all screens simultaneously.
- Work inside the existing Stitch project and preserve useful approved work.
- Inspect the existing screen inventory before adding, merging or removing screens.
- Create CSS architecture before converting individual pages.
- Do not use Tailwind utility classes, Tailwind directives or Tailwind-dependent styling.
- Use custom, descriptive, reusable class names. Avoid generic names that collide across components.
- Do not invent real medicine records, research findings, business metrics, users, orders or financial data.
- Treat new role and district-management requirements as proposed product requirements until verified against the actual RBAC, database and API implementation.
- Every screen must have a checklist and pass its applicable checks before approval.

## Phase 1 — Establish the project and screen inventory

<WritingBlock id="84101" variant="document"># PROMPT 01 — MASTER PROJECT COMPLETION CONTROLLER

You are the lead product designer, UI/UX architect, CSS design-system architect and application workflow auditor for the existing Pharmacy Fantasy project in Google Stitch.

Your task is to complete and improve the existing project without losing useful existing designs.

The product is a B2B pharmaceutical wholesale and distribution platform.

The final experience must support:
- Public
- Guest
- Shared Account
- Support & System
- Super Admin
- Operations Admin
- Warehouse Operator
- Shopkeeper (Chemist)
- Delivery Rider

CORE DESIGN REQUIREMENTS:
1. Tailwind-free styling everywhere.
2. Use only custom CSS files and semantic, unique, reusable CSS class names.
3. Maintain a centralized design-token system.
4. Create a dedicated sidebar CSS file before converting individual screens.
5. Reuse shared application shells, panels, drawers, modals, forms, tables and interaction patterns.
6. Optimize the number of screens by consolidating appropriate workflows into global left, right, center, top and bottom panels, drawers, popovers and modals.
7. Do not merge screens that have materially different permissions, workflows, navigation or information architecture.
8. Every role must have an appropriate dashboard, navigation, actions and data visibility.
9. Every screen must have its own completion checklist.
10. Validate all screen content, interactions, navigation and responsive states.

WORKING RULES:
- First inspect the entire existing Stitch project.
- Record existing screens, components, navigation, panels, overlays and design patterns.
- Preserve useful existing designs.
- Identify missing screens and components.
- Create a dependency-aware implementation sequence.
- Do not fabricate database records or API responses.
- Clearly label proposed features that need backend implementation.
- Do not declare a screen complete until its checklist passes.

Maintain a master registry with:
Screen ID | Route | Role | Purpose | Layout | Components | CSS Files | Data Requirements | Interactions | Dependencies | Status | QA Result.

Complete the project in small, reviewable steps. Do not skip phases or silently remove functionality.</WritingBlock>

<WritingBlock id="84102" variant="document"># PROMPT 02 — EXISTING STITCH PROJECT INVENTORY

Inspect every existing page, screen, frame, component, navigation item, modal, drawer and reusable design in this Stitch project.

Create a complete inventory grouped by:
1. Public
2. Guest
3. Shared Account
4. Support & System
5. Super Admin
6. Operations Admin
7. Warehouse Operator
8. Shopkeeper (Chemist)
9. Delivery Rider
10. Shared global components

For every screen, record:
- Existing name and screen ID.
- Intended route.
- Intended user role.
- Main task.
- Header, sidebar and content structure.
- Existing components and interactions.
- Existing CSS/styling approach, where identifiable.
- Duplicate or overlapping functionality.
- Missing functionality.
- Responsive requirements.
- Related screens and navigation paths.

Identify screens that should remain independent, screens that can become tabs or views, and screens that can be consolidated into global panels or overlays.

Do not delete or merge any existing screen before documenting its functionality and dependencies.

Produce:
A. Existing screen registry.
B. Duplicate-screen report.
C. Missing-screen report.
D. Consolidation proposal.
E. Screen migration order.
F. Screens requiring product-owner approval.</WritingBlock>

<WritingBlock id="84103" variant="document"># PROMPT 03 — ROLE AND PERMISSION AUDIT

Audit all nine requested audiences and roles.

Distinguish:
- Public visitor: unauthenticated access to approved public information.
- Guest: limited unauthenticated or temporary access.
- Shared Account: an authorized account with explicitly scoped shared access; define owner, members, invitation, access expiry and revocation requirements.
- Support & System: support personnel and system operations capabilities, with strictly limited access to sensitive data.
- Super Admin: global governance and platform oversight.
- Operations Admin: district-scoped operational management.
- Warehouse Operator: assigned warehouse inventory and order fulfilment.
- Shopkeeper (Chemist): own verified pharmacy account, catalog, orders and financial records.
- Delivery Rider: assigned deliveries and proof-of-delivery workflow.

Build a permission matrix covering:
View | Create | Edit | Approve | Assign | Cancel | Export | Delete | Override | Audit.

Apply least-privilege access. Never assume that a role can access another role's records merely because a screen is visible.

Identify:
- Existing documented roles.
- New proposed roles or access profiles.
- Permission conflicts.
- Role hierarchy.
- Data-scope rules.
- Cross-district access rules.
- Sensitive information restrictions.

Preserve the documented Super Admin authority and Operations Admin restriction against creating or assigning Super Admin accounts.

Produce a role-permission matrix and a screen-visibility matrix. Flag all permissions that require backend confirmation.</WritingBlock>

<WritingBlock id="84104" variant="document"># PROMPT 04 — GLOBAL SCREEN AND PANEL ARCHITECTURE

Reorganize the existing screen inventory into an efficient application architecture.

Evaluate every screen for placement into:
- Global left navigation/sidebar.
- Global top navigation/header.
- Center workspace/content area.
- Global right contextual panel.
- Global bottom action/navigation panel.
- Right-side detail drawer.
- Left-side navigation drawer.
- Modal dialog.
- Confirmation dialog.
- Popover/menu.
- Full-screen workflow.
- Dedicated route.

Define shared panel behavior:
- Open and close.
- Expand and collapse.
- Resize where useful.
- Persist or reset state appropriately.
- Keyboard navigation.
- Focus management.
- Mobile behavior.
- Role-based visibility.
- Context-aware content.
- Deep-link and browser-history behavior where appropriate.

Do not turn every workflow into a modal. Complex multi-step tasks should have a dedicated page or sufficiently large drawer.

Create:
1. Global layout map.
2. Panel ownership and responsibility map.
3. Overlay hierarchy.
4. Screen-to-panel mapping.
5. Navigation and route map.
6. Screen consolidation recommendations.

Do not remove business functionality when reducing screen count.</WritingBlock>

## Phase 2 — Tailwind-free CSS architecture

The project documentation already identifies `frontend/src/app/globals.css` as the central token and theme foundation, and `frontend/src/components/sidebar.tsx` as the role-partitioned sidebar. Use these as architectural references, but verify the actual source structure before claiming a migration is implemented. <FileCite ref_id="turn25file1" />

<WritingBlock id="84105" variant="document"># PROMPT 05 — TAILWIND-FREE CSS ARCHITECTURE

Establish a complete custom CSS architecture for Pharmacy Fantasy.

STRICT RULE:
No Tailwind CSS utilities, Tailwind directives, Tailwind configuration-dependent styling or inline utility-class substitutes.

Use semantic class names with a project-specific namespace, for example:
.pf-app-shell
.pf-sidebar
.pf-sidebar__brand
.pf-sidebar__navigation
.pf-sidebar__item
.pf-sidebar__item--active
.pf-sidebar__group
.pf-sidebar__footer

Create and document the proposed CSS file structure:

src/
app/
globals.css
styles/
tokens.css
reset.css
typography.css
themes.css
utilities.css
responsive.css
accessibility.css
components/
sidebar/
sidebar.css
header/
header.css
panels/
panels.css
drawers/
drawers.css
modals/
modals.css
buttons/
buttons.css
forms/
forms.css
tables/
tables.css
cards/
cards.css
badges/
badges.css
notifications/
notifications.css
charts/
charts.css
navigation/
navigation.css
features/
public/
public.css
guest/
guest.css
super-admin/
super-admin.css
operations-admin/
operations-admin.css
warehouse/
warehouse.css
shopkeeper/
shopkeeper.css
delivery/
delivery.css

Adapt this proposed structure to the existing repository instead of creating unnecessary duplicate files.

Define:
- CSS import order.
- Design tokens.
- Typography scale.
- Spacing scale.
- Color system.
- Borders and radii.
- Shadows and elevations.
- Z-index layers.
- Breakpoints.
- Motion and transition rules.
- Light and dark themes.
- Component naming conventions.
- Component variant conventions.
- CSS ownership rules.

Every CSS file must have a clearly defined responsibility. Avoid duplicated declarations and conflicting selectors.</WritingBlock>

<WritingBlock id="84106" variant="document"># PROMPT 06 — CENTRAL DESIGN TOKENS AND GLOBAL CSS

Create the complete global CSS token system for Pharmacy Fantasy.

Start with the documented Emerald and Slate palette and existing light/dark theme concept. Improve it consistently without changing the product identity arbitrarily.

Create tokens for:
- Brand primary, secondary and accent colors.
- Success, warning, danger, info and neutral states.
- Primary, secondary and elevated backgrounds.
- Surface and overlay colors.
- Text hierarchy.
- Borders and dividers.
- Focus indicators.
- Typography families and weights.
- Font sizes and line heights.
- Spacing.
- Container widths.
- Border radii.
- Shadows.
- Transitions.
- Animation durations.
- Z-index layers.
- Desktop, tablet and mobile breakpoints.

Implement:
:root
[data-theme="light"]
[data-theme="dark"]

Add:
- CSS reset and normalization.
- Accessible default focus styles.
- Selection styling.
- Scrollbar styling where appropriate.
- Reduced-motion support.
- Responsive base containers.
- Consistent form control defaults.

Use CSS custom properties instead of repeating literal colors, spacing or shadows.

Do not create arbitrary one-off values when a shared token is appropriate.

Document every token and its intended usage.</WritingBlock>

<WritingBlock id="84107" variant="document"># PROMPT 07 — DEDICATED SIDEBAR CSS FILE

Before redesigning other screens, create the complete reusable sidebar design and its CSS specification in a dedicated file:

components/sidebar/sidebar.css

The sidebar must support all applicable authenticated roles:
- Super Admin
- Operations Admin
- Warehouse Operator
- Shopkeeper (Chemist)
- Delivery Rider
- Support & System
- Shared Account, where permitted

Design all sidebar elements:
1. Brand logo and workspace identity.
2. Organization or district identity.
3. Active workspace selector.
4. Role and account identity.
5. Search navigation.
6. Navigation groups.
7. Primary navigation items.
8. Nested navigation items.
9. Active route indicator.
10. Collapsed sidebar.
11. Expanded sidebar.
12. Tooltip behavior.
13. Notification indicators.
14. Count badges.
15. Permission-based hidden or disabled items.
16. Favorites or pinned navigation.
17. Sidebar footer.
18. Profile menu trigger.
19. Settings access.
20. Collapse/expand control.
21. Mobile overlay mode.
22. Keyboard-accessible navigation.

Use custom class names:
.pf-sidebar
.pf-sidebar__header
.pf-sidebar__brand
.pf-sidebar__workspace
.pf-sidebar__search
.pf-sidebar__group
.pf-sidebar__group-title
.pf-sidebar__item
.pf-sidebar__item-icon
.pf-sidebar__item-label
.pf-sidebar__item-badge
.pf-sidebar__item--active
.pf-sidebar__item--disabled
.pf-sidebar__submenu
.pf-sidebar__footer
.pf-sidebar--collapsed
.pf-sidebar--mobile-open

Create all CSS for:
- Default.
- Hover.
- Focus-visible.
- Active.
- Disabled.
- Expanded.
- Collapsed.
- Mobile.
- Tablet.
- Desktop.
- Dark theme.
- Reduced motion.

Use the same sidebar component with role-specific navigation data. Do not create a different unrelated sidebar design for every role.

Show the complete sidebar design and all variants in Stitch before applying it to individual screens.</WritingBlock>

<WritingBlock id="84109" variant="document"># PROMPT 08 — CSS COMPONENT LIBRARY

Build the reusable Tailwind-free CSS component library.

Create separate component CSS specifications for:
- Buttons.
- Icon buttons.
- Links.
- Inputs.
- Textareas.
- Selects.
- Checkboxes.
- Radio controls.
- Switches.
- Form labels.
- Validation messages.
- Cards.
- Stat cards.
- Tables.
- Table toolbars.
- Pagination.
- Tabs.
- Breadcrumbs.
- Badges.
- Status indicators.
- Avatars.
- Dropdown menus.
- Tooltips.
- Popovers.
- Progress bars.
- Skeleton loaders.
- Empty states.
- Error states.
- Toast notifications.
- Alerts.
- Confirmation dialogs.
- Drawers.
- Modals.
- File uploaders.
- Search fields.
- Date and time controls.
- Charts and legends.
- Timeline components.
- Step indicators.
- Audit log rows.

Use the naming convention:
.pf-[component]
.pf-[component]__element
.pf-[component]--variant

Each component must include:
- Base appearance.
- Variants.
- States.
- Sizing.
- Responsive behavior.
- Theme support.
- Accessibility requirements.
- Usage rules.
- CSS file ownership.

Avoid duplicate component implementations. Prefer shared components with explicit variants.</WritingBlock>

<WritingBlock id="84110" variant="document"># PROMPT 09 — GLOBAL APPLICATION SHELL CSS

Design the shared authenticated application shell.

Create reusable CSS and component specifications for:
- Main application frame.
- Left sidebar.
- Top header.
- Breadcrumb region.
- Page title and actions.
- Center workspace.
- Optional contextual right panel.
- Optional bottom action bar.
- Notification area.
- User profile menu.
- Global search.
- Workspace selector.
- Mobile navigation.

Create layout variants for:
- Full sidebar.
- Collapsed sidebar.
- Sidebar plus center workspace.
- Sidebar plus center plus right panel.
- Full-screen workflow.
- Mobile shell.
- Delivery mobile shell.

Use grid and flexbox with responsive CSS. Prevent content overflow and avoid hardcoded dimensions that make the application unusable on smaller screens.

All authenticated screens must inherit the shared shell unless there is a documented reason not to.</WritingBlock>

<WritingBlock id="84111" variant="document"># PROMPT 10 — RESPONSIVE AND ACCESSIBLE DESIGN SYSTEM

Audit and improve every shared component for:
- 375px mobile.
- 480px mobile.
- 768px tablet.
- 1024px laptop.
- 1280px desktop.
- 1440px desktop.
- 1920px and wider displays.

Implement:
- Responsive navigation.
- Mobile sidebar overlay.
- Responsive data tables.
- Mobile-friendly forms.
- Adaptive dashboard grids.
- Responsive right panels.
- Touch-friendly controls.
- Safe content widths.
- Keyboard navigation.
- Visible focus indicators.
- Semantic landmarks.
- Accessible labels.
- Screen-reader announcements.
- Accessible dialog behavior.
- Reduced-motion preferences.
- Sufficient contrast.

Check that tables with many medicine, batch or financial columns remain usable. Use horizontal scrolling, sticky headers or a suitable mobile record-card layout when appropriate.

Do not hide essential data or actions merely to make the layout appear clean.</WritingBlock>

## Phase 3 — Migrate every existing screen to custom CSS

<WritingBlock id="84112" variant="document"># PROMPT 11 — TAILWIND REMOVAL AUDIT

Inspect every existing screen and component for Tailwind CSS usage.

Search for:
- Tailwind utility class names.
- Tailwind directives.
- Tailwind-dependent component styling.
- Tailwind configuration references.
- Utility-class strings inside conditional expressions.
- Tailwind classes generated dynamically.
- Third-party UI components that depend on Tailwind.
- Inline styles used as a substitute for reusable CSS.

Create a migration report with:
File | Component | Existing styling | Required custom class | Target CSS file | Migration status.

Do not convert all screens in one operation.

First classify every occurrence:
A. Must replace.
B. Already custom CSS.
C. Third-party dependency requiring replacement or configuration.
D. False positive that only resembles a Tailwind class.

Do not remove a working style until its custom CSS replacement exists and has been reviewed.</WritingBlock>

<WritingBlock id="84113" variant="document"># PROMPT 12 — SIDEBAR TAILWIND MIGRATION

Migrate the sidebar first.

Replace every Tailwind class in the sidebar and its child components with the approved custom CSS class names from:

components/sidebar/sidebar.css

Preserve:
- Existing navigation destinations.
- Role-aware menu visibility.
- Active route state.
- Nested navigation behavior.
- Collapsed and expanded behavior.
- Keyboard interaction.
- Mobile navigation.
- Tooltips and badges.

Do not change permissions or navigation destinations during a styling-only migration.

Verify that all role-specific sidebar variants use the same shared component and CSS system.

Create a before/after comparison and sidebar checklist. Flag any functionality that cannot be verified in Stitch alone.</WritingBlock>

<WritingBlock id="84114" variant="document"># PROMPT 13 — SCREEN-BY-SCREEN TAILWIND MIGRATION

Migrate every screen individually using this exact process:

1. Open the existing screen.
2. Record its current structure and interactions.
3. Identify all Tailwind classes and styling dependencies.
4. Identify the required shared components.
5. Confirm the correct custom CSS files exist.
6. Add missing reusable CSS components before using them.
7. Replace Tailwind classes with semantic custom class names.
8. Preserve existing content, route and interaction intent.
9. Apply responsive rules.
10. Check light and dark themes.
11. Check keyboard and accessibility behavior.
12. Compare the new screen with the approved Design Kit.
13. Record all unresolved issues.
14. Approve only after the screen checklist passes.

Do not replace Tailwind with arbitrary inline styles.

Do not create page-specific duplicate styles when an existing shared component can be reused.

Maintain one migration record for every screen. Continue until every existing screen has been audited and migrated.</WritingBlock>

<WritingBlock id="84115" variant="document"># PROMPT 14 — CUSTOM CSS CLASS REPLACEMENT AUDIT

Inspect all migrated screens and verify that every visual element uses the correct custom CSS class.

For every element, check:
- Class naming consistency.
- Component ownership.
- CSS import availability.
- Selector uniqueness.
- Selector specificity.
- Reusable variants.
- Responsive rules.
- Theme rules.
- Interactive states.
- Accessibility states.
- Unused CSS.
- Duplicate CSS.
- Conflicting CSS.
- Missing CSS.

Replace generic or conflicting class names with the project namespace.

Do not create multiple class names for the same component behavior unless the variants have a real design or functional difference.

Produce a component-to-CSS mapping and a list of unresolved selectors.</WritingBlock>

<WritingBlock id="84116" variant="document"># PROMPT 15 — CSS CONSOLIDATION AND PERFORMANCE

Audit the complete custom CSS architecture after migration.

Check:
- Duplicate declarations.
- Unused selectors.
- Overly broad selectors.
- Excessive !important usage.
- Conflicting media queries.
- Repeated magic numbers.
- Excessive specificity.
- Unnecessary animations.
- Unused tokens.
- Unnecessary page-specific CSS.
- Broken theme inheritance.
- CSS import order.

Consolidate reusable styles without breaking screen-specific layouts.

Ensure each component has a clear CSS owner.

Keep feature-specific styling separate from global foundations.

Do not optimize by removing meaningful component states, responsive rules or accessibility styles.

Produce a final CSS architecture report and a list of source-code checks required to confirm that Tailwind has been completely removed from the real application.</WritingBlock>

## Phase 4 — Public and guest experience

<WritingBlock id="84117" variant="document"># PROMPT 16 — PUBLIC WEBSITE EXPANSION

Redesign and expand the public Pharmacy Fantasy experience.

Create useful, content-rich public pages for:
1. Home.
2. About Pharmacy Fantasy.
3. How the pharmaceutical distribution platform works.
4. Retail chemist onboarding.
5. Wholesale medicine catalog introduction.
6. Warehouse and supply-chain operations.
7. Delivery and fulfilment.
8. Quality and compliance approach.
9. GST invoicing information.
10. Contact and support.
11. Frequently asked questions.
12. Privacy policy.
13. Terms and conditions.
14. Public announcements.
15. Public medicine and pharmaceutical knowledge center.

Add:
- Clear navigation.
- Detailed hero content.
- Product and service explanations.
- Feature sections.
- Trust and compliance explanations.
- Process diagrams.
- Role-specific entry points.
- Searchable knowledge content.
- Useful calls to action.
- Footer navigation.

Do not expose private trade prices, protected account information, operational dashboards or sensitive business data.

Do not create fictional company certifications, licences, testimonials, partners or performance claims. Clearly mark content that needs business-owner approval.</WritingBlock>

<WritingBlock id="84118" variant="document"># PROMPT 17 — MEDICINE KNOWLEDGE AND RESEARCH CENTER

Design a content-rich public medicine knowledge and pharmaceutical research center.

Create these page types:
- Medicine information overview.
- Medicine composition and salt reference.
- Therapeutic category overview.
- Manufacturer information.
- Medicine report.
- Pharmaceutical industry research report.
- Medicine availability information.
- Product safety and regulatory information.
- Medicine update and recall notice.
- Research article.
- Reference and source detail.
- Editorial review and publication history.

Each report must have:
- Title.
- Summary.
- Publication date.
- Last-reviewed date.
- Author or responsible editorial source.
- Category.
- Detailed content.
- References and citations.
- Relevant regulatory notices.
- Related articles.
- Clear limitations and disclaimers.

Only display medicine facts and research claims that can be supported by verified sources. Do not invent clinical evidence, efficacy claims, indications, dosage, contraindications or availability.

Do not present public information as personalized medical advice. Do not recommend self-medication or replacing a pharmacist or clinician.

If verified research data is unavailable, show a clearly labelled content-unavailable state rather than fabricated findings.

Use a readable long-form research layout with a contents panel, related-content panel and responsive article body.</WritingBlock>

<WritingBlock id="84119" variant="document"># PROMPT 18 — GUEST EXPERIENCE AND ONBOARDING

Create the complete Guest experience.

Include:
- Guest landing page.
- Limited medicine catalog preview.
- Public medicine information.
- Research center access.
- Registration guidance.
- Login.
- Password recovery.
- Account verification explanation.
- Chemist registration form.
- Registration status.
- Support contact.
- Access restriction explanation.
- Session expiry.
- Account invitation acceptance where applicable.

Clearly distinguish guest browsing from a verified Shopkeeper account.

Guest users must not see protected wholesale trade prices, private credit limits, private order records, invoices or other chemists' information.

Create helpful empty, restricted and registration-pending states.</WritingBlock>

<WritingBlock id="84120" variant="document"># PROMPT 19 — SHARED ACCOUNT WORKSPACE

Design a Shared Account workspace as a scoped access model, not an unrestricted shared login.

Include:
- Account owner.
- Authorized members.
- Invitations.
- Member list.
- Access permissions.
- Workspace switching.
- Shared resources.
- Member activity.
- Invitation expiry.
- Access revocation.
- Session management.
- Account security.
- Ownership transfer workflow, if supported.

Define separate permissions for viewing, ordering, managing profiles and accessing financial information.

Display the active account and member identity clearly throughout the interface.

Prevent users from confusing their personal identity with the shared business workspace.

Do not assume that shared accounts are already implemented. Flag the required authentication, membership and permission APIs for backend verification.</WritingBlock>

## Phase 5 — Super Admin and district-level operations

**District-management requirement:** the requested model is one responsible Operations Admin per district. The existing documentation describes a global Super Admin and operational Admin hierarchy, but does not establish a district entity, district assignment model or uniqueness constraint. Treat district ownership as a new requirement that must be mapped to actual database and backend permissions before implementation. <FileCite ref_id="turn25file7" />

<WritingBlock id="84121" variant="document"># PROMPT 20 — SUPER ADMIN GLOBAL CONTROL CENTER

Design a complete Super Admin Control Center.

The Super Admin must have a global overview of the entire Pharmacy Fantasy network.

Include:
- Global dashboard.
- District directory.
- District performance.
- Operations Admin directory.
- Warehouse directory.
- Shopkeeper directory.
- Delivery Rider directory.
- Staff and user management.
- Role and permission governance.
- Organization and workspace management.
- Product master oversight.
- Inventory oversight.
- Order monitoring.
- Delivery monitoring.
- Invoice and ledger oversight.
- Payments and collections.
- Reports and analytics.
- Audit logs.
- Support and system status.
- Security and access management.
- Configuration.
- System notifications.
- Integration status.

For every district, display:
- District name and identifier.
- Assigned Operations Admin.
- Admin assignment status.
- Warehouses serving the district.
- Shopkeepers in scope.
- Delivery Riders in scope.
- Order and delivery status.
- Inventory and fulfilment indicators.
- Operational exceptions.
- Recent activity.

Use actual verified values only. Do not invent district totals or user records.

Create global detail drawers for districts, users and operational exceptions.

Clearly distinguish global visibility from the authority to perform district-scoped actions.</WritingBlock>

<WritingBlock id="84122" variant="document"># PROMPT 21 — DISTRICT OPERATIONS ADMIN GOVERNANCE

Design district-based Operations Admin management.

Business requirement:
Each district must have one responsible Operations Admin who manages operations within that district.

Create:
- District list.
- District detail page.
- Assign Operations Admin flow.
- Change or replace Operations Admin flow.
- District coverage view.
- District warehouse assignment.
- District shopkeeper management.
- District delivery team management.
- District order overview.
- District inventory overview.
- District financial and collection overview.
- District performance reports.
- District audit history.

Enforce the proposed rule that an active district has one designated responsible Operations Admin. Define what happens during vacancy, reassignment, suspension or temporary delegation.

Super Admin must be able to review all districts and manage assignments.

Operations Admin must see only their authorized district scope unless an explicit additional assignment is granted.

Do not allow a district Admin to access another district's protected records.

Flag required database constraints, backend permission checks and assignment-history records. Do not assume they already exist.</WritingBlock>

<WritingBlock id="84123" variant="document"># PROMPT 22 — OPERATIONS ADMIN WORKSPACE

Design the complete district-scoped Operations Admin workspace.

Include:
- District dashboard.
- Operational task center.
- Shopkeeper verification.
- Shopkeeper account management.
- Drug licence and GSTIN review.
- Credit approval and credit limit management.
- Warehouse management.
- Warehouse staff management.
- Delivery Rider management.
- Order monitoring.
- Delivery assignment.
- Collection tracking.
- Invoice and return oversight.
- District reports.
- Staff activity.
- Notifications.
- Operational exceptions.
- District settings where authorized.

Every list, chart, count and detail must be scoped to the assigned district.

Show the assigned district prominently in the header.

Provide a clear explanation when a user attempts an action outside their permissions.

Do not grant Super Admin role creation or assignment privileges to Operations Admin.

Ensure verification status and credit approval remain separate concepts.</WritingBlock>

<WritingBlock id="84124" variant="document"># PROMPT 23 — SUPPORT AND SYSTEM OPERATIONS

Design the Support & System workspace with controlled permissions.

Include:
- Support dashboard.
- Customer support requests.
- Issue and ticket management.
- Account access troubleshooting.
- Registration and verification support.
- Order issue tracking.
- Delivery issue tracking.
- Incident management.
- System health overview.
- Service status.
- Integration monitoring.
- Notification delivery status.
- Audit search.
- Knowledge base.
- Escalation to Operations Admin.
- Escalation to Super Admin.

Use read-only access by default for sensitive business and financial records.

Any privileged support action must require explicit permission, a reason, an audit trail and appropriate approval.

Do not expose passwords, authentication secrets or unrestricted customer financial data.

Distinguish support-agent functions from automated system-health information.</WritingBlock>

## Phase 6 — Warehouse, shopkeeper and delivery workflows

<WritingBlock id="84125" variant="document"># PROMPT 24 — WAREHOUSE OPERATOR WORKSPACE

Design the complete Warehouse Operator workspace.

The Warehouse Operator must manage inventory and fulfil orders for Shopkeepers within their assigned warehouse scope.

Include:
- Warehouse dashboard.
- Active warehouse selector when multiple warehouses are assigned.
- Incoming orders.
- Order queue.
- Order details.
- FEFO batch allocation.
- Picking list.
- Packing workflow.
- Packed-order queue.
- Dispatch-ready queue.
- Inventory overview.
- Batch management.
- Expiry monitoring.
- Stock receiving.
- Purchase entry.
- Stock adjustments.
- Physical stock reconciliation.
- Damaged and quarantined stock.
- Warehouse transfers, where supported.
- Delivery challans.
- Challan returns.
- Invoice return workflow.
- Advance payment recording, where authorized.
- Warehouse activity history.

Display order status and stock availability accurately.

A Shopkeeper's order should appear in the appropriate warehouse queue only after the actual order-creation workflow succeeds.

Use the documented order lifecycle:
PLACED → CONFIRMED → PICKING → PACKED → DISPATCHED/IN_TRANSIT → DELIVERED.

Support FEFO allocation and prevent invalid or expired batches from being allocated.

Never show stock from another warehouse as available for fulfilment unless the system explicitly supports that allocation.</WritingBlock>

<WritingBlock id="84126" variant="document"># PROMPT 25 — WAREHOUSE INVENTORY AND BATCH MANAGEMENT

Create detailed inventory management screens.

Include:
- Product inventory list.
- Batch-level inventory.
- Batch detail drawer.
- Inward purchase entry.
- Supplier information.
- Purchase invoice records.
- Rack and location information.
- Stock movement history.
- Expiry alerts.
- Low-stock alerts.
- Damaged stock.
- Quarantine stock.
- Stock adjustment approval.
- Physical audit reconciliation.
- Transfer history.

Show the appropriate product and batch attributes:
- Medicine name.
- Composition.
- Manufacturer.
- Pack size.
- HSN.
- Batch number.
- Expiry date.
- Purchase rate.
- Selling rate.
- MRP.
- Available quantity.
- Reserved quantity, if supported.
- Dispatched quantity.
- Warehouse location.

Use real inventory values only.

Make expiry status understandable and consistent. Do not rely on color alone.

Ensure every adjustment displays the reason, responsible user, timestamp and audit history.</WritingBlock>

<WritingBlock id="84127" variant="document"># PROMPT 26 — SHOPKEEPER CHEMIST WORKSPACE

Design the complete Shopkeeper (Chemist) experience.

The Chemist must be able to browse available medicines, place orders and receive deliveries.

Include:
- Chemist dashboard.
- Medicine catalog.
- Medicine detail.
- Composition search.
- Manufacturer filters.
- Therapeutic category filters.
- Pack-size filters.
- Available stock indication.
- Approved trade pricing.
- Product schemes, when supported.
- Cart.
- Order review.
- Credit availability.
- Order placement.
- Order history.
- Order tracking.
- Delivery status.
- Invoice history.
- Delivery challan history.
- Payments.
- Advance payment records.
- Credit ledger.
- Account statement.
- Return requests.
- Notifications.
- Business profile.
- Drug licence and GSTIN documents.

Only verified Chemist accounts can access protected trade pricing and ordering.

Keep business verification separate from credit approval.

Show clear messages when:
- Verification is pending.
- Documents are rejected.
- Credit approval is pending.
- Credit limit is insufficient.
- A medicine is unavailable.
- An order cannot be fulfilled.

The Chemist must only see their own protected account and financial records.</WritingBlock>

<WritingBlock id="84128" variant="document"># PROMPT 27 — MEDICINE CATALOG AND ORDERING EXPERIENCE

Redesign the medicine browsing and ordering journey.

Create:
1. Catalog home.
2. Search results.
3. Advanced filter panel.
4. Medicine details.
5. Composition-based results.
6. Manufacturer results.
7. Category results.
8. Scheme and offer details, if supported.
9. Cart.
10. Quantity editor.
11. Order summary.
12. Credit-limit validation.
13. Order confirmation.
14. Order success.
15. Order failure.
16. Order detail.
17. Order tracking.

For each medicine, display only verified fields available to the user.

Separate public medicine information from protected wholesale trade information.

Show:
- Product identity.
- Composition.
- Manufacturer.
- Pack size.
- MRP.
- Approved trade rate, if authorized.
- Availability.
- Batch details only where permitted.
- Relevant regulatory information where verified.

Prevent duplicate or invalid cart lines and show accurate totals.

Never fabricate stock availability, discounts, schemes or prices.</WritingBlock>

<WritingBlock id="84129" variant="document"># PROMPT 28 — DELIVERY RIDER WORKSPACE

Design the complete Delivery Rider experience, optimized for mobile use.

Include:
- Delivery dashboard.
- Assigned deliveries.
- Delivery list.
- Delivery detail.
- Customer and shop address.
- Contact action.
- Navigation action.
- Delivery sequence.
- Pickup confirmation.
- Carton and package verification.
- In-transit status.
- Delivery completion.
- Customer signature capture.
- Shop stamp or receipt photo.
- Proof-of-delivery preview.
- Failed delivery.
- Delivery refusal.
- Delivery notes.
- Cash collection.
- UPI collection record, where supported.
- Collection summary.
- Delivery history.

Use the documented delivery lifecycle:
ASSIGNED → PICKED_UP → IN_TRANSIT → DELIVERED or FAILED.

Only show deliveries assigned to the logged-in rider.

Do not allow delivery completion without the required proof-of-delivery evidence.

Show clear offline, upload-pending and upload-failed states if offline capture is implemented.

Use large touch targets and simple, low-distraction interactions suitable for field work.</WritingBlock>

<WritingBlock id="84130" variant="document"># PROMPT 29 — END-TO-END ORDER AND DELIVERY WORKFLOW

Create a complete connected workflow across Shopkeeper, Warehouse Operator, Operations Admin and Delivery Rider.

Workflow:

1. Verified Shopkeeper browses medicines.
2. Shopkeeper creates a cart.
3. System validates product availability and approved credit.
4. Shopkeeper submits the order.
5. Order appears in the correct warehouse queue.
6. Warehouse Operator reviews and confirms.
7. FEFO batch allocation occurs.
8. Warehouse Operator picks and packs the items.
9. Delivery challan is created as required.
10. Authorized user assigns a Delivery Rider.
11. Rider picks up the shipment.
12. Rider completes delivery.
13. Rider submits valid proof of delivery.
14. Order status is updated.
15. Shopkeeper can review delivery and invoice information.
16. Authorized staff can resolve exceptions or returns.

Create workflow screens, state indicators, detail panels, confirmations, notifications and exception views.

Every status transition must have:
- Authorized actor.
- Preconditions.
- Available action.
- Confirmation behavior.
- Success state.
- Failure state.
- Audit record.
- Next responsible role.

Do not display a successful transition until the underlying action succeeds.</WritingBlock>

<WritingBlock id="84131" variant="document"># PROMPT 30 — GLOBAL SEARCH, NOTIFICATIONS AND ACTIVITY

Create shared global features for all authenticated roles.

Include:
- Global search.
- Role-aware search results.
- Search history where appropriate.
- Notification center.
- Unread notification state.
- Notification preferences.
- Activity feed.
- Recent records.
- Task reminders.
- Operational alerts.
- System announcements.
- Contextual help.
- User profile menu.

Search results must respect the user's permissions and assigned data scope.

Notifications must link to the relevant authorized screen or record.

Do not expose another district's, warehouse's, chemist's or rider's protected data through search previews or notifications.

Use shared components and the approved custom CSS library.</WritingBlock>

## Phase 7 — Financial, compliance and operational content

<WritingBlock id="84132" variant="document"># PROMPT 31 — INVOICES, RETURNS AND FINANCIAL LEDGER

Audit and improve all financial screens.

Include:
- GST tax invoices.
- Invoice detail.
- Delivery challans.
- Challan returns.
- Invoice returns.
- Credit notes.
- Advance payments.
- Payment records.
- Customer ledger.
- Outstanding balances.
- Account statements.
- Financial transaction history.

Preserve the distinction between:
- Pre-invoice challan return.
- Post-invoice sales return and credit note.

Display the relevant taxable amounts, discounts, SGST, CGST and totals from verified transaction data.

Every financial adjustment must preserve the original transaction relationship and audit history.

Only authorized users may create or modify financial records.

Do not fabricate invoice numbers, payment records, balances or GST values.</WritingBlock>

<WritingBlock id="84133" variant="document"># PROMPT 32 — REPORTS AND ANALYTICS BY ROLE

Create role-specific reporting screens.

Super Admin:
- Global network performance.
- District comparison.
- Operational health.
- Financial overview.
- Audit and security reports.

Operations Admin:
- Assigned district performance.
- Orders.
- Deliveries.
- Collections.
- Shopkeeper activity.
- Warehouse performance.

Warehouse Operator:
- Inventory.
- Stock movement.
- Batch expiry.
- Picking and packing.
- Dispatch performance.

Shopkeeper:
- Personal purchases.
- Invoices.
- Payments.
- Outstanding balance.
- Account statement.

Delivery Rider:
- Assigned deliveries.
- Completed deliveries.
- Failed deliveries.
- Collections.

Use real source data and documented calculation definitions.

For every KPI and chart, document:
- Source fields.
- Source operation.
- Calculation formula.
- Date range.
- Scope.
- Permission.
- Empty state.
- Error state.

Do not create fabricated trend lines or percentage improvements.</WritingBlock>

## Phase 8 — Screen-by-screen QA and completion gates

<WritingBlock id="84134" variant="document"># PROMPT 33 — INDIVIDUAL SCREEN COMPLETION CHECKLISTS

Create an independent checklist for every screen in the project.

Every checklist must cover:

A. DESIGN
- Correct approved design tokens.
- Correct custom CSS classes.
- Correct typography.
- Correct spacing.
- Correct visual hierarchy.
- Consistent component variants.

B. LAYOUT
- Correct sidebar.
- Correct header.
- Correct center content.
- Correct right and left panels.
- Correct bottom panel.
- Correct overlays.
- Correct responsive behavior.

C. FUNCTIONALITY
- Every button has a defined action.
- Every input has validation.
- Every filter works.
- Every tab works.
- Every drawer works.
- Every modal works.
- Navigation destinations are correct.
- Loading, empty, success and error states exist.

D. DATA
- Correct source operation.
- Correct fields.
- Correct record scope.
- Correct role permissions.
- No fabricated business data.
- Correct currency and date formatting.

E. ACCESSIBILITY
- Keyboard operation.
- Focus visibility.
- Accessible labels.
- Contrast.
- Screen-reader behavior.
- Reduced-motion behavior.

F. QUALITY
- No broken layout.
- No missing components.
- No duplicate styles.
- No Tailwind classes.
- No incorrect route.
- No unresolved design inconsistencies.

Use PASS, FAIL or N/A for every applicable item.

A screen cannot be marked complete if any applicable critical item fails.

Create a screen-specific report with evidence and unresolved issues.</WritingBlock>

<WritingBlock id="84135" variant="document"># PROMPT 34 — COMPONENT-LEVEL FUNCTIONAL AUDIT

Inspect every component on every screen.

For each component, verify:
- It is visible in the correct context.
- It uses the approved Design Kit.
- It uses custom CSS.
- It has correct content.
- It has the correct interaction.
- It has the correct permission.
- It has the correct responsive behavior.
- It has correct loading, empty and error states.
- It connects to the correct navigation destination.
- It does not expose unauthorized information.

Pay special attention to:
- Sidebar items.
- Header controls.
- Dashboard KPI cards.
- Tables.
- Row actions.
- Filters.
- Forms.
- Drawers.
- Modals.
- Popovers.
- Notifications.
- Charts.
- Status badges.
- Action bars.

Fix all visual and interaction inconsistencies.

If a shared component is wrong, correct the shared component first and then inspect every screen that uses it.</WritingBlock>

<WritingBlock id="84136" variant="document"># PROMPT 35 — CROSS-ROLE WORKFLOW AND PERMISSION TEST

Test the complete experience across all nine audiences and roles.

Check:
- Public to Guest journey.
- Guest to registration.
- Registration to verification.
- Verified Chemist to ordering.
- Shopkeeper to Warehouse order handoff.
- Warehouse to Delivery Rider assignment.
- Rider to delivery completion.
- Delivery to invoice and ledger visibility.
- Operations Admin to district management.
- Super Admin to district oversight.
- Support to authorized escalation.
- Shared Account member invitation and access.

Test unauthorized access attempts, cross-district access and cross-warehouse access.

For each workflow, record:
- Starting role.
- Starting screen.
- Action.
- Expected result.
- Permission check.
- Next role.
- Next screen.
- Final status.
- Failure behavior.

Do not treat a clickable prototype transition as proof that the real backend enforces authorization.</WritingBlock>

<WritingBlock id="84137" variant="document"># PROMPT 36 — RESPONSIVE SCREEN AUDIT

Review every screen at mobile, tablet, laptop, desktop and wide-screen sizes.

Check:
- Sidebar.
- Header.
- Navigation.
- Page title.
- Main content.
- Tables.
- Forms.
- Charts.
- Cards.
- Right panel.
- Left panel.
- Bottom actions.
- Drawers.
- Modals.
- Popovers.

Identify overflow, overlap, clipping, unreadable text, unusable controls and hidden actions.

Fix each issue using the approved responsive CSS system.

Do not solve mobile layout problems by removing important content or actions.

Provide a responsive QA result for each screen.</WritingBlock>

<WritingBlock id="84138" variant="document"># PROMPT 37 — FINAL TAILWIND-FREE AUDIT

Perform a complete final styling audit across every screen and component.

Verify that:
- No Tailwind utility classes remain.
- No Tailwind directives remain.
- No Tailwind-dependent styling remains.
- All screens use approved custom CSS class names.
- All shared components use the approved CSS files.
- Sidebar uses its dedicated CSS file.
- CSS files are imported correctly.
- There are no missing selectors.
- There are no duplicated component implementations.
- There are no conflicting style definitions.
- Responsive and theme styles work.

Produce a final migration report:

Total screens audited.
Total screens migrated.
Total components audited.
Total CSS files.
Remaining Tailwind references.
Remaining styling defects.
Unverified source-code findings.
Final status.

Do not claim zero Tailwind usage without inspecting the actual source code or a verified scan report.</WritingBlock>

<WritingBlock id="84139" variant="document"># PROMPT 38 — FINAL CONTENT AND DATA AUDIT

Inspect every screen for incorrect, missing, duplicated, fabricated or misleading content.

Verify:
- Medicine details.
- Composition.
- Manufacturer.
- Pack size.
- Prices.
- Stock.
- Batch information.
- Expiry information.
- Order data.
- Delivery data.
- User records.
- District assignments.
- Warehouse assignments.
- Invoice information.
- Financial records.
- Reports.
- Research articles.
- Regulatory content.
- Notifications.

Every dynamic business-data item must have an identified and verified source.

For public research content, verify source, author, publication date, review date and references.

For missing data, show an appropriate empty or unavailable state.

For unavailable APIs, show an error state with a retry action. Never insert sample business records as fallback content.

Create an issue register and fix every confirmed content defect.</WritingBlock>

<WritingBlock id="84140" variant="document"># PROMPT 39 — FINAL NAVIGATION AND SCREEN CONSOLIDATION AUDIT

Inspect the complete application navigation.

Verify:
- Every visible navigation item.
- Every route.
- Every breadcrumb.
- Every contextual action.
- Every drawer destination.
- Every modal action.
- Every notification link.
- Every back action.
- Every cross-role workflow handoff.

Identify duplicate screens and redundant navigation.

Where appropriate, move secondary details into global panels or drawers.

Keep independent routes for complex workflows and screens requiring distinct permissions.

Ensure that consolidating screens does not remove functionality or make the application harder to understand.

Update the screen registry, navigation map and component usage map.

Flag every missing or broken navigation connection.</WritingBlock>

<WritingBlock id="84141" variant="document"># PROMPT 40 — FINAL PROJECT ACCEPTANCE AND HANDOFF

Perform the final Pharmacy Fantasy Stitch project audit.

Review:
1. Complete screen inventory.
2. Role and permission coverage.
3. District administration coverage.
4. Warehouse workflow coverage.
5. Chemist ordering coverage.
6. Delivery Rider coverage.
7. Public and Guest content coverage.
8. Shared Account coverage.
9. Support & System coverage.
10. Tailwind-free CSS architecture.
11. Sidebar CSS.
12. Shared component library.
13. Global panels and overlays.
14. Responsive behavior.
15. Accessibility.
16. Navigation.
17. Screen interactions.
18. Content accuracy.
19. Data mapping.
20. Final QA.

Produce:
- Final screen registry.
- Final CSS file registry.
- Final component registry.
- Final role and permission matrix.
- Final panel architecture.
- Final workflow diagrams.
- Final screen checklist results.
- Open defects.
- Backend implementation dependencies.
- Source-code migration dependencies.
- Final acceptance report.

Classify each feature as:
VERIFIED
DESIGN_COMPLETE
IMPLEMENTED_NOT_VERIFIED
DOCUMENTED_ONLY
MISSING
PROPOSED
FUTURE

Do not declare the entire product production-ready merely because its Stitch designs are complete.

Only report completion when every applicable design checklist passes and all remaining implementation dependencies are explicitly identified.</WritingBlock>

## Phase 9 — Reusable prompts for repeated work

These prompts are particularly important when the project has many screens. Use them repeatedly rather than asking Stitch to redesign everything in one pass.

<WritingBlock id="84142" variant="document"># PROMPT 41 — REDESIGN ONE SCREEN COMPLETELY

Redesign the selected existing Pharmacy Fantasy screen.

Do not create a new unrelated design.

STEP 1 — UNDERSTAND
Identify the screen's purpose, role, route, current components, interactions and dependencies.

STEP 2 — AUDIT
Check the existing screen for Tailwind classes, inconsistent styles, missing components, poor layout, missing states and incorrect content.

STEP 3 — DESIGN KIT
Identify all required design-system components.

If any component is missing, create or update its shared component and CSS specification before using it.

STEP 4 — CSS
Replace every Tailwind class with an approved semantic custom CSS class.

Use existing CSS files wherever possible. Create a new CSS file only when the component has a distinct styling responsibility.

STEP 5 — LAYOUT
Place components correctly in the shared sidebar, header, center workspace, contextual panels, bottom panel or overlay.

STEP 6 — ROLE AND DATA
Verify role permissions, data scope, source fields and available actions.

STEP 7 — INTERACTION
Define all buttons, filters, tabs, forms, drawers, modals and navigation.

STEP 8 — RESPONSIVENESS
Review mobile, tablet, laptop, desktop and wide-screen layouts.

STEP 9 — CHECKLIST
Run the full individual-screen checklist.

STEP 10 — APPROVAL
Provide:
- Updated screen.
- Components reused.
- Components created.
- CSS files used.
- Tailwind classes removed.
- Interaction changes.
- Remaining API or backend dependencies.
- Checklist PASS/FAIL result.

Do not proceed to the next screen until the current screen is reviewed.</WritingBlock>

<WritingBlock id="84143" variant="document"># PROMPT 42 — UPDATE THE DESIGN KIT BEFORE SCREEN REDESIGN

Inspect the selected screen and identify any component that is missing from or inconsistent with the approved Pharmacy Fantasy Design Kit.

For every missing component:
1. Identify the component purpose.
2. Define its reusable structure.
3. Define its CSS class naming.
4. Define variants.
5. Define interactive states.
6. Define responsive behavior.
7. Define theme behavior.
8. Define accessibility requirements.
9. Assign its CSS file.
10. Add it to the component registry.

Update the shared Design Kit first.

Then update every existing screen that uses the affected component.

Do not create one-off components when a shared component can satisfy the requirement.

Maintain backwards consistency with already approved screens.</WritingBlock>

<WritingBlock id="84144" variant="document"># PROMPT 43 — DISTRICT OWNERSHIP AND ROLE COORDINATION VALIDATION

Review the district-management model across the complete application.

Verify that:
- Each district has one designated responsible Operations Admin.
- Super Admin can oversee all districts.
- Operations Admin manages only authorized district operations.
- Warehouse Operators are assigned to the appropriate warehouse scope.
- Shopkeepers are associated with the appropriate operational scope.
- Delivery Riders receive authorized assignments.
- Orders are routed to the correct warehouse.
- Delivery assignments remain within authorized operational scope.
- District changes preserve assignment history.
- Staff reassignment does not silently transfer unrelated permissions.

Create a visual district hierarchy and assignment map.

Identify missing business rules, database relationships and API permissions.

Do not create fake district records or assume that district ownership has already been implemented.

Flag any conflict between the current backend and this proposed operating model.</WritingBlock>

## Recommended final screen architecture

Use this as the target organization for the project. It is a proposed architecture, not a claim that all these routes already exist.

| Area | Main workspace | Shared panels and overlays |
|---|---|---|
| Public | Website, medicine knowledge, research | Search, article references, contact |
| Guest | Catalog preview, onboarding | Login, registration, help |
| Shared Account | Workspace and members | Invitations, permissions, profile |
| Support & System | Tickets, incidents, system health | User context, escalation, audit detail |
| Super Admin | Global control and district governance | District, user, warehouse detail |
| Operations Admin | District operations | Chemist, staff, delivery assignment |
| Warehouse Operator | Inventory and fulfilment | Batch, order, picking and packing drawers |
| Shopkeeper | Medicine catalog and orders | Cart, medicine details, credit and invoice |
| Delivery Rider | Assigned delivery workflow | Navigation, signature and POD |

## Critical rules to preserve from the existing documentation

1. The existing documentation has five established operational roles: Super Admin, Operations Admin, Warehouse, Delivery and Shopkeeper. Public, Guest, Shared Account and Support & System need explicit access-model definitions rather than being casually added to the existing five-role hierarchy. <FileCite ref_id="turn25file7" />
2. The existing `pages.md` describes instant registration activation. That conflicts with the verified-chemist requirement. Redesign the registration journey around document submission and verification; do not carry forward instant activation as an approved business rule. <FileCite ref_id="turn25file3" />
3. Warehouse fulfilment should retain FEFO batch allocation and the documented order lifecycle. <FileCite ref_id="turn25file3" />
4. Delivery completion should retain signature/photo proof-of-delivery requirements. <FileCite ref_id="turn25file1" />
5. Public medicine reports must be evidence-based and must not present invented research as clinical information.

## Recommended execution order

- **Inventory and architecture**

Prompts 01–04. Establish what exists and what needs to change.

- **CSS foundation**

Prompts 05–10. Build and approve the CSS system, starting with the dedicated sidebar CSS.

- **Migration**

Prompts 11–15. Remove Tailwind and migrate screens one by one.

- **Public and guest**

Prompts 16–19. Expand public information and research experiences.

- **Administration**

Prompts 20–23. Establish global governance and district-level operations.

- **Operational roles**

Prompts 24–30. Complete warehouse, chemist, delivery and cross-role workflows.

- **Business reporting**

Prompts 31–32. Complete financial and operational reporting.

- **Quality gates**

Prompts 33–40. Audit all screens, data, permissions, styling and navigation.

- **Repeatable completion**

Prompts 41–43. Use these to finish individual screens and validate district coordination.

**My recommendation:** do not start redesigning all screens immediately. First execute Prompts 01–10 and approve the complete CSS Design Kit. This prevents every screen from developing its own styling conventions. Then migrate the sidebar and proceed screen by screen.

The final engineering acceptance should additionally require a real source-code scan for Tailwind references, successful frontend type-check/build, and backend permission tests. Stitch approval alone cannot verify those.

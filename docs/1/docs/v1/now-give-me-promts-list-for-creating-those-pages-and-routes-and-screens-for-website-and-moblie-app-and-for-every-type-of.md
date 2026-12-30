# Pharmacy Fantasy — Google Stitch complete UI/UX prompt pack

Use the following prompts in your **Google Stitch project** to generate the complete Pharmacy Fantasy website, admin workspaces, chemist mobile PWA and delivery Android app.

The recommended approach is to create the design system first, then generate screens in role-based batches, and finally connect all screens through navigation and workflow testing.

**Design scope**

### 5

Authenticated roles

### 3

Application experiences

### 24/7

Digital availability

### V1

Multi-warehouse

**Experiences to generate**
- Public marketing and information website.
- Super Admin and Operations Admin web applications.
- Warehouse management web application.
- Chemist / Retail Shopkeeper mobile-first PWA.
- Delivery Boy native Android application.

**Supplier:** External supplier interaction only in V1. Do not create a supplier login or supplier portal.

## How to use this prompt pack

1. Open Google Stitch and create a new project named **Pharmacy Fantasy**.
2. Submit Prompt 01 first to establish the design system.
3. Submit Prompt 02 to establish the application architecture.
4. Generate the screens in the order specified below.
5. Use the same Stitch project and existing design references for every batch.
6. After generating each batch, run the navigation and consistency prompts.

**Important:** Generate screens in small batches. Do not ask Stitch to create the entire application in one prompt; that makes navigation, visual consistency and component coverage harder to control.

---

# Part A — Project foundation and design system

## Prompt 01 — Master project initialization

<WritingBlock id="73101" variant="document"># GOOGLE STITCH MASTER PROJECT INITIALIZATION — PHARMACY FANTASY

Create a complete enterprise-grade B2B pharmaceutical wholesale and distribution platform named Pharmacy Fantasy.

Project context:
Pharmacy Fantasy connects pharmaceutical suppliers, stockists, warehouses, delivery operations and verified retail chemists through a 24/7 digital platform.

The product must support five authenticated roles:

1. SUPER_ADMIN
2. ADMIN (Operations Admin)
3. WAREHOUSE
4. DELIVERY
5. SHOPKEEPER (Retail Chemist)

External suppliers, stockists and manufacturers do not have login access in V1. They are managed by Operations Admin through internal supplier and procurement workflows.

APPLICATION EXPERIENCES:

A. Public Website
B. Super Admin Web Workspace
C. Operations Admin Web Workspace
D. Warehouse Management Web Workspace
E. Retail Chemist Mobile-First PWA
F. Delivery Boy Native Android App

BUSINESS ARCHITECTURE:

- Multiple branches and warehouses.
- Multiple warehouse staff assignments.
- Verified chemist onboarding.
- Separate chemist verification and credit approval.
- Pharmaceutical SKU and batch management.
- Batch-level inventory and FEFO allocation.
- Supplier procurement and goods receiving.
- Wholesale orders and fulfillment.
- Delivery assignment and proof of delivery.
- GST invoices, delivery challans and returns.
- Credit, payments, advances and customer ledger.
- Notifications, support, audit logs and reports.
- Online and offline-aware delivery operations.

DESIGN OBJECTIVES:

Create a premium, modern, professional pharmaceutical enterprise platform. Avoid generic ecommerce templates and generic admin dashboards.

The design must feel reliable, precise, secure, operationally efficient and suitable for daily use by pharmaceutical distributors and chemists.

Create a unified design language across all applications while allowing each role to have its own navigation, dashboard and interaction patterns.

Use reusable design components, responsive layouts, realistic Indian pharmaceutical business data, accessible contrast and clear workflow states.

Do not generate fake backend functionality or claim that screens are connected to real APIs. Design the complete UI and interaction prototypes with clearly defined navigation and action states.

Create the project foundation before generating individual screens.</WritingBlock>

## Prompt 02 — Global design system

<WritingBlock id="73102" variant="document">Create the complete Pharmacy Fantasy Design System.

Define and apply:

1. Brand colors, primary and secondary palettes.
2. Semantic colors for success, warning, error, information, pending and disabled states.
3. Typography hierarchy for desktop, tablet and mobile.
4. Spacing, grid, responsive breakpoints and layout rules.
5. Border radius, shadows, elevation and dividers.
6. Light and dark themes.
7. Icon system and icon sizing.
8. Form controls and validation states.
9. Data tables, filters, sorting, pagination and bulk actions.
10. Dashboard cards and analytical widgets.
11. Navigation sidebars, topbars, breadcrumbs and mobile navigation.
12. Tabs, segmented controls and stepper components.
13. Modals, drawers, bottom sheets, popovers and confirmation dialogs.
14. Toasts, alerts, banners and notification panels.
15. Empty, loading, skeleton, offline and error states.
16. File upload, document preview and image capture components.
17. Barcode scanning and batch selection components.
18. Signature and proof-of-delivery components.
19. Order status and delivery tracking components.
20. Invoice and printable document components.

Visual direction:

- Professional healthcare and pharmaceutical distribution identity.
- Premium enterprise SaaS.
- Clean, data-rich layouts.
- High information density without visual clutter.
- Consistent status indicators.
- Clear typography and readable tables.
- Strong mobile usability.

Create a reusable component library and apply the same tokens to all Pharmacy Fantasy applications.

Ensure WCAG 2.1 AA-oriented contrast and keyboard accessibility.</WritingBlock>

## Prompt 03 — Responsive layout system

<WritingBlock id="73103" variant="document">Create the responsive layout architecture for Pharmacy Fantasy.

Generate three responsive layout families:

DESKTOP:
- 1440px and 1920px workspace layouts.
- Left collapsible sidebar.
- Top navigation and global search.
- Center workspace.
- Optional right contextual panel.
- Breadcrumbs and page actions.
- Tables, charts, drawers and modals.

TABLET:
- 768px to 1024px.
- Collapsible navigation.
- Responsive tables and split panels.
- Touch-friendly controls.
- Contextual drawers.

MOBILE:
- 360px to 430px.
- Mobile-first layouts.
- Bottom navigation where appropriate.
- Compact headers.
- Bottom sheets and full-screen dialogs.
- Touch-friendly buttons and forms.
- Scrollable data cards.
- Mobile search and filtering.
- Offline and network status indicators.

Define separate responsive layouts for:
1. Public website.
2. Admin workspace.
3. Warehouse workspace.
4. Chemist PWA.
5. Delivery Android app.

Do not simply shrink desktop screens. Reorganize content and interaction patterns for each device.</WritingBlock>

## Prompt 04 — Global navigation and information architecture

<WritingBlock id="73104" variant="document">Create the global Pharmacy Fantasy navigation and route architecture.

Use separate application namespaces:

Public website:
/

Super Admin:
/super-admin

Operations Admin:
/admin

Warehouse:
/warehouse

Chemist:
/retail

Delivery Android:
/delivery

Shared:
/account
/notifications
/help
/support

Create:

- Role-specific navigation menus.
- Nested navigation groups.
- Active and selected states.
- Breadcrumb navigation.
- Global search.
- Warehouse selector.
- User profile menu.
- Notification center.
- Help and support access.
- Quick actions.
- Contextual right-side panels.

Every navigation item must point to a defined page.

Do not show routes from another role unless the user has the required permission.

Create an information architecture map showing the complete relationship between public pages, role workspaces and shared screens.</WritingBlock>

---

# Part B — Public website prompts

## Prompt 05 — Public website homepage

<WritingBlock id="73105" variant="document">Create the Pharmacy Fantasy public website homepage at route `/`.

The website is an Indian B2B pharmaceutical wholesale and distribution platform.

Sections:

1. Premium navigation header with logo, product categories, how it works, about, contact and login.
2. Hero section explaining digital medicine wholesale purchasing.
3. Primary CTA: Register Your Pharmacy.
4. Secondary CTA: Explore Products.
5. Platform benefits.
6. Pharmaceutical product category showcase.
7. Brand and manufacturer showcase.
8. How ordering works.
9. Warehouse and distribution capabilities.
10. Delivery and order tracking benefits.
11. Business statistics section using clearly marked sample data.
12. Frequently asked questions.
13. Contact and enquiry section.
14. Footer with legal, support and business links.

Design must be trustworthy, professional and conversion-focused.

Do not expose confidential wholesale pricing, exact warehouse stock or private customer data.

Link every CTA to its actual route.</WritingBlock>

## Prompt 06 — Public website remaining pages

<WritingBlock id="73106" variant="document">Create the remaining Pharmacy Fantasy public website screens as a connected group.

Generate these exact routes:

/about
/how-it-works
/products
/products/[slug]
/categories
/categories/[slug]
/brands
/brands/[slug]
/manufacturers
/manufacturers/[slug]
/for-pharmacies
/for-distributors
/delivery
/become-a-partner
/contact
/support
/faq
/privacy-policy
/terms
/refund-policy
/shipping-policy
/404
/500

Requirements:

- Reuse the public website design system.
- Provide consistent header and footer.
- Product pages must show permitted public product information only.
- Category and brand pages must support search, filtering and pagination.
- Product detail pages must have a clear registration/login CTA for protected purchasing.
- Contact and enquiry forms must have validation and success states.
- FAQ must support categories and search.
- Legal pages must use readable long-form layouts.
- Error pages must provide working navigation back to the homepage.

Connect all public pages through navigation, internal links and contextual CTAs.</WritingBlock>

## Prompt 07 — Public authentication and registration

<WritingBlock id="73107" variant="document">Create the complete public authentication and onboarding screen group.

Routes:

/login
/register
/forgot-password
/reset-password
/verify-phone
/verify-email
/registration-success
/account-pending
/access-denied

Support the five authenticated roles using a unified login interface and role-based redirection.

Registration in V1:
- Chemist registration.
- Delivery staff registration or invitation-based onboarding as configured.

Chemist registration fields:
- Owner name.
- Shop name.
- Phone.
- Email.
- Address.
- GSTIN.
- Drug License details.
- Document uploads.
- Password and consent.

Delivery registration fields:
- Name.
- Phone.
- Email if applicable.
- Vehicle type.
- Vehicle registration.
- Identity/document upload.

Show clear account verification states.

Chemists must not gain protected wholesale pricing, order placement or financial access until approved.

Do not implement instant chemist verification.

Create OTP, validation, document upload, pending, rejection, correction-required and success states.</WritingBlock>

---

# Part C — Super Admin screens

## Prompt 08 — Super Admin application shell and dashboard

<WritingBlock id="73108" variant="document">Create the Super Admin application shell and dashboard.

Routes:

/super-admin
/super-admin/dashboard
/super-admin/analytics
/super-admin/live-operations

The Super Admin has global governance authority.

Dashboard sections:

- Total sales.
- Total orders.
- Active chemists.
- Pending verification.
- Total outstanding credit.
- Total collection.
- Total warehouses.
- Stock health.
- Expiry alerts.
- Procurement performance.
- Delivery performance.
- Recent activity.
- Financial overview.
- Business alerts.
- System health.

Include:

- Global date filter.
- Branch filter.
- Warehouse filter.
- Business performance charts.
- Recent activity feed.
- Critical alert panel.
- Quick actions.
- Drill-down navigation to underlying records.

Create premium enterprise dashboard UI with realistic sample data.

Make desktop primary but ensure tablet and mobile responsiveness.</WritingBlock>

## Prompt 09 — Super Admin organization, branch and warehouse management

<WritingBlock id="73109" variant="document">Generate the Super Admin organizational management screens.

Routes:

/super-admin/organizations
/super-admin/organizations/create
/super-admin/organizations/[id]
/super-admin/branches
/super-admin/branches/create
/super-admin/branches/[id]
/super-admin/warehouses
/super-admin/warehouses/create
/super-admin/warehouses/[id]
/super-admin/warehouses/[id]/staff
/super-admin/warehouses/[id]/inventory
/super-admin/warehouses/[id]/orders

Screens must support:

- Create and edit organization.
- Branch details.
- Warehouse registration.
- Warehouse location and contact details.
- Warehouse operating configuration.
- Staff assignment.
- Warehouse inventory overview.
- Warehouse order overview.
- Warehouse status and activation.
- Warehouse performance.

Include multi-warehouse selection and clear branch relationships.

All warehouse-specific information must remain scoped to the selected warehouse.</WritingBlock>

## Prompt 10 — Super Admin users, roles and security

<WritingBlock id="73110" variant="document">Generate all Super Admin identity, permissions and security screens.

Routes:

/super-admin/users
/super-admin/users/create
/super-admin/users/[id]
/super-admin/users/[id]/permissions
/super-admin/roles
/super-admin/permissions
/super-admin/teams
/super-admin/staff-activity
/super-admin/audit-logs
/super-admin/security
/super-admin/sessions

Features:

- User directory.
- Role filters.
- Create and edit user.
- Role assignment.
- Permission matrix.
- Warehouse scope assignment.
- Account activation and suspension.
- Session management.
- Security events.
- Audit log.
- Role change history.
- Access review.
- Suspicious activity alerts.

Roles:
SUPER_ADMIN, ADMIN, WAREHOUSE, DELIVERY, SHOPKEEPER.

Operations Admin must not be allowed to create or promote Super Admin.

Create permission-denied and confirmation states for sensitive actions.</WritingBlock>

## Prompt 11 — Super Admin products, suppliers and inventory

<WritingBlock id="73111" variant="document">Generate the Super Admin product, supplier and inventory governance screens.

Routes:

/super-admin/products
/super-admin/products/create
/super-admin/products/[id]
/super-admin/categories
/super-admin/brands
/super-admin/manufacturers
/super-admin/suppliers
/super-admin/suppliers/create
/super-admin/suppliers/[id]
/super-admin/distributors
/super-admin/inventory
/super-admin/batches
/super-admin/expiry
/super-admin/low-stock
/super-admin/adjustments
/super-admin/transfers
/super-admin/audits

Features:

- Pharmaceutical product master.
- Composition and generic name.
- Brand, manufacturer and category.
- SKU and barcode.
- Pack size.
- HSN and GST.
- Supplier directory.
- Supplier product mapping.
- Warehouse inventory.
- Batch and expiry.
- FEFO status.
- Low-stock alerts.
- Stock adjustments.
- Transfer overview.
- Inventory audit.

Supplier records are internal management records. Do not create supplier login or portal screens.

Make batch and warehouse context visible wherever inventory is displayed.</WritingBlock>

## Prompt 12 — Super Admin orders, delivery and finance

<WritingBlock id="73112" variant="document">Generate the Super Admin order, delivery and financial management screens.

Routes:

/super-admin/orders
/super-admin/orders/[id]
/super-admin/deliveries
/super-admin/deliveries/tracking
/super-admin/deliveries/assignments
/super-admin/invoices
/super-admin/challans
/super-admin/returns
/super-admin/credit-notes
/super-admin/payments
/super-admin/advances
/super-admin/ledger
/super-admin/credit-management

Include:

- Global order queue.
- Order details and event timeline.
- Warehouse allocation.
- Picking and packing progress.
- Delivery assignments.
- Delivery tracking.
- POD viewer.
- Invoice preview.
- Challan preview.
- Return approval and inspection.
- Credit notes.
- Payment verification.
- Advance payment.
- Customer ledger.
- Credit exposure.
- Financial audit history.

Create realistic Indian GST invoice previews with separate taxable value, discounts, CGST, SGST and grand total fields.

All financial actions must show permissions, confirmation and audit information.</WritingBlock>

## Prompt 13 — Super Admin reporting and configuration

<WritingBlock id="73113" variant="document">Create Super Admin reports, analytics, notifications and settings.

Routes:

/super-admin/reports
/super-admin/reports/sales
/super-admin/reports/purchases
/super-admin/reports/inventory
/super-admin/reports/warehouse-performance
/super-admin/reports/tax
/super-admin/reports/collections
/super-admin/reports/profitability
/super-admin/notifications
/super-admin/announcements
/super-admin/settings
/super-admin/settings/company
/super-admin/settings/tax
/super-admin/settings/credit
/super-admin/settings/warehouses
/super-admin/settings/delivery
/super-admin/settings/notifications
/super-admin/settings/integrations
/super-admin/settings/backup
/super-admin/profile
/super-admin/help

Include filters, charts, report drill-down, export, print, date comparison, configuration forms, integration status, backup status and audit trail.

Make every report navigable to its underlying business records.</WritingBlock>

---

# Part D — Operations Admin screens

## Prompt 14 — Operations Admin shell and dashboard

<WritingBlock id="73114" variant="document">Create the Operations Admin application shell and dashboard.

Routes:

/admin
/admin/dashboard

The Operations Admin manages daily pharmaceutical wholesale operations.

Dashboard must show:

- New chemist applications.
- Verification pending.
- Credit requests.
- Orders awaiting review.
- Warehouse picking queues.
- Stock shortages.
- Purchase orders awaiting supplier response.
- Incoming purchase deliveries.
- Delivery assignments pending.
- Failed deliveries.
- Pending payment verification.
- Returns awaiting inspection.
- Outstanding collections.
- Near-expiry stock.
- Daily sales and purchases.

Include a priority-based task inbox.

Each task should link directly to the correct screen and record.

Use a clear operational dashboard instead of copying the Super Admin global dashboard.</WritingBlock>

## Prompt 15 — Chemist verification and account management

<WritingBlock id="73115" variant="document">Generate Operations Admin chemist management and verification screens.

Routes:

/admin/shopkeepers
/admin/shopkeepers/create
/admin/shopkeepers/[id]
/admin/shopkeepers/[id]/verification
/admin/shopkeepers/[id]/credit
/admin/shopkeepers/[id]/ledger
/admin/shopkeepers/[id]/orders
/admin/verifications
/admin/verifications/[id]

Features:

- Chemist directory.
- Search by shop, owner, phone and license.
- Document preview.
- Drug License validation checklist.
- GSTIN and business detail review.
- Address and contact review.
- Approve.
- Reject with mandatory reason.
- Request correction.
- Verification history.
- Account activation and suspension.
- Credit request and separate credit approval.
- Customer order and ledger overview.

Show pending, verified, rejected, correction-required, suspended and credit-restricted states.

Do not automatically approve credit after chemist verification.</WritingBlock>

## Prompt 16 — Operations Admin staff, warehouse and suppliers

<WritingBlock id="73116" variant="document">Generate Operations Admin operational administration screens.

Routes:

/admin/users
/admin/users/create
/admin/users/[id]
/admin/warehouse-staff
/admin/delivery-staff
/admin/warehouses
/admin/warehouses/[id]
/admin/warehouses/[id]/staff
/admin/suppliers
/admin/suppliers/create
/admin/suppliers/[id]
/admin/suppliers/[id]/purchases
/admin/distributors
/admin/manufacturers

Include:

- Staff directory.
- Create staff.
- Assign role.
- Assign warehouse scope.
- Assign delivery areas.
- Activate and deactivate accounts.
- Supplier records.
- Supplier contacts.
- Supplier quotation history.
- Supplier product mapping.
- Purchase history.
- Supplier performance.

Do not allow Operations Admin to create or promote Super Admin.

Supplier interactions are external. Internal staff record all supplier activity in the platform.</WritingBlock>

## Prompt 17 — Operations Admin procurement and stock monitoring

<WritingBlock id="73117" variant="document">Generate Operations Admin procurement and inventory screens.

Routes:

/admin/purchases
/admin/purchases/create
/admin/purchases/[id]
/admin/products
/admin/products/[id]
/admin/inventory
/admin/inventory/transfers
/admin/inventory/expiry
/admin/inventory/low-stock

Features:

- Create purchase orders.
- Record supplier quotations.
- Review purchase price.
- Monitor supplier confirmation.
- Expected delivery.
- Partial receipt.
- Supplier invoice status.
- Warehouse inward status.
- Stock availability across warehouses.
- Transfer approval.
- Near-expiry and expired batches.
- Low-stock alerts.
- Purchase discrepancy resolution.

Provide a clear timeline from purchase order creation to final goods receipt.</WritingBlock>

## Prompt 18 — Operations Admin orders and delivery

<WritingBlock id="73118" variant="document">Generate Operations Admin order and delivery management screens.

Routes:

/admin/orders
/admin/orders/queue
/admin/orders/picking
/admin/orders/packed
/admin/orders/[id]
/admin/deliveries
/admin/deliveries/assignments
/admin/deliveries/tracking
/admin/deliveries/exceptions

Include:

- All order statuses.
- Order exception queue.
- Warehouse allocation.
- Shortage handling.
- Cancellation review.
- Delivery personnel selection.
- Delivery assignment.
- Multi-order trip planning.
- Delivery status tracking.
- Failed delivery management.
- POD preview.
- Payment collection tracking.
- Delivery settlement.

Show each order's current owner and next responsible role.

Design map, list and detailed record views.</WritingBlock>

## Prompt 19 — Operations Admin finance, reports and support

<WritingBlock id="73119" variant="document">Generate Operations Admin financial and business operation screens.

Routes:

/admin/invoices
/admin/challans
/admin/returns
/admin/payments
/admin/advances
/admin/ledger
/admin/credit-management
/admin/reports
/admin/reports/sales
/admin/reports/inventory
/admin/reports/collections
/admin/reports/tax
/admin/reports/warehouse-performance
/admin/notifications
/admin/announcements
/admin/activity
/admin/profile
/admin/settings
/admin/help

Include:

- Invoice management.
- Challan management.
- Returns and credit notes.
- Payment verification.
- Cash and UPI reconciliation.
- Advances.
- Customer statements.
- Outstanding balances.
- Credit limits and overdue accounts.
- Reports and export.
- Support tickets.
- Activity history.

Use strict financial action confirmation and audit history.</WritingBlock>

---

# Part E — Warehouse web application

## Prompt 20 — Warehouse application shell and dashboard

<WritingBlock id="73120" variant="document">Create the Pharmacy Fantasy Warehouse Management application.

Base route: `/warehouse`

Design for desktop warehouse operators and tablet use on the warehouse floor.

Include:

- Warehouse selector.
- Assigned warehouse information.
- Staff profile and permissions.
- Left navigation.
- Global barcode search.
- Notifications.
- Task queue.

Dashboard metrics:

- Expected inward deliveries.
- Goods received today.
- Orders awaiting picking.
- Picking in progress.
- Packing in progress.
- Ready for dispatch.
- Low-stock products.
- Expiry alerts.
- Damaged stock.
- Transfers awaiting dispatch.
- Transfers awaiting receipt.

Create a task-focused interface with large operational controls and clear warehouse status indicators.

Every query and action must respect the active warehouse.</WritingBlock>

## Prompt 21 — Warehouse procurement and receiving

<WritingBlock id="73121" variant="document">Generate warehouse purchase receiving and supplier inward screens.

Routes:

/warehouse/purchases
/warehouse/purchases/create
/warehouse/purchases/[id]
/warehouse/purchases/[id]/receiving
/warehouse/purchases/import
/warehouse/suppliers
/warehouse/suppliers/[id]
/warehouse/receiving

Features:

- Expected purchase deliveries.
- Purchase order reference.
- Supplier invoice details.
- Product line matching.
- Barcode scanning.
- Batch number.
- Expiry date.
- Quantity ordered.
- Quantity received.
- Damaged and rejected quantities.
- Purchase rate.
- Tax and discount.
- Partial receiving.
- Discrepancy recording.
- Goods receipt confirmation.

Show a clear receiving progress stepper.

Prevent accidental duplicate purchase receipt.</WritingBlock>

## Prompt 22 — Warehouse product and inventory management

<WritingBlock id="73122" variant="document">Generate warehouse product and inventory screens.

Routes:

/warehouse/products
/warehouse/products/create
/warehouse/products/[id]
/warehouse/inventory
/warehouse/batches
/warehouse/batches/[id]
/warehouse/expiry
/warehouse/expired
/warehouse/low-stock
/warehouse/damaged
/warehouse/adjustments
/warehouse/audits

Include:

- Product SKU list.
- Product details.
- Barcode.
- Batch-level stock.
- Rack and bin location.
- Purchase rate.
- Selling rate.
- MRP.
- Expiry.
- FEFO priority.
- Physical count.
- Stock adjustment.
- Damage and expiry quarantine.
- Stock audit.
- Stock movement timeline.

Make the interface efficient for barcode scanning and warehouse floor operations.

Use explicit reason codes for stock adjustments.</WritingBlock>

## Prompt 23 — Warehouse order processing, picking and packing

<WritingBlock id="73123" variant="document">Generate the complete warehouse order fulfillment workspace.

Routes:

/warehouse/orders
/warehouse/orders/queue
/warehouse/orders/[id]
/warehouse/orders/[id]/allocation
/warehouse/orders/[id]/picking
/warehouse/orders/[id]/packing
/warehouse/orders/packed
/warehouse/orders/cancelled

Create:

- Order queue.
- Order detail.
- FEFO batch allocation.
- Stock availability.
- Picking list.
- Barcode scanning.
- Picked quantity confirmation.
- Shortage report.
- Packing checklist.
- Carton count.
- Packaging label.
- Final quality check.
- Dispatch-ready status.

Design a high-efficiency picking screen optimized for tablet and desktop.

Every product row must show ordered quantity, allocated batch, expiry, required quantity, picked quantity and discrepancy.

Prevent duplicate picking and unauthorized order status changes.</WritingBlock>

## Prompt 24 — Warehouse challans, invoices and returns

<WritingBlock id="73124" variant="document">Generate warehouse financial-document and returns screens.

Routes:

/warehouse/challans
/warehouse/challans/create
/warehouse/challans/[id]
/warehouse/invoices
/warehouse/invoices/create
/warehouse/invoices/[id]
/warehouse/challan-returns
/warehouse/invoice-returns
/warehouse/credit-notes
/warehouse/payments
/warehouse/advances
/warehouse/ledger

Include:

- Challan generation.
- Carton and transporter information.
- Invoice preview.
- GST calculation display.
- Print and PDF preview.
- Pre-invoice challan return.
- Post-invoice sales return.
- Return inspection.
- Credit note processing according to permission.
- Advance receipt.
- Payment record.
- Customer ledger view.

Make the distinction between challan returns and invoice returns visually explicit.</WritingBlock>

## Prompt 25 — Warehouse transfers, dispatch and reports

<WritingBlock id="73125" variant="document">Generate warehouse transfers, dispatch and operational reporting screens.

Routes:

/warehouse/transfers
/warehouse/transfers/[id]
/warehouse/transfers/receive
/warehouse/deliveries
/warehouse/deliveries/ready
/warehouse/deliveries/assign
/warehouse/deliveries/[id]
/warehouse/reports
/warehouse/reports/stock-movement
/warehouse/reports/expiry
/warehouse/reports/picking
/warehouse/reports/transfers
/warehouse/notifications
/warehouse/profile

Features:

- Transfer request.
- Source and destination warehouse.
- Dispatch quantity.
- In-transit status.
- Destination receipt.
- Shortage/damage reporting.
- Delivery readiness.
- Delivery staff handover.
- Stock movement reports.
- Expiry reports.
- Picking productivity.
- Transfer discrepancy report.

Clearly distinguish dispatched transfer quantity from verified received quantity.</WritingBlock>

---

# Part F — Chemist / Retail Shopkeeper mobile PWA

## Prompt 26 — Chemist mobile app design foundation

<WritingBlock id="73126" variant="document">Create the Pharmacy Fantasy Retail Chemist mobile-first PWA.

Base route: `/retail`

Target devices: Android smartphones, iPhones and responsive desktop browsers.

The application is for verified retail pharmacies purchasing medicines from Pharmacy Fantasy.

Design:

- Mobile-first layout.
- Bottom navigation.
- Compact top header.
- Search-first medicine catalog.
- Clear medicine and pack-size information.
- Trade prices visible only to approved chemists.
- Scheme and discount information.
- Simple cart and checkout.
- Order tracking.
- Invoice and ledger.
- Notifications.
- Offline and network states.

Bottom navigation:

Home
Catalog
Orders
Ledger
Account

Create a premium healthcare-commerce experience, not a consumer medicine delivery application.

Do not include patient prescriptions or direct-to-consumer medicine ordering features.</WritingBlock>

## Prompt 27 — Chemist onboarding and verification

<WritingBlock id="73127" variant="document">Generate all Chemist onboarding and verification mobile screens.

Routes:

/retail/onboarding
/retail/onboarding/business
/retail/onboarding/licenses
/retail/onboarding/gst
/retail/onboarding/address
/retail/onboarding/documents
/retail/onboarding/submitted
/retail/verification
/retail/verification/rejected

Include:

- Multi-step registration.
- Shop details.
- Owner details.
- Business address.
- Drug License.
- GSTIN.
- Document camera upload.
- File upload.
- Preview.
- Validation.
- Submission confirmation.
- Pending review.
- Correction required.
- Rejected.
- Approved.

Clearly explain why protected purchasing remains locked before approval.

Create accessible mobile forms with save-and-resume behavior.</WritingBlock>

## Prompt 28 — Chemist dashboard and medicine catalog

<WritingBlock id="73128" variant="document">Generate Chemist PWA dashboard and catalog screens.

Routes:

/retail/dashboard
/retail/catalog
/retail/catalog/search
/retail/catalog/categories
/retail/catalog/brands/[id]
/retail/catalog/offers
/retail/catalog/schemes
/retail/favourites
/retail/recently-viewed

Dashboard:

- Search medicines.
- Recent orders.
- Frequently purchased medicines.
- Special schemes.
- Active deliveries.
- Pending payments.
- Credit availability.
- Notifications.

Catalog:

- Medicine name.
- Composition.
- Brand.
- Manufacturer.
- Pack size.
- MRP.
- Authorized trade price.
- Schemes.
- Availability indicator.
- Product details.

Include search suggestions, filters, sort, pagination and favourite actions.

Do not expose exact warehouse inventory quantities or purchase costs.</WritingBlock>

## Prompt 29 — Chemist cart, checkout and order management

<WritingBlock id="73129" variant="document">Generate Chemist cart, checkout and order screens.

Routes:

/retail/cart
/retail/cart/review
/retail/checkout
/retail/checkout/address
/retail/checkout/warehouse
/retail/checkout/payment
/retail/checkout/confirmation
/retail/orders
/retail/orders/active
/retail/orders/[id]
/retail/orders/[id]/tracking
/retail/orders/[id]/invoice
/retail/orders/history
/retail/orders/reorder

Features:

- Cart quantity editing.
- Scheme calculations.
- Price breakdown.
- Tax breakdown.
- Warehouse selection.
- Delivery address.
- Payment method.
- Credit eligibility.
- Order review.
- Order placement.
- Order confirmation.
- Tracking timeline.
- Reorder.

Show clear errors for stock changes, invalid account status and credit-limit failures.

Support order cancellation only when the business workflow permits it.</WritingBlock>

## Prompt 30 — Chemist invoices, payments, credit and returns

<WritingBlock id="73130" variant="document">Generate the complete Chemist finance and returns screens.

Routes:

/retail/invoices
/retail/invoices/[id]
/retail/challans
/retail/payments
/retail/payments/make
/retail/payments/[id]
/retail/ledger
/retail/ledger/statement
/retail/credit
/retail/advances
/retail/returns
/retail/returns/create
/retail/returns/[id]

Features:

- Invoice list and detail.
- PDF invoice.
- Delivery challan.
- Payment history.
- Payment initiation.
- Payment receipt.
- Outstanding balance.
- Debit and credit ledger.
- Credit limit.
- Credit utilization.
- Advance payment balance.
- Return request.
- Return status.
- Credit note visibility.

Show only the logged-in chemist's own financial records.

Never show an unverified payment as settled.</WritingBlock>

## Prompt 31 — Chemist profile, support and notifications

<WritingBlock id="73131" variant="document">Generate Chemist account management and support screens.

Routes:

/retail/notifications
/retail/support
/retail/support/tickets
/retail/support/tickets/create
/retail/support/tickets/[id]
/retail/profile
/retail/profile/shop-profile
/retail/profile/licenses
/retail/profile/gst
/retail/profile/addresses
/retail/profile/team
/retail/settings
/retail/help

Include:

- Notifications.
- Notification detail.
- Support tickets.
- Ticket conversation.
- Document updates.
- Shop profile.
- License updates.
- GST information.
- Delivery addresses.
- Authorized team.
- Password and account security.
- Language and theme.
- Help center.

Use mobile-friendly forms and clear status indicators.</WritingBlock>

---

# Part G — Delivery Boy native Android app

## Prompt 32 — Delivery Android design foundation and dashboard

<WritingBlock id="73132" variant="document">Create the Pharmacy Fantasy Delivery Boy native Android application.

Base namespace: `/delivery`

Target Android smartphones.

Design priorities:

- Native Android-style interaction.
- Large touch targets.
- Clear trip and assignment information.
- Minimal typing.
- GPS and navigation actions.
- Camera and signature capture.
- Offline-ready task screens.
- Visible synchronization status.
- Battery and connectivity awareness.

Generate:

/delivery/onboarding
/delivery/verification
/delivery/login
/delivery/dashboard
/delivery/availability
/delivery/assignments
/delivery/assignments/new
/delivery/assignments/[id]
/delivery/history
/delivery/notifications
/delivery/profile
/delivery/settings
/delivery/help

Dashboard:

- Assigned orders.
- Today's trips.
- Pending pickups.
- In-transit deliveries.
- Completed deliveries.
- Failed deliveries.
- Cash/UPI collection.
- Settlement pending.

Create a practical courier interface rather than a generic analytics dashboard.</WritingBlock>

## Prompt 33 — Delivery trip and navigation

<WritingBlock id="73133" variant="document">Generate the complete Delivery Boy trip and navigation experience.

Routes:

/delivery/trips/[id]
/delivery/routes
/delivery/navigation/[id]
/delivery/pickup/[id]
/delivery/in-transit
/delivery/stops/[id]

Include:

- Assigned trip details.
- Warehouse pickup location.
- Pickup verification.
- Carton count.
- Order references.
- Delivery stop sequence.
- Map and navigation action.
- Customer address.
- Contact action.
- Arrival confirmation.
- Delivery instructions.
- Trip progress.
- Multi-stop route overview.

Design for one-handed mobile operation and outdoor visibility.

Provide offline states for previously synchronized assignments.</WritingBlock>

## Prompt 34 — Delivery verification, POD and payment

<WritingBlock id="73134" variant="document">Generate delivery completion and payment collection screens.

Routes:

/delivery/verification/[id]
/delivery/signature/[id]
/delivery/proof/[id]
/delivery/camera/[id]
/delivery/payment/[id]
/delivery/failed/[id]
/delivery/returns/[id]
/delivery/cash-settlement

Include:

- Recipient verification.
- Recipient name and role.
- Signature pad.
- Shop stamp photo.
- Proof-of-delivery photo.
- Quantity and carton confirmation.
- Payment amount due.
- Cash collection.
- UPI payment status.
- Payment receipt.
- Failed delivery reason.
- Return to warehouse.
- Cash settlement.

Require valid POD before marking an order delivered.

Show offline upload queue and synchronization confirmation.

Do not permit delivery personnel to edit invoices or retailer ledger records.</WritingBlock>

---

# Part H — Shared screens, popups and workflow components

## Prompt 35 — Shared notification center

<WritingBlock id="73135" variant="document">Generate the unified Pharmacy Fantasy notification center for all five user roles.

Routes:

/notifications
/notifications/[id]
/account/notifications

Notification categories:

- Orders.
- Chemist verification.
- Credit.
- Procurement.
- Inventory.
- Expiry.
- Picking and packing.
- Dispatch.
- Delivery.
- POD.
- Payments.
- Returns.
- Support.
- Security.
- System.

Create:

- Notification inbox.
- Unread/read filters.
- Category filters.
- Notification detail.
- Mark as read.
- Mark all as read.
- Notification preferences.
- Related-record deep links.

Each role must see only relevant notifications.

Every deep link must respect the recipient's current permissions.</WritingBlock>

## Prompt 36 — Shared popups, drawers and modals

<WritingBlock id="73136" variant="document">Create the complete Pharmacy Fantasy shared interaction component library.

Generate reusable prototypes for:

AUTH:
- Login modal.
- OTP verification.
- Password reset.
- Session expired.
- Access denied.

USERS:
- Add user.
- Edit user.
- Change role.
- Change permissions.
- Deactivate user.

VERIFICATION:
- Document preview.
- Approve.
- Reject.
- Request correction.

PRODUCTS:
- Create product.
- Edit product.
- Barcode details.
- Product status.

INVENTORY:
- Add batch.
- Edit batch.
- Stock adjustment.
- Stock audit.
- Expiry quarantine.
- Transfer.

PROCUREMENT:
- Add supplier.
- Create purchase order.
- Supplier invoice.
- Goods receipt.
- Discrepancy.

ORDERS:
- Confirm order.
- Cancel order.
- Allocate batches.
- Shortage.
- Picking.
- Packing.

DELIVERY:
- Assign delivery.
- Pickup confirmation.
- Recipient verification.
- Signature.
- POD.
- Failed delivery.

FINANCE:
- Invoice preview.
- Challan preview.
- Payment verification.
- Advance receipt.
- Credit note.
- Return approval.

REPORTS:
- Filters.
- Export.
- Print.
- Date range.

All components must share the design system and show validation, loading, success and failure states.</WritingBlock>

---

# Part I — Advanced screen interaction and connectivity prompts

## Prompt 37 — Connect every page and route

<WritingBlock id="73137" variant="document">Review the complete Pharmacy Fantasy Stitch project.

Connect every generated page through its correct route and navigation.

Requirements:

1. Every sidebar item must navigate to its correct screen.
2. Every topbar action must work in the prototype.
3. Every breadcrumb must navigate to its parent.
4. Every table row must open its record details.
5. Every create button must open the correct form.
6. Every edit button must open the correct edit state.
7. Every approve/reject button must show the correct confirmation state.
8. Every notification must open the related record.
9. Every order status action must lead to the next appropriate screen.
10. Every mobile bottom navigation item must work.
11. Every back button must return to the expected previous page.
12. Every public CTA must point to the correct registration or information page.

Use the exact route namespaces:

/super-admin
/admin
/warehouse
/retail
/delivery

Do not create duplicate pages for the same route.

Do not create dead-end screens.

Produce a route-to-screen connectivity matrix and identify all missing routes.</WritingBlock>

## Prompt 38 — Multi-role workflow connection

<WritingBlock id="73138" variant="document">Connect Pharmacy Fantasy screens through complete multi-user business workflows.

Implement prototype navigation and status transitions for:

1. Chemist registration → Operations Admin verification → Chemist approval.
2. Credit request → Operations Admin review → Credit decision.
3. Supplier quotation → Purchase order → Supplier dispatch → Warehouse receiving.
4. Goods receipt → Batch creation → Inventory update.
5. Chemist catalog → Cart → Checkout → Order placement.
6. Order placement → Warehouse queue → FEFO allocation → Picking → Packing.
7. Packing → Invoice/challan → Delivery assignment.
8. Delivery assignment → Pickup → Navigation → POD → Delivered.
9. Payment collection → Verification → Ledger update.
10. Chemist return → Warehouse inspection → Admin decision → Credit note.
11. Warehouse transfer → Source dispatch → Destination receipt → Reconciliation.
12. Notifications → Related record → Authorized action.

For every workflow define:

- Initiating user.
- Responsible role.
- Current screen.
- Next screen.
- Current status.
- Available actions.
- Required fields.
- Validation errors.
- Success state.
- Notification recipients.
- Activity timeline.

Keep each role's screen and actions permission-aware.

Use sample data consistently between linked screens.</WritingBlock>

## Prompt 39 — Complete action and button coverage

<WritingBlock id="73139" variant="document">Audit all Pharmacy Fantasy generated screens for missing interactions.

Inspect every:

- Button.
- Icon button.
- Navigation item.
- Dropdown.
- Search input.
- Filter.
- Table row.
- Tab.
- Form.
- Checkbox.
- Toggle.
- Modal.
- Drawer.
- Bottom sheet.
- Upload control.
- Status action.
- Confirmation dialog.
- Notification.
- Breadcrumb.
- Mobile navigation action.

For each interactive element, define:

1. Unique action identifier.
2. Label.
3. Owning role.
4. Allowed roles.
5. Current route.
6. Destination route or interaction.
7. Required inputs.
8. Validation.
9. Success feedback.
10. Error feedback.
11. State transition.
12. Audit requirement.

Remove decorative buttons that appear functional but have no action.

Create a complete action coverage report.</WritingBlock>

## Prompt 40 — Responsive, accessibility and visual consistency audit

<WritingBlock id="73140" variant="document">Perform a full UI/UX audit of the Pharmacy Fantasy project.

Review:

- All public website screens.
- Super Admin.
- Operations Admin.
- Warehouse.
- Chemist PWA.
- Delivery Android app.
- Shared components.
- Modals, popups and drawers.

Check:

1. Design system consistency.
2. Typography.
3. Spacing.
4. Colors and status indicators.
5. Desktop responsiveness.
6. Tablet responsiveness.
7. Mobile responsiveness.
8. Touch target size.
9. Keyboard navigation.
10. Accessible contrast.
11. Form validation.
12. Table usability.
13. Navigation consistency.
14. Loading states.
15. Empty states.
16. Error states.
17. Offline states.
18. Duplicate components.
19. Missing screens.
20. Missing routes.

Do not redesign screens arbitrarily. Preserve the approved design language and improve only where necessary.

Produce a prioritized UI/UX audit with critical, high, medium and low severity issues.</WritingBlock>

---

# Part J — Business workflow test prompts

## Prompt 41 — Chemist and admin end-to-end test

<WritingBlock id="73141" variant="document">Test the complete Pharmacy Fantasy chemist onboarding and purchasing workflow using sample users.

Actors:
- Public visitor.
- Retail Shopkeeper.
- Operations Admin.
- Warehouse Staff.
- Delivery Boy.

Test sequence:

1. Public visitor opens registration.
2. Chemist submits business information.
3. Chemist uploads license and GST documents.
4. Admin receives verification task.
5. Admin reviews and requests correction.
6. Chemist uploads corrected document.
7. Admin approves chemist.
8. Chemist requests credit separately.
9. Admin approves or rejects credit.
10. Chemist browses protected catalog.
11. Chemist creates order.
12. Warehouse receives order.
13. Warehouse processes order.
14. Delivery assignment is created.
15. Delivery Boy completes delivery and POD.
16. Chemist sees invoice and ledger.

Test invalid, rejected, suspended and unauthorized account scenarios.

Show each step with its screen and expected result.</WritingBlock>

## Prompt 42 — Procurement and warehouse end-to-end test

<WritingBlock id="73142" variant="document">Test Pharmacy Fantasy procurement and warehouse workflow.

Actors:
- Operations Admin.
- External Supplier (outside platform).
- Warehouse Staff.
- Super Admin.

Sequence:

1. Admin creates supplier record.
2. Admin records quotation.
3. Admin creates purchase order.
4. Supplier confirms externally.
5. Admin records supplier confirmation.
6. Supplier delivers goods.
7. Warehouse checks purchase order.
8. Warehouse matches supplier invoice.
9. Warehouse records accepted and rejected quantities.
10. Warehouse records batch and expiry.
11. System updates stock.
12. Admin reviews discrepancy.
13. Super Admin views purchase report.

Test partial delivery, damaged stock, duplicate invoice, expired batch and quantity mismatch.

Show correct screen transitions and expected inventory results.</WritingBlock>

## Prompt 43 — Order to delivery end-to-end test

<WritingBlock id="73143" variant="document">Test the Pharmacy Fantasy wholesale order to delivery workflow.

Actors:
- Chemist.
- Warehouse Staff.
- Operations Admin.
- Delivery Boy.
- Super Admin.

Test:

1. Chemist creates order.
2. System validates account, stock, price and credit/payment eligibility.
3. Warehouse receives new order.
4. Warehouse confirms.
5. Warehouse allocates FEFO batches.
6. Warehouse picks items.
7. Warehouse records shortages if any.
8. Warehouse packs cartons.
9. Authorized staff generates required documents.
10. Admin assigns delivery person.
11. Delivery Boy verifies pickup.
12. Delivery Boy completes trip.
13. Chemist verifies goods.
14. Delivery Boy captures POD.
15. Payment is collected where applicable.
16. System updates delivery status.
17. Chemist sees final invoice and order history.

Test failed delivery, missing POD, duplicate completion, offline synchronization and payment failure.</WritingBlock>

## Prompt 44 — Finance, returns and multi-warehouse test

<WritingBlock id="73144" variant="document">Test financial and multi-warehouse workflows.

FINANCE:
- Invoice creation.
- GST calculation display.
- Payment initiation.
- Payment verification.
- Advance receipt.
- Ledger update.
- Duplicate payment prevention.
- Credit note.
- Financial reconciliation.

RETURNS:
- Chemist return request.
- Admin review.
- Warehouse inspection.
- Challan return.
- Invoice return.
- Credit note and ledger adjustment.

MULTI-WAREHOUSE:
- Source warehouse selection.
- Destination selection.
- Transfer request.
- Approval.
- Dispatch.
- In-transit stock.
- Destination receipt.
- Shortage discrepancy.
- Final reconciliation.

Ensure that financial and stock histories remain traceable.

Generate the complete workflow test report and identify missing screens or invalid state transitions.</WritingBlock>

---

# Part K — Final Stitch quality-control prompts

## Prompt 45 — Complete project screen inventory

<WritingBlock id="73145" variant="document">Create the final Pharmacy Fantasy screen inventory.

Inspect every page generated in the Stitch project.

Create a structured inventory with:

- Screen ID.
- Application.
- Role.
- Screen name.
- Route.
- Parent route.
- Navigation group.
- Device type.
- Main purpose.
- Components.
- Actions.
- Related workflows.
- Previous screen.
- Next screen.
- Access restrictions.
- Completion status.

Group screens by:

1. Public website.
2. Authentication.
3. Super Admin.
4. Operations Admin.
5. Warehouse.
6. Chemist PWA.
7. Delivery Android.
8. Shared screens.
9. Modals and popups.
10. Error and empty states.

Identify missing pages, duplicated screens, incomplete workflows and inconsistent routes.

Do not invent new business modules. Clearly mark optional future screens separately from V1 required screens.</WritingBlock>

## Prompt 46 — Final visual consistency and production handoff

<WritingBlock id="73146" variant="document">Prepare the final Pharmacy Fantasy UI/UX design handoff.

Review the full Stitch project and produce:

1. Approved global design system.
2. Complete screen inventory.
3. Complete route map.
4. Role-based navigation maps.
5. Component library.
6. Desktop screen specifications.
7. Tablet screen specifications.
8. Chemist mobile PWA specifications.
9. Delivery Android screen specifications.
10. Modal and popup inventory.
11. Action and button registry.
12. Multi-user workflow diagrams.
13. State transition diagrams.
14. Responsive design rules.
15. Accessibility requirements.
16. Empty, loading, error and offline states.
17. Developer handoff notes.
18. Missing-screen report.
19. UI consistency audit.
20. V1 versus future-feature separation.

Use consistent route naming and component reuse.

The result must be ready for engineering implementation in Next.js web applications and a native Android delivery application.

Do not claim real backend integrations exist merely because a prototype interaction is designed.</WritingBlock>

---

# Recommended generation order

Use this schedule to avoid generating disconnected or inconsistent screens.

- **Phase 1 — Foundation**

**Start here**

Prompts 01–04

Project identity, design system, responsive layouts and route architecture.

- **Phase 2 — Public website**

Prompts 05–07

Homepage, information pages, authentication and registration.

- **Phase 3 — Super Admin**

Prompts 08–13

Global management and governance.

- **Phase 4 — Operations Admin**

Prompts 14–19

Verification, procurement, operations and finance.

- **Phase 5 — Warehouse**

Prompts 20–25

Receiving, inventory, batches, orders and dispatch.

- **Phase 6 — Chemist PWA**

Prompts 26–31

Onboarding, catalog, ordering and account management.

- **Phase 7 — Delivery Android**

Prompts 32–34

Assignments, navigation, POD and collections.

- **Phase 8 — Shared components**

Prompts 35–36

Notifications, drawers, modals and popups.

- **Phase 9 — Connectivity**

Prompts 37–40

Route connections, role interactions, action coverage and visual audit.

- **Phase 10 — Testing and handoff**

Prompts 41–46

End-to-end workflow tests, screen inventory and developer handoff.

## Suggested screen-generation batches

| Batch | Screens | Priority |
|---|---|---|
| 1 | Homepage, login, registration | Critical |
| 2 | Super Admin dashboard, users, warehouses | Critical |
| 3 | Admin dashboard, verification, suppliers | Critical |
| 4 | Warehouse dashboard, receiving, inventory | Critical |
| 5 | Warehouse orders, picking, packing, dispatch | Critical |
| 6 | Chemist onboarding, dashboard, catalog | Critical |
| 7 | Chemist cart, checkout, orders, tracking | Critical |
| 8 | Delivery dashboard, trips, POD | Critical |
| 9 | Invoices, payments, returns, ledger | Critical |
| 10 | Reports, settings, audit, support | High |
| 11 | Notifications, shared modals and popups | High |
| 12 | Error, empty, offline and responsive states | High |

## Final instruction to use after each batch

<WritingBlock id="73147" variant="document">Continue working in the existing Pharmacy Fantasy Google Stitch project.

Before generating the next batch:

1. Review the existing global design system.
2. Reuse existing components and visual styles.
3. Check all existing routes to prevent duplicates.
4. Follow the finalized five-role permission architecture.
5. Preserve multi-warehouse behavior.
6. Preserve separate chemist verification and credit approval.
7. Do not create supplier login screens.
8. Use consistent sample business records across related screens.
9. Connect new screens to existing navigation.
10. Include loading, empty, error, success and permission-denied states.
11. Ensure desktop, tablet and mobile responsiveness.
12. Report which screens were created and which routes remain incomplete.

Generate only the requested next screen batch. Do not redesign completed screens without a specific reason.</WritingBlock>

---

## My recommendation for the project

Do not treat the number of generated screens as the only measure of completion. For Pharmacy Fantasy, the critical quality measure is whether a chemist's order can travel through the warehouse, delivery, invoice, payment and ledger screens without breaking the user journey.

**Your V1 completion criteria should be:**

- Every required route has a screen.
- Every screen has the correct role permissions.
- Every important button has an action.
- Every business workflow connects multiple users.
- Every status change has a defined next step.
- Every mobile flow works at smartphone size.
- Every shared component is visually consistent.
- Every critical workflow has a test scenario.

The 47 prompts above form the generation and quality-control sequence for your Stitch project.

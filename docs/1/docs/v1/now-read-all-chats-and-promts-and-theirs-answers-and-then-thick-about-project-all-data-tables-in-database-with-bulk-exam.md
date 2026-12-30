# Pharmacy Fantasy — Complete Database, Sample Data & Screen Design Plan

The correct approach is to make the **database the source of truth for the screen inventory**. Every database table should have a defined purpose, relationships, sample records, owning role, and one or more screens that read or manage it.

I reviewed the uploaded `DATABASE.md`, `API.md`, `backend.md`, `INDEX.md`, and `TODO.md`. The documented database currently defines the core entities for users, shopkeeper and delivery profiles, products, stock batches, orders, challans, returns, invoices, advance payments, and delivery assignments. The ERD and roadmap also identify the main operational relationships. <FileCite ref_id="turn15file8" /> <FileCite ref_id="turn15file5" />

**Important distinction:** the existing documentation is a starting schema, not yet a complete enterprise database for every agreed Pharmacy Fantasy workflow. I will preserve the documented entities and identify additional tables as proposed extensions rather than presenting them as already implemented.

The design target is:

- One Google Stitch project for the complete Pharmacy Fantasy ecosystem.
- Screens for all five roles: Super Admin, Operations Admin, Warehouse, Delivery, and Shopkeeper.
- A database table catalogue with field definitions, relationships, indexes, ownership, and sample data.
- A data explorer screen for every table, plus a relational database explorer showing how tables connect.
- Bulk demo data: target 50–1,000 records per selected table, with consistent foreign keys and realistic linked workflows.
- Every screen connected to the correct table, API operation, permissions, and navigation route.

## 1. Database scope: documented tables and proposed extensions

### A. Tables explicitly documented in `DATABASE.md`

These are the baseline tables and their documented responsibilities.

| Table | Main purpose | Primary screens |
|---|---|---|
| `users` | All five user roles | User directory, user profile, access management |
| `shopkeeper_profiles` | Retail chemist details, credit limit, outstanding balance | Chemist profile, verification, credit, ledger |
| `delivery_profiles` | Courier vehicle, assigned area, availability | Delivery staff, courier profile, availability |
| `products` | Pharmaceutical SKU catalogue | Product list, product details, catalogue |
| `stock_batches` | Batch, expiry, received and available quantities | Batch register, inventory, FEFO, expiry |
| `orders` | Wholesale orders and order lifecycle | Order list, order detail, order queue |
| `delivery_challans` | Dispatch documents | Challan register, challan detail, dispatch |
| `challan_items` | Products and batches dispatched on a challan | Challan line items, dispatch detail |
| `challan_returns` | Pre-invoice or transit returns | Challan return register, return processing |
| `challan_return_items` | Returned quantities and items | Challan return detail |
| `invoices` | GST tax invoices | Invoice register, invoice detail, printable invoice |
| `invoice_returns` | Post-invoice returns and credit notes | Credit-note register, return approval |
| `invoice_return_items` | Individual returned invoice items | Credit-note detail |
| `advance_payments` | Retailer advance receipts | Advance register, receipt detail |
| `delivery_assignments` | Courier assignment and POD status | Delivery assignment, tracking, delivery history |

The documented ERD connects users to profiles and orders, products to batches and transaction line items, orders to invoices/challans/delivery assignments/payments, and invoices/challans to their returns. <FileCite ref_id="turn15file8" />

### B. Proposed V1 database extensions

These are additional entities I recommend designing because the agreed product includes multi-warehouse operations, supplier procurement, verification, permissions, payments, auditability, and reliable delivery workflows. They should be reviewed and approved before database migrations are written.

| Domain | Proposed tables | Why they are needed |
|---|---|---|
| Organization | `organizations`, `branches`, `warehouses`, `warehouse_users` | Multi-branch and multi-warehouse ownership and access |
| Access control | `roles`, `permissions`, `role_permissions`, `user_sessions` | Explicit permission management and session control |
| Chemist verification | `shopkeeper_documents`, `shopkeeper_verifications`, `shopkeeper_addresses`, `shopkeeper_credit_reviews` | Document review, approval history, addresses, and separate credit decisions |
| Product master | `categories`, `brands`, `manufacturers`, `product_prices`, `product_schemes` | Structured catalogue, pricing and trade offers |
| Procurement | `suppliers`, `purchase_orders`, `purchase_order_items`, `supplier_invoices`, `supplier_invoice_items`, `goods_receipts`, `goods_receipt_items` | Supplier ordering, goods inward, purchase reconciliation |
| Inventory | `warehouse_inventory`, `stock_movements`, `stock_adjustments`, `stock_transfers`, `stock_transfer_items`, `stock_reservations`, `stock_audits` | Warehouse-level stock, traceability, reservations, transfers and audits |
| Orders | `order_items`, `order_status_history`, `order_allocations`, `order_item_batches` | Line items, lifecycle history, warehouse allocation, batch-level fulfillment |
| Delivery | `delivery_trips`, `delivery_stops`, `delivery_events`, `proof_of_deliveries`, `delivery_collections` | Multi-stop routes, tracking events, POD and collected money |
| Finance | `payments`, `payment_allocations`, `ledger_entries`, `credit_notes`, `credit_note_items`, `refunds` | Reconciliation, account ledger, credit and refunds |
| Returns | `challan_return_items` already documented; add `return_inspections` if inspection needs its own record | Inspection, quarantine and restock decisions |
| Notifications | `notifications`, `notification_preferences` | In-app alerts and user preferences |
| Governance | `audit_logs`, `system_settings`, `document_files` | Traceability, configuration and document metadata |

**Schema design rule:** do not duplicate data just to make a screen easier. For example, a warehouse inventory screen should derive its available stock from warehouse, batch, reservation and movement data. It should not maintain an unrelated second stock total.

## 2. Database-to-screen mapping

Use this as the screen coverage matrix in Stitch. A table can appear in multiple screens, but each screen must have a clearly defined purpose.

| Screen / route | Main tables | Supporting tables |
|---|---|---|
| `/super-admin/dashboard` | `orders`, `invoices`, `payments`, `stock_batches` | `warehouses`, `users`, `delivery_assignments` |
| `/super-admin/organizations` | `organizations`, `branches` | `users`, `warehouses` |
| `/super-admin/warehouses` | `warehouses`, `warehouse_users` | `warehouse_inventory`, `stock_batches` |
| `/super-admin/users` | `users` | `roles`, `permissions`, `user_sessions`, `audit_logs` |
| `/super-admin/roles` | `roles`, `permissions`, `role_permissions` | `users`, `audit_logs` |
| `/super-admin/shopkeepers` | `shopkeeper_profiles` | `shopkeeper_documents`, `shopkeeper_verifications`, `shopkeeper_credit_reviews` |
| `/super-admin/products` | `products` | `categories`, `brands`, `manufacturers`, `product_prices`, `product_schemes` |
| `/super-admin/suppliers` | `suppliers` | `purchase_orders`, `supplier_invoices` |
| `/super-admin/inventory` | `warehouse_inventory`, `stock_batches` | `stock_movements`, `stock_reservations`, `stock_adjustments` |
| `/super-admin/transfers` | `stock_transfers`, `stock_transfer_items` | `warehouses`, `stock_batches`, `stock_movements` |
| `/super-admin/orders` | `orders`, `order_items` | `order_status_history`, `order_allocations`, `users` |
| `/super-admin/deliveries` | `delivery_assignments`, `delivery_trips` | `delivery_stops`, `delivery_events`, `proof_of_deliveries` |
| `/super-admin/invoices` | `invoices` | `invoice_returns`, `credit_notes`, `payments` |
| `/super-admin/finance` | `payments`, `payment_allocations`, `ledger_entries` | `advance_payments`, `refunds`, `credit_notes` |
| `/admin/verifications` | `shopkeeper_verifications` | `shopkeeper_profiles`, `shopkeeper_documents` |
| `/admin/credit-management` | `shopkeeper_credit_reviews` | `shopkeeper_profiles`, `ledger_entries`, `payments` |
| `/admin/purchases` | `purchase_orders`, `purchase_order_items` | `suppliers`, `supplier_invoices`, `goods_receipts` |
| `/warehouse/inventory` | `warehouse_inventory` | `stock_batches`, `stock_movements`, `stock_reservations` |
| `/warehouse/batches` | `stock_batches` | `products`, `warehouses`, `goods_receipt_items` |
| `/warehouse/expiry` | `stock_batches` | `products`, `warehouse_inventory` |
| `/warehouse/receiving` | `goods_receipts`, `goods_receipt_items` | `purchase_orders`, `supplier_invoices`, `stock_batches` |
| `/warehouse/picking` | `orders`, `order_items`, `order_allocations` | `order_item_batches`, `stock_batches` |
| `/warehouse/packing` | `orders`, `order_items` | `delivery_challans`, `challan_items` |
| `/warehouse/transfers` | `stock_transfers`, `stock_transfer_items` | `warehouses`, `stock_batches`, `stock_movements` |
| `/retail/catalog` | `products` | `categories`, `brands`, `product_prices`, `product_schemes` |
| `/retail/orders` | `orders`, `order_items` | `order_status_history`, `order_allocations` |
| `/retail/invoices` | `invoices` | `invoice_returns`, `credit_notes` |
| `/retail/payments` | `payments`, `payment_allocations` | `advance_payments`, `ledger_entries` |
| `/retail/ledger` | `ledger_entries` | `invoices`, `payments`, `credit_notes`, `refunds` |
| `/delivery/assignments` | `delivery_assignments` | `orders`, `delivery_profiles`, `warehouses` |
| `/delivery/trips` | `delivery_trips`, `delivery_stops` | `delivery_events`, `proof_of_deliveries` |
| `/delivery/history` | `delivery_assignments` | `delivery_events`, `proof_of_deliveries`, `delivery_collections` |
| `/notifications` | `notifications` | `notification_preferences`, `users` |
| `/audit-logs` | `audit_logs` | `users`, `warehouses`, affected record references |

### Screen coverage requirements

Every table needs these common experiences, where appropriate:

1. **List view:** searchable, filterable, sortable, paginated table.
2. **Detail view:** complete record with related records and activity history.
3. **Create/edit view:** validated form, field descriptions and relationship selectors.
4. **Bulk operations:** CSV import/export, selected-row actions and import validation.
5. **Relationship view:** parent, child and linked records.
6. **Audit view:** who created, updated, approved, dispatched or reversed the record.
7. **Empty/error/loading states:** no records, access denied, failed loading, validation errors and retry.
8. **Mobile view:** responsive cards or compact table, not a squeezed desktop grid.

---

## 3. Bulk sample-data strategy

Do not generate 1,000 unrelated rows for every table. Generate **relationally consistent seed data** so that opening an order shows its actual chemist, items, allocated batches, invoice, payment, challan and delivery record.

Suggested demo dataset:

| Table group | Suggested rows |
|---|---:|
| Organizations | 2–5 |
| Branches | 3–10 |
| Warehouses | 3–8 |
| Users | 50–100 |
| Shopkeeper profiles | 50–200 |
| Delivery profiles | 10–30 |
| Roles and permissions | 5–15 roles; 30–100 permissions |
| Products | 500–1,000 |
| Categories | 20–50 |
| Brands | 50–150 |
| Manufacturers | 30–100 |
| Suppliers | 50–100 |
| Product prices and schemes | 200–1,000 each |
| Stock batches | 500–1,000 |
| Warehouse inventory | 500–1,000 |
| Stock movements | 1,000 |
| Purchase orders | 50–200 |
| Goods receipts | 50–200 |
| Orders | 200–1,000 |
| Order items | 500–1,000 |
| Invoices | 200–1,000 |
| Payments | 100–500 |
| Delivery challans | 100–500 |
| Delivery assignments | 100–500 |
| Delivery events and POD | 100–500 |
| Returns and credit notes | 50–200 |
| Ledger entries | 500–1,000 |
| Notifications | 100–500 |
| Audit logs | 500–1,000 |

These are **demo-data targets**, not real business volumes or existing database counts. Keep sensitive fields synthetic: never use real passwords, real drug-license numbers, real customer phone numbers, or real bank references.

## 4. Google Stitch master prompt pack

Use these prompts sequentially in the **same Pharmacy Fantasy Stitch project**. The first prompts establish the database structure and relationship visualizations. The remaining prompts generate screens by domain.

<WritingBlock id="84621" variant="document"># PHARMACY FANTASY — DATABASE & DATA-DRIVEN SCREEN DESIGN PROMPTS

## GLOBAL INSTRUCTION

You are designing the complete Pharmacy Fantasy B2B pharmaceutical wholesale platform.

Use the existing Pharmacy Fantasy Stitch project. Preserve the approved five-role architecture:

1. SUPER_ADMIN
2. ADMIN (Operations Admin)
3. WAREHOUSE
4. DELIVERY
5. SHOPKEEPER

The product includes a public website, Super Admin web application, Operations Admin web application, Warehouse web application, Shopkeeper mobile-first PWA, and Delivery Android application.

Use PostgreSQL relational database concepts. Every screen must be connected conceptually to the correct database tables, fields, primary keys, foreign keys, relationships, role permissions, and business workflows.

Use realistic synthetic Indian pharmaceutical wholesale data, INR currency, GST fields, West Bengal addresses, realistic medicine names, batches, expiry dates, manufacturers, suppliers and chemist accounts.

Never use real personal data, real credentials, or real financial identifiers.

Do not invent a new role or supplier login portal. Suppliers are managed internally by Admin and Warehouse.

---

## PROMPT 01 — DATABASE MASTER CATALOGUE

Create a complete Pharmacy Fantasy Database Catalogue section.

Design a professional database management interface showing:

- Total database tables.
- Tables grouped by domain.
- Primary keys and foreign keys.
- Columns, data types, nullability and default values.
- Unique constraints.
- Indexes.
- Relationship counts.
- Record counts.
- Last updated time.
- Table owner/domain.
- Whether the table is documented, proposed, or future scope.

Create domain groups:

1. Identity and access management.
2. Organizations and warehouses.
3. Chemist registration and verification.
4. Product catalogue.
5. Suppliers and procurement.
6. Inventory and batch management.
7. Orders and fulfillment.
8. Invoices and challans.
9. Delivery and tracking.
10. Payments and financial ledger.
11. Returns and credit notes.
12. Notifications.
13. Audit and system configuration.

Provide a database table directory with search, filters, pagination, table detail drawer and schema detail page.

Show a clear status distinction:
- Documented baseline.
- Proposed V1 extension.
- Future enhancement.

Do not claim a proposed table already exists in the production database.

## PROMPT 02 — DATABASE RELATIONSHIP EXPLORER

Create an interactive database relationship explorer.

Design:
- Central relationship canvas.
- Tables represented as connected nodes.
- Foreign-key connections.
- One-to-one, one-to-many and many-to-many indicators.
- Zoom, pan and search.
- Domain filters.
- Show all relationships.
- Highlight selected table and its connected tables.
- Display parent and child tables.
- Display relationship cardinality.
- Display foreign-key column names.
- Display referenced primary-key columns.

Create selectable views:
1. Full database ERD.
2. Identity and access ERD.
3. Product and inventory ERD.
4. Procurement ERD.
5. Order and fulfillment ERD.
6. Delivery ERD.
7. Finance and ledger ERD.
8. Returns and credit-note ERD.

When a table is selected, open a right-side detail panel showing its columns, indexes, record count, dependencies and related screens.

Make the graph visually readable even when many tables are connected.

## PROMPT 03 — TABLE DETAIL AND DATA EXPLORER

Create a reusable table detail screen.

Required tabs:
- Overview.
- Columns.
- Data rows.
- Relationships.
- Indexes and constraints.
- API usage.
- Connected screens.
- Change history.

Data grid:
- Row selection.
- Search.
- Column filters.
- Sort.
- Pagination.
- Column visibility.
- Density control.
- Export CSV.
- Import CSV.
- JSON row preview.
- Create record.
- Edit record.
- View record.
- Relationship navigation.

Include:
- Primary key badge.
- Foreign key link.
- Null value representation.
- Enum/status labels.
- Date and timestamp formatting.
- Decimal precision.
- Record validation errors.
- Loading, empty and failure states.

Create realistic sample records, with 50–1,000 rows per selected table depending on its domain and appropriate data volume.

Do not display all records on one page. Use server-style pagination.

## PROMPT 04 — BULK SAMPLE DATA GENERATOR

Create a database seed-data management screen.

Allow the administrator to choose:
- Database domain.
- Table.
- Number of sample records.
- Data scenario.
- Relationship generation.
- Import preview.
- Validation.
- Seed execution preview.
- Reset demo data.

Record-count options:
50, 100, 250, 500 and 1,000.

Generate realistic linked records, not unrelated random rows.

Examples:
- Every order references an existing shopkeeper.
- Every order item references a valid product.
- Every batch references a valid product and warehouse.
- Every invoice references its order.
- Every payment references the correct account and allocation.
- Every challan references its order.
- Every delivery assignment references a valid delivery user.
- Every POD references a real delivery assignment.
- Every return references its original challan or invoice.

Show:
- Planned insert count.
- Existing parent records.
- Missing foreign keys.
- Duplicate records.
- Validation errors.
- Import summary.
- Rollback preview.

Use synthetic data only. Never expose credentials or real customer information.

## PROMPT 05 — IDENTITY, USERS AND PERMISSIONS SCREENS

Create database-driven screens for:

Tables:
users, roles, permissions, role_permissions, user_sessions, shopkeeper_profiles, delivery_profiles, shopkeeper_documents, shopkeeper_verifications, shopkeeper_addresses, shopkeeper_credit_reviews, warehouse_users.

Screens:
- User directory.
- User detail.
- Create user.
- Role directory.
- Permission matrix.
- Role-permission mapping.
- Session management.
- Shopkeeper directory.
- Shopkeeper profile.
- Document verification.
- Verification history.
- Credit review.
- Delivery profile.
- Warehouse staff assignment.

Include role-based access and activity history.

Super Admin can govern all roles.
Operations Admin cannot create or assign Super Admin.
Warehouse, Delivery and Shopkeeper cannot manage user roles.

## PROMPT 06 — ORGANIZATIONS AND WAREHOUSE SCREENS

Create screens for:

Tables:
organizations, branches, warehouses, warehouse_users, warehouse_settings.

Screens:
- Organization directory.
- Organization details.
- Branch directory.
- Branch details.
- Warehouse directory.
- Warehouse details.
- Warehouse staff assignment.
- Active warehouse selector.
- Warehouse operating settings.
- Warehouse performance dashboard.

Show warehouse addresses, operating status, staff, stock value, stock quantities, active batches, pending orders and transfer activity.

Enforce warehouse data scope in every relevant view.

## PROMPT 07 — PRODUCT CATALOGUE SCREENS

Create screens for:

Tables:
products, categories, brands, manufacturers, product_prices, product_schemes.

Screens:
- Product directory.
- Product details.
- Product creation and editing.
- Category directory.
- Brand directory.
- Manufacturer directory.
- Price management.
- Trade discount management.
- Scheme management.
- Product import.
- Product history.

Display:
- Medicine name.
- Composition.
- Strength.
- Dosage form.
- Pack size.
- Manufacturer.
- Brand.
- HSN.
- MRP.
- Trade rate.
- Discounts.
- GST.
- Availability.

Use synthetic Indian medicine catalogue records.

Public visitors must not see confidential trade prices or exact warehouse stock.

## PROMPT 08 — SUPPLIER AND PROCUREMENT SCREENS

Create screens for:

Tables:
suppliers, purchase_orders, purchase_order_items, supplier_invoices, supplier_invoice_items, goods_receipts, goods_receipt_items.

Screens:
- Supplier directory.
- Supplier profile.
- Supplier purchase history.
- Purchase order directory.
- Create purchase order.
- Purchase order details.
- Supplier invoice register.
- Invoice matching.
- Goods receiving.
- Goods receipt details.
- Purchase discrepancy review.

Supplier accounts are internal records. Do not create a supplier login portal.

Show ordered quantities, received quantities, damaged quantities, invoice values, batch details and outstanding discrepancies.

## PROMPT 09 — INVENTORY AND BATCH SCREENS

Create screens for:

Tables:
warehouse_inventory, stock_batches, stock_movements, stock_adjustments, stock_transfers, stock_transfer_items, stock_reservations, stock_audits.

Screens:
- Inventory overview.
- Warehouse stock.
- Batch register.
- Batch detail.
- FEFO allocation view.
- Expiry monitoring.
- Near-expiry products.
- Expired stock.
- Low-stock products.
- Damaged stock.
- Stock movement history.
- Stock adjustment.
- Stock audit.
- Transfer directory.
- Transfer detail.
- Transfer dispatch.
- Transfer receiving.
- Transfer discrepancy.

Show product, batch, warehouse, received quantity, available quantity, reserved quantity, sold quantity, expiry and purchase rate.

Preserve full stock movement history. Never represent stock as an unexplained editable number.

## PROMPT 10 — ORDER AND FULFILLMENT SCREENS

Create screens for:

Tables:
orders, order_items, order_status_history, order_allocations, order_item_batches.

Screens:
- Order dashboard.
- Order directory.
- Order details.
- Order item detail.
- New order.
- Order approval.
- Warehouse allocation.
- Picking queue.
- Picking detail.
- Batch allocation.
- Packing.
- Packed orders.
- Order cancellation.
- Order history.

Show the complete workflow:

PLACED → CONFIRMED → PICKING → PACKED → DISPATCHED → DELIVERED.

Include cancellation and exception states.

Validate stock and approved retailer credit before confirmation.

Use FEFO batch selection. Display shelf-life warnings for batches with less than 60 days remaining.

## PROMPT 11 — INVOICES, CHALLANS AND RETURNS

Create screens for:

Tables:
invoices, delivery_challans, challan_items, challan_returns, challan_return_items, invoice_returns, invoice_return_items, credit_notes, credit_note_items, return_inspections.

Screens:
- Invoice directory.
- Invoice detail.
- Invoice PDF preview.
- Challan directory.
- Challan detail.
- Challan creation.
- Challan return register.
- Challan return inspection.
- Invoice return register.
- Credit note detail.
- Return approval.
- Restock or quarantine decision.

Clearly distinguish:
- Pre-invoice challan return.
- Post-invoice sales return.
- Credit note.
- Restock.
- Quarantine.
- Scrap.

Use GST calculations and show Rate, MRP, DIS1%, DIS2%, SGST and CGST where applicable.

## PROMPT 12 — DELIVERY AND MOBILE APP SCREENS

Create screens for:

Tables:
delivery_assignments, delivery_trips, delivery_stops, delivery_events, proof_of_deliveries, delivery_collections, delivery_profiles.

Web screens:
- Delivery overview.
- Assignment directory.
- Assignment details.
- Trip monitor.
- Route tracking.
- Failed delivery management.
- Delivery history.

Android screens:
- Delivery dashboard.
- Assigned trips.
- Trip details.
- Pickup confirmation.
- Navigation.
- Stop details.
- Recipient verification.
- Signature capture.
- Proof of delivery.
- Payment collection.
- Failed delivery.
- Return handover.
- Offline synchronization.

Require a valid POD before marking a delivery complete.

Support offline capture of previously synchronized assignments and queued event synchronization.

## PROMPT 13 — PAYMENTS AND FINANCIAL LEDGER

Create screens for:

Tables:
payments, payment_allocations, advance_payments, ledger_entries, refunds, credit_notes, credit_note_items, shopkeeper_credit_reviews.

Screens:
- Financial dashboard.
- Payment register.
- Payment details.
- Payment allocation.
- Advance receipt register.
- Advance receipt detail.
- Retailer ledger.
- Retailer statement.
- Credit management.
- Credit review.
- Refund register.
- Reconciliation.
- Collection settlement.

Show debit, credit, opening balance, closing balance, invoice references, payment references and allocation history.

Never overwrite historical financial transactions.

Use immutable transaction history and auditable reversals.

## PROMPT 14 — NOTIFICATIONS, AUDIT AND SYSTEM CONFIGURATION

Create screens for:

Tables:
notifications, notification_preferences, audit_logs, document_files, system_settings.

Screens:
- Notification center.
- Notification details.
- Notification preferences.
- Audit log explorer.
- Record change history.
- Document library.
- System settings.
- Security events.

Every important operation should have a traceable actor, timestamp, affected record and action.

## PROMPT 15 — COMPLETE DATABASE-TO-SCREEN MAPPING

Create a master mapping interface connecting every database table to:

- Application domain.
- User role.
- Route.
- Screen.
- Screen component.
- GraphQL query.
- GraphQL mutation.
- Primary key.
- Foreign keys.
- Parent table.
- Child table.
- CRUD permissions.
- Bulk import/export capability.

For every table, show:
- Screens that read it.
- Screens that create it.
- Screens that update it.
- Screens that approve it.
- Screens that reference it.

Highlight missing mappings.

A table must not be considered complete until its ownership, relationships, screen usage and permissions have been documented.

## PROMPT 16 — CROSS-ROLE WORKFLOW CONNECTION

Connect the five role workspaces using consistent database relationships.

Workflow A:
Shopkeeper registration → document submission → Admin verification → credit review → approved catalogue access.

Workflow B:
Supplier purchase → purchase order → goods receipt → batch creation → warehouse inventory.

Workflow C:
Shopkeeper order → order validation → warehouse allocation → FEFO picking → packing → invoice/challan → delivery assignment → POD → payment → ledger.

Workflow D:
Challan return → warehouse inspection → inventory decision.

Workflow E:
Invoice return → credit note → GST reversal → retailer ledger adjustment.

Workflow F:
Warehouse transfer → source dispatch → destination receipt → discrepancy resolution.

Show the same record consistently in each authorized role workspace.

## PROMPT 17 — GLOBAL TABLE DESIGN SYSTEM

Create reusable table components for all database-driven screens.

Components:
- Data table.
- Compact table.
- Mobile record cards.
- Filter bar.
- Saved views.
- Column chooser.
- Bulk selection toolbar.
- Pagination.
- Table footer.
- Row actions.
- Detail drawer.
- Relationship panel.
- Activity timeline.
- Import preview.
- Export dialog.
- Confirmation dialog.
- Validation panel.

Support:
- 50, 100, 250, 500 and 1,000 sample records.
- Server-side pagination.
- Search and filters.
- Sorting.
- Bulk selection.
- CSV export.
- Responsive layouts.
- Keyboard accessibility.
- English and Bengali labels.

Do not render 1,000 records as one enormous unpaginated page.

## PROMPT 18 — DATA QUALITY AND RELATIONSHIP VALIDATION

Create a database data-quality dashboard.

Check:
- Missing foreign keys.
- Orphan records.
- Duplicate unique identifiers.
- Missing mandatory values.
- Invalid statuses.
- Invalid date ranges.
- Negative inventory.
- Batch expiry inconsistencies.
- Unallocated payments.
- Invoice-order mismatches.
- Challan-order mismatches.
- Delivery assignments without valid orders.
- Returns without original documents.
- Ledger reconciliation errors.

Display severity, affected table, affected record, reason and recommended correction.

Do not automatically modify financial or inventory data without an authorized workflow.

## PROMPT 19 — FINAL SCREEN AND ROUTE AUDIT

Audit the complete Pharmacy Fantasy Stitch project.

Check:
- Every approved route exists.
- Every database table is mapped to its relevant screens.
- Every table has a data list and detail view where applicable.
- Every relationship has a visible navigation path.
- Every role sees only permitted records and actions.
- Every form has validation.
- Every button has an intended action.
- Every table has pagination and empty/loading/error states.
- Every workflow has connected screens.
- Web and Android layouts are consistent.
- Sample data is relationally valid.
- No supplier portal or unauthorized role has been added.

Create a final coverage report:
1. Total database tables.
2. Documented baseline tables.
3. Proposed V1 tables.
4. Future tables.
5. Total generated screens.
6. Routes covered.
7. Tables with complete screen mapping.
8. Tables with sample records.
9. Missing relationships.
10. Missing permissions.
11. Unresolved design issues.

Do not mark incomplete items as complete.

## PROMPT 20 — BATCH CONTINUATION

Continue generating the next domain without redesigning the existing project.

Preserve:
- Existing design system.
- Navigation.
- Typography.
- Color tokens.
- Table components.
- Drawer and modal patterns.
- Data terminology.
- Route naming.
- Database relationships.
- Role permissions.

Do not create duplicate screens. Update the screen inventory and table-to-screen mapping after every batch.</WritingBlock>

---

## 5. Sample data examples

Use these as the visual data style in Stitch. They are synthetic examples, not real stock or customer records.

**`products`**

| id | name | composition | pack_size | MRP | category |
|---|---|---|---|---:|---|
| PRD-0001 | AZITHRAL 500 | Azithromycin 500mg | 3 Tablets | ₹119.00 | Antibiotics |
| PRD-0002 | DOLO 650 | Paracetamol 650mg | 15 Tablets | ₹30.00 | Analgesics |
| PRD-0003 | PANTOCID 40 | Pantoprazole 40mg | 15 Tablets | ₹175.00 | Gastro |
| PRD-0004 | CETRIZINE 10 | Cetirizine 10mg | 10 Tablets | ₹22.00 | Allergy |
| PRD-0005 | ORS POWDER | Oral Rehydration Salts | 1 Sachet | ₹21.00 | Nutrition |

**`stock_batches`**

| id | product_id | warehouse_id | batch_number | expiry_date | available_qty |
|---|---|---|---|---|---:|
| BAT-0001 | PRD-0001 | WH-001 | AZ24001 | 2027-08-31 | 120 |
| BAT-0002 | PRD-0001 | WH-001 | AZ24002 | 2027-11-30 | 250 |
| BAT-0003 | PRD-0002 | WH-001 | DL24012 | 2027-04-30 | 500 |
| BAT-0004 | PRD-0003 | WH-002 | PT24009 | 2027-09-30 | 180 |
| BAT-0005 | PRD-0004 | WH-002 | CT24021 | 2027-03-31 | 75 |

**`orders`**

| order_number | shopkeeper_id | status | total_amount | placed_at |
|---|---|---|---:|---|
| ORD-20261218-0001 | USR-0051 | PLACED | ₹2,450.00 | 2026-12-18 |
| ORD-20261218-0002 | USR-0052 | CONFIRMED | ₹4,820.00 | 2026-12-18 |
| ORD-20261218-0003 | USR-0053 | PICKING | ₹1,850.00 | 2026-12-18 |
| ORD-20261218-0004 | USR-0054 | PACKED | ₹3,240.00 | 2026-12-18 |
| ORD-20261218-0005 | USR-0055 | DISPATCHED | ₹5,120.00 | 2026-12-18 |

**`delivery_assignments`**

| id | order_id | delivery_boy_id | status |
|---|---|---|---|
| DLV-0001 | ORD-20261218-0005 | USR-0201 | IN_TRANSIT |
| DLV-0002 | ORD-20261218-0004 | USR-0202 | ASSIGNED |
| DLV-0003 | ORD-20261218-0003 | USR-0203 | PICKED_UP |

Use matching IDs across related tables. For example, selecting `ORD-20261218-0005` should reveal the actual order items, invoice, challan, allocated batches, delivery assignment, delivery events and payment records.

## 6. Database and screen completion checklist

**Implementation tracking**

### /

## 7. Important implementation decision

The Stitch screens are a design prototype. A table displayed in Stitch does not automatically create a PostgreSQL table, seed records, connect a GraphQL resolver, or enforce permissions. The engineering implementation must separately deliver:

- PostgreSQL migrations and SQLAlchemy models.
- Synthetic seed-data scripts with foreign-key-safe insertion order.
- Strawberry GraphQL queries and mutations.
- Server-side pagination and filtering.
- RBAC and warehouse-level authorization.
- Tests for database integrity and cross-role workflows.

The original backend documentation already establishes FastAPI, Strawberry GraphQL, SQLAlchemy async and service-layer responsibilities, while the database roadmap includes indexing, partitioning and retention considerations. <FileCite ref_id="turn15file3" /> <FileCite ref_id="turn15file8" />

**My recommendation:** complete Prompts 01–04 first. They establish the database catalogue, relationship explorer, table detail pattern and bulk data design. Then generate Prompts 05–14 by domain, and finish with Prompts 15–20 to connect and audit all screens. This prevents hundreds of attractive but disconnected screens from being created.

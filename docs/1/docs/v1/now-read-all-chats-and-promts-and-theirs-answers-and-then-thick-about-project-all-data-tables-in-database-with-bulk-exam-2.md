# Pharmacy Fantasy — Master Google Stitch Prompt Pack: Database + APIs + Screens + Routes

This version extends the previous database prompt pack by adding a complete **API-to-table-to-screen-to-route architecture**. The goal is not simply to create database tables and attractive data grids. It is to make every screen traceable to the API operations that supply or change its data, the database tables behind those operations, and the role allowed to use them.

I checked the project documentation again. The current API contract uses **FastAPI + Strawberry GraphQL**, with `POST /graphql` and Bearer-token authentication. It documents authentication, user management, product and batch queries, purchase entry, order placement and fulfillment, challans, returns, advance payments, and delivery/POD operations. <FileCite ref_id="turn17file3" />

There is an important distinction to preserve in Stitch:

- **Documented API:** explicitly present in `API.md`.
- **Planned API:** required by the agreed product but not fully specified in the current API contract.
- **Future API:** subscriptions, live GPS streaming, Tally export and other roadmap integrations.

Do not show planned or future operations as already implemented.

## 1. Master API architecture

**Web applications + Android Delivery App**
Public website · Super Admin · Admin · Warehouse · Shopkeeper PWA · Delivery Android

**Apollo Client / GraphQL API Explorer**
Queries · Mutations · Subscriptions · Auth headers · Variables

**FastAPI + Strawberry GraphQL**
Resolvers · RBAC · Validation · Services · DataLoaders

**SQLAlchemy Async + PostgreSQL**
Tables · Relationships · Transactions · Indexes · Migrations

**Redis + Background Workers + File Storage**
Caching · Notifications · Realtime events · PDFs · POD files · Imports

The API contract currently documents the GraphQL endpoint, not a fully specified REST endpoint for every domain. Keep GraphQL as the primary interface. Show REST routes such as health checks, file uploads or exports only when identified as existing or explicitly marked proposed.

## 2. API catalogue: documented operations

These operation names should be represented exactly as documented in the API reference.

| Domain | GraphQL operations | Main tables |
|---|---|---|
| Authentication | `me`, `login`, `register` | `users`, `shopkeeper_profiles`, `delivery_profiles` |
| User management | `users`, `createUser`, `assignUserRole` | `users` |
| Product catalogue | `products`, `createProduct` | `products` |
| Inventory | `stockBatches`, `recordPurchaseEntry` | `stock_batches`, purchase-related entities |
| Orders | `orders`, `placeOrder`, `confirmOrder`, `updateOrderStatus` | `orders`, `order_items`, `stock_batches` |
| Dashboard | `dashboardStats` | orders, stock, finance and related entities |
| Challans | `createDeliveryChallan` | `delivery_challans`, `challan_items` |
| Challan returns | `createChallanReturn` | `challan_returns`, `challan_return_items` |
| Invoice returns | `createInvoiceReturn` | `invoice_returns`, `invoice_return_items` |
| Advance payments | `recordAdvancePayment` | `advance_payments`, shopkeeper account records |
| Delivery | `myDeliveries`, `assignDelivery` | `delivery_assignments`, `users`, `orders` |
| POD/status | `updateDeliveryStatus` | `delivery_assignments` and POD data |

**Important API contract gaps to show visibly in the design:**

- The current API document does not provide a complete invoice query and invoice creation contract.
- It does not yet document full payment allocation, retailer ledger, warehouse transfer, supplier directory, credit review, notification management, audit-log, or multi-warehouse API operations.
- `uploadProofOfDelivery` is named in the documentation heading, but the shown example combines status and proof-image data in `updateDeliveryStatus`. Do not invent a second implemented mutation.
- The current documented order API does not fully specify every line-item, allocation and picking query.

These must appear in an API coverage dashboard as missing or planned operations, not falsely completed APIs. <FileCite ref_id="turn17file3" /> <FileCite ref_id="turn17file5" />

## 3. Master Stitch prompts

Copy each prompt into the existing Google Stitch Pharmacy Fantasy project. Run them in order, preserving the same design system and existing screens.

<WritingBlock id="95101" variant="document"># PHARMACY FANTASY — DATABASE, API AND SCREEN IMPLEMENTATION MASTER PROMPTS

## GLOBAL PROJECT RULES

You are extending the existing Pharmacy Fantasy Google Stitch project.

Do not create a new project. Do not discard existing screens or design decisions.

### Product architecture

Five roles:
1. SUPER_ADMIN
2. ADMIN
3. WAREHOUSE
4. DELIVERY
5. SHOPKEEPER

Application surfaces:
- Public website.
- Super Admin web.
- Operations Admin web.
- Warehouse web.
- Shopkeeper mobile-first PWA.
- Delivery native Android app.

### Technology context

- Frontend: Next.js, TypeScript, Apollo Client.
- Backend: FastAPI, Strawberry GraphQL.
- Database: PostgreSQL.
- ORM: SQLAlchemy Async.
- Cache and messaging: Redis.
- API endpoint documented: POST /graphql.
- Authentication: Bearer access token.
- Primary API style: GraphQL.

### Critical design rules

1. Every table must map to its API operations and screens.
2. Every API operation must map to its underlying tables and screens.
3. Every screen must map to a route and authorized role.
4. Every data-changing action must show the mutation it invokes.
5. Every table must have a sample data explorer.
6. Every important relationship must be navigable.
7. Every API must have a status: DOCUMENTED, PROPOSED, FUTURE, or MISSING.
8. Never show a proposed API as implemented.
9. Never invent an implemented API response.
10. Do not create a supplier login role or supplier portal.
11. Do not expose passwords, password hashes, JWT secrets, private tokens, or real personal data.
12. Use synthetic Indian pharmaceutical demo data and INR.
13. Preserve existing route names wherever they have already been approved.
14. Use server-side pagination for large datasets.
15. Apply role and warehouse scope to all protected data.

---

# PHASE 1 — MASTER ARCHITECTURE

## PROMPT 01 — MASTER SYSTEM ARCHITECTURE

Create the complete Pharmacy Fantasy system architecture page.

Show the relationship between:

- Public website.
- Super Admin.
- Operations Admin.
- Warehouse.
- Shopkeeper PWA.
- Delivery Android.
- Apollo Client.
- GraphQL API.
- FastAPI.
- Strawberry resolvers.
- Service layer.
- SQLAlchemy models.
- PostgreSQL.
- Redis.
- Background workers.
- File storage.
- PDF generation.
- Notifications.

Create a system architecture diagram with connected layers.

For every application surface, show:
- Route namespace.
- Authorized role.
- API client.
- Main API domains.
- Main database domains.
- Data access boundary.

Add separate views for frontend, backend, database and infrastructure.

## PROMPT 02 — MASTER DATABASE CATALOGUE

Create a database catalogue with every documented and proposed database table.

Group tables into:

1. Identity and authentication.
2. Role and permissions.
3. Organization and branches.
4. Warehouse management.
5. Chemist registration and verification.
6. Product catalogue.
7. Suppliers and procurement.
8. Inventory and batches.
9. Orders and fulfillment.
10. Challans and invoices.
11. Delivery and tracking.
12. Payments and financial ledger.
13. Returns and credit notes.
14. Notifications.
15. Audit and configuration.

For every table show:
- Table name.
- Domain.
- Description.
- Primary key.
- Foreign keys.
- Important columns.
- Data types.
- Constraints.
- Indexes.
- Relationships.
- Estimated sample rows.
- Owning role.
- API operations.
- Connected routes.
- Connected screens.
- Implementation status.

Status options:
DOCUMENTED, PROPOSED, FUTURE, MISSING.

The documented database schema is the baseline. Proposed additions must remain visibly separate until approved.

## PROMPT 03 — COMPLETE ERD AND RELATIONSHIP GRAPH

Create a full interactive ERD screen.

Include:
- Table nodes.
- Primary-key indicators.
- Foreign-key indicators.
- Relationship cardinality.
- One-to-one connections.
- One-to-many connections.
- Many-to-many connections.
- Parent and child tables.
- Relationship direction.
- Domain colors.
- Search.
- Zoom.
- Pan.
- Highlight connected tables.
- Isolate selected domain.
- Show table dependencies.

Create separate diagrams for:
- Identity.
- User access.
- Product catalogue.
- Procurement.
- Inventory.
- Orders.
- Warehouse fulfillment.
- Challans and invoices.
- Delivery.
- Finance.
- Returns.
- Notifications and audit.

When a user selects a table, open a right-side panel with:
- Columns.
- PK and FK.
- Related tables.
- API operations.
- Connected screens.
- Routes.
- Record counts.

## PROMPT 04 — TABLE DETAIL AND DATA EXPLORER

Create a reusable detail page for every database table.

Required tabs:

1. Overview.
2. Columns.
3. Data rows.
4. Relationships.
5. API operations.
6. Connected screens.
7. Constraints and indexes.
8. Audit history.

Data explorer features:
- Search.
- Filters.
- Sorting.
- Pagination.
- Column visibility.
- Column resizing.
- Row selection.
- Bulk selection.
- Row detail drawer.
- JSON preview.
- Create record.
- Edit record.
- Export CSV.
- Import CSV.
- Import validation.
- Relationship navigation.

Sample row count choices:
50, 100, 250, 500, 1,000.

Use realistic synthetic records. Do not display 1,000 records in one unpaginated grid.

## PROMPT 05 — BULK SEED DATA MANAGER

Create a seed-data management screen.

Allow users with the appropriate administrative permission to select:
- Database domain.
- Table.
- Sample data scenario.
- Row count.
- Related table generation.
- Existing dataset.
- Duplicate handling.
- Preview.
- Validation.
- Import.
- Rollback preview.

Generate relationally valid data.

Examples:
- Every order references an existing chemist.
- Every order item references an existing product.
- Every stock batch references a product and warehouse.
- Every invoice references an existing order.
- Every challan references an existing order.
- Every payment references the correct account.
- Every delivery assignment references an existing courier.
- Every POD references an existing delivery assignment.
- Every return references its original invoice or challan.
- Every stock movement references its source and destination context.

Show planned rows, existing parent rows, foreign-key errors, duplicates, invalid data and import result.

Use synthetic records only.

---

# PHASE 2 — API MANAGEMENT AND EXPLORER

## PROMPT 06 — MASTER API CATALOGUE

Create a complete API directory.

Group operations by domain:

- Authentication.
- Users.
- Roles and permissions.
- Organizations.
- Warehouses.
- Shopkeepers.
- Verification.
- Products.
- Categories and brands.
- Suppliers.
- Procurement.
- Inventory.
- Stock batches.
- Transfers.
- Orders.
- Picking and packing.
- Invoices.
- Challans.
- Returns.
- Credit notes.
- Payments.
- Ledger.
- Delivery.
- POD.
- Notifications.
- Reports.
- Audit logs.
- Settings.

For each API show:
- Operation name.
- GraphQL type: Query, Mutation or Subscription.
- Description.
- Endpoint.
- Authentication required.
- Authorized roles.
- Input fields.
- Output fields.
- Tables read.
- Tables written.
- Related routes.
- Related screens.
- Error states.
- Status: DOCUMENTED, PROPOSED, FUTURE, MISSING.

The existing API.md operations must retain their exact names and meanings.

Do not invent implementation status.

## PROMPT 07 — GRAPHQL API EXPLORER

Create an enterprise GraphQL API explorer screen.

Layout:
- Left sidebar: API domains and operation list.
- Center: GraphQL query/mutation editor.
- Right panel: variables, headers and response preview.
- Bottom panel: errors, execution history and timing.

Features:
- Search operations.
- Filter Query, Mutation, Subscription.
- Open operation detail.
- View input schema.
- View return schema.
- View example query.
- View variables.
- View authorization requirements.
- View related database tables.
- View connected application screens.
- View implementation status.

Show the configured endpoint as POST /graphql.

Use a demo mode. Do not claim an API was actually executed or connected to a live backend.

## PROMPT 08 — API DETAIL SCREEN

Create a detail page for every API operation.

Show:

- Operation name.
- Domain.
- Operation type.
- Endpoint.
- Description.
- Authentication.
- Required role.
- Input schema.
- Output schema.
- Example GraphQL document.
- Example variables.
- Example response.
- Error response examples.
- Tables read.
- Tables modified.
- Related services.
- Related routes.
- Connected UI components.
- Implementation status.
- Test status.

Provide tabs:
Overview, Schema, Request, Response, Database Mapping, Screens, Permissions, Tests, History.

## PROMPT 09 — API REQUEST AND RESPONSE LIBRARY

Create an API request library.

Include:
- Saved example operations.
- Example GraphQL variables.
- Example response JSON.
- Auth header preview with masked token.
- Error examples.
- Pagination examples.
- Search examples.
- Filter examples.
- Role access examples.

Show only safe synthetic examples.

Do not expose live tokens or secrets.

## PROMPT 10 — API COVERAGE AND GAP ANALYSIS

Create an API coverage dashboard.

Measure:
- Total documented operations.
- Proposed operations.
- Future operations.
- Missing operations.
- Queries.
- Mutations.
- Subscriptions.
- Tables without API mappings.
- Screens without API mappings.
- APIs without screens.
- APIs without role rules.
- APIs without test cases.

Create a missing API queue with:
- Domain.
- Operation needed.
- Tables affected.
- Screens affected.
- Required roles.
- Priority.
- Implementation status.

Do not mark proposed operations as complete.

## PROMPT 11 — API PERMISSION MATRIX

Create an API authorization matrix for all five roles.

For every operation show:
- Super Admin.
- Operations Admin.
- Warehouse.
- Delivery.
- Shopkeeper.

Permissions:
- READ.
- CREATE.
- UPDATE.
- APPROVE.
- DELETE.
- EXPORT.

Add warehouse-level and owner-level record scope.

Show denied operations clearly.

The Operations Admin cannot create or promote Super Admin.

The Shopkeeper can only access their own orders, invoices, payments and ledger.

The Delivery user can only access assigned deliveries and required delivery information.

The Warehouse user is scoped to assigned warehouse(s).

---

# PHASE 3 — TABLE TO API TO SCREEN MAPPING

## PROMPT 12 — COMPLETE TABLE/API/SCREEN MATRIX

Create a master relational mapping interface.

For each database table show:

TABLE → API QUERY → API MUTATION → SERVICE → ROUTE → SCREEN → ROLE.

Include:
- Table name.
- Primary key.
- Foreign keys.
- Read APIs.
- Create APIs.
- Update APIs.
- Approval APIs.
- Related services.
- Connected routes.
- Connected screens.
- Authorized roles.
- Data scope.

Provide filters by:
- Table.
- API operation.
- Route.
- Screen.
- Role.
- Domain.
- Implementation status.

Create a visual relationship matrix and searchable data grid.

## PROMPT 13 — API TO DATABASE TRACEABILITY

Create an API-to-database traceability page.

For each API operation show:
- Which tables it reads.
- Which tables it writes.
- Which columns it uses.
- Which foreign keys it relies on.
- Which service handles the business logic.
- Which validations are required.
- Which screens invoke it.

For each table show all operations that read or modify it.

For each mutation, show the expected transaction boundary.

Highlight:
- Tables with no read API.
- Tables with no write API.
- APIs that reference undefined tables.
- APIs with incomplete schemas.
- Missing validation.
- Missing authorization.

## PROMPT 14 — SCREEN TO API TRACEABILITY

Create a screen-to-API mapping dashboard.

For every screen show:
- Route.
- Application surface.
- Role.
- Main components.
- Query operations.
- Mutation operations.
- Subscription operations if available.
- Loading state.
- Empty state.
- Error state.
- Success state.
- Data tables.
- Required permissions.

When a screen is selected, show all APIs it needs.

When an API is selected, show all screens that call it.

Do not create screens with fake unconnected buttons.

## PROMPT 15 — ROUTE TO API REGISTRY

Create a route registry for the whole application.

Group routes into:
- Public website.
- Super Admin.
- Operations Admin.
- Warehouse.
- Shopkeeper.
- Delivery Android.
- Shared account and notification routes.

For every route show:
- Route path.
- Screen title.
- Role.
- Layout.
- APIs.
- Tables.
- Permissions.
- Navigation parent.
- Child routes.
- Direct-link behavior.
- Mobile support.
- Status.

Highlight orphan routes, duplicate routes and screens with no API mapping.

Preserve the previously approved Pharmacy Fantasy route structure.

---

# PHASE 4 — DOMAIN SCREEN GENERATION

## PROMPT 16 — IDENTITY AND ACCESS DOMAIN

Generate all database-driven screens for:

users, roles, permissions, role_permissions, user_sessions, shopkeeper_profiles, delivery_profiles, shopkeeper_documents, shopkeeper_verifications, shopkeeper_addresses, shopkeeper_credit_reviews, warehouse_users.

Create:
- User list.
- User detail.
- User creation.
- Role directory.
- Permission matrix.
- Session management.
- Chemist directory.
- Chemist profile.
- KYC documents.
- Verification queue.
- Verification history.
- Credit review.
- Delivery profile.
- Warehouse staff assignment.

Connect documented user operations where applicable.

Show proposed API status for missing verification and permission operations.

## PROMPT 17 — ORGANIZATION AND WAREHOUSE DOMAIN

Generate screens for:

organizations, branches, warehouses, warehouse_users, warehouse_settings.

Create:
- Organization directory.
- Organization details.
- Branch directory.
- Warehouse directory.
- Warehouse detail.
- Warehouse configuration.
- Staff assignments.
- Warehouse selector.
- Warehouse performance.

Map each screen to proposed API operations until actual contracts exist.

## PROMPT 18 — PRODUCT CATALOGUE DOMAIN

Generate screens for:

products, categories, brands, manufacturers, product_prices, product_schemes.

Create:
- Product directory.
- Product details.
- Product create/edit.
- Category directory.
- Brand directory.
- Manufacturer directory.
- Trade price management.
- Scheme management.
- Bulk product import.
- Product history.

Use documented products and createProduct operations.

Map additional tables to proposed operations where needed.

## PROMPT 19 — SUPPLIER AND PROCUREMENT DOMAIN

Generate screens for:

suppliers, purchase_orders, purchase_order_items, supplier_invoices, supplier_invoice_items, goods_receipts, goods_receipt_items.

Create:
- Supplier directory.
- Supplier detail.
- Purchase order list.
- Purchase order creation.
- Purchase order detail.
- Supplier invoice entry.
- Goods receipt.
- Goods receipt detail.
- Invoice matching.
- Purchase discrepancy.

Connect recordPurchaseEntry where applicable.

Do not create supplier login or external supplier workspace.

Clearly label the remaining procurement operations as proposed.

## PROMPT 20 — INVENTORY DOMAIN

Generate screens for:

stock_batches, warehouse_inventory, stock_movements, stock_adjustments, stock_transfers, stock_transfer_items, stock_reservations, stock_audits.

Create:
- Inventory overview.
- Warehouse stock.
- Batch register.
- Batch detail.
- Expiry monitoring.
- Low-stock list.
- Damaged inventory.
- FEFO allocation.
- Stock movements.
- Stock adjustment.
- Stock transfer.
- Stock audit.
- Transfer receiving.

Connect stockBatches and existing documented product operations.

Show missing multi-warehouse and stock-adjustment APIs as proposed.

## PROMPT 21 — ORDERS AND FULFILLMENT DOMAIN

Generate screens for:

orders, order_items, order_status_history, order_allocations, order_item_batches.

Create:
- Order directory.
- Order detail.
- Order items.
- Order queue.
- Order confirmation.
- Warehouse allocation.
- FEFO allocation.
- Picking queue.
- Picking detail.
- Packing queue.
- Packed orders.
- Cancellation.
- Order timeline.

Connect:
orders, placeOrder, confirmOrder, updateOrderStatus, dashboardStats.

Show missing item-detail, allocation-detail and order-history operations as proposed.

## PROMPT 22 — INVOICES AND CHALLANS DOMAIN

Generate screens for:

invoices, delivery_challans, challan_items, challan_returns, challan_return_items.

Create:
- Invoice register.
- Invoice detail.
- Invoice PDF preview.
- Challan register.
- Challan detail.
- Create challan.
- Challan item list.
- Challan return register.
- Challan return detail.

Connect createDeliveryChallan.

Show missing invoice query and creation operations as proposed.

## PROMPT 23 — RETURNS AND CREDIT NOTES DOMAIN

Generate screens for:

invoice_returns, invoice_return_items, credit_notes, credit_note_items, return_inspections.

Create:
- Challan return workflow.
- Invoice return workflow.
- Return detail.
- Inspection screen.
- Credit-note register.
- Credit-note detail.
- Restock decision.
- Quarantine decision.
- GST reversal preview.

Connect createChallanReturn and createInvoiceReturn.

Show any additional inspection and credit-note query operations as proposed.

## PROMPT 24 — FINANCE AND LEDGER DOMAIN

Generate screens for:

payments, payment_allocations, advance_payments, ledger_entries, refunds, credit_notes, credit_note_items.

Create:
- Payment register.
- Payment details.
- Payment allocation.
- Advance payment register.
- Advance receipt detail.
- Retailer ledger.
- Customer statement.
- Credit management.
- Refund register.
- Financial reconciliation.

Connect recordAdvancePayment.

Show missing payment, ledger, refund and reconciliation APIs as proposed.

## PROMPT 25 — DELIVERY DOMAIN

Generate screens for:

delivery_assignments, delivery_trips, delivery_stops, delivery_events, proof_of_deliveries, delivery_collections, delivery_profiles.

Create:
- Delivery dashboard.
- Assignment list.
- Assignment details.
- Trip monitor.
- Route tracking.
- Pickup confirmation.
- Recipient verification.
- Signature capture.
- POD preview.
- Delivery history.
- Failed delivery.
- Collection settlement.

Connect myDeliveries, assignDelivery and updateDeliveryStatus.

Show future live GPS subscription separately.

## PROMPT 26 — NOTIFICATIONS, AUDIT AND SETTINGS

Generate screens for:

notifications, notification_preferences, audit_logs, document_files, system_settings.

Create:
- Notification center.
- Notification detail.
- Notification preferences.
- Audit log explorer.
- Record change history.
- Document library.
- System settings.
- Security event history.

Show proposed API operations where they are not in the current contract.

---

# PHASE 5 — API-DRIVEN ROLE APPLICATIONS

## PROMPT 27 — SUPER ADMIN APPLICATION

Generate the complete Super Admin application.

Every page must show:
- Correct route.
- Correct tables.
- Query operations.
- Mutation operations.
- Role access.
- Detail navigation.
- Activity history.

Include global analytics, users, organizations, warehouses, catalogue, suppliers, inventory, orders, deliveries, finance, reports, security and system settings.

## PROMPT 28 — OPERATIONS ADMIN APPLICATION

Generate the complete Operations Admin application.

Include:
- Dashboard.
- Chemist verification.
- Credit review.
- Staff management.
- Supplier and procurement.
- Product and price management.
- Warehouse monitoring.
- Order exceptions.
- Delivery assignments.
- Payments.
- Collections.
- Reports.
- Notifications.

Do not grant Super Admin creation or promotion.

## PROMPT 29 — WAREHOUSE APPLICATION

Generate the complete Warehouse workspace.

Include:
- Warehouse dashboard.
- Procurement receiving.
- Batch register.
- FEFO inventory.
- Expiry.
- Low stock.
- Orders.
- Picking.
- Packing.
- Challans.
- Invoices.
- Returns.
- Stock transfers.
- Payments and advances where authorized.

Every list and action must map to database and API registries.

## PROMPT 30 — SHOPKEEPER PWA

Generate the complete Chemist PWA.

Include:
- Registration.
- Verification.
- Document upload.
- Dashboard.
- Catalogue.
- Search.
- Product detail.
- Trade prices.
- Schemes.
- Cart.
- Checkout.
- Orders.
- Tracking.
- Invoices.
- Payments.
- Ledger.
- Credit.
- Returns.
- Notifications.
- Support.
- Profile.

Only verified chemists can access protected trade prices and financial information.

Every customer record must be scoped to the authenticated chemist.

## PROMPT 31 — DELIVERY ANDROID APPLICATION

Generate the native Android delivery experience.

Include:
- Login.
- Dashboard.
- Assignments.
- Trip detail.
- Pickup.
- Navigation.
- Delivery stops.
- Recipient verification.
- Signature.
- POD.
- Payment collection.
- Failed delivery.
- Returns.
- History.
- Offline sync.

Use mobile-first task flows.

Only show data from authorized assignments.

Do not allow delivery completion without valid POD.

---

# PHASE 6 — REAL DATA AND SAMPLE RECORDS

## PROMPT 32 — SAMPLE DATA FOR EVERY TABLE

Generate sample data previews for every documented and approved proposed table.

Use:
- 50 rows for small reference tables.
- 100 rows for ordinary operational tables.
- 250 rows for transaction tables.
- 500 rows for high-volume operational tables.
- 1,000 rows for products, movements, orders, notifications and audit-style datasets when appropriate.

Every sample row must have:
- Valid primary key.
- Valid foreign keys.
- Correct field types.
- Valid enum values.
- Consistent timestamps.
- Realistic monetary precision.
- Correct status transitions.

Use stable synthetic IDs and deterministic references so the same linked record is consistent across screens.

## PROMPT 33 — RELATIONAL DATA SCENARIOS

Generate linked end-to-end demo scenarios.

Scenario A: Chemist onboarding.
Scenario B: Supplier purchase and goods receipt.
Scenario C: Batch inventory and expiry.
Scenario D: Chemist wholesale order.
Scenario E: FEFO batch allocation.
Scenario F: Warehouse picking and packing.
Scenario G: Invoice and delivery challan.
Scenario H: Delivery assignment and POD.
Scenario I: Payment and ledger reconciliation.
Scenario J: Challan return.
Scenario K: Invoice return and credit note.
Scenario L: Warehouse transfer.

For each scenario, show the exact linked record IDs across all tables.

Every screen opened from the scenario must display the same record values.

## PROMPT 34 — BULK DATA TABLE PREVIEW

Create an interactive table preview for all sample datasets.

Features:
- Row count.
- Pagination.
- Filters.
- Search.
- Sorting.
- Relationship links.
- JSON view.
- Row detail.
- Export preview.
- Import validation.

Show sample row IDs and foreign-key navigation.

Use realistic data, not repeated dummy rows.

---

# PHASE 7 — BUSINESS WORKFLOW API CONNECTIONS

## PROMPT 35 — CHEMIST ONBOARDING API FLOW

Connect:
registration → user profile → documents → verification → credit review → catalogue access.

Show API operations and database writes at each step.

Mark undocumented API operations as proposed.

## PROMPT 36 — PROCUREMENT TO INVENTORY API FLOW

Connect:
supplier → purchase order → supplier invoice → goods receipt → stock batch → warehouse inventory.

Show API operations, transaction boundaries, database tables and responsible roles.

Use recordPurchaseEntry where appropriate.

Mark other missing operations as proposed.

## PROMPT 37 — ORDER TO DELIVERY API FLOW

Connect:
catalogue → cart → placeOrder → credit validation → confirmOrder → FEFO allocation → picking → packing → invoice → challan → assignDelivery → pickup → POD → delivery completion.

Show the table records and API operations involved at each step.

## PROMPT 38 — RETURNS AND FINANCE API FLOW

Connect:
return request → original challan/invoice → return items → inspection → credit note → GST reversal → ledger update → refund or account credit.

Show documented and proposed API boundaries.

## PROMPT 39 — MULTI-WAREHOUSE API FLOW

Connect:
warehouse selection → warehouse inventory → order allocation → stock reservation → source dispatch → destination receipt → discrepancy resolution.

Display warehouse_id scope on all relevant screens.

Mark APIs that need to be designed as proposed.

---

# PHASE 8 — GLOBAL QUALITY AND FINAL AUDIT

## PROMPT 40 — API AND DATABASE TEST SCREENS

Create a QA interface for:
- Query tests.
- Mutation tests.
- Validation tests.
- Permission tests.
- Foreign-key tests.
- Pagination tests.
- Bulk import tests.
- FEFO tests.
- GST calculation tests.
- Payment allocation tests.
- Delivery/POD tests.
- Cross-role workflow tests.

Display:
- Test name.
- API operation.
- Tables affected.
- Test data.
- Expected result.
- Actual result placeholder.
- Pass/fail status.
- Defect reference.

Do not fabricate successful test execution.

## PROMPT 41 — API ERROR AND STATE LIBRARY

Create reusable UI states for:
- Unauthorized.
- Forbidden.
- Record not found.
- Invalid input.
- Duplicate record.
- Foreign-key violation.
- Insufficient stock.
- Credit limit exceeded.
- Expired batch.
- Concurrent stock reservation conflict.
- Payment failure.
- Delivery/POD validation failure.
- Network timeout.
- Offline mode.
- Rate limit.
- Internal server error.

Map each state to affected API operations and screens.

## PROMPT 42 — COMPLETE ROUTE AND API COVERAGE AUDIT

Audit every route and screen.

Check:
- Route exists.
- Screen exists.
- Role is defined.
- Table mapping exists.
- Query mapping exists.
- Mutation mapping exists.
- Permission is defined.
- Loading state exists.
- Empty state exists.
- Error state exists.
- Sample data exists.
- Relationships are navigable.
- Workflow is connected.

Generate an issue list for every missing item.

## PROMPT 43 — COMPLETE DATABASE API SCREEN GRAPH

Create one final interactive graph connecting:

DATABASE TABLES ↔ GRAPHQL APIs ↔ SERVICES ↔ APPLICATION SCREENS ↔ ROUTES ↔ USER ROLES.

A user should be able to select any node and inspect its complete connections.

Add filters:
- Domain.
- Role.
- Route.
- API type.
- Table.
- Status.
- Application surface.

Highlight orphan nodes and broken relationships.

## PROMPT 44 — FINAL STITCH HANDOFF

Create a production-oriented design handoff.

Include:
- Screen inventory.
- Route inventory.
- Database table inventory.
- ERD.
- API catalogue.
- GraphQL operation details.
- Table/API mapping.
- API/screen mapping.
- Role permissions.
- Sample data catalogue.
- Workflow diagrams.
- Reusable components.
- Responsive states.
- Accessibility audit.
- Missing requirements.
- Design handoff status.

Do not state that the database, APIs or backend are implemented merely because prototype screens exist.

## PROMPT 45 — CONTINUE WITHOUT DUPLICATES

Continue the next unfinished domain in the same Stitch project.

Before generating:
1. Inspect existing screens.
2. Inspect existing route inventory.
3. Inspect existing database catalogue.
4. Inspect existing API catalogue.
5. Identify missing screens only.
6. Reuse existing components.
7. Preserve all current relationships and terminology.
8. Update the coverage report.

Never create duplicate pages or inconsistent API names.</WritingBlock>

## 4. API and database mapping examples for Stitch

The following examples give Stitch a concrete mapping format to use. The operation names are from the current API reference; proposed operations are clearly identified.

| Table | API operation | Type | Screen | Route |
|---|---|---|---|---|
| `users` | `me` | Query | My account | `/account/profile` |
| `users` | `users` | Query | User directory | `/admin/users` |
| `users` | `createUser` | Mutation | Create user | `/admin/users/create` |
| `users` | `assignUserRole` | Mutation | Role assignment | `/admin/users/[id]` |
| `products` | `products` | Query | Product catalogue | `/retail/catalog` |
| `products` | `createProduct` | Mutation | Product editor | `/warehouse/products/create` |
| `stock_batches` | `stockBatches` | Query | Batch register | `/warehouse/batches` |
| Purchase entries | `recordPurchaseEntry` | Mutation | Goods receiving | `/warehouse/receiving` |
| `orders` | `orders` | Query | Order directory | `/admin/orders` |
| `orders` | `placeOrder` | Mutation | Checkout | `/retail/checkout` |
| `orders` | `confirmOrder` | Mutation | Confirm order | `/warehouse/orders/[id]` |
| `orders` | `updateOrderStatus` | Mutation | Picking/packing | `/warehouse/orders/[id]` |
| Dashboard data | `dashboardStats` | Query | Operations dashboard | `/admin/dashboard` |
| `delivery_challans` | `createDeliveryChallan` | Mutation | Create challan | `/warehouse/challans/create` |
| `challan_returns` | `createChallanReturn` | Mutation | Challan return | `/warehouse/challan-returns` |
| `invoice_returns` | `createInvoiceReturn` | Mutation | Invoice return | `/warehouse/invoice-returns` |
| `advance_payments` | `recordAdvancePayment` | Mutation | Advance receipt | `/warehouse/advances` |
| `delivery_assignments` | `myDeliveries` | Query | My deliveries | `/delivery/assignments` |
| `delivery_assignments` | `assignDelivery` | Mutation | Assign courier | `/admin/deliveries/assignments` |
| Delivery/POD data | `updateDeliveryStatus` | Mutation | Delivery completion | `/delivery/stops/[id]` |

For tables such as `ledger_entries`, `stock_transfers`, `notifications`, `audit_logs`, and `shopkeeper_verifications`, show **PROPOSED API** until the backend contract defines the corresponding operation.

## 5. Recommended API catalogue routes

Create these additional screens inside the Super Admin technical administration workspace:

| Route | Screen |
|---|---|
| `/super-admin/developer` | Developer overview |
| `/super-admin/developer/database` | Database catalogue |
| `/super-admin/developer/database/[table]` | Table detail and rows |
| `/super-admin/developer/database/relationships` | ERD explorer |
| `/super-admin/developer/database/seed-data` | Bulk sample-data manager |
| `/super-admin/developer/apis` | API directory |
| `/super-admin/developer/apis/[operation]` | API operation detail |
| `/super-admin/developer/apis/explorer` | GraphQL explorer |
| `/super-admin/developer/apis/coverage` | API coverage |
| `/super-admin/developer/mapping` | Table/API/screen mapping |
| `/super-admin/developer/routes` | Route registry |
| `/super-admin/developer/permissions` | API permission matrix |
| `/super-admin/developer/data-quality` | Data-quality dashboard |
| `/super-admin/developer/tests` | API and database test centre |
| `/super-admin/developer/audit` | Technical change history |

These are proposed technical-administration screens. Keep them restricted to Super Admin unless a separate developer permission is explicitly approved.

## 6. Final table-to-screen-to-API acceptance rules

Use this as the final review standard in Stitch.

**A complete database-driven screen must contain**

- **Route:** exact route, parent layout, navigation and authorized roles.

- **Database:** table names, primary keys, foreign keys and fields.

- **API:** query, mutation, variables, response and error states.

- **Permissions:** read, create, update, approve, export and record scope.

- **Sample data:** realistic rows with valid relationships and pagination.

- **Connections:** parent, child and cross-domain records are navigable.

- **Workflow:** actions connect to the next authorized screen and state.

- **Quality:** loading, empty, success, error and offline states.

**A screen is not complete just because its table is visible.** Its API contract, database mapping, role permissions, related records and workflow actions must also be represented.

## 7. Recommended execution sequence

| Batch | Prompts | Deliverable |
|---|---:|---|
| 1 | 01–05 | Architecture, database, ERD and seed-data design |
| 2 | 06–11 | API catalogue, explorer, permissions and gaps |
| 3 | 12–15 | Table/API/screen/route traceability |
| 4 | 16–26 | All domain database screens |
| 5 | 27–31 | Five role applications |
| 6 | 32–34 | Bulk sample data and linked scenarios |
| 7 | 35–39 | Complete business workflows |
| 8 | 40–45 | QA, coverage, graph and handoff |

**My strongest recommendation:** do not start generating the individual table pages until the database catalogue, API catalogue and mapping screens are established. Otherwise Stitch can generate hundreds of screens with mismatched field names, invented APIs and inconsistent record relationships.

The final target is one connected design system where selecting any order, product, batch, chemist, invoice, payment or delivery assignment lets you trace its database record, API operation, route, related records and authorized user screens.

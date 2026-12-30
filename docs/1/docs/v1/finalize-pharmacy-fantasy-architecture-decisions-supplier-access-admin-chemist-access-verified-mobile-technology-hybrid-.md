# Pharmacy Fantasy — Final Website & Mobile App Architecture

**Architecture decisions finalized** **Version 1 baseline**

Pharmacy Fantasy will operate as a **24/7, multi-warehouse B2B pharmaceutical distribution platform** connecting the central administration team, warehouses, chemists, delivery personnel and suppliers.

The five decisions are now fixed:

| Decision | Final selection | Architectural consequence |
|---|---|---|
| Supplier access | **Admin-managed** | No independent supplier login or supplier portal in V1. Operations Admin manages supplier records, verification, purchase orders and supplier invoices. |
| Chemist access | **Verified** | Chemists can register and complete onboarding, but trade prices, ordering, credit and account information remain restricted until approval. |
| Mobile technology | **Hybrid** | Retailer app is a mobile-first PWA; delivery app is native Android; management and warehouse use responsive web applications. |
| Warehouse architecture | **Multi-warehouse** | Inventory, batches, staff, orders, dispatch and reporting are scoped to warehouse/branch locations. |
| Operational availability | **Always (24/7 platform)** | Users can access the platform and submit permitted requests at any time. Warehouse processing and delivery schedules are configurable separately. |

These choices extend the existing five-role RBAC model rather than introducing a sixth supplier role. The existing documentation already defines the five roles and identifies multi-warehouse support as a future architectural requirement; this decision promotes that capability into the V1 design. <FileCite ref_id="turn3file0" /> <FileCite ref_id="turn3file3" /> <FileCite ref_id="turn3file9" />

## 1. Final application structure

### Pharmacy Fantasy

*Shared identity · Shared business platform · Role-scoped access*

**Core platform services**

Authentication · RBAC · Catalog · Orders · Inventory · Finance · Notifications · Audit

**Public website**
Marketing, public catalog, registration and support
**Web**

**Admin workspace**
Super Admin and Operations Admin
**Web**

**Warehouse workspace**
Inventory, orders, batches and dispatch
**Responsive web**

**Chemist app**
Catalog, wholesale orders, invoices and credit
**Mobile PWA**

**Delivery app**
Trips, GPS, proof of delivery and collections
**Native Android**

**Supplier management**
Supplier records and procurement managed internally
**Admin only**

**Application deployment domains**

| Application | Proposed domain |
|---|---|
| Public website | `pharmacyfantasy.in` |
| Admin and operations | `app.pharmacyfantasy.in` |
| Chemist PWA | `retail.pharmacyfantasy.in` |
| Warehouse workspace | `warehouse.pharmacyfantasy.in` |
| Delivery app | Android application; API under shared backend domain |
| API | `api.pharmacyfantasy.in` |

These are proposed domain conventions, not verified existing DNS records.

## 2. Final role and access architecture

| Role | Main access | Critical restrictions |
|---|---|---|
| Super Admin | Entire platform, all warehouses, users, finance, security, settings | Root governance account |
| Operations Admin | Retailers, suppliers, staff, procurement, orders, delivery, reports | Cannot create or modify Super Admin |
| Warehouse Staff | Assigned warehouse, products, batches, stock, picking, packing, invoices | No global access outside assigned scope |
| Delivery Boy | Assigned warehouse trips, stops, orders and collections | Cannot access inventory or unrelated customer accounts |
| Retail Shopkeeper | Approved shop profile, catalog, trade prices, own orders, invoices and ledger | Cannot access another retailer's data |

**Supplier access rule:** Suppliers are business records, not user accounts in V1. Admins and authorized warehouse staff manage supplier information and purchasing. Supplier self-service access is excluded.

**Chemist verification rule:** registration does not equal approval. Before approval, a chemist can see onboarding status and submit documents, but cannot see protected wholesale rates, place orders, use credit or view financial records.

The existing RBAC documentation provides the underlying role authority and server-side permission model. The new verification and warehouse-scope requirements must be enforced in backend resolvers and services, not only hidden in the frontend. <FileCite ref_id="turn3file0" />

## 3. Final public website routes

Base: `pharmacyfantasy.in`

| Route | Screen |
|---|---|
| `/` | Homepage |
| `/about` | About Pharmacy Fantasy |
| `/how-it-works` | Distribution workflow |
| `/products` | Public medicine catalog |
| `/products/[slug]` | Public product information |
| `/categories` | Medicine categories |
| `/categories/[slug]` | Category details |
| `/brands` | Brands |
| `/brands/[slug]` | Brand details |
| `/manufacturers` | Manufacturers |
| `/manufacturers/[slug]` | Manufacturer details |
| `/for-pharmacies` | Chemist onboarding information |
| `/for-distributors` | Supplier/distributor information |
| `/delivery` | Delivery information |
| `/become-a-partner` | Business partnership enquiry |
| `/contact` | Contact |
| `/support` | Public support |
| `/faq` | Frequently asked questions |
| `/login` | Login |
| `/register` | Chemist registration |
| `/forgot-password` | Password recovery |
| `/reset-password` | Password reset |
| `/verify-phone` | Phone verification |
| `/verify-email` | Email verification |
| `/registration-success` | Registration confirmation |
| `/account-pending` | Verification pending |
| `/access-denied` | Access denied |
| `/privacy-policy` | Privacy policy |
| `/terms` | Terms and conditions |
| `/refund-policy` | Refund and returns policy |
| `/shipping-policy` | Shipping policy |
| `/404` | Not found |
| `/500` | Server error |

Public catalog pages must not reveal retailer-specific trade prices, purchase rates, batch-level inventory, exact warehouse stock or customer credit information.

## 4. Super Admin website routes

Base: `/super-admin`

| Route | Screen |
|---|---|
| `/super-admin` | Global overview |
| `/super-admin/dashboard` | Executive dashboard |
| `/super-admin/analytics` | Business analytics |
| `/super-admin/live-operations` | Live order and warehouse activity |
| `/super-admin/organizations` | Organization management |
| `/super-admin/branches` | Branch management |
| `/super-admin/warehouses` | All warehouses |
| `/super-admin/warehouses/create` | Create warehouse |
| `/super-admin/warehouses/[id]` | Warehouse details |
| `/super-admin/warehouses/[id]/staff` | Warehouse staff |
| `/super-admin/warehouses/[id]/inventory` | Warehouse inventory |
| `/super-admin/warehouses/[id]/orders` | Warehouse orders |
| `/super-admin/users` | All users |
| `/super-admin/users/create` | Create user |
| `/super-admin/users/[id]` | User details |
| `/super-admin/users/[id]/permissions` | User permissions |
| `/super-admin/roles` | Role management |
| `/super-admin/permissions` | Permission policies |
| `/super-admin/teams` | Teams |
| `/super-admin/staff-activity` | Staff activity |
| `/super-admin/shopkeepers` | All chemists |
| `/super-admin/shopkeepers/[id]` | Chemist details |
| `/super-admin/shopkeepers/verification` | Verification oversight |
| `/super-admin/suppliers` | Supplier master |
| `/super-admin/suppliers/create` | Add supplier |
| `/super-admin/suppliers/[id]` | Supplier details |
| `/super-admin/distributors` | Distributor records |
| `/super-admin/manufacturers` | Manufacturer records |
| `/super-admin/products` | Product master |
| `/super-admin/products/create` | Create SKU |
| `/super-admin/products/[id]` | Product details |
| `/super-admin/categories` | Categories |
| `/super-admin/brands` | Brands |
| `/super-admin/inventory` | Consolidated inventory |
| `/super-admin/inventory/batches` | Batch register |
| `/super-admin/inventory/expiry` | Expiry dashboard |
| `/super-admin/inventory/low-stock` | Low stock |
| `/super-admin/inventory/adjustments` | Stock adjustments |
| `/super-admin/inventory/transfers` | Inter-warehouse transfers |
| `/super-admin/inventory/audits` | Stock audits |
| `/super-admin/purchases` | All purchases |
| `/super-admin/purchases/suppliers` | Supplier purchases |
| `/super-admin/orders` | All orders |
| `/super-admin/orders/[id]` | Order details |
| `/super-admin/deliveries` | All deliveries |
| `/super-admin/deliveries/tracking` | Fleet tracking |
| `/super-admin/deliveries/assignments` | Delivery assignments |
| `/super-admin/invoices` | Invoices |
| `/super-admin/challans` | Delivery challans |
| `/super-admin/returns` | Returns |
| `/super-admin/credit-notes` | Credit notes |
| `/super-admin/payments` | Payments |
| `/super-admin/advances` | Advance payments |
| `/super-admin/ledger` | Financial ledger |
| `/super-admin/credit-management` | Credit limits and exposure |
| `/super-admin/reports` | Reports hub |
| `/super-admin/reports/sales` | Sales reports |
| `/super-admin/reports/purchases` | Purchase reports |
| `/super-admin/reports/inventory` | Inventory reports |
| `/super-admin/reports/warehouse-performance` | Warehouse comparison |
| `/super-admin/reports/tax` | Tax reports |
| `/super-admin/reports/collections` | Collection reports |
| `/super-admin/reports/profitability` | Profitability |
| `/super-admin/notifications` | Notification center |
| `/super-admin/announcements` | Platform announcements |
| `/super-admin/audit-logs` | Audit logs |
| `/super-admin/security` | Security center |
| `/super-admin/sessions` | Active sessions |
| `/super-admin/settings` | Platform settings |
| `/super-admin/settings/company` | Company settings |
| `/super-admin/settings/tax` | Tax settings |
| `/super-admin/settings/credit` | Credit policies |
| `/super-admin/settings/warehouses` | Warehouse policies |
| `/super-admin/settings/delivery` | Delivery policies |
| `/super-admin/settings/notifications` | Notification settings |
| `/super-admin/settings/integrations` | Integrations |
| `/super-admin/settings/backup` | Backup and recovery |
| `/super-admin/profile` | Personal profile |
| `/super-admin/help` | Admin help |

**Super Admin-specific screens:** warehouse performance comparison, cross-warehouse stock transfer oversight, central purchase and sales reports, financial reconciliation, role governance, security events, system health and platform-wide policy configuration.

## 5. Operations Admin website routes

Base: `/admin`

| Route | Screen |
|---|---|
| `/admin` | Operations overview |
| `/admin/dashboard` | Daily operations dashboard |
| `/admin/orders` | Orders |
| `/admin/orders/[id]` | Order details |
| `/admin/orders/queue` | Pending order queue |
| `/admin/orders/picking` | Picking progress |
| `/admin/orders/packed` | Packed orders |
| `/admin/warehouses` | Assigned warehouses |
| `/admin/warehouses/[id]` | Warehouse operations |
| `/admin/warehouses/[id]/staff` | Staff assignment |
| `/admin/warehouses/[id]/inventory` | Stock overview |
| `/admin/shopkeepers` | Chemist directory |
| `/admin/shopkeepers/create` | Chemist onboarding |
| `/admin/shopkeepers/[id]` | Chemist details |
| `/admin/shopkeepers/[id]/verification` | Document verification |
| `/admin/shopkeepers/[id]/credit` | Credit approval |
| `/admin/shopkeepers/[id]/ledger` | Chemist ledger |
| `/admin/shopkeepers/[id]/orders` | Chemist orders |
| `/admin/verifications` | Pending verification queue |
| `/admin/verifications/[id]` | Review application |
| `/admin/users` | Staff users |
| `/admin/users/create` | Create staff account |
| `/admin/users/[id]` | Staff details |
| `/admin/warehouse-staff` | Warehouse team |
| `/admin/delivery-staff` | Delivery team |
| `/admin/suppliers` | Supplier management |
| `/admin/suppliers/create` | Add supplier |
| `/admin/suppliers/[id]` | Supplier profile |
| `/admin/suppliers/[id]/purchases` | Supplier purchase history |
| `/admin/distributors` | Distributor management |
| `/admin/manufacturers` | Manufacturer management |
| `/admin/products` | Product catalog |
| `/admin/inventory` | Inventory overview |
| `/admin/inventory/transfers` | Warehouse transfer management |
| `/admin/inventory/expiry` | Expiry monitoring |
| `/admin/inventory/low-stock` | Low-stock monitoring |
| `/admin/purchases` | Procurement |
| `/admin/purchases/create` | Create purchase entry |
| `/admin/purchases/[id]` | Purchase details |
| `/admin/deliveries` | Delivery management |
| `/admin/deliveries/assignments` | Assign delivery personnel |
| `/admin/deliveries/tracking` | Delivery tracking |
| `/admin/deliveries/exceptions` | Failed and delayed deliveries |
| `/admin/invoices` | Invoice management |
| `/admin/challans` | Challan management |
| `/admin/returns` | Returns management |
| `/admin/payments` | Payment management |
| `/admin/advances` | Advance payments |
| `/admin/ledger` | Ledger |
| `/admin/credit-management` | Retailer credit |
| `/admin/reports` | Reports |
| `/admin/reports/sales` | Sales |
| `/admin/reports/inventory` | Inventory |
| `/admin/reports/collections` | Collections |
| `/admin/reports/tax` | Tax |
| `/admin/reports/warehouse-performance` | Warehouse performance |
| `/admin/notifications` | Notifications |
| `/admin/announcements` | Announcements |
| `/admin/activity` | Operational activity |
| `/admin/profile` | Profile |
| `/admin/settings` | Operational settings |
| `/admin/help` | Help |

Operations Admin manages supplier records and supplier procurement. They do not receive a supplier login or a separate external supplier portal.

## 6. Warehouse website routes

Base: `/warehouse`

The warehouse workspace is **warehouse-context aware**. A user with access to more than one warehouse must select or switch their active warehouse. All operational screens must display the active warehouse and prevent accidental cross-warehouse stock changes.

| Route | Screen |
|---|---|
| `/warehouse` | Warehouse dashboard |
| `/warehouse/select` | Select active warehouse |
| `/warehouse/overview` | Warehouse overview |
| `/warehouse/orders` | Orders |
| `/warehouse/orders/queue` | New order queue |
| `/warehouse/orders/[id]` | Order details |
| `/warehouse/orders/[id]/allocation` | FEFO allocation |
| `/warehouse/orders/[id]/picking` | Picking |
| `/warehouse/orders/[id]/packing` | Packing |
| `/warehouse/orders/packed` | Ready for dispatch |
| `/warehouse/orders/cancelled` | Cancelled orders |
| `/warehouse/products` | Product catalog |
| `/warehouse/products/create` | Create SKU |
| `/warehouse/products/[id]` | Product details |
| `/warehouse/inventory` | Stock overview |
| `/warehouse/inventory/batches` | Batch register |
| `/warehouse/inventory/batches/[id]` | Batch details |
| `/warehouse/inventory/expiry` | Near-expiry stock |
| `/warehouse/inventory/expired` | Expired stock |
| `/warehouse/inventory/low-stock` | Low stock |
| `/warehouse/inventory/damaged` | Damaged stock |
| `/warehouse/inventory/adjustments` | Stock adjustments |
| `/warehouse/inventory/audits` | Stock audits |
| `/warehouse/inventory/transfers` | Transfer requests |
| `/warehouse/inventory/transfers/[id]` | Transfer details |
| `/warehouse/inventory/transfers/receive` | Receive transfer |
| `/warehouse/purchases` | Purchase entries |
| `/warehouse/purchases/create` | New purchase |
| `/warehouse/purchases/[id]` | Purchase details |
| `/warehouse/purchases/import` | Import purchase data |
| `/warehouse/suppliers` | Supplier directory |
| `/warehouse/suppliers/[id]` | Supplier details |
| `/warehouse/deliveries` | Dispatch dashboard |
| `/warehouse/deliveries/ready` | Ready to dispatch |
| `/warehouse/deliveries/assign` | Assign courier |
| `/warehouse/deliveries/[id]` | Dispatch details |
| `/warehouse/challans` | Challans |
| `/warehouse/challans/create` | Create challan |
| `/warehouse/challans/[id]` | Challan details |
| `/warehouse/challan-returns` | Pre-invoice returns |
| `/warehouse/invoices` | GST invoices |
| `/warehouse/invoices/create` | Generate invoice |
| `/warehouse/invoices/[id]` | Invoice details |
| `/warehouse/invoice-returns` | Post-invoice returns |
| `/warehouse/credit-notes` | Credit notes |
| `/warehouse/payments` | Payment entries |
| `/warehouse/advances` | Advance receipts |
| `/warehouse/ledger` | Warehouse financial ledger |
| `/warehouse/reports` | Warehouse reports |
| `/warehouse/reports/stock-movement` | Stock movement |
| `/warehouse/reports/expiry` | Expiry report |
| `/warehouse/reports/picking` | Picking performance |
| `/warehouse/reports/transfers` | Transfer history |
| `/warehouse/notifications` | Warehouse notifications |
| `/warehouse/profile` | Staff profile |

**Additional multi-warehouse workflows**

- Select source and destination warehouse.
- Request stock transfer.
- Approve transfer, where permission requires it.
- Reserve stock at source.
- Generate transfer challan.
- Dispatch and track transfer.
- Receive and verify quantities at destination.
- Record shortages, damage or discrepancies.
- Update stock ledgers at both locations.
- Reconcile the transfer without silently overwriting stock history.

Warehouse staff should be scoped by assigned `warehouse_id` and explicit permissions. Global stock visibility is not implied by having warehouse access.

## 7. Chemist / Retailer mobile PWA routes

Base: `/retail`

**Verified access required**

| Route | Screen |
|---|---|
| `/retail` | App entry |
| `/retail/onboarding` | Shop onboarding |
| `/retail/onboarding/business` | Business details |
| `/retail/onboarding/licenses` | Drug license submission |
| `/retail/onboarding/gst` | GST details |
| `/retail/onboarding/address` | Shop address |
| `/retail/onboarding/documents` | Document upload |
| `/retail/onboarding/submitted` | Submission confirmation |
| `/retail/verification` | Verification status |
| `/retail/verification/rejected` | Rejection and correction |
| `/retail/dashboard` | Chemist home |
| `/retail/catalog` | Medicine catalog |
| `/retail/catalog/search` | Search |
| `/retail/catalog/categories` | Categories |
| `/retail/catalog/brands` | Brands |
| `/retail/catalog/[id]` | Medicine details |
| `/retail/catalog/offers` | Offers |
| `/retail/catalog/schemes` | Trade schemes |
| `/retail/favourites` | Favourite medicines |
| `/retail/recently-viewed` | Recently viewed |
| `/retail/cart` | Shopping cart |
| `/retail/cart/review` | Cart review |
| `/retail/checkout` | Checkout |
| `/retail/checkout/address` | Delivery address |
| `/retail/checkout/warehouse` | Fulfilment warehouse |
| `/retail/checkout/payment` | Payment method |
| `/retail/checkout/confirmation` | Order confirmation |
| `/retail/orders` | All orders |
| `/retail/orders/active` | Active orders |
| `/retail/orders/[id]` | Order details |
| `/retail/orders/[id]/tracking` | Delivery tracking |
| `/retail/orders/[id]/invoice` | Invoice |
| `/retail/orders/[id]/returns` | Return request |
| `/retail/orders/history` | Order history |
| `/retail/reorder` | Reorder previous items |
| `/retail/invoices` | Invoices |
| `/retail/invoices/[id]` | Invoice details |
| `/retail/challans` | Delivery challans |
| `/retail/payments` | Payment history |
| `/retail/payments/make` | Make payment |
| `/retail/payments/[id]` | Payment receipt |
| `/retail/ledger` | Account ledger |
| `/retail/ledger/statement` | Ledger statement |
| `/retail/credit` | Credit availability |
| `/retail/advances` | Advance payment history |
| `/retail/returns` | Returns |
| `/retail/notifications` | Notifications |
| `/retail/support` | Support |
| `/retail/support/tickets` | Support tickets |
| `/retail/support/tickets/create` | Create ticket |
| `/retail/profile` | User profile |
| `/retail/shop-profile` | Shop profile |
| `/retail/shop-profile/licenses` | License details |
| `/retail/shop-profile/gst` | GST profile |
| `/retail/addresses` | Delivery addresses |
| `/retail/team` | Shop team members |
| `/retail/settings` | App settings |
| `/retail/help` | Help |

**Chemist onboarding state machine**

- **Registered**

Phone/email verification and account creation.

- **Documents submitted**

Shop details, address, drug license and applicable GST details.

- **Under review**

Admin checks documents, business identity and eligibility.

- **Approved**

Trade prices, schemes, cart, orders and account services become available.

- **Rejected / correction required**

Chemist sees the reason and can resubmit documents.

A verified chemist may still have a separate credit approval state. Approval to access the trade catalog does not automatically grant credit.

**Mobile navigation**

- Home
- Categories
- Cart
- Orders
- Account

## 8. Delivery native Android app routes and screens

Base route namespace: `/delivery` for deep links and corresponding native navigation destinations.

| Route | Native screen |
|---|---|
| `/delivery/onboarding` | Courier onboarding |
| `/delivery/verification` | Identity and vehicle verification |
| `/delivery/login` | Login |
| `/delivery/dashboard` | Delivery home |
| `/delivery/availability` | Availability status |
| `/delivery/assignments` | Assigned deliveries |
| `/delivery/assignments/new` | New assignment |
| `/delivery/assignments/[id]` | Assignment details |
| `/delivery/trips` | Trips |
| `/delivery/trips/[id]` | Trip details |
| `/delivery/routes` | Route overview |
| `/delivery/navigation/[id]` | Navigation |
| `/delivery/pickup` | Warehouse pickup queue |
| `/delivery/pickup/[id]` | Pickup verification |
| `/delivery/in-transit` | Active deliveries |
| `/delivery/stops/[id]` | Stop details |
| `/delivery/verification/[id]` | Recipient verification |
| `/delivery/signature/[id]` | Digital signature |
| `/delivery/proof/[id]` | Proof of delivery |
| `/delivery/camera/[id]` | POD camera |
| `/delivery/payment/[id]` | Cash/UPI collection |
| `/delivery/failed/[id]` | Failed delivery |
| `/delivery/returns/[id]` | Return to warehouse |
| `/delivery/history` | Delivery history |
| `/delivery/earnings` | Earnings or incentives, if configured |
| `/delivery/cash-settlement` | Cash settlement |
| `/delivery/notifications` | Notifications |
| `/delivery/profile` | Courier profile |
| `/delivery/vehicle` | Vehicle information |
| `/delivery/help` | Help |
| `/delivery/settings` | App settings |

**Delivery process:** assigned → pickup verified → in transit → recipient verified → proof/signature captured → payment recorded, if applicable → delivered. Failed deliveries and returns use separate controlled states.

Offline-first behavior is required for assigned trip details, route access, signature/POD capture and queued synchronization. The backend must validate delivery transitions and POD before an order can be marked delivered. <FileCite ref_id="turn3file0" /> <FileCite ref_id="turn3file2" />

## 9. Shared account, notification and support routes

These routes are shared by authenticated applications, with role-specific data and permissions.

| Route | Screen |
|---|---|
| `/account/profile` | Account profile |
| `/account/security` | Security settings |
| `/account/change-password` | Change password |
| `/account/sessions` | Active sessions |
| `/account/notifications` | Notification preferences |
| `/account/language` | Language preferences |
| `/account/theme` | Light/dark theme |
| `/notifications` | Notification center |
| `/notifications/[id]` | Notification details |
| `/help` | Help center |
| `/help/articles` | Help articles |
| `/help/articles/[slug]` | Article details |
| `/support` | Support home |
| `/support/tickets` | Support tickets |
| `/support/tickets/[id]` | Ticket details |
| `/support/tickets/create` | Create ticket |
| `/legal/privacy` | Privacy |
| `/legal/terms` | Terms |

Notifications should deep-link into the relevant order, delivery, invoice, verification, payment, stock or warehouse screen. A notification must not grant access to a resource that the recipient cannot otherwise access.

## 10. Common drawers, dialogs and mobile popups

These are reusable screen components, not independent route pages.

| Module | Required drawers, dialogs and popups |
|---|---|
| Authentication | OTP, password reset, session expired, logout confirmation |
| Chemist verification | Document preview, approve, reject, request correction |
| Users | Add user, edit user, deactivate, assign role, permission details |
| Warehouse | Select warehouse, create warehouse, transfer stock, transfer discrepancy |
| Products | Add SKU, edit SKU, barcode, product details, price history |
| Inventory | Add batch, edit batch, stock adjustment, stock audit, expiry warning |
| Procurement | Add supplier, supplier verification, purchase entry, invoice upload |
| Orders | Order details, confirm, cancel, allocate stock, shortage |
| Picking | Scan barcode, confirm quantity, picking mismatch |
| Packing | Carton details, labels, seal confirmation |
| Dispatch | Assign courier, pickup verification, dispatch confirmation |
| Delivery | Navigation, recipient verification, signature, POD camera |
| Invoices | Invoice preview, print, PDF, email/share |
| Challans | Create, edit, print, return |
| Returns | Return request, inspection, approval, credit note |
| Payments | Record payment, verify payment, receipt |
| Credit | Credit limit, approval, exception, overdue warning |
| Reports | Filters, export, print, drill-down |
| Notifications | Notification details, mark read, preferences |
| Settings | Configuration, confirmation, integration test |

**Global application shell**

- Desktop: top bar, role-aware sidebar, breadcrumbs, workspace selector, global search, notification center and profile menu.
- Tablet: collapsible sidebar, split panels and responsive tables.
- Mobile: bottom navigation, task-focused screens, sheets, camera/scanner and touch-friendly controls.
- Every data screen: loading, skeleton, empty, error, permission denied, offline, success and retry states.
- Every destructive operation: confirmation, authorization and audit trail.

## 11. Final mobile navigation design

**Chemist PWA**

*Home*

*Categories*

*Cart*

*Orders*

*Account*

---

**Delivery Android**

*Home*

*Trips*

*Map*

*Earnings*

*Profile*

---

**Warehouse responsive workspace**

*Overview*

*Orders*

*Scan*

*Inventory*

*Dispatch*

The warehouse and admin workspaces should also support tablet and mobile browser layouts, but their primary experience remains a desktop-oriented operational workspace.

## 12. Multi-warehouse data and API architecture

The existing project documentation defines PostgreSQL, SQLAlchemy 2.0 async, FastAPI, Strawberry GraphQL and Redis. Retain this stack as the baseline. <FileCite ref_id="turn3file3" /> <FileCite ref_id="turn3file6" />

The multi-warehouse decision requires extending the existing schema.

**Required data model additions**

| Entity | Purpose |
|---|---|
| `organizations` | Business/legal organization |
| `branches` | Business branches |
| `warehouses` | Physical storage and dispatch locations |
| `warehouse_users` | User-to-warehouse access assignments |
| `warehouse_settings` | Warehouse-specific operating policies |
| `warehouse_inventory` | Product stock by warehouse |
| `stock_batches` | Batch, expiry and stock quantities scoped to warehouse |
| `stock_movements` | Immutable inventory movement history |
| `stock_transfers` | Transfer header and lifecycle |
| `stock_transfer_items` | Transfer quantities by product and batch |
| `purchase_orders` | Supplier procurement records |
| `supplier_invoices` | Supplier bill records |
| `chemist_warehouse_preferences` | Preferred or assigned fulfilment locations |
| `warehouse_order_allocations` | Order and order-item warehouse allocation |
| `warehouse_audit_logs` | Warehouse-specific audit events |

The existing `stock_batches` table should be extended with `warehouse_id`, rather than treating all batches as one global stock pool.

**Core API modules**

| GraphQL/API domain | Example operations |
|---|---|
| Auth | `login`, `registerChemist`, `verifyOTP`, `refreshToken` |
| Users/RBAC | `users`, `assignRole`, `permissions` |
| Verification | `submitDocuments`, `reviewVerification`, `approveChemist` |
| Warehouses | `warehouses`, `selectWarehouse`, `warehouseStaff` |
| Products | `products`, `productDetails`, `searchProducts` |
| Inventory | `warehouseInventory`, `stockBatches`, `stockMovements` |
| Transfers | `createTransfer`, `approveTransfer`, `dispatchTransfer`, `receiveTransfer` |
| Procurement | `suppliers`, `purchaseOrders`, `receivePurchase` |
| Orders | `placeOrder`, `confirmOrder`, `cancelOrder`, `allocateOrder` |
| Picking/Packing | `startPicking`, `confirmPick`, `completePacking` |
| Delivery | `assignDelivery`, `pickupDelivery`, `submitPOD`, `completeDelivery` |
| Finance | `invoices`, `payments`, `ledger`, `creditNotes`, `advancePayments` |
| Notifications | `notifications`, `markNotificationRead` |
| Reports | `salesReport`, `warehouseReport`, `stockReport`, `taxReport` |

All warehouse-specific queries and mutations must validate the user's warehouse assignment on the server. A client-provided `warehouse_id` is a selection, not proof of authorization.

## 13. 24/7 operational availability architecture

**Platform target: 24/7**

Always available does not mean every warehouse must physically pick, pack and deliver medicines throughout the night. It means the platform should remain accessible and handle business requests safely around the clock.

**24/7 platform services**

**Website and apps**

*Continuous access*

**Database**

*Durable transactions and recovery*

**Notifications**

*Event-driven alerts*

**Background workers**

*Async processing and retries*

---

**Configurable physical operations**

Warehouse opening hours · Cut-off times · Holiday calendar · Picking shifts · Delivery slots · Service areas · Emergency contacts

Required production capabilities:

1. Health checks and external uptime monitoring.
2. Redundant application instances and zero-downtime deployments.
3. PostgreSQL backups, off-site replication and tested restoration.
4. Redis-backed event distribution and background processing.
5. Idempotent order submission and payment processing.
6. Atomic stock reservations and database row-level locking to prevent overselling.
7. Retry queues and dead-letter handling for failed background jobs.
8. Monitoring for order latency, failed transactions, database connections and delivery synchronization.
9. Offline delivery synchronization and conflict resolution.
10. Maintenance mode that does not corrupt or lose pending orders.

The existing deployment manual documents a single Docker Compose deployment with PostgreSQL, Redis, FastAPI and Next.js, plus daily backups and future high-availability work. That is a useful baseline, but it does not by itself establish 24/7 production availability. High availability, tested recovery and zero-downtime deployment need explicit implementation. <FileCite ref_id="turn3file5" /> <FileCite ref_id="turn3file7" />

## 14. Critical business rules across all screens

| Rule | Required behavior |
|---|---|
| Chemist approval | No protected trade prices or ordering before approval |
| Credit approval | Separate from chemist verification |
| Warehouse stock | Every batch and stock movement belongs to a warehouse |
| FEFO | Allocate earliest-expiring valid batches first |
| Concurrent orders | Lock/reserve stock atomically |
| Warehouse transfer | Dispatch and receipt must be separately recorded |
| Order placement | Validate stock, customer status, pricing and credit |
| Delivery | Require validated POD before delivered status |
| Challan return | Separate from post-invoice sales return |
| Invoice return | Generate appropriate credit note and tax reversal |
| Payments | Preserve immutable financial transaction history |
| Supplier records | Managed by authorized internal staff |
| User permissions | Enforced in backend, not just frontend |
| Audit | Record critical role, price, inventory and finance changes |

These rules preserve the existing project’s FEFO, GST, returns, credit and delivery integrity requirements while adding warehouse-level isolation. <FileCite ref_id="turn3file0" /> <FileCite ref_id="turn3file1" />

## 15. Implementation roadmap

| Phase | Deliverable | Priority |
|---|---|---|
| 1 | Authentication, five roles, permission engine, chemist verification | P0 |
| 2 | Organization, branches, multi-warehouse schema and warehouse switching | P0 |
| 3 | Product master, suppliers, procurement, batch and FEFO inventory | P0 |
| 4 | Chemist PWA, protected catalog, pricing, schemes, cart and orders | P0 |
| 5 | Warehouse queue, allocation, picking, packing, transfers and dispatch | P0 |
| 6 | Native delivery app, GPS, offline mode and POD | P0 |
| 7 | GST invoices, challans, returns, payments, credit and ledger | P0 |
| 8 | Reports, monitoring, backup recovery and high availability | P0 |
| 9 | Advanced analytics, supplier self-service and integrations | Later |

**V1 scope exclusions:** supplier self-service portal, independent supplier login, continuous physical warehouse shifts, and advanced government or accounting integrations. These should not block the core V1 platform.

---

## 16. Final architecture acceptance checklist

**Architecture implementation readiness**

### /

*Use this checklist to track implementation acceptance. Checking an item here does not mean the code has already been implemented or tested.*

**Final decision:** Pharmacy Fantasy V1 is a five-role, admin-managed supplier, verified-chemist, hybrid-mobile, multi-warehouse platform with 24/7 digital availability. The route namespaces and screens above are the approved architectural baseline. The existing `pages.md`, `ROLES.md`, `DATABASE.md`, `API.md`, `frontend.md`, `backend.md`, `DEPLOYMENT.md` and `TODO.md` should now be reconciled against this baseline before implementation begins.

The next useful deliverable is a consolidated `PHARMACY_FANTASY_MASTER_ARCHITECTURE.md` and updated route registry with unique screen IDs, role permissions, navigation relationships, component inventories and API dependencies.

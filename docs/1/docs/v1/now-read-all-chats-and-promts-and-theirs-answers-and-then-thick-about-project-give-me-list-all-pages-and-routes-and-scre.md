# Pharmacy Fantasy — Complete Website & Mobile App Screen Architecture

**Pharmacy Fantasy should be designed as a complete B2B pharmaceutical wholesale distribution platform**, not simply a medicine ordering website.

The platform needs to connect pharmaceutical distributors, warehouse operations, delivery personnel and retail chemists through one centralized system that operates 24/7.

I have consolidated the available Pharmacy Fantasy project discussions and uploaded technical documentation, including `PROJECT.md`, `ROLES.md`, `DATABASE.md`, `API.md`, `backend.md`, `frontend.md`, `pages.md`, `DEPLOYMENT.md`, `TODO.md` and `ui_ux_audit.md`.

## 1. Final user architecture

The current documented system has five roles. These should remain the foundation of Version 1.

![enterprise pharmaceutical business executive administrator portrait professional]()

**1. Super Admin**

**Full system authority**
Global configuration, business oversight, users, finance, security and audit.

---

![pharmaceutical operations manager office professional portrait]()

**2. Operations Admin**

**Business operations**
Staff management, retailer onboarding, credit limits, orders, delivery and reporting.

---

![pharmaceutical warehouse inventory worker organizing medicine cartons]()

**3. Warehouse Staff**

**Warehouse operations**
Products, supplier purchases, batches, expiry, FEFO, picking, packing, invoices and returns.

---

![pharmaceutical delivery courier motorcycle delivery worker]()

**4. Delivery Boy**

**Field operations**
Assigned deliveries, route navigation, pickup, payments, signatures and proof of delivery.

---

![Indian independent pharmacist chemist retail medical shop counter]()

**5. Retail Shopkeeper / Chemist**

**Wholesale customer**
Medicine catalog, wholesale prices, schemes, cart, orders, invoices, payments and credit ledger.

**Important architectural decision:** One backend, one shared database, one authentication and authorization system, but separate role-specific web workspaces and mobile experiences.

The public website, internal management portal and mobile application should not expose the same navigation or permissions.

## 2. Platform architecture: website and mobile applications

I recommend four user-facing applications and one internal system.

**A. Public Website**

**Web**

Marketing, product discovery, pharmacy registration, partner registration and login.
`pharmacyfantasy.in`

---

**B. Admin & Warehouse Management**

**Web**

Super Admin, Operations Admin and Warehouse Staff. Full desktop operational workspace.
`app.pharmacyfantasy.in`

---

**C. Chemist / Retailer App**

**Mobile**

Medicine discovery, live wholesale pricing, schemes, ordering, delivery tracking and accounts.
`Pharmacy Fantasy Retail`

---

**D. Delivery Partner App**

**Mobile**

Delivery assignments, route navigation, pickup, payment collection and proof of delivery.
`Pharmacy Fantasy Delivery`

---

**E. Supplier / Stockist Portal**

**Proposed extension**

External distributors and stockists can manage their profiles, offers, purchase orders, dispatches and invoices.
`partners.pharmacyfantasy.in`

The supplier portal is an important proposed expansion. Your current five-role RBAC does not yet include a supplier account. It should be added as a separately scoped external partner role rather than giving suppliers warehouse permissions.

## 3. Complete public website routes

These pages are accessible without an authenticated account, except where indicated.

| Route | Screen | Purpose |
|---|---|---|
| `/` | Home | Main landing page |
| `/about` | About us | Business introduction |
| `/how-it-works` | How it works | Distribution process |
| `/products` | Medicine discovery | Public catalog preview |
| `/products/[slug]` | Product details | Medicine information |
| `/categories` | Categories | Medicine categories |
| `/categories/[slug]` | Category details | Category catalog |
| `/manufacturers` | Manufacturers | Brand directory |
| `/manufacturers/[slug]` | Manufacturer details | Brand portfolio |
| `/services` | Services | Wholesale services |
| `/delivery` | Delivery information | Delivery coverage |
| `/business-model` | Business model | Partner information |
| `/for-pharmacies` | Chemist portal information | Retailer benefits |
| `/for-distributors` | Distributor information | Supplier benefits |
| `/become-a-partner` | Partnership | Partner application |
| `/contact` | Contact | Contact information |
| `/support` | Support center | Customer assistance |
| `/faq` | FAQs | Common questions |
| `/privacy-policy` | Privacy policy | Data privacy |
| `/terms` | Terms and conditions | Legal terms |
| `/refund-policy` | Return policy | Return conditions |
| `/shipping-policy` | Shipping policy | Delivery terms |
| `/login` | Universal login | Authentication |
| `/register` | Account registration | Chemist and delivery onboarding |
| `/forgot-password` | Password recovery | Credential recovery |
| `/reset-password` | Reset password | New credentials |
| `/verify-phone` | OTP verification | Phone verification |
| `/verify-email` | Email verification | Email verification |
| `/registration-success` | Registration complete | Onboarding confirmation |
| `/account-pending` | Verification pending | Account approval status |
| `/access-denied` | Access denied | Authorization error |
| `/404` | Not found | Missing page |
| `/500` | Server error | Application failure |

**Public catalog restriction:** The public medicine pages should not expose confidential trade prices, exact stock quantities, retailer credit information or distributor purchase rates. Those belong to authenticated accounts.

---

## 4. Super Admin — Complete website routes

**Role 1** **Super Admin**

This is the global control center. It needs visibility across the business, all users, warehouse operations, finances, security and system configuration.

Base route: `/dashboard`

| Route | Screen |
|---|---|
| `/dashboard` | Executive dashboard |
| `/dashboard/overview` | Business overview |
| `/dashboard/analytics` | Business analytics |
| `/dashboard/live-operations` | Live operational monitoring |
| `/dashboard/organizations` | Organization management |
| `/dashboard/branches` | Branch management |
| `/dashboard/warehouses` | Warehouse management |
| `/dashboard/users` | All users |
| `/dashboard/users/create` | Create user |
| `/dashboard/users/[id]` | User profile |
| `/dashboard/users/[id]/permissions` | Permission management |
| `/dashboard/roles` | Role management |
| `/dashboard/permissions` | Permission matrix |
| `/dashboard/teams` | Team management |
| `/dashboard/staff-activity` | Staff activity |
| `/dashboard/shopkeepers` | Chemist directory |
| `/dashboard/shopkeepers/[id]` | Chemist profile |
| `/dashboard/suppliers` | Supplier directory |
| `/dashboard/suppliers/[id]` | Supplier profile |
| `/dashboard/distributors` | Distributor directory |
| `/dashboard/manufacturers` | Manufacturer directory |
| `/dashboard/products` | Product master |
| `/dashboard/products/create` | Create medicine SKU |
| `/dashboard/products/[id]` | Product details |
| `/dashboard/categories` | Category management |
| `/dashboard/brands` | Brand management |
| `/dashboard/inventory` | Global inventory |
| `/dashboard/inventory/batches` | Batch management |
| `/dashboard/inventory/expiry` | Expiry management |
| `/dashboard/inventory/low-stock` | Low-stock management |
| `/dashboard/inventory/adjustments` | Stock adjustments |
| `/dashboard/inventory/audits` | Stock audits |
| `/dashboard/purchases` | Purchase management |
| `/dashboard/purchases/suppliers` | Supplier purchases |
| `/dashboard/orders` | All orders |
| `/dashboard/orders/[id]` | Order details |
| `/dashboard/deliveries` | Delivery management |
| `/dashboard/deliveries/tracking` | Live delivery tracking |
| `/dashboard/deliveries/assignments` | Delivery assignments |
| `/dashboard/invoices` | Invoice management |
| `/dashboard/invoices/[id]` | Invoice details |
| `/dashboard/challans` | Delivery challans |
| `/dashboard/returns` | Returns management |
| `/dashboard/credit-notes` | Credit notes |
| `/dashboard/payments` | Payments |
| `/dashboard/advances` | Advance payments |
| `/dashboard/ledger` | Financial ledger |
| `/dashboard/credit-management` | Credit limit management |
| `/dashboard/reports` | Reports center |
| `/dashboard/reports/sales` | Sales reports |
| `/dashboard/reports/purchases` | Purchase reports |
| `/dashboard/reports/inventory` | Inventory reports |
| `/dashboard/reports/tax` | GST reports |
| `/dashboard/reports/collections` | Collection reports |
| `/dashboard/reports/profitability` | Profitability reports |
| `/dashboard/notifications` | Notifications |
| `/dashboard/announcements` | Business announcements |
| `/dashboard/audit-logs` | Audit history |
| `/dashboard/security` | Security center |
| `/dashboard/sessions` | Active sessions |
| `/dashboard/settings` | Global settings |
| `/dashboard/settings/company` | Company profile |
| `/dashboard/settings/tax` | GST settings |
| `/dashboard/settings/credit` | Credit policies |
| `/dashboard/settings/delivery` | Delivery settings |
| `/dashboard/settings/notifications` | Notification settings |
| `/dashboard/settings/integrations` | External integrations |
| `/dashboard/settings/backup` | Backup management |
| `/dashboard/profile` | My profile |
| `/dashboard/help` | Admin help center |

### Super Admin special screens

- Global business performance dashboard.
- All-warehouse stock comparison.
- Company-wide outstanding credit.
- Sales and collection comparison.
- User creation and role hierarchy.
- Operations Admin governance.
- Financial reconciliation.
- GST and statutory reporting.
- Audit and security investigation.
- System availability and service health.
- Business configuration and operational policies.

---

## 5. Operations Admin — Complete website routes

**Role 2** **Operations Admin**

Operations Admin should have nearly all operational screens, but must never create, modify or promote a Super Admin.

Base route: `/dashboard`

| Route | Screen |
|---|---|
| `/dashboard` | Operations dashboard |
| `/dashboard/overview` | Daily operational overview |
| `/dashboard/orders` | Order management |
| `/dashboard/orders/[id]` | Order processing details |
| `/dashboard/orders/queue` | Pending order queue |
| `/dashboard/orders/picking` | Picking progress |
| `/dashboard/orders/packed` | Packed orders |
| `/dashboard/shopkeepers` | Retailer management |
| `/dashboard/shopkeepers/create` | Add chemist |
| `/dashboard/shopkeepers/[id]` | Retailer details |
| `/dashboard/shopkeepers/[id]/verification` | License verification |
| `/dashboard/shopkeepers/[id]/credit` | Credit limit management |
| `/dashboard/shopkeepers/[id]/ledger` | Retailer ledger |
| `/dashboard/shopkeepers/[id]/orders` | Retailer order history |
| `/dashboard/users` | Staff management |
| `/dashboard/users/create` | Add staff |
| `/dashboard/users/[id]` | Staff profile |
| `/dashboard/warehouse-staff` | Warehouse team |
| `/dashboard/delivery-staff` | Delivery team |
| `/dashboard/suppliers` | Supplier management |
| `/dashboard/distributors` | Distributor management |
| `/dashboard/products` | Product catalog |
| `/dashboard/inventory` | Stock overview |
| `/dashboard/inventory/expiry` | Expiry monitoring |
| `/dashboard/inventory/low-stock` | Replenishment alerts |
| `/dashboard/purchases` | Purchase monitoring |
| `/dashboard/deliveries` | Delivery operations |
| `/dashboard/deliveries/assignments` | Assign couriers |
| `/dashboard/deliveries/tracking` | Delivery tracking |
| `/dashboard/deliveries/exceptions` | Failed deliveries |
| `/dashboard/invoices` | Tax invoices |
| `/dashboard/challans` | Delivery challans |
| `/dashboard/returns` | Sales and challan returns |
| `/dashboard/payments` | Payment collections |
| `/dashboard/advances` | Advance receipts |
| `/dashboard/ledger` | Financial accounts |
| `/dashboard/reports` | Business reporting |
| `/dashboard/reports/sales` | Sales analytics |
| `/dashboard/reports/inventory` | Stock analytics |
| `/dashboard/reports/collections` | Collection analytics |
| `/dashboard/reports/tax` | GST reporting |
| `/dashboard/notifications` | Operational notifications |
| `/dashboard/announcements` | Staff announcements |
| `/dashboard/activity` | Activity history |
| `/dashboard/profile` | My profile |
| `/dashboard/settings` | Operational preferences |
| `/dashboard/help` | Help center |

### Operations Admin special screens

1. New chemist registration approval.
2. Drug License and GSTIN verification.
3. Credit limit approval and modification.
4. Assign warehouse staff.
5. Assign delivery staff.
6. Monitor all pending orders.
7. Monitor courier routes and failed deliveries.
8. Resolve order disputes.
9. Track collections and outstanding accounts.
10. Daily business closing report.

---

## 6. Warehouse Staff — Complete website routes

**Role 3** **Warehouse Staff**

This workspace should be optimized for speed, scanning, keyboard navigation and high-volume order processing.

Base route: `/warehouse`

| Route | Screen |
|---|---|
| `/warehouse` | Warehouse dashboard |
| `/warehouse/orders` | Incoming orders |
| `/warehouse/orders/queue` | Live picking queue |
| `/warehouse/orders/[id]` | Order details |
| `/warehouse/orders/[id]/allocation` | FEFO allocation |
| `/warehouse/orders/[id]/picking` | Picking screen |
| `/warehouse/orders/[id]/packing` | Packing screen |
| `/warehouse/orders/packed` | Packed orders |
| `/warehouse/orders/cancelled` | Cancelled orders |
| `/warehouse/products` | Product master |
| `/warehouse/products/create` | Add medicine |
| `/warehouse/products/[id]` | Product details |
| `/warehouse/inventory` | Stock overview |
| `/warehouse/inventory/batches` | Batch inventory |
| `/warehouse/inventory/batches/[id]` | Batch details |
| `/warehouse/inventory/expiry` | Expiry monitoring |
| `/warehouse/inventory/expired` | Expired stock |
| `/warehouse/inventory/low-stock` | Low stock |
| `/warehouse/inventory/damaged` | Damaged goods |
| `/warehouse/inventory/adjustments` | Stock adjustments |
| `/warehouse/inventory/audits` | Physical stock audit |
| `/warehouse/purchases` | Purchase entries |
| `/warehouse/purchases/create` | Inward purchase |
| `/warehouse/purchases/[id]` | Purchase details |
| `/warehouse/purchases/import` | CSV / Excel import |
| `/warehouse/suppliers` | Supplier directory |
| `/warehouse/suppliers/[id]` | Supplier details |
| `/warehouse/deliveries` | Dispatch management |
| `/warehouse/deliveries/ready` | Ready for dispatch |
| `/warehouse/deliveries/assign` | Assign delivery boy |
| `/warehouse/challans` | Delivery challans |
| `/warehouse/challans/create` | Create challan |
| `/warehouse/challans/[id]` | Challan details |
| `/warehouse/challan-returns` | Challan returns |
| `/warehouse/invoices` | Tax invoices |
| `/warehouse/invoices/create` | Generate invoice |
| `/warehouse/invoices/[id]` | Invoice details |
| `/warehouse/invoice-returns` | Sales returns |
| `/warehouse/credit-notes` | Credit notes |
| `/warehouse/payments` | Payment receipts |
| `/warehouse/advances` | Advance payments |
| `/warehouse/ledger` | Retailer ledger |
| `/warehouse/reports` | Warehouse reports |
| `/warehouse/reports/stock-movement` | Stock movement |
| `/warehouse/reports/expiry` | Expiry reports |
| `/warehouse/reports/picking` | Picking performance |
| `/warehouse/notifications` | Warehouse alerts |
| `/warehouse/profile` | Staff profile |

### Warehouse operational screens

![pharmaceutical medicine warehouse inventory management shelves barcode scanning]()

**Inventory management**

![warehouse worker scanning pharmaceutical medicine barcode cartons]()

**Barcode scanning**

![warehouse medicine order picking packing workstation]()

**Order picking**

![pharmaceutical wholesale cartons dispatch loading warehouse]()

**Dispatch management**

Important drawers, dialogs and full-screen workflows:

- Add medicine SKU.
- Receive supplier purchase invoice.
- Scan barcode.
- Add stock batch.
- Allocate stock using FEFO.
- Generate picking slip.
- Confirm picked quantity.
- Pack and seal cartons.
- Print carton labels.
- Create delivery challan.
- Assign delivery person.
- Generate GST invoice.
- Process challan return.
- Process invoice return.
- Record advance payment.
- Resolve inventory discrepancy.

---

## 7. Delivery Boy — Complete mobile application

**Role 4** **Delivery Partner**

The delivery application should be mobile-first. Do not simply shrink the desktop dashboard to fit a phone.

Recommended base route: `/delivery`

| Route | Screen |
|---|---|
| `/delivery` | Delivery home |
| `/delivery/onboarding` | Delivery onboarding |
| `/delivery/verification` | Identity verification |
| `/delivery/dashboard` | Daily delivery dashboard |
| `/delivery/assignments` | Assigned deliveries |
| `/delivery/assignments/new` | New assignment alert |
| `/delivery/assignments/[id]` | Delivery details |
| `/delivery/trips` | Delivery trips |
| `/delivery/trips/[id]` | Trip details |
| `/delivery/routes` | Route overview |
| `/delivery/navigation/[id]` | Navigation |
| `/delivery/pickup` | Warehouse pickup |
| `/delivery/pickup/[id]` | Pickup verification |
| `/delivery/in-transit` | Active delivery |
| `/delivery/stops/[id]` | Individual pharmacy stop |
| `/delivery/verification/[id]` | Customer verification |
| `/delivery/signature/[id]` | Digital signature |
| `/delivery/proof/[id]` | Proof of delivery |
| `/delivery/camera/[id]` | Delivery photo capture |
| `/delivery/payment/[id]` | Collect payment |
| `/delivery/failed/[id]` | Failed delivery |
| `/delivery/returns/[id]` | Return to warehouse |
| `/delivery/history` | Delivery history |
| `/delivery/earnings` | Collection summary |
| `/delivery/cash-settlement` | Cash settlement |
| `/delivery/notifications` | Notifications |
| `/delivery/profile` | Personal profile |
| `/delivery/vehicle` | Vehicle information |
| `/delivery/help` | Help and support |
| `/delivery/settings` | App settings |

### Delivery application screen flow

<AsyncImageGroup query={["modern courier delivery mobile app dashboard assigned deliveries UI","mobile courier route navigation multiple delivery stops interface","mobile delivery proof of delivery digital signature capture app UI","mobile courier cash collection payment confirmation app UI"]} aspectRatio="3:4" layout="carousel"/>

- **Delivery dashboard**

Today's assigned orders, completed deliveries, pending stops and collections.

- **New assignment notification**

Order number, pharmacy address, carton count and expected amount.

- **Warehouse pickup**

Verify cartons against the delivery challan and confirm physical handover.

- **Route navigation**

Show all assigned pharmacy destinations in optimized visit order.

- **Retailer handover**

Verify shop identity, delivered quantities and rejected items.

- **Signature and POD**

Capture digital signature, shop stamp and delivery photograph.

- **Payment collection**

Cash, UPI and other authorized payment methods with receipt.

- **Delivery completion**

Upload POD and synchronize delivery status with the warehouse.

- **Cash settlement**

Submit collected cash and reconcile pending collections.

**Critical requirement:** The delivery app must support offline operation. A courier should be able to access previously synchronized assignments, record a signature and queue delivery confirmation when connectivity is unavailable. Synchronization must happen when connectivity returns.

---

## 8. Retail Shopkeeper / Chemist — Complete mobile application

**Role 5** **Retail Pharmacy Customer**

This is one of the most important applications in Pharmacy Fantasy.

Your earlier requirement was that chemists should be able to install the app, browse medicines, view wholesale prices and ratings, and eventually place orders.

The application should make purchasing medicines as simple as ordering from a modern B2B commerce application.

Recommended base route: `/retail`

<AsyncImageGroup query={["modern pharmaceutical wholesale B2B mobile app home screen medicine catalog","pharmacy medicine product catalog mobile shopping app interface","medicine shopping cart checkout mobile application interface","pharmacy B2B mobile order tracking screen interface"]} aspectRatio="3:4" layout="carousel"/>

### Retailer routes

| Route | Screen |
|---|---|
| `/retail` | Retailer app home |
| `/retail/onboarding` | Shop onboarding |
| `/retail/verification` | Shop verification |
| `/retail/dashboard` | Retailer dashboard |
| `/retail/catalog` | Complete medicine catalog |
| `/retail/catalog/search` | Medicine search |
| `/retail/catalog/categories` | Medicine categories |
| `/retail/catalog/brands` | Brand directory |
| `/retail/catalog/[id]` | Medicine details |
| `/retail/catalog/[id]/batches` | Available batch information, if authorized |
| `/retail/catalog/offers` | Available medicine offers |
| `/retail/catalog/schemes` | Trade discount schemes |
| `/retail/favourites` | Favourite medicines |
| `/retail/recently-viewed` | Recently viewed medicines |
| `/retail/cart` | Shopping cart |
| `/retail/cart/review` | Order review |
| `/retail/checkout` | Checkout |
| `/retail/checkout/address` | Delivery address |
| `/retail/checkout/payment` | Payment method |
| `/retail/checkout/confirmation` | Order confirmation |
| `/retail/orders` | My orders |
| `/retail/orders/active` | Active orders |
| `/retail/orders/[id]` | Order details |
| `/retail/orders/[id]/tracking` | Delivery tracking |
| `/retail/orders/[id]/invoice` | Invoice details |
| `/retail/orders/[id]/returns` | Request return |
| `/retail/orders/history` | Previous orders |
| `/retail/reorder` | Reorder medicines |
| `/retail/invoices` | Invoice history |
| `/retail/invoices/[id]` | Invoice details |
| `/retail/challans` | Delivery challans |
| `/retail/payments` | Payment history |
| `/retail/payments/make` | Make payment |
| `/retail/payments/[id]` | Payment details |
| `/retail/ledger` | Account ledger |
| `/retail/ledger/statement` | Account statement |
| `/retail/credit` | Credit limit and availability |
| `/retail/advances` | Advance payment records |
| `/retail/returns` | Return history |
| `/retail/notifications` | Notifications |
| `/retail/support` | Customer support |
| `/retail/support/tickets` | Support tickets |
| `/retail/support/tickets/create` | Create support ticket |
| `/retail/profile` | My profile |
| `/retail/shop-profile` | Pharmacy details |
| `/retail/shop-profile/licenses` | Drug licenses |
| `/retail/shop-profile/gst` | GST information |
| `/retail/addresses` | Delivery addresses |
| `/retail/team` | Shop employees, if enabled |
| `/retail/settings` | App preferences |
| `/retail/help` | Help center |

### Retailer home screen components

GOOD MORNING · YOUR PHARMACY

### Find your medicines

Search medicine, brand or composition

**My orders**
Track purchases

**Schemes**
Trade discounts

**My credit**
Available balance

**Invoices**
Billing history

**Medicine categories**

![medicine tablets pharmaceutical blister packs]()

*Tablets*

![pharmaceutical medicine syrup bottles]()

*Syrups*

![pharmaceutical capsule blister packs]()

*Capsules*

---

Home
Categories
Cart
Orders
Account

### Medicine detail screen — mandatory fields

Each medicine should display:

- Medicine brand name.
- Generic composition.
- Manufacturer.
- Strength and dosage form.
- Pack size.
- HSN code, where appropriate.
- MRP.
- Wholesale trade rate.
- DIS1 and DIS2 discounts.
- Applicable schemes and free quantities.
- GST breakdown.
- Available / unavailable status.
- Minimum order quantity, if applicable.
- Quantity selector.
- Add to cart.
- Product information and ratings.

The exact stock quantity, purchase cost and batch-level information must be governed by retailer permissions and commercial policy.

### Retail ordering flow

**01**

**Browse medicines**
Search brands, compositions and categories.

**02**

**Add to cart**
Select quantities and schemes.

**03**

**Review pricing**
See discounts, GST and final bill.

**04**

**Credit validation**
Check available credit before submission.

**05**

**Place order**
Order enters the live warehouse queue.

**06**

**Track fulfillment**
Confirmed → Picking → Packed.

**07**

**Delivery**
Track courier and receive goods.

**08**

**Invoice and ledger**
View invoice and update account records.

---

## 9. Supplier / Stockist — Proposed partner portal

This is the additional business-facing application I recommend adding to the long-term Pharmacy Fantasy architecture.

A pharmaceutical stockist or distributor should be able to join the platform, submit company information and supply medicines to your warehouse.

Recommended base route: `/partner`

| Route | Screen |
|---|---|
| `/partner` | Partner landing |
| `/partner/register` | Supplier registration |
| `/partner/login` | Partner login |
| `/partner/onboarding` | Company onboarding |
| `/partner/verification` | GSTIN and license verification |
| `/partner/dashboard` | Supplier dashboard |
| `/partner/company` | Company profile |
| `/partner/licenses` | License documents |
| `/partner/catalog` | Supplier product catalog |
| `/partner/catalog/create` | Add product offer |
| `/partner/catalog/[id]` | Offer details |
| `/partner/price-lists` | Wholesale price lists |
| `/partner/schemes` | Manufacturer schemes |
| `/partner/purchase-orders` | Purchase orders received |
| `/partner/purchase-orders/[id]` | Purchase order details |
| `/partner/purchase-orders/[id]/confirm` | Confirm order |
| `/partner/dispatches` | Dispatch management |
| `/partner/dispatches/create` | Create dispatch |
| `/partner/dispatches/[id]` | Dispatch details |
| `/partner/invoices` | Supplier invoices |
| `/partner/invoices/[id]` | Invoice details |
| `/partner/payments` | Payment status |
| `/partner/ledger` | Supplier ledger |
| `/partner/returns` | Purchase returns |
| `/partner/notifications` | Notifications |
| `/partner/support` | Partner support |
| `/partner/profile` | Profile |
| `/partner/settings` | Settings |

### Supplier onboarding screens

1. Company name and business type.
2. GSTIN.
3. Drug License details.
4. Authorized representative.
5. Business address.
6. Bank account verification.
7. Product and brand portfolio.
8. Document upload.
9. Verification status.
10. Agreement acceptance.

**Important:** Supplier registration should not automatically authorize a supplier to publish medicines or accept purchase orders. Admin verification and commercial approval must come first.

---

## 10. Shared account, notification and support screens

These screens should be reusable across all five existing roles and the proposed supplier role, with permissions controlling which information is visible.

| Route | Screen |
|---|---|
| `/account/profile` | Personal profile |
| `/account/security` | Security settings |
| `/account/change-password` | Change password |
| `/account/sessions` | Active sessions |
| `/account/notifications` | Notification preferences |
| `/account/language` | Language preferences |
| `/account/theme` | Appearance preferences |
| `/notifications` | Notification center |
| `/notifications/[id]` | Notification details |
| `/help` | Help center |
| `/help/articles` | Help articles |
| `/help/articles/[slug]` | Article details |
| `/support` | Support center |
| `/support/tickets` | My support tickets |
| `/support/tickets/[id]` | Ticket details |
| `/support/tickets/create` | Create ticket |
| `/legal/privacy` | Privacy information |
| `/legal/terms` | Terms and conditions |

### Notification categories

The notification center should support:

- New order received.
- Order confirmed.
- Order picking started.
- Order packed.
- Delivery assigned.
- Delivery started.
- Delivery completed.
- Delivery failed.
- Payment received.
- Payment overdue.
- Credit limit warning.
- New medicine added.
- Price changed.
- New scheme available.
- Stock availability changed.
- Batch expiry alert.
- Purchase invoice received.
- Supplier order confirmed.
- Return approved or rejected.
- Account verification.
- Security and login alerts.

Each notification should have a dedicated destination route, contextual information, read/unread status and appropriate action.

## 11. Native mobile application screen architecture

The mobile applications should use native-feeling navigation, rather than reproducing every desktop URL literally.

I recommend:

| Application | Primary navigation |
|---|---|
| Retailer | Home, Catalog, Cart, Orders, Account |
| Delivery | Home, Trips, Map, Earnings, Profile |
| Warehouse mobile (optional) | Queue, Scan, Inventory, Dispatch, Profile |
| Admin mobile (optional) | Overview, Orders, Approvals, Reports, Profile |

### Mobile-specific screens and features

![modern pharmacy mobile app bottom navigation interface]()

**Bottom navigation**

*Persistent navigation for primary tasks.*

![mobile medicine search filters product listing app interface]()

**Medicine discovery**

*Search, filter and product comparison.*

![mobile barcode scanner inventory app interface camera]()

**Barcode scanner**

*Warehouse receiving and picking.*

![mobile delivery route map courier app interface]()

**Delivery navigation**

*Multiple stops and navigation.*

Additional mobile requirements:

- Push notifications.
- Deep links to orders and invoices.
- Camera and document scanning.
- Barcode scanning.
- Digital signature capture.
- GPS location permissions.
- Background synchronization.
- Offline order and delivery data.
- Biometric app lock (optional).
- Bengali and English language support.
- Android back-button handling.
- Secure local storage.

---

## 12. Complete reusable drawers, modals and popups

A route inventory is not sufficient. Every major screen needs its own secondary interactions.

These should be implemented as reusable components and context-specific workflows.

| Module | Required interactions |
|---|---|
| Authentication | OTP modal, password reset, session expiry |
| Users | Add user, edit user, deactivate, assign role |
| Products | Add SKU, edit product, view details, barcode |
| Inventory | Add batch, edit batch, stock adjustment, stock audit |
| Purchases | New purchase, import CSV, verify supplier invoice |
| Orders | Create order, order detail, confirm, cancel |
| FEFO | Batch allocation, manual override, shortage resolution |
| Picking | Scan item, confirm quantity, report mismatch |
| Packing | Carton creation, label printing, packing confirmation |
| Delivery | Assign courier, pickup confirmation, route details |
| POD | Signature pad, camera, recipient verification |
| Invoices | Preview, print, PDF, email/share |
| Challans | Create, edit, print, return |
| Returns | Return request, inspection, approval, credit note |
| Payments | Record payment, verify transaction, receipt |
| Credit | Change limit, approve exception, credit warning |
| Suppliers | Add supplier, verify documents, approve supplier |
| Reports | Date filter, export, print, drill-down |
| Notifications | Notification detail, mark read, preferences |
| Settings | Confirmation, configuration, integration testing |

### Global application components

Every application should have a consistent set of components:

- Top navigation / application bar.
- Role-specific sidebar.
- Mobile drawer.
- Breadcrumbs.
- Global search.
- Notification center.
- User profile menu.
- Quick action menu.
- Search and filter panels.
- Data tables with pagination.
- Card and list views.
- Status badges.
- Progress indicators.
- Loading skeletons.
- Empty states.
- Error and retry screens.
- Confirmation dialogs.
- Toast notifications.
- Keyboard shortcuts.
- Responsive forms.
- Accessible focus management.

---

## 13. Core business modules and their screen dependencies

The following diagram represents the business flow that all the screens must support.

**Supplier / Stockist**
Purchase supply and supplier invoices

**Warehouse receiving**
Purchase entry · Batch · Expiry · Stock

**Medicine catalog**
SKU · Price · MRP · Scheme · Availability

**Retail Chemist**
Browse · Cart · Credit check · Place order

**Warehouse fulfillment**
Confirmation · FEFO · Picking · Packing

**Delivery partner**
Assignment · Pickup · Route · POD

**Chemist receives medicines**
Invoice · Payment · Ledger · Returns

All these workflows should update the same transactional backend, with real-time events where operationally necessary.

### Business rules that must drive screen behavior

1. FEFO allocation must use valid batches with the earliest expiry first.
2. Orders must validate available stock and approved retailer credit.
3. Retailers must never see another retailer's orders or account information.
4. Delivery cannot become completed without valid POD.
5. Pre-invoice challan returns and post-invoice sales returns must remain separate workflows.
6. Sales returns must generate the correct GST reversal and credit note.
7. Payments must update the retailer ledger without silently overwriting financial history.
8. Role changes and financial overrides must be auditable.
9. Stock adjustments must preserve batch-level traceability.
10. All money calculations must use consistent decimal precision and statutory rounding rules.

---

## 14. Recommended final URL architecture

One important improvement: avoid putting every role under `/dashboard`. Use separate route namespaces so navigation, access control and mobile deep links remain clean.

```
pharmacyfantasy.in/
│
├── Public website
│ ├── /
│ ├── /about
│ ├── /products
│ ├── /categories
│ ├── /manufacturers
│ ├── /for-pharmacies
│ ├── /for-distributors
│ ├── /become-a-partner
│ ├── /contact
│ └── /support
│
├── Authentication
│ ├── /login
│ ├── /register
│ ├── /forgot-password
│ ├── /reset-password
│ └── /verify-phone
│
├── /super-admin
│ ├── /overview
│ ├── /users
│ ├── /roles
│ ├── /organizations
│ ├── /warehouses
│ ├── /suppliers
│ ├── /products
│ ├── /inventory
│ ├── /orders
│ ├── /deliveries
│ ├── /finance
│ ├── /reports
│ ├── /audit-logs
│ └── /settings
│
├── /admin
│ ├── /overview
│ ├── /shopkeepers
│ ├── /staff
│ ├── /suppliers
│ ├── /orders
│ ├── /inventory
│ ├── /deliveries
│ ├── /credit-management
│ ├── /payments
│ └── /reports
│
├── /warehouse
│ ├── /overview
│ ├── /products
│ ├── /inventory
│ ├── /batches
│ ├── /purchases
│ ├── /orders
│ ├── /picking
│ ├── /packing
│ ├── /dispatch
│ ├── /challans
│ ├── /invoices
│ ├── /returns
│ └── /payments
│
├── /retail
│ ├── /home
│ ├── /catalog
│ ├── /search
│ ├── /categories
│ ├── /schemes
│ ├── /cart
│ ├── /checkout
│ ├── /orders
│ ├── /tracking
│ ├── /invoices
│ ├── /payments
│ ├── /ledger
│ ├── /returns
│ └── /account
│
├── /delivery
│ ├── /home
│ ├── /assignments
│ ├── /trips
│ ├── /routes
│ ├── /pickup
│ ├── /navigation
│ ├── /proof-of-delivery
│ ├── /payments
│ ├── /settlements
│ └── /profile
│
├── /partner
│ ├── /overview
│ ├── /company
│ ├── /verification
│ ├── /catalog
│ ├── /price-lists
│ ├── /purchase-orders
│ ├── /dispatches
│ ├── /invoices
│ ├── /payments
│ └── /ledger
│
└── Shared
├── /notifications
├── /help
├── /support
├── /account
└── /legal
```

The detailed routes in the previous sections should be implemented as nested routes under these namespaces.

For an existing deployment, retain the old `/dashboard/...` URLs temporarily and redirect authenticated users to their new role-specific routes. Do not break existing bookmarks or API clients.

## 15. Screen states required for every major page

Every screen should be designed beyond its default successful state.

| State | Required design |
|---|---|
| Default | Normal populated screen |
| Loading | Skeleton and progress |
| Empty | No data available |
| Error | Error explanation and retry |
| Offline | Connection unavailable |
| Restricted | Permission denied |
| Pending | Waiting for approval |
| Success | Completed operation |
| Partial | Some items processed |
| Warning | Expiry, credit or stock warning |
| Confirmation | User action confirmation |
| Mobile | Responsive compact version |

For example, the orders page needs separate screens or states for placed, confirmed, picking, packed, dispatched, delivered, failed, cancelled and returned orders.

## 16. UI/UX design requirements

The uploaded UI/UX audit identified serious existing problems: zero responsive media queries, accessibility gaps, hardcoded dark-mode colors, missing reusable components and poor mobile table behavior. These must be resolved before production. <FileCite ref_id="turn0file10"/>

My recommendations:

| Area | Design requirement |
|---|---|
| Desktop | Enterprise operations workspace |
| Tablet | Responsive split-panel workspace |
| Mobile | Native-style task-oriented experience |
| Typography | Clear pharmaceutical and financial data hierarchy |
| Icons | Consistent Lucide SVG icons |
| Styling | Semantic CSS and reusable design tokens |
| Themes | Light and dark |
| Language | Bengali and English |
| Accessibility | WCAG 2.1 AA target |
| Tables | Responsive, sticky headers and pagination |
| Forms | Inline validation and clear errors |
| Notifications | Real-time updates and push |
| Navigation | Role-specific menus and breadcrumbs |

## 17. Recommended implementation priority

Do not attempt to build every proposed screen simultaneously. Build the complete business flow first.

**Phase 1 — Foundation**
**Critical**

Public website, authentication, RBAC, users, organization and company settings.

---

**Phase 2 — Medicine and inventory**

Product master, supplier records, purchases, batch management, FEFO, expiry and stock audits.

---

**Phase 3 — Retail commerce**

Chemist app, catalog, pricing, schemes, cart, checkout, credit checks and orders.

---

**Phase 4 — Warehouse operations**

Real-time order queue, picking, packing, challans, invoices and returns.

---

**Phase 5 — Delivery**

Delivery mobile app, assignments, GPS, navigation, POD, collections and settlement.

---

**Phase 6 — Finance and reporting**

Ledger, advances, credit management, reconciliation, GST and analytics.

---

**Phase 7 — Supplier portal**

Partner registration, verification, supplier catalog, purchase orders and dispatches.

---

**Phase 8 — Enterprise expansion**

Multi-warehouse, integrations, offline synchronization, advanced analytics, automated replenishment and statutory integrations.

## 18. Important decisions to finalize before designing all screens

There are four architectural details that need to be resolved rather than silently assumed.

**1. Supplier / Stockist access**

---

**2. Chemist registration and medicine pricing**

---

**3. Mobile application technology**

---

**4. Warehouse architecture**

---

**5. 24/7 operational availability**

## 19. Final recommendation

The current `pages.md` documents 13 primary screens, while this expanded architecture covers the additional business workflows, role-specific workspaces, mobile experiences and operational states. <FileCite ref_id="turn0file6"/>

I recommend treating the inventory above as the master screen specification, with individual page counts finalized after route deduplication and screen-state mapping.

**One important distinction:** 24/7 platform availability means the software, APIs, order intake, notifications and monitoring remain available continuously. It does not automatically mean medicines can be dispatched at every hour.

The next useful deliverable is a single `PHARMACY_FANTASY_MASTER_SCREEN_INVENTORY.md` containing every route, screen ID, role permission, web/mobile variant, component, drawer, popup, screen state and API dependency, so designers and AI coding agents can implement and test the entire platform without missing screens.

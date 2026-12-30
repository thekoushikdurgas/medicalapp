# Pharmacy Fantasy — Complete user responsibilities, actions and workflow map

The platform should be designed around **five authenticated user roles**, plus public visitors and external suppliers. The key is to define not only what each user can do individually, but also how one user's action creates work for another user.

The existing Pharmacy Fantasy documentation establishes the five-role hierarchy and the core modules: product catalog, inventory, orders, invoices, delivery challans, returns, payments, credit and reports. <FileCite ref_id="turn13file1" /> <FileCite ref_id="turn13file2" />

I’m applying your later V1 decisions where older documentation differs: **chemist verification before protected purchasing, multi-warehouse support, admin-managed suppliers, and a 24/7 digital platform**. The older `pages.md` describes only 13 application screens and instant activation; that is not sufficient for the finalized V1 workflow. <FileCite ref_id="turn13file2" />

## 1. User types and their operating boundaries

| User type | Main responsibility | Main application | Data and actions they control |
|---|---|---|---|
| Public visitor | Discover Pharmacy Fantasy and request access | Public website | Public information and registration |
| Super Admin | Govern the complete business and platform | Admin workspace | Global configuration, users, branches, warehouses, finance, audit |
| Operations Admin | Run daily wholesale operations | Admin workspace | Chemist verification, supplier procurement, orders, dispatch, collections |
| Warehouse Staff | Manage physical stock and fulfill orders | Warehouse workspace | Receiving, batches, FEFO, picking, packing, transfers, dispatch |
| Delivery Boy | Complete assigned deliveries | Android app | Trips, pickup, navigation, POD, collections, failed deliveries |
| Retail Shopkeeper / Chemist | Purchase medicines and manage their shop account | Chemist PWA | Catalog, cart, orders, invoices, payments, credit and returns |
| External supplier / stockist / manufacturer | Supply medicines and resolve procurement issues | Outside the platform in V1 | Quotations, PO confirmation, goods, invoices and supplier queries; no login |

**Important:** Supplier is an external business party, not a sixth V1 login role. Operations Admin maintains supplier records and procurement activity inside the platform.

## 2. Online and physical responsibilities

Every workflow has three connected environments:

**A. Online — outside the platform**

Website discovery, phone calls, email, WhatsApp, supplier communication, payment-provider services, maps and notifications.

---

**B. Inside Pharmacy Fantasy**

Dashboards, routes, forms, search, approvals, inventory, orders, financial records, notifications, reports and audit logs.

---

**C. Local — physical business operations**

Supplier goods receiving, warehouse rack storage, barcode scanning, picking, packing, vehicle handover, delivery, signature, cash collection and physical stock audits.

The platform should connect these environments through recorded events. For example, a supplier may confirm a purchase order by phone, but the purchase order confirmation must be recorded by authorized staff in Pharmacy Fantasy. A delivery may happen physically, but its completion must be supported by a recorded proof of delivery.

## 3. Responsibilities and actions for each user

### 3.1 Public visitor / prospective chemist

**Routes:** `/`, `/about`, `/how-it-works`, `/products`, `/categories`, `/brands`, `/manufacturers`, `/for-pharmacies`, `/for-distributors`, `/contact`, `/faq`, `/support`, `/login`, `/register`.

| Screen or section | Actions |
|---|---|
| Homepage | View platform information, service areas and portal links |
| Products and categories | Browse permitted public catalog information |
| Brands and manufacturers | Explore product brands and manufacturers |
| For pharmacies | Understand wholesale purchasing and registration |
| For distributors | Understand supplier relationship process |
| Contact and support | Submit enquiry or contact business |
| Registration | Start chemist or delivery registration |
| Login | Enter existing account |
| Legal pages | Read privacy, terms, returns and delivery policies |

**Flow:** Visitor → Public website → Registration → Account created → Verification or staff onboarding → Correct role workspace.

Public visitors must not see protected trade prices, exact warehouse quantities, purchase rates, customer ledgers or private business data.

### 3.2 Super Admin

**Routes:** `/super-admin/*`

| Module | Responsibilities and actions |
|---|---|
| Dashboard | Review overall sales, orders, stock, credit exposure and operational alerts |
| Organizations and branches | Create, edit, activate and manage business locations |
| Warehouses | Create warehouses, configure locations and assign warehouse users |
| Users and roles | Create users, assign roles, change permissions, deactivate accounts |
| Chemist governance | Review verification status, escalations and account restrictions |
| Supplier master | Create and manage supplier records and supplier relationships |
| Product master | Manage products, brands, categories, HSN and tax configuration |
| Inventory oversight | Monitor stock, batches, expiry, adjustments and transfers |
| Orders | Review all orders, escalations and exceptional cancellations |
| Procurement | Review purchases, supplier invoices and purchase performance |
| Delivery | Review assignments, exceptions, tracking and POD |
| Finance | Review invoices, returns, credit notes, payments, advances and ledgers |
| Credit management | Set policy and authorize exceptional credit decisions |
| Reports | View consolidated sales, stock, tax, collections and profitability |
| Audit and security | Review login sessions, sensitive actions, access changes and system events |
| Settings | Manage company, warehouse, tax, delivery, notification and integration settings |

**Super Admin workflow**

1. Configure organization and branches.
2. Create warehouses and assign authorized staff.
3. Create Operations Admin accounts.
4. Establish supplier, product and pricing governance.
5. Review chemist verification and credit escalations.
6. Monitor purchases, orders, inventory and deliveries.
7. Review financial and tax reports.
8. Investigate exceptions and approve authorized overrides.

Super Admin has global authority, but sensitive financial and stock changes must remain auditable rather than silently rewriting history.

### 3.3 Operations Admin

**Routes:** `/admin/*`

| Module | Responsibilities and actions |
|---|---|
| Dashboard | See pending work, approvals, order queues and daily business performance |
| Chemists | Review applications, licenses, GSTIN, addresses and account status |
| Verification | Approve, reject or request corrected documents |
| Credit | Review credit applications, limits, outstanding balances and overdue accounts |
| Users | Create and manage warehouse and delivery staff; manage permitted accounts |
| Warehouses | Monitor warehouse capacity, stock and operational performance |
| Suppliers | Create supplier records, update contacts, collect quotations and maintain terms |
| Procurement | Create purchase orders, record supplier confirmations and monitor receipts |
| Products | Review product data, prices, tax and availability |
| Inventory | Monitor low stock, expiry, damaged stock and inter-warehouse transfers |
| Orders | Review orders, resolve shortages and authorize exceptional actions |
| Delivery | Assign delivery personnel, monitor routes and investigate failed deliveries |
| Finance | Review invoices, collections, payments, returns and customer ledgers |
| Reports | Sales, purchasing, inventory, tax, collections and warehouse performance |
| Support | Respond to chemist queries and operational complaints |

**Operations Admin workflow**

1. Receive new chemist registration.
2. Check documents and business information.
3. Approve or reject verification.
4. Separately review any credit request.
5. Record supplier quotations and create purchase orders.
6. Monitor supplier delivery and warehouse receipt.
7. Monitor chemist orders and warehouse fulfillment.
8. Assign delivery staff.
9. Review delivery proof and payment collection.
10. Reconcile ledger, returns and reports.

**Permission boundary:** Operations Admin cannot create or promote a Super Admin. The existing RBAC document explicitly establishes that restriction. <FileCite ref_id="turn13file1" />

### 3.4 Warehouse Staff

**Routes:** `/warehouse/*`

| Module | Responsibilities and actions |
|---|---|
| Warehouse selector | Select an assigned active warehouse |
| Dashboard | View inward stock, picking queue, packing queue, expiry and dispatch |
| Supplier receiving | Match incoming goods with purchase order and supplier invoice |
| Product SKU | Create or update permitted product information |
| Batch management | Record batch number, expiry, quantity and rates |
| Inventory | View exact warehouse stock and stock movements |
| Barcode scanner | Scan product and batch identifiers |
| Stock adjustment | Record breakage, damage, expiry and physical discrepancies |
| Expiry management | Identify near-expiry and expired batches |
| FEFO allocation | Allocate earliest-expiring eligible stock first |
| Order queue | View new chemist orders |
| Picking | Confirm item and quantity picked |
| Packing | Confirm cartons, quantities and packing status |
| Challans | Create, preview and issue delivery challans |
| Invoices | Generate and manage authorized tax invoices |
| Transfers | Dispatch and receive warehouse transfers |
| Returns | Inspect returned products and process the permitted return workflow |
| Advance payments | Record authorized retailer advance receipts |
| Reports | Stock movement, expiry, picking and transfer reports |

**Warehouse physical workflow**

Supplier delivery → Unload → Match invoice and purchase order → Inspect product → Check batch and expiry → Record goods receipt → Put away into racks → Update stock.

**Order workflow**

New order → Validate availability → Allocate eligible batches using FEFO → Pick → Scan/confirm → Pack → Generate dispatch documents → Handover to delivery staff.

The project documentation explicitly assigns receiving, batches, FEFO, order processing, invoices, challans and return handling to Warehouse Staff. <FileCite ref_id="turn13file1" />

### 3.5 Delivery Boy

**Application:** Native Android delivery app.
**Routes / deep links:** `/delivery/*`

| Screen | Responsibilities and actions |
|---|---|
| Onboarding | Submit personal, phone and vehicle information |
| Verification | View delivery account approval status |
| Dashboard | View today's assignments and collections |
| Availability | Set availability according to configured shifts |
| Assignments | Accept/view assigned delivery tasks |
| Trip details | View order, cartons, shop and destination |
| Route and navigation | Open navigation and follow assigned route |
| Pickup | Verify cartons and acknowledge warehouse handover |
| In transit | Update trip status |
| Delivery stop | Confirm arrival and recipient details |
| POD | Capture signature, stamp or proof image |
| Payment | Record authorized cash/UPI collection |
| Failed delivery | Record reason, evidence and return status |
| Returns | Return undelivered goods to warehouse |
| Settlement | Submit cash and collection reconciliation |
| History | Review completed and failed deliveries |

**Delivery status flow**

**{i+1}. {s}**

The existing screen specification requires signature or proof capture before delivery is marked delivered. <FileCite ref_id="turn13file2" />

### 3.6 Retail Shopkeeper / Chemist

**Application:** Mobile-first PWA.
**Routes:** `/retail/*`

| Module | Responsibilities and actions |
|---|---|
| Registration | Register shop, owner and contact details |
| Documents | Upload Drug License, GSTIN and required business documents |
| Verification | Check pending, approved, rejected or correction-required status |
| Dashboard | See order progress, credit headroom, invoices and alerts |
| Catalog | Search medicines by name, composition, brand or category |
| Product details | View permitted pack sizes, rates and schemes |
| Favourites | Save frequently purchased medicines |
| Cart | Add items, edit quantities and remove products |
| Checkout | Select delivery address, eligible warehouse and payment method |
| Orders | Place, review, cancel when allowed and reorder |
| Tracking | Follow dispatch and delivery progress |
| Invoices | View and download own invoices |
| Challans | View own dispatch challans |
| Payments | View and make payments through supported methods |
| Ledger | Review own debit, credit and balance entries |
| Credit | View approved credit limit and available headroom |
| Advances | View advance payment receipts and balances |
| Returns | Submit shortage, damage or eligible return requests |
| Support | Create and track support tickets |
| Profile | Maintain shop, address, license and authorized team details |

**Chemist account flow**

Registration → Document submission → Admin review → Verification approved → Protected catalog access → Order placement.

Credit has a separate approval process. A verified chemist does not automatically receive credit.

**Order flow**

Browse → Product details → Add to cart → Review quantities and price → Select delivery details → Validate payment/credit eligibility → Place order → Track order → Receive medicines → Review invoice and ledger.

Pending or rejected accounts must not receive protected trade pricing or purchasing access. The user's own invoices, payments and orders are the only records visible to that chemist.

### 3.7 External supplier / stockist / manufacturer

**V1 access:** No independent supplier login or supplier portal.

| External activity | What happens inside Pharmacy Fantasy |
|---|---|
| Supplier provides price list | Admin records quotation and rates |
| Supplier confirms availability | Admin updates purchase order |
| Supplier receives purchase order | Admin records sent/confirmed status |
| Supplier dispatches goods | Warehouse expects an inward receipt |
| Supplier delivers medicines | Warehouse checks quantity, batch, expiry and condition |
| Supplier provides invoice | Warehouse/Admin records supplier invoice |
| Supplier reports shortage or replacement | Admin records discrepancy and resolution |
| Supplier requests payment | Finance/Admin reviews payable and records settlement |

A future supplier portal can be added separately, but should not be treated as part of the finalized V1 user-role structure.

## 4. Multi-user workflows — how users work together

This is the most important part of the system. Each workflow needs a clear initiating user, responsible user, next user, status transition, notification and audit record.

### Flow 1 — Chemist registration and verification

- **Chemist — `/retail/onboarding`**

Creates account, enters shop details and uploads documents.

- **System — `/admin/verifications`**

Creates a verification case and alerts Operations Admin.

- **Operations Admin — `/admin/verifications/[id]`**

Reviews documents, checks details and approves, rejects or requests corrections.

- **Chemist — `/retail/verification`**

Receives status and can submit corrected documents.

- **Operations Admin / Super Admin**

Handles escalations and exceptional cases.

**Final state: Verified or rejected**

Required events:
- `CHEMIST_REGISTERED`
- `DOCUMENTS_SUBMITTED`
- `VERIFICATION_ASSIGNED`
- `DOCUMENTS_CORRECTION_REQUESTED`
- `CHEMIST_VERIFIED`
- `CHEMIST_REJECTED`
- `CHEMIST_SUSPENDED`

**Separate credit workflow:** Chemist → Credit request → Operations Admin review → Credit decision → Chemist sees approved limit. The verification decision must not automatically approve credit.

### Flow 2 — Supplier procurement and warehouse receiving

- **Operations Admin:** Select supplier and prepare purchase order.

- **External supplier:** Receives PO, confirms availability and dispatches goods outside the platform.

- **Operations Admin:** Records supplier confirmation and expected delivery.

- **Warehouse Staff:** Receives goods and matches PO, invoice and physical quantities.

- **Warehouse Staff:** Records batches, expiry, rates, damage and accepted quantities.

- **System:** Updates warehouse inventory and records stock movements.

- **Operations Admin / Super Admin:** Reviews discrepancies, purchase cost and supplier performance.

Required screens:
- `/admin/suppliers`
- `/admin/purchases`
- `/admin/purchases/[id]`
- `/warehouse/purchases`
- `/warehouse/purchases/[id]`
- `/warehouse/receiving`
- `/warehouse/batches`
- `/warehouse/inventory`
- `/super-admin/reports/purchases`

Required controls:
- PO approval, dispatch confirmation, partial receipt, over-receipt handling, short receipt, damaged stock, duplicate invoice detection, batch validation, expiry validation and supplier credit/debit adjustments.

### Flow 3 — Chemist order to warehouse fulfillment

- **Chemist:** Creates cart and submits order.

- **System:** Checks verification, product availability, pricing, warehouse eligibility and credit/payment rules.

- **Operations Admin:** Reviews exceptions, shortages or orders requiring approval.

- **Warehouse Staff:** Receives the new order in the live queue.

- **Warehouse Staff:** Confirms, allocates batches using FEFO, picks and packs.

- **System:** Updates the order and sends status notifications.

- **Chemist:** Tracks the order in the PWA.

Recommended order lifecycle

**{i+1}**
{s}

Not every order needs an admin approval step. Normal validated orders can move directly to warehouse processing. Exceptions should create an admin task rather than silently blocking the queue.

**Important exception paths:**
- Product unavailable → Partial fulfillment, substitute suggestion if permitted, or order revision.
- Credit exceeded → Payment required or authorized credit exception.
- Chemist cancellation → Allowed only in permitted pre-processing states.
- Batch unavailable or expired → Reallocation, never dispatch an ineligible batch.
- Warehouse shortage → Record discrepancy and notify Operations Admin and Chemist.

### Flow 4 — Packing, dispatch, delivery and proof

| Step | Responsible user | Screen / action | Next user |
|---|---|---|---|
| 1. Order packed | Warehouse | Packing completion | Operations Admin / dispatch |
| 2. Documents prepared | Authorized Warehouse / Admin | Invoice and delivery challan | Delivery Boy |
| 3. Delivery assigned | Operations Admin | `/admin/deliveries/assignments` | Delivery Boy |
| 4. Goods handed over | Warehouse + Delivery | Pickup scan and acknowledgement | Delivery Boy |
| 5. Delivery executed | Delivery Boy | Route, stop and navigation | Chemist |
| 6. Goods accepted | Chemist + Delivery Boy | Quantity check and signature/POD | Delivery Boy |
| 7. Payment collected | Delivery Boy or authorized cashier | Payment receipt | Finance/Admin |
| 8. Delivery closed | System + Operations Admin | Status and settlement review | Chemist |

A delivery assignment should contain:
- Order and challan references.
- Warehouse and pickup details.
- Delivery destination and recipient.
- Carton and package counts.
- Expected payment collection, if applicable.
- Assigned delivery person and trip.
- POD requirement and delivery instructions.

**Failed delivery:** Delivery Boy records the reason and evidence → goods are returned to the warehouse → Warehouse Staff verifies returned goods → Operations Admin resolves the order and any financial impact.

### Flow 5 — Invoice, payment, ledger and advance

1. Authorized staff generates invoice for the appropriate order.
2. System calculates taxable amount, discounts and GST.
3. Chemist receives invoice in their account.
4. Chemist pays using supported methods or authorized credit.
5. Payment provider or authorized cashier supplies confirmation.
6. Finance/Admin or authorized staff verifies the transaction.
7. System records a ledger credit/payment entry.
8. Chemist sees updated outstanding balance and receipt.
9. Super Admin and Operations Admin review reconciliation.

**Important:** A payment attempt is not the same as a confirmed payment. The ledger should only be updated according to the verified payment event. Duplicate payment callbacks must not create duplicate ledger entries.

### Flow 6 — Returns, credit notes and refunds

| Stage | Responsible user | Action |
|---|---|---|
| Request | Chemist | Submit item, quantity, reason and evidence |
| Review | Operations Admin | Check eligibility and invoice/challan reference |
| Physical return | Delivery / Chemist | Arrange return according to policy |
| Inspection | Warehouse Staff | Check batch, condition, expiry and quantity |
| Decision | Authorized Admin / finance | Approve, reject or request more information |
| Financial document | Authorized staff | Issue credit note or other applicable adjustment |
| Ledger | System | Record credit/refund adjustment |
| Closure | Chemist | See final return and account status |

Two separate workflows are required:

- **Challan return:** Goods rejected before invoice finalization.
- **Invoice return:** Goods returned after invoicing, potentially requiring a GST-adjusted credit note.

The project screen specification already distinguishes these return types. <FileCite ref_id="turn13file2" />

### Flow 7 — Multi-warehouse transfer

**Initiator:** Operations Admin or authorized Warehouse Staff.

1. Source warehouse requests or prepares transfer.
2. Destination warehouse is selected.
3. Transfer items and quantities are recorded.
4. Required approval is obtained.
5. Source warehouse picks and dispatches goods.
6. Stock moves into an in-transit state.
7. Destination warehouse receives and checks goods.
8. Destination records accepted, short, damaged or rejected quantities.
9. System reconciles transfer and updates both warehouse inventories.
10. Admin reviews any discrepancy.

Never increase destination stock merely because a transfer was dispatched. Stock should be reconciled on verified receipt.

### Flow 8 — Notifications and support

| Trigger | Notification recipient | Required action |
|---|---|---|
| New chemist application | Operations Admin | Review application |
| Verification decision | Chemist | View status |
| Credit decision | Chemist | View limit and conditions |
| New order | Warehouse Staff | Process order |
| Order exception | Operations Admin | Resolve exception |
| Picking/packing complete | Dispatch/Admin | Prepare dispatch |
| Delivery assigned | Delivery Boy | Start trip |
| Delivery completed | Chemist and Admin | Review POD/status |
| Payment received | Chemist and finance | Verify receipt and ledger |
| Return submitted | Admin/Warehouse | Review and inspect |
| Low stock/near expiry | Warehouse and Admin | Replenish or take action |
| Transfer discrepancy | Both warehouses and Admin | Reconcile |

Notifications should link to the correct record, not just open a generic dashboard. Access must be rechecked when the recipient opens that link.

## 5. Cross-role responsibility matrix

This matrix shows which users participate in each business process.

Legend: **O** = owns the process, **A** = performs an action, **R** = reviews/approves, **V** = views status, **—** = no normal access.

| Business process | Super Admin | Operations Admin | Warehouse | Delivery | Chemist | Supplier |
|---|---:|---:|---:|---:|---:|---:|
| Platform configuration | O | A | — | — | — | — |
| User and role governance | O | A | — | — | — | — |
| Chemist registration | V | R | — | — | O | — |
| Chemist verification | R | O | — | — | A | — |
| Credit approval | R | O | — | — | A | — |
| Supplier onboarding | R | O | — | — | — | A (external information) |
| Supplier quotation | V | O | — | — | — | A |
| Purchase order | R | O | A (authorized preparation) | — | — | V / confirm externally |
| Supplier dispatch | V | R | A (receive) | — | — | O |
| Goods receipt | V | R | O | — | — | A (deliver) |
| Product master | R | A | A | — | V | — |
| Batch and inventory | R | A | O | — | V (limited) | — |
| Stock transfer | R | A / R | O (source and destination) | — | — | — |
| Wholesale order | V | R (exceptions) | A (fulfillment) | — | O | — |
| FEFO picking | V | R | O | — | V (status) | — |
| Packing and dispatch | V | R | O | A (pickup) | V | — |
| Delivery assignment | V | O | A (handover) | A (accept assignment) | V | — |
| Delivery and POD | V | R | A (handover) | O | A (acceptance) | — |
| Payment collection | R | R | A (if authorized) | A (if assigned) | A (pay) | — |
| Invoice and challan | R | R | A (authorized issue) | V | V (own documents) | — |
| Returns and inspection | R | R | A | A (physical return) | O (request) | — |
| Credit notes | R | O / authorized | A (if permitted) | — | V | — |
| Ledger reconciliation | R | O | A (authorized receipts) | A (collection handover) | V (own ledger) | — |
| Business reports | O | A | A (warehouse reports) | V (own trips) | V (own account) | — |
| Audit and security | O | A | V (limited) | V (own activity) | V (own activity) | — |

This is a proposed operating responsibility matrix based on the role descriptions and finalized V1 boundaries. It should be implemented as server-enforced permissions, not just hidden UI buttons.

## 6. Combined screens and routes required

The application needs shared screens as well as role-specific screens. These are the important cross-role routes to design and test.

| Screen / route | Users involved | Shared purpose |
|---|---|---|
| `/login` | All five roles | Authentication and role-based routing |
| `/notifications` | All roles | User-specific alerts |
| `/notifications/[id]` | All roles | Open related workflow record |
| `/account/profile` | All roles | Account and contact information |
| `/account/security` | All roles | Password, sessions and security |
| `/help` | All roles | Role-specific help |
| `/support/tickets` | Chemist, Admin, Super Admin | Support lifecycle |
| `/support/tickets/[id]` | Chemist, Admin | Discussion and resolution |
| `/admin/verifications/[id]` | Admin, Super Admin | Chemist verification |
| `/admin/purchases/[id]` | Admin, Warehouse | Purchase lifecycle |
| `/warehouse/purchases/[id]` | Warehouse, Admin | Goods receipt |
| `/warehouse/orders/[id]` | Warehouse, Admin | Order fulfillment |
| `/retail/orders/[id]` | Chemist, Warehouse, Admin | Order details with role-specific access |
| `/admin/deliveries/[id]` | Admin, Warehouse, Delivery | Dispatch and tracking |
| `/delivery/assignments/[id]` | Delivery, Admin | Assignment and pickup |
| `/retail/orders/[id]/tracking` | Chemist, Delivery, Admin | Delivery status |
| `/admin/invoices/[id]` | Admin, Warehouse | Invoice management |
| `/retail/invoices/[id]` | Chemist, Admin | Customer invoice |
| `/admin/returns/[id]` | Admin, Warehouse, Chemist | Return processing |
| `/admin/payments/[id]` | Admin, Super Admin, authorized staff | Payment reconciliation |
| `/retail/ledger` | Chemist, Admin | Own account ledger |
| `/warehouse/transfers/[id]` | Source warehouse, destination warehouse, Admin | Transfer lifecycle |

**Shared does not mean identical.** The same order record should have different actions depending on who opens it.

For example:

- Chemist sees order items, price, status, invoice and cancellation eligibility.
- Warehouse sees allocation, batch, picking, packing and dispatch controls.
- Operations Admin sees exception handling, assignment and escalation.
- Super Admin sees the complete record and audit history.
- Delivery Boy sees only assigned delivery information, not wholesale purchase costs or other customer data.

## 7. Important multi-user interaction screens

These screens require more than a simple list/detail page.

![enterprise admin dashboard approval management table user verification UI]()

**Verification workspace**

Applicant queue, document viewer, validation checklist, correction request, approve/reject controls, reviewer comments and status history.

---

![warehouse inventory management batch picking barcode scanning dashboard interface]()

**Warehouse order workspace**

New orders, batch allocation, barcode scanner, picking checklist, shortage resolution, packing and dispatch readiness.

---

![delivery logistics mobile application route stop proof of delivery screen]()

**Delivery workspace**

Assignment, trip route, pickup verification, delivery stop, recipient verification, signature, POD and collection.

---

![pharmacy wholesale ecommerce mobile app medicine catalog shopping cart interface]()

**Chemist purchasing workspace**

Product search, pack-size selection, trade price, schemes, cart, checkout, order tracking and ledger.

---

![financial accounts receivable customer ledger reconciliation dashboard interface]()

**Finance and reconciliation workspace**

Invoices, receipts, advances, payments, credit notes, customer ledger, outstanding balances and settlement exceptions.

## 8. Every important action should follow a standard interaction pattern

For every button, menu item, form, popup, drawer and status transition, implement these elements:

| Element | Required behavior |
|---|---|
| View | Display only authorized records |
| Create | Validate required fields and permissions |
| Edit | Validate allowed fields and current record state |
| Approve | Record approver, timestamp and decision |
| Reject | Require reason and notify relevant user |
| Request correction | Identify missing or invalid information |
| Assign | Validate assignee, workload and scope |
| Start | Check prerequisites before changing state |
| Complete | Validate required data and evidence |
| Cancel | Check cancellation policy and downstream impact |
| Return | Record reason, quantity and inspection state |
| Upload | Validate file type, size and ownership |
| Download | Enforce access to the underlying document |
| Notify | Send to the right recipient and track delivery |
| Audit | Record actor, action, object, time and outcome |

Each workflow screen should also include:
- Search, filters, sort, pagination and saved views.
- Empty, loading, success, error and offline states.
- Confirmation dialogs for irreversible actions.
- Activity timeline and status history.
- Role-aware actions and permission-denied states.
- Responsive behavior for mobile, tablet and desktop.

## 9. Special cases and rules that must be tested

| Situation | Expected system behavior |
|---|---|
| Chemist not verified | Block protected pricing, checkout and financial access |
| Chemist verified but credit not approved | Permit eligible prepaid ordering; do not grant credit |
| Chemist account suspended | Block new orders and show restriction reason |
| Warehouse staff assigned to multiple warehouses | Require active warehouse selection and scope records |
| Order contains items from different warehouses | Apply defined allocation/split-order policy |
| Two warehouse staff pick the same order | Prevent conflicting allocations and duplicate picking |
| Stock changes during checkout | Revalidate stock before order confirmation |
| Batch expires before dispatch | Block allocation/dispatch of invalid batch |
| Supplier delivers partial quantity | Record partial receipt and outstanding quantity |
| Duplicate supplier invoice | Detect and prevent duplicate purchase posting |
| Delivery Boy loses network | Save supported offline actions and synchronize safely |
| Recipient unavailable | Mark failed with reason and return workflow |
| POD missing | Do not complete delivery |
| Payment callback repeats | Do not post duplicate payment or ledger entry |
| Return already processed | Prevent duplicate credit note |
| Warehouse transfer has shortage | Record dispatched and received quantities separately |
| Admin loses permission | Invalidate or deny subsequent protected requests |
| Chemist opens another shop's URL | Return access denied |
| Delivery Boy opens unassigned order | Return access denied |
| User opens old notification | Recheck current record permission and status |

## 10. End-to-end system map

This is the overall operational flow connecting all user types.

**Public visitor / Chemist registration**

**Operations Admin — Verification and credit decision**

**Verified Chemist — Catalog and order**

**System — Price, stock, credit and order validation**

**Warehouse Staff — FEFO, picking, packing and documents**

**Operations Admin — Delivery assignment**

**Delivery Boy — Pickup, transport and POD**

**Chemist — Receives goods and checks invoice**

**Finance — Payment, ledger and reconciliation**

**Super Admin — Oversight, audit and reporting**

The supplier procurement and replenishment workflow runs in parallel with this sales flow, keeping warehouse stock available.

## 11. Final V1 implementation checklist

### 1. Administration
- Super Admin governance and global dashboard
- Operations Admin daily operations dashboard
- Chemist verification and separate credit approval
- Supplier master and purchase order management
- Branches, warehouses and warehouse assignments

### 2. Warehouse and procurement
- Product master and SKU management
- Purchase orders and supplier invoice recording
- Goods receiving and batch traceability
- Multi-warehouse inventory and transfers
- Expiry monitoring and FEFO
- Order queue, picking, packing and dispatch

### 3. Chemist and delivery
- Chemist PWA catalog and protected pricing
- Cart, checkout, order history and reorder
- Android delivery assignments and navigation
- Pickup, recipient verification and POD
- Offline delivery actions and synchronization

### 4. Finance and service
- Invoices and delivery challans
- Challan returns and invoice returns
- Credit notes and GST adjustments
- Payments, advances and customer ledger
- Collections and reconciliation
- Notifications and support tickets

### 5. Reliability and governance
- Audit log for sensitive actions
- Duplicate and concurrency protection
- Warehouse and customer data isolation
- Reports and exports
- 24/7 monitoring, backups and recovery tests
- Role-by-role end-to-end testing

**V1 delivery tracker**
**n+g.items.length,0)?"success":"info"}>/{groups.reduce((n,g)=>n+g.items.length,0)} completed**

n+g.items.length,0)*100}%`}/>

**{i+1}. **

---

## 12. Important gaps to resolve before development

These are not all settled by the source documents or the existing V1 decisions. They need explicit product rules before implementation:

1. **Order allocation:** Can an order be fulfilled from multiple warehouses, or must one warehouse fulfill the whole order?
2. **Order approval:** Which orders require Operations Admin approval, and which proceed automatically?
3. **Delivery assignment:** Can a delivery person handle multiple orders in one trip, and how are routes optimized?
4. **Payment policy:** Which methods are accepted, when is payment due, and who can verify cash or UPI?
5. **Invoice timing:** Is the GST invoice issued before dispatch, at dispatch or under a different approved business process?
6. **Returns policy:** Define time limits, eligible product conditions, batch matching and refund/credit-note rules.
7. **Warehouse sub-permissions:** Decide which staff can receive goods, change stock, issue invoices, approve adjustments and dispatch orders.
8. **24/7 operation:** Define automatic alerts, after-hours escalation, support coverage and warehouse/delivery operating shifts.

**My recommendation:** Make the workflow registry the source of truth for implementation. Each action should have a unique action ID, owning role, permitted roles, route, screen, prerequisites, state transition, API mutation, notification recipients, audit event and test cases. This will make it possible to test every individual screen and every interaction between users instead of merely checking that all pages load.

I can turn this into a complete `USER_RESPONSIBILITIES_AND_WORKFLOWS.md` specification with action IDs, route mappings, state machines, permission rules and end-to-end test scenarios for the Pharmacy Fantasy repository.

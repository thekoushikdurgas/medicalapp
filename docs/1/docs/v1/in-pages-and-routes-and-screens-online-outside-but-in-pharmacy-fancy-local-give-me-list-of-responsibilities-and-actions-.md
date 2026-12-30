# Pharmacy Fantasy — Responsibilities & Actions by User Type

The platform has five internal/user roles, with different responsibilities across the public internet, external business interactions and operations inside Pharmacy Fantasy.

The important distinction is:

- **Online / outside Pharmacy Fantasy:** Activities on the public website, phone, email, WhatsApp, external payment services, supplier interactions, maps and other external systems.
- **Inside Pharmacy Fantasy:** Activities performed through the website, admin portal, warehouse workspace, chemist PWA or delivery Android app.
- **Physical / local operations:** Activities performed at a pharmacy, warehouse, supplier premises or during delivery, which must be recorded or synchronized in Pharmacy Fantasy.

The final access decisions remain: suppliers are managed by admins, chemists require verification, the delivery app is native Android, the chemist app is a PWA, and warehouse operations are multi-location.

## 1. Complete responsibility map

### Pharmacy Fantasy business ecosystem

**External business ecosystem**

Suppliers · Manufacturers · Chemists · Banks · Payment gateways · Transport and maps · Communication services

**Pharmacy Fantasy platform**

**Super Admin**

*Governance and ownership*

**Operations Admin**

*Business operations*

**Warehouse Staff**

*Stock and fulfillment*

**Delivery Boy**

*Last-mile delivery*

**Retail Shopkeeper / Chemist**

*Verified buyer and customer account*

**Physical outcomes**

Procurement · Stock receiving · Medicine orders · Packing · Delivery · Payment · Returns · Reconciliation

## 2. Super Admin — Owner and platform governance

**Main responsibility:** Own the platform, control business policies, monitor the entire distribution network and ensure every user and transaction is accountable.

### A. Online / outside activities

- Review business performance and market expansion opportunities.
- Communicate with major manufacturers, distributors and business partners.
- Approve commercial agreements and strategic supplier relationships.
- Review external banking, payment gateway and service-provider accounts.
- Monitor infrastructure, hosting, domains and external integrations.
- Review regulatory and statutory requirements with qualified professionals.

### B. Inside Pharmacy Fantasy

| Module / screen | Responsibilities and actions |
|---|---|
| Global dashboard | View total sales, orders, inventory value, collections and outstanding balances |
| Organization | Create and manage legal/business entities |
| Branches | Add branches and configure business locations |
| Warehouses | Create, activate, suspend and configure warehouses |
| Users | Create, edit, deactivate and reactivate accounts |
| Roles and permissions | Define roles, policies and permission boundaries |
| Operations Admins | Appoint and manage administrators |
| Chemists | View verification, account and credit status |
| Suppliers | Create, review and manage supplier master records |
| Products | Govern medicine catalog and product data |
| Inventory | View consolidated stock and warehouse-level stock |
| Stock transfers | Monitor and authorize exceptional transfers |
| Orders | Monitor all orders and resolve escalations |
| Procurement | Monitor supplier purchases and costs |
| Delivery | Monitor delivery performance and unresolved exceptions |
| Invoices | Review statutory invoices and credit notes |
| Payments | Monitor payment collection and reconciliation |
| Credit management | Set policies and approve exceptional credit limits |
| Reports | Review financial, operational, tax and warehouse reports |
| Audit logs | Investigate user and transaction changes |
| Security | Monitor sessions, access and security events |
| Settings | Configure platform-wide business policies |
| Backup and recovery | Review backup health and recovery readiness |

### C. Physical / local responsibilities

- Visit warehouses and branches for operational audits.
- Review stock discrepancies and high-value inventory.
- Verify management reports against actual operations.
- Resolve escalated business disputes.
- Review warehouse and delivery performance.

### Important restrictions and controls

- Super Admin has platform-wide authority, but sensitive financial actions should still require reason codes and audit records.
- Critical changes should be attributable to the acting user.
- Do not silently edit historical invoices, payments or stock movements.

## 3. Operations Admin — Business and distribution operations

**Main responsibility:** Run day-to-day business operations, manage people and customers, coordinate suppliers, supervise orders and ensure each warehouse and delivery team performs correctly.

### A. Online / outside activities

- Contact suppliers and distributors for quotations and availability.
- Request updated price lists, schemes and purchase offers.
- Communicate with chemists about onboarding, orders and payment issues.
- Contact delivery personnel regarding route and delivery exceptions.
- Coordinate with banks and payment providers for payment issues.
- Communicate with manufacturers about product availability and recalls.
- Receive supplier invoices and supporting documents through approved channels.
- Handle customer complaints and business enquiries.

### B. Inside Pharmacy Fantasy

| Module / screen | Responsibilities and actions |
|---|---|
| Operations dashboard | Review pending orders, sales, collections, stock and overdue accounts |
| Chemist onboarding | Review new applications and submitted documents |
| Chemist verification | Verify drug licenses, business details and applicable GST records |
| Chemist accounts | Approve, suspend or reactivate retailer accounts |
| Credit management | Review and approve credit limits within delegated authority |
| Supplier management | Create supplier profiles, update contact and bank details, manage documents |
| Supplier procurement | Record quotations, purchase orders, supplier invoices and purchase history |
| Product catalog | Review product details, pricing and availability |
| Warehouse management | Assign staff, monitor warehouses and manage operating policies within authority |
| Inventory monitoring | Review stock, expiry, shortages and inter-warehouse transfer requests |
| Order management | Review, confirm, cancel or escalate orders according to permissions |
| Delivery management | Assign delivery personnel and monitor delayed or failed deliveries |
| Invoice management | Review invoices, challans, returns and credit notes |
| Payments | Monitor receipts, collections and payment discrepancies |
| Retailer ledger | Review outstanding balances and overdue accounts |
| Staff management | Create and manage warehouse and delivery users |
| Reports | Generate sales, purchasing, stock, tax and collection reports |
| Notifications | Send business announcements and operational alerts |
| Support | Resolve customer and staff tickets |

### C. Physical / local responsibilities

- Visit warehouses to inspect operational performance.
- Coordinate with suppliers for stock shortages or urgent replenishment.
- Review chemist documents where physical verification is needed.
- Coordinate dispatch priorities with warehouse staff.
- Verify cash and UPI collections against system records.
- Investigate failed deliveries, damaged stock and customer complaints.
- Conduct periodic stock and process audits.

### Important restrictions

- Cannot create or promote a Super Admin.
- Cannot access warehouses outside delegated scope unless explicitly granted.
- Cannot approve their own exceptional financial transactions where segregation of duties is required.
- Cannot create a supplier login in V1.

## 4. Warehouse Staff — Procurement, inventory and fulfillment

**Main responsibility:** Maintain accurate warehouse stock and fulfill approved chemist orders from receiving medicines to dispatch.

### A. Online / outside activities

- Receive supplier purchase invoices by email or other approved channels.
- Communicate with suppliers about shortages, damaged cartons and incorrect batches.
- Verify product and batch information against supplier documentation.
- Coordinate stock availability with Operations Admin.
- Contact delivery personnel about packed orders and dispatch readiness.
- Communicate with chemists through approved support channels for order-related issues.

### B. Inside Pharmacy Fantasy

| Module / screen | Responsibilities and actions |
|---|---|
| Warehouse selection | Select an authorized active warehouse |
| Warehouse dashboard | View pending orders, stock, expiry and dispatch queue |
| Supplier directory | View authorized supplier information |
| Purchase entry | Record supplier purchases and invoice details |
| Goods receiving | Receive and verify medicines against purchase records |
| Product master | Add or update medicine SKUs within permission |
| Batch management | Record batch number, expiry date, purchase rate and quantity |
| Inventory | View warehouse stock and stock movement |
| Barcode scanner | Scan product and batch barcodes |
| Stock adjustment | Record approved shortage, breakage, damage or discrepancy |
| Expiry management | Identify near-expiry and expired stock |
| FEFO allocation | Allocate eligible batches by earliest expiry |
| Order queue | View new orders assigned to the warehouse |
| Order confirmation | Confirm quantities and availability |
| Picking | Pick the required products and quantities |
| Packing | Pack cartons and confirm package details |
| Dispatch | Prepare goods for courier handover |
| Challans | Generate and print delivery challans |
| Invoices | Generate and manage GST invoices within delegated permissions |
| Returns | Inspect returned goods and record their condition |
| Credit notes | Process approved post-invoice returns |
| Payments | Record authorized cash, UPI or advance receipts |
| Stock transfers | Request, dispatch or receive inter-warehouse transfers |
| Reports | View stock movement, expiry, picking and dispatch reports |

### C. Physical / local responsibilities

- Receive medicine cartons at the warehouse.
- Check supplier invoice, product, batch, quantity and expiry.
- Inspect packaging and identify damaged goods.
- Store stock in the correct racks and locations.
- Scan medicines during receiving and picking.
- Conduct physical stock counts.
- Apply FEFO during picking.
- Pack, seal and label cartons.
- Hand over shipments to delivery personnel.
- Receive returned goods and physically inspect them.
- Separate expired, damaged, quarantined and saleable stock.
- Verify stock transfers between warehouses.

### Warehouse-specific actions requiring controls

| Action | Required control |
|---|---|
| Receive purchase | Match against supplier invoice and purchase record |
| Add batch | Validate batch number, expiry and product |
| Adjust stock | Reason code, quantity and audit record |
| Allocate order | Check available, eligible batch quantities |
| Override FEFO | Authorized exception with reason |
| Dispatch transfer | Record source warehouse and shipped quantities |
| Receive transfer | Independently confirm received quantities |
| Process return | Inspect and classify returned stock |
| Issue credit note | Authorized financial approval and tax calculation |

**Important:** A warehouse worker's inventory is restricted to their assigned warehouse. A transfer to another warehouse must be an explicit stock-transfer transaction, not a direct stock edit.

## 5. Delivery Boy — Transportation and proof of delivery

**Main responsibility:** Safely transport packed orders from the assigned warehouse to the correct chemist, collect delivery evidence and handle collections and returns.

### A. Online / outside activities

- Receive delivery assignments through the native Android app and push notifications.
- Use external map/navigation services to find the warehouse and chemist.
- Contact the chemist when the destination is difficult to locate.
- Contact Operations Admin when a delivery is delayed or unsuccessful.
- Contact the warehouse when a package or challan discrepancy is found.
- Coordinate cash or UPI collection with the receiving chemist.

### B. Inside Pharmacy Fantasy — Android app

| Screen / module | Responsibilities and actions |
|---|---|
| Login | Sign in securely |
| Verification | Complete identity and vehicle verification |
| Availability | Set availability or duty status |
| Dashboard | View today's assignments and pending deliveries |
| Assignments | Accept or review assigned delivery work |
| Assignment details | View order, destination, carton count and instructions |
| Trips | Organize deliveries into trips |
| Routes | View delivery sequence |
| Navigation | Open directions to the next destination |
| Warehouse pickup | Verify packages and pickup quantities |
| In transit | Update trip and delivery status |
| Stop details | View chemist and delivery instructions |
| Recipient verification | Verify receiving person according to policy |
| Signature | Capture digital signature |
| Proof of delivery | Capture photo, timestamp and delivery evidence |
| Payments | Record cash or UPI collection when required |
| Failed delivery | Record reason and evidence |
| Returns | Record return-to-warehouse handover |
| History | Review completed and failed deliveries |
| Cash settlement | Submit collected cash and reconcile |
| Profile | Manage phone and vehicle information |
| Help | Report incidents and request support |

### C. Physical / local responsibilities

1. Report to the assigned warehouse.
2. Verify the order and carton count.
3. Collect the packages and acknowledge pickup.
4. Transport medicines safely.
5. Follow the assigned route and delivery sequence.
6. Locate the chemist and verify the receiving person.
7. Hand over the correct packages.
8. Obtain signature, stamp or other permitted POD evidence.
9. Record payment collection if applicable.
10. Mark delivery completed only after required evidence is captured.
11. Return undelivered packages to the warehouse.
12. Submit collected cash and reconcile discrepancies.

### Delivery status flow

- **Assigned** — Delivery allocated to courier.

- **Pickup verified** — Warehouse hands over packages.

- **In transit** — Courier starts the trip.

- **Arrived** — Courier reaches the chemist.

- **Recipient verified** — Receiving person confirmed.

- **POD captured** — Signature or permitted proof recorded.

- **Delivered** — Backend validates completion.

- **Settled** — Collected money reconciled where applicable.

Failed delivery must have a reason, such as shop closed, recipient unavailable, address issue, refused goods or damaged package. The courier cannot simply mark a failed delivery as completed.

**Offline responsibility:** If connectivity is unavailable, the courier app should securely queue permitted actions and synchronize them later. The backend must validate the final event sequence and prevent duplicate payment or delivery records.

## 6. Retail Shopkeeper / Chemist — Medicine buyer and account owner

**Main responsibility:** Maintain a verified pharmacy account, discover medicines, purchase wholesale stock, receive deliveries, manage invoices and settle payments.

### A. Online / outside activities

- Visit the public Pharmacy Fantasy website.
- Register the pharmacy and submit business information.
- Provide drug license and applicable GST documents.
- Communicate with Operations Admin for verification.
- Receive product, price, scheme and order notifications.
- Contact customer support about orders, returns or payments.
- Use supported external payment services to pay invoices.
- Share order and invoice information with authorized shop staff.
- Receive deliveries at the registered pharmacy address.

### B. Inside Pharmacy Fantasy — Chemist PWA

| Screen / module | Responsibilities and actions |
|---|---|
| Registration | Create a pharmacy account |
| Onboarding | Submit shop and owner details |
| Document upload | Submit drug license and applicable GST documents |
| Verification | Check application status and correction requests |
| Dashboard | View orders, outstanding balances and notifications |
| Medicine catalog | Browse available medicines |
| Search | Search by medicine name, brand, composition or category |
| Product details | Review strength, pack size, manufacturer and product information |
| Pricing | View authorized wholesale prices after approval |
| Schemes | Review eligible trade discounts and offers |
| Favourites | Save regularly purchased medicines |
| Cart | Add, remove and update medicine quantities |
| Checkout | Select warehouse fulfilment and delivery address |
| Payment | Choose permitted payment method |
| Orders | View placed and previous orders |
| Order tracking | Follow confirmation, packing and dispatch |
| Reorder | Repeat previous purchases |
| Invoices | View and download GST invoices |
| Challans | View delivery challans |
| Payments | View payment records and make payments |
| Ledger | View debit, credit and balance history |
| Credit | View approved credit limit and available balance |
| Advances | View advance payments |
| Returns | Request return and check status |
| Support | Submit and track complaints |
| Shop profile | Maintain pharmacy details and licenses |
| Team | Manage authorized shop staff, if enabled |
| Settings | Manage notification, language and account preferences |

### C. Physical / local responsibilities

- Maintain accurate pharmacy and license information.
- Review medicine requirements before placing orders.
- Check product, quantity, batch and package condition when receiving.
- Verify invoice and challan against the actual delivery.
- Report missing, damaged or incorrect items.
- Store medicines according to applicable storage requirements.
- Make payments through approved methods.
- Maintain pharmacy purchase and sales records.
- Return medicines through the approved return process.
- Keep account contact and delivery details current.

### Chemist access restrictions

**Before verification**
**Restricted account**
- Register and verify phone/email.
- Submit shop documents.
- View onboarding progress.
- Correct rejected or missing documents.
- Contact support.

---

**After verification**
**Approved chemist**
- View protected wholesale pricing and eligible schemes.
- Add products to cart and place orders.
- View own orders, invoices, payments and ledger.
- Request eligible returns.
- Use approved credit facilities.

An approved account does not automatically receive a credit limit. Credit must be approved separately. A suspended, expired or restricted account must not continue placing orders merely because it was verified previously.

## 7. External supplier, stockist and manufacturer — No direct account in V1

This is an important distinction in the finalized architecture.

**Supplier is an external business party, not a sixth Pharmacy Fantasy login role.**

### A. Online / outside Pharmacy Fantasy

Supplier or stockist responsibilities:

- Provide medicine quotations and price lists.
- Share product availability and schemes.
- Receive purchase orders through email, phone or another agreed channel.
- Confirm ordered quantities and expected dispatch.
- Prepare goods and supplier invoices.
- Provide batch numbers and expiry details.
- Dispatch medicines to the assigned warehouse.
- Communicate shortages, substitutions or discontinued products.
- Provide credit notes or replacement goods when applicable.
- Respond to payment and invoice reconciliation requests.

### B. Inside Pharmacy Fantasy — managed by internal users

| Supplier-related activity | Responsible Pharmacy Fantasy user |
|---|---|
| Create supplier record | Operations Admin / Super Admin |
| Update supplier details | Authorized Admin |
| Verify supplier documents | Operations Admin / Super Admin |
| Record supplier quotation | Operations Admin |
| Create purchase order | Authorized Admin |
| Receive supplier invoice | Warehouse Staff / Admin |
| Record incoming stock | Warehouse Staff |
| Validate batch and expiry | Warehouse Staff |
| Reconcile purchase quantity | Warehouse Staff / Admin |
| Record supplier payment | Authorized finance role |
| Manage supplier returns | Authorized warehouse/admin user |
| Review supplier performance | Operations Admin / Super Admin |

### C. Physical / local supplier activities

- Supply authentic, properly documented medicines.
- Deliver the correct quantity and batch.
- Provide valid invoices and required documentation.
- Follow agreed storage and transportation requirements.
- Resolve discrepancies and replacement requests.

**Future possibility:** A supplier portal can be introduced later, with its own restricted permissions for quotations, purchase-order acknowledgement, dispatch and invoice submission. It must not inherit warehouse or admin permissions.

## 8. Public visitor and prospective business customer

A visitor does not need an authenticated account to explore public information.

| Where | Responsibility/action |
|---|---|
| Homepage | Understand Pharmacy Fantasy services |
| About | Learn about the company |
| How it works | Understand the wholesale workflow |
| Public products | Browse permitted product information |
| Categories and brands | Discover available product ranges |
| For pharmacies | Understand chemist onboarding |
| For distributors | Understand supplier relationships |
| Become a partner | Submit a business enquiry |
| Contact | Contact the company |
| FAQ | Read common questions |
| Support | Find public help information |
| Register | Begin chemist registration |
| Login | Access an existing account |

Visitors must not access private trade pricing, inventory, invoices, customer data or internal dashboards.

---

## 9. End-to-end responsibility handover matrix

This is the most important part of the operating model: every business activity needs a clear owner, a handover and a completion condition.

| Business activity | Primary owner | Supporting role | Completion evidence |
|---|---|---|---|
| Platform governance | Super Admin | Operations Admin | Approved policy and audit |
| Branch creation | Super Admin | Operations Admin | Active branch |
| Warehouse creation | Super Admin | Operations Admin | Configured warehouse |
| Chemist registration | Chemist | Operations Admin | Submitted application |
| Chemist verification | Operations Admin | Super Admin for escalation | Verification decision |
| Supplier onboarding | Operations Admin | Super Admin | Verified supplier record |
| Supplier quotation | Supplier | Operations Admin | Recorded quotation |
| Purchase order | Operations Admin | Super Admin for exceptional approval | Purchase order |
| Supplier dispatch | Supplier | Warehouse Staff | Dispatch documents |
| Goods receiving | Warehouse Staff | Operations Admin | Verified goods receipt |
| Batch entry | Warehouse Staff | Operations Admin | Batch record |
| Stock audit | Warehouse Staff | Operations Admin | Reconciled audit |
| Stock transfer | Source/destination warehouse staff | Admin approval where required | Transfer received |
| Medicine ordering | Chemist | Platform | Order placed |
| Order confirmation | Warehouse Staff | Operations Admin | Confirmed order |
| FEFO allocation | Warehouse Staff/system | Operations Admin for exception | Batch allocation |
| Picking and packing | Warehouse Staff | Operations Admin | Packed order |
| Invoice generation | Authorized warehouse/finance staff | Operations Admin | GST invoice |
| Delivery assignment | Operations Admin | Warehouse Staff | Courier assignment |
| Pickup | Delivery Boy | Warehouse Staff | Pickup acknowledgement |
| Delivery | Delivery Boy | Chemist | Valid POD |
| Payment collection | Delivery Boy or authorized cashier | Operations Admin | Collection record |
| Payment reconciliation | Authorized finance staff | Operations Admin | Reconciled transaction |
| Sales return | Chemist | Warehouse Staff | Inspected return |
| Credit note | Authorized finance staff | Operations Admin | Approved credit note |
| Customer complaint | Operations Admin | Relevant team | Resolved support ticket |
| Platform incident | Super Admin | Technical/Operations Admin | Incident resolution |

## 10. Responsibility boundaries — who can do what?

| Action | Super Admin | Operations Admin | Warehouse | Delivery | Chemist |
|---|:---:|:---:|:---:|:---:|:---:|
| Create Super Admin | Yes | No | No | No | No |
| Create Operations Admin | Yes | Yes | No | No | No |
| Create warehouse staff | Yes | Yes | No | No | No |
| Create delivery staff | Yes | Yes | No | No | No |
| Self-register as chemist | No | No | No | No | Yes |
| Approve chemist | Yes | Yes | No | No | No |
| Manage suppliers | Yes | Yes | Limited | No | No |
| Create products | Yes | Yes | Yes, if authorized | No | No |
| Receive stock | Yes | Yes | Yes | No | No |
| Adjust inventory | Yes | Yes | Assigned warehouse only | No | No |
| Transfer inventory | Oversight | Authorized approval | Assigned warehouse actions | No | No |
| Place wholesale order | No | No | No | No | Yes |
| Fulfill order | Oversight | Oversight | Yes | No | No |
| Assign delivery | Yes | Yes | Within assigned dispatch permissions | No | No |
| Complete delivery | Oversight | Monitor | No | Assigned orders | Confirm receipt |
| View own invoices | Yes | Yes | Assigned scope | No | Yes |
| View own ledger | Yes | Yes | Limited finance scope | No | Yes |
| Record payment | Yes | Authorized | If assigned | Collection only | Make payment |
| Approve exceptional credit | Yes | Delegated limit | No | No | No |
| View global reports | Yes | Assigned scope | Warehouse scope | Own activity | Own account |

The word "Yes" does not mean unlimited access. All actions must still obey assigned warehouse, branch, organization, financial approval and record-ownership policies.

## 11. Example: One medicine order from beginning to end

### Medicine procurement-to-delivery lifecycle

- **Supplier — outside platform**

Provides quotation, medicine, invoice, batch and expiry details.

- **Operations Admin — admin website**

Records supplier, purchase details and procurement approval.

- **Warehouse Staff — warehouse website**

Receives medicine, checks invoice and batch, updates warehouse stock.

- **Chemist — retail PWA**

Searches medicine, checks trade price and scheme, places order.

- **Warehouse Staff — warehouse website**

Confirms order, allocates FEFO batches, picks and packs medicine.

- **Operations Admin — admin website**

Assigns a delivery person and monitors dispatch.

- **Delivery Boy — native Android**

Collects carton, follows route and delivers medicine.

- **Chemist — physical pharmacy**

Checks goods, acknowledges delivery and receives invoice.

- **Finance / authorized staff**

Records payment, reconciles collection and updates ledger.

## 12. Additional responsibilities shared by all five roles

These should be implemented as shared capabilities with different permission levels.

| Shared capability | Responsibilities |
|---|---|
| Notifications | Receive, review and act on relevant alerts |
| Support | Report problems and follow resolution |
| Profile | Maintain authorized personal details |
| Security | Protect login credentials and sessions |
| Activity history | Review actions within permitted scope |
| Language | Use supported interface language |
| Offline handling | Safely continue permitted tasks and synchronize |
| Audit | Preserve evidence of critical operations |

## 13. What must be visible on every role's dashboard?

| Role | Dashboard should answer |
|---|---|
| Super Admin | Is the entire business healthy? What needs executive attention? |
| Operations Admin | What needs to be approved, purchased, processed or resolved today? |
| Warehouse Staff | What stock must be received, picked, packed, transferred or dispatched? |
| Delivery Boy | Where must I go next, what must I deliver and what must I collect? |
| Chemist | What can I buy, where is my order and what do I owe? |

---

## 14. Final design principle for Pharmacy Fantasy

Every screen and action should be designed around these five questions:

1. **Who is responsible?** The role and actual assigned user.
2. **Where does the action happen?** Public website, external service, admin portal, warehouse, retail PWA or delivery app.
3. **What can the user do?** View, create, update, approve, reject, assign, dispatch, receive or reconcile.
4. **What is the handover?** Which user or department receives the next task?
5. **What proves completion?** A status transition, transaction record, invoice, scan, signature, receipt or audit event.

This creates an operational system rather than a collection of disconnected screens. Every route should have an owner, every action should have a permission, and every handover should have a traceable record.

The next useful step is to convert this into a **role-by-role responsibility and action registry**, assigning a unique action ID to every button, menu item, form submission, approval, drawer and workflow transition across the website and both mobile experiences.

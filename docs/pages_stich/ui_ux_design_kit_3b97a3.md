# Pharmacy Fantasy — Complete UI/UX Design Kit

**Document:** `UI_UX_DESIGN_KIT.md`  
**Product:** Pharmacy Fantasy  
**Scope:** Responsive web application + role-aware mobile experience  
**Roles:** Super Admin, Operations Admin, Warehouse Staff, Delivery Boy, Retail Shopkeeper  
**Status:** Design specification for implementation  
**Design principle:** One consistent product system, five focused role experiences.

---

## 1. Purpose and design outcomes

Pharmacy Fantasy is a B2B pharmaceutical wholesale and distribution platform. The interface must support the complete operational journey:

1. Warehouse staff maintain products, supplier purchases, batches and stock.
2. Retail shopkeepers browse trade products and place wholesale orders.
3. The system checks credit eligibility and sends placed orders to the warehouse queue.
4. Warehouse staff allocate batches using FEFO, pick, verify and pack orders.
5. Delivery challans and invoices are prepared for dispatch.
6. Delivery staff collect assigned consignments, complete delivery and capture proof of delivery.
7. Payments, advances, returns, credit notes and ledgers remain traceable.
8. Admin roles monitor users, operations, finance, compliance and system activity.

The design must make high-frequency work fast, reduce data-entry errors, expose important exceptions, and make financial or stock-changing actions explicit and auditable.

### Design principles

- **Role clarity:** Users only see navigation and actions relevant to their assigned role.
- **Operational priority:** Pending orders, urgent expiry, low stock, failed delivery and overdue balances receive clear visual priority.
- **Progressive disclosure:** Show the summary first; reveal complex details in drawers, detail pages or expandable sections.
- **Traceability:** Every stock, order, payment, return and delivery record has an identifiable reference and timeline.
- **Responsive by design:** Mobile is not a compressed desktop. Use task-specific mobile layouts.
- **Accessible by default:** Keyboard support, visible focus, labels, text status, contrast and reduced-motion support.
- **Bilingual readiness:** Design for English and Bengali text expansion and mixed-language product names.
- **Safe operations:** Confirm irreversible actions and clearly show the effect before committing.

---

## 2. Product information architecture

### 2.1 Global application areas

| Area | Purpose | Access |
|---|---|---|
| Public landing | Explain the wholesale platform and provide portal entry | Public |
| Authentication | Login, registration, password recovery and session handling | Public / invited users |
| Role workspace | Role-specific dashboard and operational navigation | Authenticated |
| Notifications | Alerts, assignments, stock exceptions and system messages | Authenticated |
| Profile and preferences | Account, language, theme, password and support | Authenticated |
| Help and policies | Help, support, privacy and terms | Public / authenticated |
| System states | Loading, offline, error, maintenance and permission states | All |

### 2.2 Five role experiences

| Role | Primary job | Main navigation |
|---|---|---|
| Super Admin | Govern the whole business and system | Overview, Analytics, Users, Inventory, Finance, Reports, Settings |
| Operations Admin | Coordinate daily business operations | Overview, Orders, Chemists, Staff, Deliveries, Payments, Reports |
| Warehouse Staff | Receive, store, allocate, pick, pack and invoice stock | Overview, Orders, Scan, Products, Inventory, Purchases, Invoices |
| Delivery Boy | Complete assigned delivery runs and collections | Today, Pickup, Route, Collections, History, Profile |
| Retail Shopkeeper | Browse trade catalogue, order and manage account | Home, Catalogue, Cart, Orders, Account |

A user may only see screens and actions granted by server-enforced permissions. Hiding a button in the client is not an authorization control.

---

## 3. Design foundations

### 3.1 Brand direction

Use a clean pharmaceutical operations aesthetic: calm, trustworthy, precise and modern. Emerald is the primary brand color; slate provides neutral structure. Avoid excessive gradients, decorative glass effects, emoji navigation and dense dashboard clutter.

### 3.2 Color tokens

These are recommended design-system tokens. Preserve the existing emerald/slate direction and validate final contrast during implementation.

| Token | Light value | Usage |
|---|---|---|
| `--color-primary-500` | `#10B981` | Primary brand |
| `--color-primary-600` | `#059669` | Primary buttons and active controls |
| `--color-primary-700` | `#047857` | Hover / pressed |
| `--bg-primary` | `#FFFFFF` | Main page surface |
| `--bg-secondary` | `#F8FAFC` | App background / grouped areas |
| `--bg-card` | `#FFFFFF` | Cards and panels |
| `--border-color` | `#E2E8F0` | Dividers and outlines |
| `--text-primary` | `#0F172A` | Main text |
| `--text-secondary` | `#475569` | Supporting text |
| `--text-muted` | `#64748B` | Hints and metadata |
| `--color-success` | `#15803D` | Completed / healthy |
| `--color-warning` | `#B45309` | Attention required |
| `--color-danger` | `#B91C1C` | Failed / critical |
| `--color-info` | `#1D4ED8` | Informational |

Dark theme tokens:

| Token | Dark value |
|---|---|
| `--bg-primary` | `#0B1120` |
| `--bg-secondary` | `#0F172A` |
| `--bg-card` | `#1E293B` |
| `--border-color` | `#334155` |
| `--text-primary` | `#F8FAFC` |
| `--text-secondary` | `#CBD5E1` |
| `--text-muted` | `#94A3B8` |

**Status colors must never be the only signal.** Pair color with a text label and, where appropriate, a consistent icon.

Suggested semantic statuses:
- Success: Delivered, Paid, Active, Verified, In Stock.
- Warning: Pending, Near Expiry, Credit Near Limit, Awaiting Review.
- Danger: Failed, Overdue, Expired, Rejected, Critical Stock.
- Info: Assigned, In Transit, Processing, Draft.

### 3.3 Typography

Use a highly legible sans-serif family with Bengali glyph support. Suggested stack:

```css
font-family: Inter, "Noto Sans Bengali", "Noto Sans", system-ui, sans-serif;
```

| Style | Size | Weight | Use |
|---|---:|---:|---|
| Display | 32–40 px | 700 | Public hero / rare emphasis |
| Page title | 24–28 px | 700 | Page heading |
| Section title | 18–20 px | 600 | Content sections |
| Card title | 16 px | 600 | Cards and panels |
| Body | 14–16 px | 400 | Standard content |
| Label | 13–14 px | 500 | Form labels |
| Caption | 12 px | 400 | Metadata and helper text |
| Numeric KPI | 28–32 px | 700 | Primary dashboard metrics |

Use tabular numerals for money, quantities, invoice numbers and dates. Do not shrink important data to fit a card; wrap or restructure it.

### 3.4 Spacing, radius and elevation

Use a 4 px base spacing scale.

| Token | Value |
|---|---:|
| `space-1` | 4 px |
| `space-2` | 8 px |
| `space-3` | 12 px |
| `space-4` | 16 px |
| `space-5` | 20 px |
| `space-6` | 24 px |
| `space-8` | 32 px |
| `space-10` | 40 px |
| `space-12` | 48 px |

Recommended radii: small 6 px, medium 10 px, large 14 px, pill 999 px. Use subtle borders as the default separation mechanism; reserve shadows for elevated menus, drawers and dialogs.

### 3.5 Breakpoints and layout behavior

| Breakpoint | Width | Layout |
|---|---:|---|
| Small mobile | 320–374 px | Single column, compact top bar, bottom navigation |
| Mobile | 375–767 px | Single column, bottom navigation, full-screen forms |
| Tablet | 768–1023 px | Collapsible sidebar or navigation rail; 2-column cards |
| Desktop | 1024–1439 px | Sidebar + content; responsive data tables |
| Wide desktop | 1440 px+ | Centered content with controlled max width; 3–4 column grids |
| Large display | 1920 px+ | Centered workspace; avoid stretching tables and text lines |

Required behavior:
- Sidebar becomes a slide-over drawer below desktop width.
- Form grids collapse to one column on narrow screens.
- Tables use responsive row cards or an explicitly scrollable table with a visible scroll cue.
- No horizontal page overflow at 320 px.
- Keep primary actions reachable without forcing users to scroll to the top.
- Use safe-area insets on mobile devices.

---

## 4. Application shell and navigation

### 4.1 Desktop shell

**Top app bar**
- Brand mark and workspace name.
- Global search.
- Notification button with unread count.
- Language selector.
- Theme toggle.
- User avatar, role and account menu.

**Left sidebar**
- Role-specific navigation groups.
- Active item indicator.
- Collapsible labels.
- Optional workspace switcher when multiple branches/workspaces exist.
- Help/support at the bottom.

**Main content**
- Breadcrumbs.
- Page title and short description.
- Primary action aligned to the title area.
- Filters and search.
- Main content region.
- Optional contextual right drawer.

### 4.2 Mobile shell

- Compact top bar with page title, back navigation where needed, and notification/action menu.
- Role-specific bottom navigation with 4–5 primary destinations.
- Secondary pages open as stacked routes, not as tiny desktop sidebars.
- Forms use full-screen or bottom-sheet patterns depending on complexity.
- Important task actions may use a sticky bottom action bar.
- Avoid placing essential actions only inside overflow menus.

### 4.3 Role-specific bottom navigation

| Role | Tabs |
|---|---|
| Super Admin | Home, Analytics, Users, Inventory, More |
| Operations Admin | Home, Orders, Chemists, Delivery, More |
| Warehouse Staff | Home, Orders, Scan, Stock, More |
| Delivery Boy | Home, Pickup, Route, Collections, Profile |
| Retail Shopkeeper | Home, Catalogue, Cart, Orders, Account |

---

## 5. Shared page and screen inventory

This section defines shared screens available across roles, with permissions controlling access to specific actions.

### 5.1 Public and authentication screens

| ID | Screen | Main content and controls | Key states |
|---|---|---|---|
| PUB-01 | Landing page | Brand, value proposition, workflow overview, role benefits, login/register CTA, contact | Default, mobile menu |
| AUTH-01 | Splash / app loading | Logo, loading indicator, version | Loading, maintenance |
| AUTH-02 | Onboarding | Short product intro and role context | First launch, skipped |
| AUTH-03 | Login | Phone/email, password, show password, remember session, login | Invalid, loading, locked |
| AUTH-04 | Registration | Shop/staff details, phone, email, role-appropriate fields | Validation, pending review |
| AUTH-05 | OTP verification | OTP input, resend timer, change number | Invalid, expired, verified |
| AUTH-06 | Forgot password | Email/phone input | Submitted, account not found |
| AUTH-07 | Reset password | New password, confirmation, strength guidance | Weak, mismatch, success |
| AUTH-08 | Account activation | Invitation / activation status | Pending, activated, expired |
| AUTH-09 | Session expired | Explanation and sign-in action | Expired, re-authenticated |
| AUTH-10 | Access denied | Permission explanation and return action | Forbidden |
| AUTH-11 | Logout confirmation | Confirm sign-out | Confirmed, cancelled |

Registration must not imply immediate access to privileged roles. Role assignment and account activation follow the project's authorization rules.

### 5.2 Shared account, communication and support screens

| ID | Screen | Main content and controls |
|---|---|---|
| COM-01 | Notifications inbox | Filter by unread/type, grouped notifications, mark read |
| COM-02 | Notification detail | Event, related record, timestamp, deep link |
| COM-03 | Activity timeline | Actor, action, record reference, timestamp |
| ACC-01 | Profile | Name, phone, email, assigned role, account state |
| ACC-02 | Edit profile | Editable personal details |
| ACC-03 | Change password | Current and new password |
| ACC-04 | App settings | Theme, language, notification preferences |
| ACC-05 | Language selection | English / বাংলা |
| ACC-06 | Device and permissions | Camera, location, notification permission state |
| SUP-01 | Help centre | Searchable help topics |
| SUP-02 | Contact support | Issue category, description, attachment |
| SUP-03 | Complaint / support ticket | Ticket status and conversation |
| LEG-01 | Privacy policy | Policy content |
| LEG-02 | Terms and conditions | Terms content |
| SYS-01 | Maintenance screen | Service status and retry guidance |
| SYS-02 | Offline screen | Offline notice, last sync and queued work |
| SYS-03 | Update required | Version and update instructions |

---

## 6. Super Admin screen kit

**Primary objective:** Global governance, business oversight, user authority, finance visibility, auditability and configuration.

| ID | Screen | Design specification |
|---|---|---|
| SA-01 | Super Admin dashboard | Business KPI hierarchy, sales trend, order pipeline, stock alerts, outstanding balance, recent activity and critical exceptions |
| SA-02 | Business overview | Branch/warehouse summary, retailer count, staff count, operational health |
| SA-03 | Sales analytics | Date range, sales trend, product/retailer breakdown, export |
| SA-04 | Purchase analytics | Supplier spend, purchase trends, purchase summaries |
| SA-05 | Inventory overview | Total SKUs, stock value if available, low-stock and expiry alerts |
| SA-06 | Expiry overview | Expiry buckets, batch list, product, quantity, days remaining |
| SA-07 | Order monitoring | Cross-role order list, filters, lifecycle and detail drawer |
| SA-08 | Delivery monitoring | Assigned, in-transit, delivered and failed runs |
| SA-09 | Retailer directory | Searchable chemist list, verification and credit summary |
| SA-10 | Retailer details | Shop profile, license/GST details, orders, ledger and activity |
| SA-11 | Staff directory | Staff list, role, status, branch and last activity |
| SA-12 | Staff details | Profile, assigned role, permissions summary and activity |
| SA-13 | Create user | Identity, contact, role, branch and invitation |
| SA-14 | Role management | Role definitions and role assignment |
| SA-15 | Permission management | Permission matrix grouped by module/action |
| SA-16 | Financial overview | Receivables, collections, advances and credit exposure |
| SA-17 | Ledger overview | Account search, debit/credit entries and balances |
| SA-18 | GST reports | Tax period, taxable value, SGST/CGST and export |
| SA-19 | Audit logs | Actor, action, entity, timestamp, before/after context where authorized |
| SA-20 | System settings | Business profile, defaults and operational preferences |
| SA-21 | Warehouse / branch management | Branch list, location and operational status |
| SA-22 | Tax settings | GST configuration and applicable defaults |
| SA-23 | Notification settings | Event preferences and delivery channels |
| SA-24 | Integrations | Configured external integrations and connection status |
| SA-25 | System health | API, database, background task and service status |
| SA-26 | Backup management | Backup history, status and restore governance |
| SA-27 | Security management | Session/security controls and access review |

**Dashboard layout**
1. Header: “Business overview”, date range and export.
2. Primary KPI row: sales, orders, outstanding, active retailers.
3. Trend section: sales and order volume.
4. Exception panel: critical expiry, low stock, overdue balances, failed deliveries.
5. Operational tables: recent orders and recent activity.
6. Quick actions: create user, view reports, inspect exceptions.

Do not show all widgets at equal visual weight. Highlight exceptions and business-critical trends first.

---

## 7. Operations Admin screen kit

**Primary objective:** Run the daily operation and coordinate chemists, staff, orders, delivery and collections.

| ID | Screen | Design specification |
|---|---|---|
| OA-01 | Operations dashboard | Pending orders, unassigned deliveries, collections, credit exceptions and today's activity |
| OA-02 | Order management | Search, status filters, date, retailer and order queue |
| OA-03 | Order details | Items, quantities, amount, credit check, lifecycle and warehouse progress |
| OA-04 | Pending orders | Prioritized queue with age and urgency |
| OA-05 | Retailer directory | Search, status, location, credit and verification filters |
| OA-06 | Add retailer | Shop identity, contact, address, drug license and GST details |
| OA-07 | Retailer verification | Submitted documents, verification checklist and decision |
| OA-08 | Retailer details | Profile, orders, credit, ledger and documents |
| OA-09 | Credit limit management | Current limit, outstanding, available headroom and authorized adjustment |
| OA-10 | Outstanding payments | Aging buckets, retailer balance and collection follow-up |
| OA-11 | Staff directory | Staff, role, assignment and active status |
| OA-12 | Add staff | Contact, role (excluding Super Admin), branch and invitation |
| OA-13 | Staff details | Role, assignment, contact and activity |
| OA-14 | Delivery assignment | Packed orders, delivery staff, run grouping and assignment confirmation |
| OA-15 | Delivery tracking | Delivery status, route/run, last update and exception |
| OA-16 | Delivery history | Completed and failed deliveries with reason |
| OA-17 | Product catalogue | Product search, availability and product detail |
| OA-18 | Inventory overview | Stock, low-stock and expiry summaries |
| OA-19 | Expiry monitoring | Batch-level expiry and action status |
| OA-20 | Payment collection overview | Cash, UPI, bank and cheque collection summaries |
| OA-21 | Sales reports | Date range, retailer/product breakdown |
| OA-22 | Purchase reports | Supplier and purchase summaries |
| OA-23 | Stock reports | Stock movement and balance |
| OA-24 | GST reports | Tax summaries and export |
| OA-25 | Notifications | Order, retailer and delivery exceptions |

Operations Admin may create and assign roles other than Super Admin. The interface must not offer a Super Admin assignment action to this role.

---

## 8. Warehouse Staff screen kit

**Primary objective:** Receive and maintain stock, process wholesale orders, allocate batches, pack, invoice and manage returns.

| ID | Screen | Design specification |
|---|---|---|
| WH-01 | Warehouse dashboard | New orders, picking queue, packing queue, inward stock, low stock and expiry alerts |
| WH-02 | Product catalogue | SKU list, search, category, manufacturer and status |
| WH-03 | Product details | Brand, composition, pack size, manufacturer, HSN, GST and trade data |
| WH-04 | Add product | SKU master form with duplicate detection |
| WH-05 | Edit product | Editable product fields with change confirmation |
| WH-06 | Categories | Category list and assignment |
| WH-07 | Manufacturers | Manufacturer list and product relationships |
| WH-08 | Inventory dashboard | Available, reserved, damaged, low stock and expiry summaries |
| WH-09 | Batch inventory | Product, batch, expiry, rack/location and available quantity |
| WH-10 | Batch details | Batch metadata, movement history and allocation status |
| WH-11 | Add batch | Product, batch number, expiry, quantity, rate, MRP and source invoice |
| WH-12 | Barcode scanner | Scan SKU/batch barcode; manual fallback |
| WH-13 | Stock inward | Inward workflow from supplier invoice |
| WH-14 | Supplier purchase entry | Supplier, invoice, line items, tax and batch details |
| WH-15 | Supplier directory | Supplier search and profile |
| WH-16 | Purchase details | Invoice, line items, received quantities and batch mapping |
| WH-17 | Stock adjustment | Quantity, reason, evidence and confirmation |
| WH-18 | Stock audit | Expected vs counted quantity and variance |
| WH-19 | Expiry management | Expiry buckets, batch action and quarantine workflow |
| WH-20 | Low stock | Reorder threshold and affected SKUs |
| WH-21 | Stock movement | Inward, reserved, dispatched, returned and adjusted movements |
| WH-22 | New orders queue | Live queue, age, retailer, amount and status |
| WH-23 | Order details | Item list, retailer, credit status and processing timeline |
| WH-24 | FEFO allocation | Eligible batches ordered by earliest expiry; show allocation preview |
| WH-25 | Picking list | Rack/bay grouped items and pick quantities |
| WH-26 | Picking verification | Confirm scanned/picked item, batch and quantity |
| WH-27 | Packing | Package/carton grouping, final quantity and seal confirmation |
| WH-28 | Packed orders | Ready-to-dispatch queue |
| WH-29 | Delivery assignment | Assign packed order to delivery run/staff |
| WH-30 | Delivery challan | Generate challan with destination, transporter, cartons and batch breakdown |
| WH-31 | Challan details | Challan preview, print/download and status |
| WH-32 | Challan returns | Record rejected goods before invoice finalization |
| WH-33 | GST invoice generation | Buyer/seller details, line tax, discounts and totals |
| WH-34 | Invoice details | Invoice lines, payment state and related order |
| WH-35 | Invoice PDF preview | Print/download-ready invoice |
| WH-36 | Invoice returns | Post-invoice return workflow |
| WH-37 | Credit note | Returned items, tax reversal and ledger credit preview |
| WH-38 | Advance payment entry | Retailer, amount, method, reference and receipt |
| WH-39 | Payment collection | Record payment and allocate against balance where supported |
| WH-40 | Retailer ledger | Debits, credits, advances, invoices and running balance |

**Warehouse interaction requirements**
- FEFO screen must show why a batch is eligible or excluded.
- Expired batches must never appear as allocatable stock.
- Allocation preview must show batch number, expiry, quantity and remaining quantity.
- Picking verification must distinguish product mismatch, batch mismatch and quantity mismatch.
- Stock adjustment requires a reason and explicit confirmation.
- Challan return and post-invoice credit note must be visually distinct workflows.
- Financial totals must be recalculated from authoritative server results, not trusted solely from client calculations.

---

## 9. Delivery Boy screen kit

**Primary objective:** Safely complete the assigned run, capture delivery evidence and record collections.

| ID | Screen | Design specification |
|---|---|---|
| DB-01 | Delivery dashboard | Today's assigned runs, stops remaining, delivered and failed counts |
| DB-02 | Assigned deliveries | Run/stop list, shop name, address and status |
| DB-03 | Delivery details | Order reference, cartons, challan, shop contact and instructions |
| DB-04 | Pickup verification | Confirm cartons and challan at warehouse bay |
| DB-05 | Pickup confirmation | Final pickup acknowledgement |
| DB-06 | Route map | Stops, current location and navigation launch |
| DB-07 | Delivery stops | Ordered stop list with progress |
| DB-08 | Shop contact | Call/contact action and address |
| DB-09 | In transit | Current delivery status and next stop |
| DB-10 | Arrival confirmation | Confirm arrival at destination |
| DB-11 | Item verification | Confirm delivered cartons/items against challan |
| DB-12 | POD signature | Capture shopkeeper signature |
| DB-13 | Shop stamp / photo | Capture supporting delivery evidence where required |
| DB-14 | Delivery confirmation | Review POD and confirm delivery |
| DB-15 | Failed delivery | Reason, notes, evidence and retry/escalation |
| DB-16 | Cash collection | Amount received, receipt reference and confirmation |
| DB-17 | UPI collection | UPI reference/status and amount |
| DB-18 | Collection summary | Cash/UPI totals and delivery references |
| DB-19 | Handover summary | Amount to hand over and acknowledgement |
| DB-20 | Delivery history | Completed, failed and retried deliveries |
| DB-21 | Delivery profile | Staff identity, contact and app settings |

**Delivery safety**
- Location permission must be requested in context and have a manual address fallback.
- Do not mark a delivery complete before required POD evidence is captured.
- Failed delivery requires a reason.
- Collection amount and payment method must be visible before confirmation.
- Offline captured evidence must show “Pending sync” until server acknowledgement.
- Provide a clear duplicate-submit guard for delivery and payment actions.

---

## 10. Retail Shopkeeper / Chemist screen kit

**Primary objective:** Discover medicines, understand trade pricing and schemes, order within credit limits, track deliveries and manage account balances.

| ID | Screen | Design specification |
|---|---|---|
| RS-01 | Chemist home | Search, categories, offers, recent orders, credit summary and reorder shortcuts |
| RS-02 | Medicine catalogue | Search by brand, composition or category; availability and trade price |
| RS-03 | Search results | Sort/filter results and show relevant product metadata |
| RS-04 | Category listing | Product list by therapeutic/category grouping |
| RS-05 | Medicine details | Brand, composition, manufacturer, pack size, MRP, trade rate and scheme |
| RS-06 | Trade price details | Rate, applicable discounts, tax and price explanation |
| RS-07 | Schemes and offers | Eligibility, dates, buy/free quantities and terms |
| RS-08 | Availability | Stock availability indication and alternative products where supported |
| RS-09 | Cart | Selected products, quantities, free goods and price summary |
| RS-10 | Quantity selection | Pack quantity with stock/limit feedback |
| RS-11 | Order summary | Items, discounts, tax, delivery details and total |
| RS-12 | Credit availability | Outstanding, credit limit, available headroom and order impact |
| RS-13 | Place order | Final review and explicit order submission |
| RS-14 | Order confirmation | Order reference, summary and next step |
| RS-15 | My orders | Order history and status filters |
| RS-16 | Order details | Items, lifecycle, invoice and challan references |
| RS-17 | Live order tracking | Confirmed, picking, packed, dispatched and delivered timeline |
| RS-18 | Delivery tracking | Assigned delivery/run and available ETA/status |
| RS-19 | Delivery confirmation | Delivery summary and confirmation where required |
| RS-20 | Invoice list | Invoice history and payment state |
| RS-21 | Invoice details | Line items, tax breakdown, amount and due status |
| RS-22 | Invoice download | PDF preview/download |
| RS-23 | Payment history | Payment date, method, reference and allocation |
| RS-24 | Outstanding balance | Current balance and aging |
| RS-25 | Credit limit details | Credit limit, used, available and adjustment history where permitted |
| RS-26 | Ledger | Invoice debits, payments, advances and credit notes |
| RS-27 | Account statement | Date-filtered statement and export/download |
| RS-28 | Shop profile | Shop identity, contact and address |
| RS-29 | Drug license details | License numbers, documents and verification state |
| RS-30 | GSTIN details | GSTIN and verification state |
| RS-31 | Support / complaint | Submit issue with related order/invoice |

**Chemist pricing hierarchy**
- Product list card: product identity, pack size, availability, trade price and quick add.
- Product details: full pricing breakdown and scheme terms.
- Cart: line-level quantity and discount/free quantity.
- Order summary: authoritative tax and grand total.
- Never show MRP as if it were the distributor trade price.

---

## 11. Page templates and reusable layouts

Create reusable templates rather than designing every page independently.

### 11.1 Dashboard template
- Page header and date range.
- Primary KPI group (3–4 metrics).
- One primary chart or trend visualization.
- Exception/alert panel.
- Recent activity or operational queue.
- Quick actions limited to high-frequency tasks.

### 11.2 List and data-table template
- Breadcrumb and title.
- Primary action.
- Search input.
- Filter row (status, date, role/category, branch where applicable).
- Result count and active filter chips.
- Table on desktop; stacked record cards or controlled horizontal scroll on mobile.
- Pagination / load-more controls.
- Row action menu and detail drawer.
- Empty, loading, error and permission states.

### 11.3 Detail page template
- Record title and reference number.
- Status badge plus text.
- Primary action(s).
- Summary card.
- Tabs or sections: Details, Items, Documents, Timeline, Ledger/Payments where relevant.
- Related records.
- Audit/activity timeline.

### 11.4 Form template
- Clear title and purpose.
- Group related fields.
- Required markers and helper text.
- Inline validation next to fields.
- Sticky footer actions on mobile.
- Save draft only where the workflow supports drafts.
- Confirmation step for high-impact actions.

### 11.5 Side drawer template
Use the existing side-drawer pattern for complex contextual tasks such as new wholesale order, inward batch ingestion, delivery challan creation, invoice return/credit note and advance payment entry. Drawers must support focus management, Escape dismissal, explicit close control and responsive full-screen behavior on small devices.

### 11.6 Confirmation dialog template
Use a focused confirmation dialog for destructive or irreversible actions. State:
- What will happen.
- Which record is affected.
- Whether stock, balance or status changes.
- Whether the action can be reversed.
- Primary confirm and secondary cancel actions.

---

## 12. Component library specification

### 12.1 Core primitives

- Button: primary, secondary, tertiary, destructive, icon-only, loading, disabled.
- IconButton: accessible label and tooltip.
- TextField: text, email, phone, password, numeric.
- SearchInput: clear action, loading and no-results behavior.
- TextArea: character count where needed.
- Select / Combobox: searchable options and keyboard navigation.
- Checkbox and RadioGroup.
- Switch / Toggle.
- DatePicker and DateRangePicker.
- Tabs and segmented control.
- Breadcrumbs.
- Tooltip and Popover.
- Avatar and UserMenu.
- Divider and Skeleton.

### 12.2 Data and feedback components

- StatCard: label, value, delta/context and optional trend.
- StatusBadge: text + semantic color + optional icon.
- ProgressBar / Stepper: order and delivery lifecycle.
- DataTable: sort, filter, selection, sticky header, pagination.
- RecordCard: mobile equivalent of a table row.
- EmptyState: message, explanation and useful next action.
- LoadingSkeleton: page, card, table and detail variants.
- InlineAlert: info, success, warning and error.
- Toast: short-lived mutation feedback.
- ErrorPanel: retry and diagnostic reference.
- Pagination: page controls and result count.
- ChartCard: title, date context, legend and accessible summary.
- Timeline: actor, event, status and timestamp.
- FileUpload: accepted type, size, progress and retry.
- DocumentPreview: invoice/challan PDF preview.
- CurrencyDisplay: INR formatting with tabular numerals.
- QuantityStepper: decrement, value, increment and bounds.
- PriceBreakdown: rate, discounts, taxable value, GST and total.

### 12.3 Domain components

- ProductCard and ProductRow.
- BatchCard and BatchAllocationRow.
- FEFOAllocationPreview.
- StockLevelIndicator.
- ExpiryRiskBadge.
- OrderStatusStepper.
- OrderItemTable.
- PickingChecklist.
- PackingSummary.
- DeliveryRunCard.
- DeliveryStopCard.
- ProofOfDeliveryCapture.
- SignaturePad.
- PaymentMethodSelector.
- PaymentReceipt.
- CreditLimitMeter.
- LedgerEntryRow.
- GSTBreakdown.
- InvoicePreview.
- DeliveryChallanPreview.
- ReturnReasonSelector.
- RoleBadge and PermissionMatrix.

### 12.4 Component behavior rules

- Every interactive control has hover, focus, pressed, disabled and loading states as appropriate.
- Buttons must prevent duplicate submissions while a mutation is in progress.
- Inputs preserve entered values after recoverable server errors.
- Errors are shown beside the relevant field or action, not only in a generic toast.
- Tables expose sorting and selection state to assistive technology.
- Icon-only controls require accessible names.
- Avoid emoji as structural navigation or action icons; use one consistent SVG icon set.

---

## 13. Interaction and workflow specifications

### 13.1 Order lifecycle

```text
DRAFT
  → PLACED
  → CONFIRMED
  → PICKING
  → PACKED
  → DISPATCHED / IN_TRANSIT
  → DELIVERED

Pre-dispatch cancellation:
  DRAFT / PLACED / eligible pre-dispatch state → CANCELLED
```

The interface should display a stepper, current status, timestamp and next expected action. A cancelled order must communicate that any reserved stock was released where applicable.

### 13.2 Delivery run lifecycle

```text
ASSIGNED → PICKED_UP → IN_TRANSIT → DELIVERED
                              └──→ FAILED
```

A failed delivery screen must capture a reason and preserve the delivery history. Retry behavior must not erase the original failed attempt.

### 13.3 FEFO allocation flow

1. Open a placed order.
2. Review requested products and quantities.
3. Run allocation preview.
4. Show eligible batches sorted by earliest expiry.
5. Show excluded batches and exclusion reasons.
6. Confirm allocation.
7. Generate picking list grouped by rack/bay.
8. Verify picked product, batch and quantity.
9. Pack and confirm.
10. Generate challan and continue dispatch.

### 13.4 Wholesale order flow

1. Chemist searches or browses catalogue.
2. Opens product and reviews trade price/scheme.
3. Adds pack quantities to cart.
4. Reviews price, discounts, free quantity and tax.
5. Reviews credit limit impact.
6. Submits order.
7. Receives order reference and lifecycle status.
8. Tracks dispatch and delivery.
9. Views invoice and ledger entry.

### 13.5 Payment and advance flow

- Select retailer account.
- Display outstanding and available credit before entry.
- Enter amount and payment method.
- Capture method-specific reference (UPI/bank/cheque) where applicable.
- Review allocation and balance impact.
- Confirm.
- Generate receipt/reference.
- Update ledger after server confirmation.

### 13.6 Returns distinction

**Challan return:** Before invoice finalization; reconcile dispatch quantities and stock according to the business rules.

**Invoice return / credit note:** After invoicing; show return reason, item/batch, tax reversal, credit note preview and ledger impact. Keep these as visibly separate workflows.

---

## 14. Forms and validation patterns

### General form rules
- Label every field; placeholders are examples, not labels.
- Mark required fields.
- Validate on blur and submit without interrupting typing.
- Explain how to fix an error.
- Preserve data on server/network failure.
- Use correct mobile keyboard types.
- Provide password visibility and strength feedback where relevant.
- Confirm high-impact financial and inventory actions.

### Domain validation examples
- Phone: valid supported phone format.
- GSTIN: format validation plus separate verification status.
- Drug license: capture the required license fields and document state.
- Batch number: required for batch-controlled inward stock.
- Expiry: valid date and not silently normalized.
- Quantity: positive permitted unit count; enforce available stock for allocation.
- Payment: positive amount and valid method/reference as required.
- Credit: clearly show limit and order impact; server decision is authoritative.

Validation messages must not expose sensitive internal system details.

---

## 15. Tables, search, filtering and data density

### Desktop tables
- Sticky header for long tables.
- Clear column labels and units.
- Right-align currency and numeric values.
- Keep record reference and status easy to scan.
- Use row hover and selected states.
- Keep actions in a predictable final column.
- Support horizontal scroll for genuinely wide datasets.

### Mobile tables
Prefer stacked cards for order, product, delivery and retailer lists. Each card should show:
1. Main identifier/name.
2. Status.
3. One or two critical values (amount, quantity, expiry or date).
4. One primary action.
5. Overflow menu for secondary actions.

Do not squeeze 10–12 columns into a phone viewport.

### Search and filters
- Search by relevant identifiers (product, brand, composition, batch, order, invoice, retailer).
- Debounce remote search.
- Show active filters as removable chips.
- Provide reset filters.
- Preserve filters when returning from a detail page where practical.
- Show result count and no-results explanation.

---

## 16. Notifications and real-time feedback

Notification categories:
- New order placed.
- Order status changed.
- Stock inward completed.
- Low stock / expiry warning.
- Delivery assigned / pickup / failed / completed.
- Payment or advance recorded.
- Credit limit or overdue balance exception.
- Retailer verification update.
- System and security notices.

Notification content should include event, affected record, timestamp and a direct route to the relevant page. Avoid exposing sensitive financial or personal information on lock-screen previews.

Live queues may refresh automatically. Provide a visible last-updated timestamp and manual refresh fallback. Do not imply real-time guarantees unless the backend subscription/push path is actually implemented.

---

## 17. Accessibility and inclusive design

Target WCAG 2.1 AA as the baseline.

- Text and controls meet contrast requirements.
- All controls are keyboard operable.
- Visible `:focus-visible` outline.
- Logical heading hierarchy and landmarks.
- Skip-to-content link on web.
- Tables use correct header semantics and scope.
- Inputs have programmatic labels and error associations.
- Status uses text and not color alone.
- Touch targets should be comfortably large (target 44 × 44 CSS px where practical).
- Dialogs and drawers manage focus and restore focus on close.
- Respect `prefers-reduced-motion`.
- Avoid flashing or excessive animation.
- Provide accessible names for icon buttons.
- Bengali translations must be reviewed for truncation and line wrapping.

---

## 18. Motion and micro-interactions

Use restrained motion to communicate state, not decorate.

| Interaction | Behavior |
|---|---|
| Page entry | Subtle fade, optional small vertical movement |
| Drawer | Slide in with backdrop fade |
| Tab change | Short content transition |
| Button submit | Loading indicator and disabled state |
| Table row select | Clear background/border feedback |
| Order progress | Stepper updates after server acknowledgement |
| Toast | Brief entrance/exit; remains readable |
| KPI update | Optional restrained number transition |

Respect reduced-motion settings and avoid animations that delay operational tasks.

---

## 19. Empty, loading, error and offline states

Every data-driven page must define:

- **Loading:** Skeleton matching the final layout.
- **Empty:** Explain why there are no records and provide a relevant action.
- **No search results:** Explain that filters/search found no match and offer clear filters.
- **Error:** Human-readable message, retry and reference code if available.
- **Permission denied:** Explain that the account lacks access; do not show a broken page.
- **Offline:** Show offline status, last successful sync and whether the current action can be safely queued.
- **Sync pending:** Distinguish locally saved from server-confirmed.
- **Conflict:** Show conflicting record state and require a deliberate resolution.
- **Maintenance:** State that the service is temporarily unavailable.

Do not claim that an order, payment, delivery or stock change succeeded until the server confirms it.

---

## 20. Mobile-specific interaction patterns

### Camera and barcode
- Ask for camera permission only when the user starts scanning or capturing evidence.
- Include manual entry fallback.
- Provide torch toggle where supported.
- Show scan frame and detected value.
- Require confirmation before using a scanned value for a stock mutation.

### Signature and proof of delivery
- Large signature canvas with clear/reset action.
- Name/relationship field if required by policy.
- Photo capture as a separate evidence action.
- Review evidence before submission.
- Show upload progress and server-confirmed state.

### Maps and navigation
- Show destination address and stop order.
- Provide an external navigation launcher.
- If location is unavailable, retain manual address and contact details.
- Do not fabricate an ETA when no routing data is available.

### Offline operation
Offline capability is a planned capability and must be implemented with explicit sync rules. At minimum, design:
- Cached assigned delivery details.
- Local capture queue for POD evidence.
- Pending sync state.
- Retry and conflict state.
- Clear restrictions on actions that cannot safely run offline (e.g. authoritative credit checks or stock allocation).

---

## 21. Screen design acceptance checklist

A screen is ready for implementation review only when:

- [ ] Role and permission requirements are documented.
- [ ] Desktop, tablet and mobile layouts are specified.
- [ ] Page title, purpose and primary action are clear.
- [ ] Loading, empty, error and permission states exist.
- [ ] Forms include validation and recovery behavior.
- [ ] High-impact actions have confirmation and duplicate-submit protection.
- [ ] Status labels are understandable without color.
- [ ] Keyboard and screen-reader behavior is defined.
- [ ] English and Bengali text fit.
- [ ] API data fields and server-authoritative behavior are identified.
- [ ] Analytics/events do not leak sensitive data.
- [ ] Responsive behavior is tested at 320, 375, 768, 1024, 1280 and 1920 px.

---

## 22. Recommended implementation phases

### Phase 1 — Design foundation and core operations
- Token system, typography, themes, app shell and responsive navigation.
- Authentication and role routing.
- Five role dashboards.
- Chemist catalogue, product detail, cart, credit check and order placement.
- Warehouse order queue, FEFO preview, picking and packing.
- Delivery assignment, route/stop list, POD and delivery status.
- Invoice and payment viewing.

### Phase 2 — Complete warehouse and account operations
- Product and batch CRUD.
- Supplier and purchase inward.
- Stock adjustment, audit, low-stock and expiry management.
- Delivery challans and challan returns.
- Invoice returns and credit notes.
- Advance payments, collections and ledger.
- Retailer verification and credit management.
- Staff management and operational reports.

### Phase 3 — Advanced experience
- Barcode scanning.
- Offline delivery capture and background sync.
- Route optimization and richer delivery tracking.
- Real-time notifications and subscriptions.
- Advanced analytics and multi-warehouse workflows.
- Expanded compliance and integrations.

---

## 23. Design QA matrix

| Test area | Minimum checks |
|---|---|
| Role access | Each role sees only authorized screens/actions |
| Navigation | Active state, back behavior, deep links, breadcrumbs |
| Responsive | No overflow; forms and tables adapt |
| Theme | Light/dark consistency across all components |
| Accessibility | Keyboard, focus, labels, contrast, status text |
| Forms | Required, invalid, server error, loading and success |
| Tables | Sort, filter, pagination, mobile record cards |
| Orders | Every lifecycle state and invalid transition |
| FEFO | Expired/ineligible batch excluded; allocation preview correct |
| Delivery | Pickup, in-transit, delivered, failed and retry |
| POD | Signature/photo upload, offline pending and retry |
| Finance | INR formatting, tax breakdown, payment and ledger states |
| Returns | Challan return distinct from invoice return |
| Localization | English and Bengali text wrapping |
| Reliability | Slow network, duplicate submit, retry and session expiry |

---

## 24. Relationship to the existing project

This kit is a design specification, not a claim that every listed screen or component already exists in the codebase.

The existing project documentation describes:
- Next.js App Router, TypeScript, semantic CSS design tokens and Apollo Client.
- FastAPI with Strawberry GraphQL and PostgreSQL.
- Role-aware navigation and authorization.
- A side-drawer pattern for contextual workflows.
- A digital signature / camera-based proof-of-delivery experience.
- Product, inventory, orders, deliveries, invoices, shopkeepers, users and reports modules.

The UI/UX audit identifies work required in responsiveness, accessibility, visual hierarchy, dark-mode consistency, reusable components, validation, loading/error states and confirmation flows. Treat those findings as implementation priorities.

### Explicit design decisions
1. Maintain one shared design system across web and mobile.
2. Build five role-aware workspaces, not five unrelated apps.
3. Keep the same backend business rules and permission enforcement across clients.
4. Use emerald/slate semantic tokens and support light/dark themes.
5. Use reusable domain components for products, batches, orders, delivery, invoices and ledger.
6. Use a responsive table-to-card strategy on mobile.
7. Make operational exceptions more prominent than decorative dashboard widgets.
8. Treat offline support as a separately implemented capability with explicit sync states.

---

## 25. Final delivery checklist for the design team

- [ ] Foundations: color, type, spacing, radius, elevation, motion, breakpoints.
- [ ] App shell: desktop, tablet and mobile.
- [ ] Shared authentication and account screens.
- [ ] Super Admin screens.
- [ ] Operations Admin screens.
- [ ] Warehouse Staff screens.
- [ ] Delivery Boy screens.
- [ ] Retail Shopkeeper screens.
- [ ] Component library and variants.
- [ ] Workflow diagrams and interaction states.
- [ ] Empty/loading/error/offline states.
- [ ] English and Bengali layouts.
- [ ] Accessibility review.
- [ ] Responsive review.
- [ ] Developer handoff with component names, states and acceptance criteria.

**End of document.**

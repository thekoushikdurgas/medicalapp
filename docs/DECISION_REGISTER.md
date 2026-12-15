# Decision Register — Pharmacy Fantasy

> **Governance Rule:** Do **not** resolve open business, compliance, or architectural questions by silently embedding undocumented assumptions into application code, migrations, or UI behavior. Record pending policies here and in [Decisions and Open Questions](DECISIONS_AND_OPEN_QUESTIONS.md), use explicit configuration where a safe V1 default is permitted, and obtain written confirmation (or an ADR in [`docs/adr/`](adr/)) from the authorized approver before production release.

---

## 1. Governance Policy

1. **Authority & Precedence:**
   - Non-negotiable system invariants in [`AGENTS.md`](../AGENTS.md), [`README.md`](../README.md), [`SECURITY.md`](../SECURITY.md), [`docs/ARCHITECTURE.md`](ARCHITECTURE.md), and [`docs/PRODUCT_REQUIREMENTS.md`](PRODUCT_REQUIREMENTS.md) override legacy assumptions in [`docs/reference/`](reference/).
   - Any change to V1 architectural baselines (modular monolith, PostgreSQL system of record, FEFO allocation, zero-Tailwind semantic CSS, client scope) requires a formal Architecture Decision Record under [`docs/adr/`](adr/).
2. **Configuration vs. Business Sign-Off:**
   - Where a `Safe Configurable V1 Default` is listed below, engineering may implement the **conservative, invariant-preserving** behavior behind explicit settings/configuration so implementation is not stalled, while blocking live commercial rollout until the authorized approver signs off (per [`docs/RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md)).
   - Never hard-code tax rates, drug schedule classifications, statutory thresholds, supplier prices, or demo credentials.
3. **Traceability:**
   - Every decision maps back to [`docs/DECISIONS_AND_OPEN_QUESTIONS.md`](DECISIONS_AND_OPEN_QUESTIONS.md), [`docs/KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md), [`docs/domains/`](domains/), [`docs/reference/`](reference/), [`docs/pages_stich/`](pages_stich/), and Phase 0 codebase observations in `backend/`, `frontend/`, `apps/chemist-android/`, `.env.example`, and `docker-compose.yml`.

---

## 2. Summary Index

| ID | Category | Decision Topic | Priority | Phase(s) Blocked | Status | Authorized Approver |
|---|---|---|---|---|---|---|
| `DR-COM-01` | Commercial & Fulfilment | Supplier-direct shipment vs. central-warehouse-only receipt | `P0` | Phase 2, 4 | `OPEN` | Business Owner / `SUPER_ADMIN` |
| `DR-COM-02` | Commercial & Fulfilment | Customer invoicing & collections ownership on supplier-direct orders | `P1` | Phase 2, 5 | `OPEN` | `SUPER_ADMIN` + Tax Counsel |
| `DR-COM-03` | Commercial & Fulfilment | Supplier settlements, commissions & purchase returns | `P1` | Phase 2, 5 | `OPEN` | `SUPER_ADMIN` |
| `DR-COM-04` | Commercial & Fulfilment | Partial shipments, backorders, substitutions & split invoicing | `P0` | Phase 4, 5 | `OPEN` | `SUPER_ADMIN` + `ADMIN` |
| `DR-COM-05` | Commercial & Fulfilment | Minimum order value (MOV) & delivery charge policy | `P1` | Phase 4 | `OPEN` | `SUPER_ADMIN` / `ADMIN` |
| `DR-COM-06` | Commercial & Fulfilment | Service zones, delivery cut-off times & warehouse hours | `P1` | Phase 4, 6 | `OPEN` | `ADMIN` / `SUPER_ADMIN` |
| `DR-COM-07` | Commercial & Fulfilment | After-hours 24×7 ordering SLA & FEFO reservation timing | `P0` | Phase 4 | `OPEN` | `ADMIN` / `SUPER_ADMIN` |
| `DR-FIN-01` | Pricing, Credit & Finance | Discount/scheme stacking (`DIS1%`, `DIS2%`, free qty) & overrides | `P0` | Phase 3, 4 | `OPEN` | `SUPER_ADMIN` |
| `DR-FIN-02` | Pricing, Credit & Finance | Exact credit limit calculation formula | `P0` | Phase 4 | `OPEN` | `SUPER_ADMIN` |
| `DR-FIN-03` | Pricing, Credit & Finance | Credit limit approval & temporary override governance | `P0` | Phase 4 | `OPEN` | `SUPER_ADMIN` |
| `DR-FIN-04` | Pricing, Credit & Finance | Accepted payment modes, evidence & courier Cash/UPI collection | `P0` | Phase 5, 6 | `OPEN` | `SUPER_ADMIN` / `ADMIN` |
| `DR-FIN-05` | Pricing, Credit & Finance | Statutory invoice posting point & challan-to-invoice link | `P0` | Phase 4, 5 | `OPEN` | `SUPER_ADMIN` + Tax Advisor |
| `DR-FIN-06` | Pricing, Credit & Finance | GST rates, tax-inclusive/exclusive mode, free-goods tax & rounding | `P0` | Phase 3, 5 | `OPEN` | `SUPER_ADMIN` + GST Counsel |
| `DR-FIN-07` | Pricing, Credit & Finance | Trade price ownership (SKU/customer tier vs. batch `sellingRate`) | `P0` | Phase 3 | `OPEN` | `SUPER_ADMIN` / `ADMIN` |
| `DR-FIN-08` | Pricing, Credit & Finance | Multi-warehouse `StockBatch` uniqueness & storage location scope | `P0` | Phase 1, 3 | `OPEN` | Tech Lead + `SUPER_ADMIN` |
| `DR-OPS-01` | Returns, Quality & POD | Return window & eligibility by product / cold-chain class | `P1` | Phase 5 | `OPEN` | `SUPER_ADMIN` / `ADMIN` + QA |
| `DR-OPS-02` | Returns, Quality & POD | Return restocking approval & mandatory quality checks | `P0` | Phase 5 | `OPEN` | `SUPER_ADMIN` + QA/Compliance |
| `DR-OPS-03` | Returns, Quality & POD | Near-expiry cutoff, recall freeze & controlled substance handling | `P0` | Phase 3, 10 | `OPEN` | `SUPER_ADMIN` + Pharma Counsel |
| `DR-OPS-04` | Returns, Quality & POD | Accepted POD evidence types & delivery verification rules | `P0` | Phase 6 | `OPEN` | `SUPER_ADMIN` / `ADMIN` |
| `DR-OPS-05` | Returns, Quality & POD | Chemist availability thresholds & free-goods batch accounting | `P0` | Phase 3 | `OPEN` | `ADMIN` + Warehouse Lead |
| `DR-OPS-06` | Returns, Quality & POD | Stock adjustment & write-off approval thresholds | `P1` | Phase 3 | `OPEN` | `SUPER_ADMIN` |
| `DR-CMP-01` | Legal & Compliance | Mandatory licences & KYC documents per participant & SKU | `P0` | Phase 1, 2 | `OPEN` | Pharma Counsel + `SUPER_ADMIN` |
| `DR-CMP-02` | Legal & Compliance | Statutory registers & archive/retention periods | `P1` | Phase 1, 10 | `OPEN` | Legal/Tax Counsel + `SUPER_ADMIN` |
| `DR-CMP-03` | Legal & Compliance | GST, e-invoice (IRN) & e-way bill launch applicability | `P0` | Phase 5, 10 | `OPEN` | GST Counsel + `SUPER_ADMIN` |
| `DR-CMP-04` | Legal & Compliance | Supplier verification & periodic re-verification policy | `P1` | Phase 2, 10 | `OPEN` | `SUPER_ADMIN` + Compliance Lead |
| `DR-CMP-05` | Legal & Compliance | Chemist & courier self-registration vs. admin-invited onboarding | `P0` | Phase 1 | `OPEN` | `SUPER_ADMIN` + Security Lead |
| `DR-TEC-01` | Technical, Security & Ops | Frontend CSS baseline (Semantic CSS vs. Stitch Tailwind) & tokens | `P0` | Phase 7 | `ADR_REQUIRED` | Tech Lead + `SUPER_ADMIN` |
| `DR-TEC-02` | Technical, Security & Ops | V1 web screen scope (`13` vs `116` vs `173`) & Supplier Portal UI | `P0` | Phase 2, 7 | `OPEN` | Product Owner + Tech Lead |
| `DR-TEC-03` | Technical, Security & Ops | Chemist Android app V1 launch scope vs. deferred status | `P1` | Phase 8 | `ADR_REQUIRED` | Product Owner + Tech Lead |
| `DR-TEC-04` | Technical, Security & Ops | Auth transport, token TTL, refresh rotation & revocation | `P0` | Phase 1, 7, 8 | `OPEN` | Security Lead + Tech Lead |
| `DR-TEC-05` | Technical, Security & Ops | Admin MFA, lockout policy & demo quick-login removal | `P0` | Phase 1, 7, 10 | `OPEN` | Security Lead + `SUPER_ADMIN` |
| `DR-TEC-06` | Technical, Security & Ops | Role code canonicalization (`ADMIN`/`SHOPKEEPER` vs `OPS_ADMIN`/`RETAILER`) & API contract | `P0` | Phase 1, 7, 8 | `OPEN` | Tech Lead + `SUPER_ADMIN` |
| `DR-TEC-07` | Technical, Security & Ops | Private object storage, upload validation, malware scan & signed URLs | `P0` | Phase 1, 6 | `OPEN` | Infra Lead + Security Lead |
| `DR-TEC-08` | Technical, Security & Ops | Real-time warehouse queue & notification provider strategy | `P1` | Phase 9 | `OPEN` | Tech Lead + `ADMIN` |
| `DR-TEC-09` | Technical, Security & Ops | Verified-purchase product ratings eligibility & moderation | `P2` | Phase 12 | `OPEN` | `ADMIN` / Product Owner |
| `DR-TEC-10` | Technical, Security & Ops | Production ingress, internal ports, secret checks & CI/CD rollout | `P0` | Phase 1, 14 | `OPEN` | DevOps Lead + Security Lead |
| `DR-TEC-11` | Technical, Security & Ops | Database backup RPO/RTO, encryption & restore drill cadence | `P1` | Phase 10, 14 | `OPEN` | `SUPER_ADMIN` + Ops Lead |

---

## 3. Detailed Decision Records

### A. Commercial, Procurement & Fulfilment

#### `DR-COM-01` — Supplier-Direct Shipments vs. Central-Warehouse-Only Fulfilment
- **Priority / Phases Blocked:** `P0` · Phase 2 (Supplier & Procurement), Phase 4 (Ordering & Warehouse Ops)
- **Question:** Can external suppliers/stockists ship orders directly to retail chemists, or must all procured goods pass physically through the central warehouse (`MAA Eswari Pharmaceuticals`)?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#1), `docs/PRODUCT_REQUIREMENTS.md` (§2), `docs/domains/SUPPLIERS_AND_PROCUREMENT.md` ("Open commercial policy"), `docs/KNOWN_LIMITATIONS.md`.
- **Business & Architectural Impact:** Directly governs whether orders can route to external suppliers without an internal `GoodsReceipt` (`GRN`), how batch traceability (`StockBatch`) and FEFO operate, and whether `Supplier` portals need dispatch/POD workflows. Violating the central-receipt invariant without an explicit workflow risks bypassing physical inspection.
- **Safe Configurable V1 Default:** `DIRECT_DROP_SHIP = false` — all V1 fulfilment passes through central warehouse `GoodsReceipt` verification before becoming sellable stock.
- **Authorized Approver:** Business Owner / `SUPER_ADMIN` (with `ADMIN`).

#### `DR-COM-02` — Customer Invoicing & Collections Ownership on Supplier-Direct Fulfilment
- **Priority / Phases Blocked:** `P1` · Phase 2 (Procurement), Phase 5 (Finance & Invoicing)
- **Question:** If supplier-direct fulfilment is permitted later, who issues the GST tax invoice to the chemist and collects payment (the platform legal entity or the supplier)?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#2), `docs/domains/SUPPLIERS_AND_PROCUREMENT.md`, `docs/domains/FINANCE_AND_LEDGER.md`.
- **Business & Architectural Impact:** Determines legal seller GSTIN/Drug Licence headers on `invoices`, GST tax liability, credit-limit exposure on `ShopkeeperProfile`, and ledger ownership (`LedgerEntry`).
- **Safe Configurable V1 Default:** Platform/configured central distributor legal entity owns 100% of customer tax invoicing and collections (`PLATFORM_IS_MERCHANT_OF_RECORD = true`).
- **Authorized Approver:** `SUPER_ADMIN` + Qualified Indian Tax Counsel.

#### `DR-COM-03` — Supplier Settlements, Commissions & Purchase Returns
- **Priority / Phases Blocked:** `P1` · Phase 2 (Procurement), Phase 5 (Finance & Payables)
- **Question:** How are supplier payables, commissions/margins, short-supply disputes, and purchase returns (debit notes) calculated and settled?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#3), `docs/domains/SUPPLIERS_AND_PROCUREMENT.md`, `docs/pages_stich/pharmacy_fantasy_complete_pages_specification_pages.md` (`#36` Purchase Returns, `#82` Accounts Payable).
- **Business & Architectural Impact:** Defines `accounts_payable`, supplier payment records, debit-note ledger postings, and deduction from `StockBatch` on purchase returns (`PURCHASE_RETURN` movement).
- **Safe Configurable V1 Default:** Record supplier payable balances against verified `GoodsReceipt` totals with manual settlement reference entry; require explicit `ADMIN` approval for outbound supplier purchase returns.
- **Authorized Approver:** `SUPER_ADMIN`.

#### `DR-COM-04` — Partial Shipments, Backorders, Substitutions & Split Invoicing
- **Priority / Phases Blocked:** `P0` · Phase 4 (Ordering & Warehouse Ops), Phase 5 (Invoicing)
- **Question:** Are partial shipments allowed when warehouse stock is short at picking/confirmation? If yes, how are backorders, generic/brand substitutions, and split invoices represented?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#4), `docs/KNOWN_LIMITATIONS.md`, `docs/domains/ORDERS_AND_FULFILMENT.md` ("Partial fulfilment"), `docs/database/ERD.md` (`CUSTOMER_ORDER ||--o| SALES_INVOICE` 1:1), `backend/app/db/models.py` (`Order` / `OrderItem`).
- **Business & Architectural Impact:** Determines whether `Order` → `SalesInvoice` and `Order` → `DeliveryAssignment` are `1:1` or `1:N`, whether chemist consent is required for substitutions, and how credit reservations release on short-picks.
- **Safe Configurable V1 Default:** `ALLOW_PARTIAL_SHIPMENTS = false`, `ALLOW_AUTO_BACKORDERS = false`, `ALLOW_UNAPPROVED_SUBSTITUTION = false`; keep `1:N`-extensible FK schema (`order_id` without locking out split-shipment migration later), and require short-pick order quantity adjustment/confirmation before packing.
- **Authorized Approver:** `SUPER_ADMIN` + `ADMIN`.

#### `DR-COM-05` — Minimum Order Value (MOV) & Delivery Charge Policy
- **Priority / Phases Blocked:** `P1` · Phase 4 (Ordering & Checkout)
- **Question:** What is the minimum order value (by zone or customer tier), and when are delivery charges applied (and under what SAC/GST rate)?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#5).
- **Business & Architectural Impact:** Affects server-side cart/order validation, line-item freight tax calculation, and credit limit checking.
- **Safe Configurable V1 Default:** Configurable `MIN_ORDER_VALUE` (default `Decimal("0.00")`) and `DELIVERY_CHARGE` (default `Decimal("0.00")`) in system settings, enforced server-side.
- **Authorized Approver:** `SUPER_ADMIN` / `ADMIN`.

#### `DR-COM-06` — Service Zones, Delivery Cut-Off Times & Warehouse Operating Hours
- **Priority / Phases Blocked:** `P1` · Phase 4 (Ordering), Phase 6 (Delivery)
- **Question:** Which geographies/pin codes/beats are serviceable, what are daily warehouse operating hours, and what are same-day vs. next-day dispatch cut-off times?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#6), `docs/KNOWN_LIMITATIONS.md`, `docs/PRODUCT_REQUIREMENTS.md` (§1–2), `backend/app/db/models.py` (`ShopkeeperProfile.city` defaults to `"Durgapur"`).
- **Business & Architectural Impact:** Drives order serviceability validation at checkout, SLA/dispatch window display, and delivery run grouping.
- **Safe Configurable V1 Default:** Configurable service-zone table + operating calendar (default initial zone Durgapur / West Bengal; non-blocking warning if zone unconfigured in dev).
- **Authorized Approver:** `ADMIN` / `SUPER_ADMIN`.

#### `DR-COM-07` — After-Hours 24×7 Ordering SLA & FEFO Reservation Timing
- **Priority / Phases Blocked:** `P0` · Phase 4 (Ordering & Warehouse Ops)
- **Question:** When a chemist submits an order outside warehouse operating hours, when is stock reserved (at `PLACED` vs. warehouse `CONFIRMED`) and what SLA/processing window is displayed?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#7), `docs/PRODUCT_REQUIREMENTS.md` (§1), `docs/domains/ORDERS_AND_FULFILMENT.md` ("24×7 ordering", "Reservation"), `docs/BUSINESS_WORKFLOWS.md` (§4).
- **Business & Architectural Impact:** Reserves at `PLACED` risk inventory lockup by unconfirmed/cancelled orders; reserves at `CONFIRMED` risk stockouts between `PLACED` and morning warehouse confirmation.
- **Safe Configurable V1 Default:** Accept orders 24×7 into `PLACED` with server UTC `placed_at` and computed `expected_processing_window` from operating calendar; execute FEFO reservation atomically when `WAREHOUSE`/`ADMIN` triggers `confirmOrder` (`PLACED → CONFIRMED`).
- **Authorized Approver:** `ADMIN` / `SUPER_ADMIN`.

---

### B. Pricing, Credit & Finance

#### `DR-FIN-01` — Discount & Promotional Scheme Combination (`DIS1%`, `DIS2%`, Free Qty) and Overrides
- **Priority / Phases Blocked:** `P0` · Phase 3 (Catalogue & Pricing), Phase 4 (Ordering)
- **Question:** How do `DIS1%` (trade discount), `DIS2%` (cash/secondary scheme discount), and promotional `free_quantity` (e.g., Buy 10 + 1 Free) combine, and who may authorize price/discount overrides?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#8), `docs/reference/PROJECT.md` (line 58, 61–62), `docs/reference/backend.md` (lines 117–119 omit `DIS2%`), `backend/app/utils/gst.py` (single `discount_pct`), `docs/domains/CATALOGUE_AND_PRICING.md`.
- **Business & Architectural Impact:** Governs cart/order price snapshots (`OrderItem`), invoice taxable value, margin protection, and audit logging.
- **Safe Configurable V1 Default:** Disable automatic scheme stacking (`ALLOW_SCHEME_STACKING = false`); compute sequential configured discounts (`DIS1%` then `DIS2%`) from active SKU/chemist price rules; restrict manual overrides to `SUPER_ADMIN` and `ADMIN` with mandatory reason and audit log.
- **Authorized Approver:** `SUPER_ADMIN`.

#### `DR-FIN-02` — Exact Server-Side Credit Limit Calculation Formula
- **Priority / Phases Blocked:** `P0` · Phase 4 (Ordering), Phase 5 (Finance & Ledger)
- **Question:** What is the exact credit exposure formula: does it include tax-inclusive `net_amount` of pending/un-invoiced orders, unapplied advance credits, and/or overdue invoice blocks?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#9), `docs/KNOWN_LIMITATIONS.md`, `docs/domains/FINANCE_AND_LEDGER.md` ("Credit limit"), `docs/reference/backend.md` (lines 131–138 uses `float()`), `backend/app/services/order_service.py` (checks `profile.outstanding_balance + order_total > profile.credit_limit` without `FOR UPDATE` or pending orders).
- **Business & Architectural Impact:** Prevents concurrent or multi-order credit-limit bypasses while ensuring advance payments accurately expand credit headroom.
- **Safe Configurable V1 Default:** Conservative transactional check inside `SELECT ... FOR UPDATE` on `ShopkeeperProfile`: `(ledger_outstanding_balance + open_un_invoiced_orders_net + new_order_net) <= credit_limit` using `Decimal`, plus configurable overdue-block threshold.
- **Authorized Approver:** `SUPER_ADMIN`.

#### `DR-FIN-03` — Credit Limit Approval & Temporary Override Governance
- **Priority / Phases Blocked:** `P0` · Phase 4 (Ordering), Phase 7 (Frontend Admin)
- **Question:** Who is authorized to set/increase chemist `credit_limit` and approve temporary per-order credit overrides?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#10), `docs/reference/ROLES.md` (lines 45, 136 allow both `SUPER_ADMIN` and `ADMIN` to override credit ceilings), `docs/pages_stich/pharmacy_fantasy_complete_pages_specification_pages.md` (`#71`).
- **Business & Architectural Impact:** Prevents unauthorized credit exposure; defines RBAC checks and audit event payloads (`before`/`after`, `reason`, `expiry`).
- **Safe Configurable V1 Default:** `SUPER_ADMIN` and `ADMIN` may update persistent `credit_limit` (with mandatory audit reason); temporary single-order credit bypasses require `SUPER_ADMIN` (or configurable `ADMIN` ceiling).
- **Authorized Approver:** `SUPER_ADMIN`.

#### `DR-FIN-04` — Accepted Payment Modes, Evidence Rules & Courier Cash/UPI Collection
- **Priority / Phases Blocked:** `P0` · Phase 5 (Payments & Ledger), Phase 6 (Delivery)
- **Question:** Which payment modes are enabled in V1, what reference/evidence fields are mandatory per mode, and may `DELIVERY` personnel collect on-spot Cash/UPI payments?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#11), `docs/domains/FINANCE_AND_LEDGER.md` (Cash, UPI, Cheque, Bank Transfer), `docs/reference/ROLES.md` (lines 72, 134 allow `DELIVERY` cash/UPI collection), `docs/domains/DELIVERY_AND_POD.md` (omits courier collection), `docs/pages_stich/` (`mobile_db_16..19`).
- **Business & Architectural Impact:** If `DELIVERY` collects cash/UPI, the system needs driver collection records (`delivery_collections`), daily warehouse handover reconciliation, and anti-theft controls before crediting the chemist ledger.
- **Safe Configurable V1 Default:** Enable `CASH`, `UPI`, `CHEQUE`, `BANK_TRANSFER` for `WAREHOUSE`/`ADMIN`/`SUPER_ADMIN` with mandatory reference IDs for non-cash modes; set `DELIVERY_COLLECTS_PAYMENT = false` until daily courier handover reconciliation is implemented and verified.
- **Authorized Approver:** `SUPER_ADMIN` / `ADMIN`.

#### `DR-FIN-05` — Statutory Invoice Posting Point & Challan-to-Invoice Relationship
- **Priority / Phases Blocked:** `P0` · Phase 4 (Fulfilment), Phase 5 (Invoicing & Ledger)
- **Question:** At which lifecycle milestone is an immutable `SALES_INVOICE` generated and posted to the customer ledger (`CONFIRMED`, `PACKED`, `DISPATCHED`, or `DELIVERED`), and can a `DeliveryChallan` leave without an invoice?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#12), `docs/KNOWN_LIMITATIONS.md`, `docs/BUSINESS_WORKFLOWS.md` (§4.11, §7), `docs/reference/PROJECT.md` (§3.6, §3.8: "on order confirmation or dispatch" vs challan "before or alongside formal invoicing").
- **Business & Architectural Impact:** Determines whether pre-invoice `ChallanReturn` vs. post-invoice `CreditNote` applies at delivery counter refusal, and when `LedgerEntry` debits occur.
- **Safe Configurable V1 Default:** `INVOICE_POSTING_STAGE = PACKED` (generated after final picked batch verification, before dispatch handover; `DeliveryChallan` supported pre-invoice if configured, blocking duplicate invoicing per order).
- **Authorized Approver:** `SUPER_ADMIN` + Qualified Indian Tax Advisor.

#### `DR-FIN-06` — GST Slabs, Tax-Inclusive/Exclusive Basis, Free-Goods Tax & Rounding Rules
- **Priority / Phases Blocked:** `P0` · Phase 3 (Catalogue), Phase 5 (Invoicing & Credit Notes)
- **Question:** How are multi-rate GST slabs (`0%`, `5%`, `12%`, `18%`, `28%`), intra-state (`CGST+SGST`) vs. inter-state (`IGST`), tax-inclusive vs. tax-exclusive pricing, free-quantity GST treatment, and line-level vs. invoice-level rounding calculated?
- **Source & Conflicting Docs:** `docs/DATABASE_GUIDE.md` (lines 51–59), `docs/domains/FINANCE_AND_LEDGER.md` (lines 9–15), `docs/domains/COMPLIANCE_CONSIDERATIONS.md` (lines 17–19), vs. `docs/reference/PROJECT.md` (lines 64–66), `docs/reference/DATABASE.md` (lines 108–109, 209–210 hardcode 2.5% SGST + 2.5% CGST, omit IGST), `docs/reference/backend.md` (lines 120–126 round grand total to nearest Rupee), and `backend/app/utils/gst.py` (`ROUND_HALF_UP` to `0.01`, configured rates, no IGST/free goods).
- **Business & Architectural Impact:** Incorrect GST slab, IGST detection, or rounding formula causes statutory filing discrepancies in GSTR-1 / GSTR-3B.
- **Safe Configurable V1 Default:** Tax-exclusive trade rate; effective-dated tax config per SKU/HSN; auto-select `CGST+SGST` vs `IGST` by comparing warehouse and buyer GSTIN state codes; `Decimal` `ROUND_HALF_UP` to `0.01` per line component with optional configurable invoice round-off line; `free_quantity` billed at `0.00` rate pending tax-counsel review.
- **Authorized Approver:** `SUPER_ADMIN` + Qualified Indian GST Professional.

#### `DR-FIN-07` — Trade Pricing Ownership: SKU/Customer Price Lists vs. Batch-Level `sellingRate`
- **Priority / Phases Blocked:** `P0` · Phase 3 (Catalogue & Pricing)
- **Question:** Is wholesale trade price (`PTR`) defined at the SKU / customer-tier / effective-date price-list level or per `StockBatch` (`sellingRate`)?
- **Source & Conflicting Docs:** `docs/domains/CATALOGUE_AND_PRICING.md` (lines 5, 21–29 separate SKU/chemist trade price from batch master), `docs/reference/DATABASE.md` (lines 116–130 `stock_batches` has no `selling_rate`), `backend/app/db/models.py` (`StockBatch` has `purchase_rate`, `mrp` only) vs. `docs/reference/API.md` (line 179 `stockBatches.sellingRate`), `docs/reference/ROLES.md` (line 55), and `docs/reference/pages.md` (line 67).
- **Business & Architectural Impact:** Batch-level `sellingRate` breaks single-SKU cart pricing before FEFO batch allocation runs.
- **Safe Configurable V1 Default:** Define trade rates on SKU / customer-tier price lists (`price_lists` / `product_pricing`), keeping `StockBatch` limited to `purchase_rate` (cost) and `mrp` (printed batch MRP).
- **Authorized Approver:** `SUPER_ADMIN` / `ADMIN`.

#### `DR-FIN-08` — Multi-Warehouse `StockBatch` Uniqueness & Storage Location Scope
- **Priority / Phases Blocked:** `P0` · Phase 1 (Database Schema), Phase 3 (Inventory & FEFO)
- **Question:** Can the same `(product_id, batch_number)` exist across multiple warehouses, bin locations, or separate inward purchase receipts at different costs?
- **Source & Conflicting Docs:** `backend/app/db/models.py` (line 91 enforces `UniqueConstraint("product_id", "batch_number", name="uq_product_batch")` with no `warehouse_id` or `location_id`), vs. `docs/DATABASE_GUIDE.md` (line 31: "A batch belongs to a product and warehouse/location"), `docs/domains/INVENTORY_AND_BATCHES.md` (lines 5, 19), and `docs/database/ERD.md` (`WAREHOUSE ||--o{ STOCK_BATCH`).
- **Business & Architectural Impact:** Current `uq_product_batch` blocks multi-warehouse expansion and rejects split receipts for the same manufacturer batch arriving at different locations/costs.
- **Safe Configurable V1 Default:** Introduce `warehouses` and `storage_locations` tables in Phase 1/3 schema and scope uniqueness to `(warehouse_id, product_id, batch_number, goods_receipt_line_id)` (or `(warehouse_id, product_id, batch_number)` if weighted/lot-specific rule approved), preserving default single warehouse in V1.
- **Authorized Approver:** Tech Lead + `SUPER_ADMIN`.

---

### C. Returns, Quality, Inventory & POD

#### `DR-OPS-01` — Return Window & Eligibility by Product / Cold-Chain Class
- **Priority / Phases Blocked:** `P1` · Phase 5 (Returns & Credit Notes)
- **Question:** What is the maximum return window after delivery/invoice, and which categories (e.g., cold-chain/refrigerated, opened strips, Schedule H1) are non-returnable?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#13), `docs/domains/RETURNS_AND_CREDIT_NOTES.md`.
- **Business & Architectural Impact:** Prevents unverified expiry/spoilage liability on sensitive medicines.
- **Safe Configurable V1 Default:** Configurable `return_window_days` per product/category (e.g., `7` days standard, `0` days cold-chain/non-returnable), allowing `ADMIN`/`SUPER_ADMIN` override only with audit reason.
- **Authorized Approver:** `SUPER_ADMIN` / `ADMIN` + Quality Lead.

#### `DR-OPS-02` — Return Restocking Approval & Mandatory Quality Checks
- **Priority / Phases Blocked:** `P0` · Phase 5 (Returns & Credit Notes)
- **Question:** Who is authorized to move returned goods out of `QUARANTINED` back into sellable stock, and what inspection checklist is mandatory?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#14), `docs/domains/RETURNS_AND_CREDIT_NOTES.md` (lines 16–17, 24–25: "Returned stock is quarantined by default. Never automatically return goods to sellable stock."), vs. `docs/reference/API.md` (line 416 `restock: Boolean!`), `docs/reference/DATABASE.md` (line 228 mentions `RESTOCKED` or `SCRAPPED` while defaulting to `'QUARANTINED'`), and `docs/reference/ROLES.md` (line 156).
- **Business & Architectural Impact:** Auto-restocking on a client boolean risks re-selling damaged, tampered, or recalled medicine.
- **Safe Configurable V1 Default:** All challan and invoice returns enter `QUARANTINED` unconditionally; a separate audited `disposition` workflow (`RESTOCKED` / `SCRAPPED` / `SUPPLIER_RETURN`) requires inspection notes and `ADMIN` or QA-designated supervisor sign-off.
- **Authorized Approver:** `SUPER_ADMIN` + Quality/Compliance Lead.

#### `DR-OPS-03` — Near-Expiry Cutoff, Recalled Stock & Controlled (Schedule H/H1/Narcotic) Handling
- **Priority / Phases Blocked:** `P0` · Phase 3 (Inventory & FEFO), Phase 10 (Compliance Audit)
- **Question:** What is the minimum remaining shelf-life days required for FEFO allocation (e.g., `> 0` vs `>= 30` days), what automated freeze/trace actions trigger on a recall, and which controlled-drug registers/restrictions apply at launch?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#15), `docs/domains/COMPLIANCE_CONSIDERATIONS.md` (lines 9–16), `docs/domains/INVENTORY_AND_BATCHES.md` (lines 23–28, 40–42), `docs/reference/PROJECT.md` (lines 86–89, 207–209), `backend/app/services/inventory_service.py` (checks `expiry_date > current_date` and `is_quarantined.is_(False)`, missing `is_recalled`/`is_damaged`).
- **Business & Architectural Impact:** Determines FEFO batch eligibility filters, batch recall customer-tracing queries, and Schedule H/H1 fields on `products` and `invoices`.
- **Safe Configurable V1 Default:** Strict `expiry_date > business_date` + configurable `MIN_ALLOCATABLE_SHELF_LIFE_DAYS = 0` per product/rule; hard-block `is_quarantined`, `is_recalled`, and `is_damaged` in FEFO; store configurable `schedule_classification` metadata on `products` (no hardcoded drug names).
- **Authorized Approver:** `SUPER_ADMIN` + Qualified Pharmaceutical Compliance Professional.

#### `DR-OPS-04` — Accepted Proof of Delivery (POD) Evidence Types & Validation Rules
- **Priority / Phases Blocked:** `P0` · Phase 6 (Delivery & POD)
- **Question:** Which POD evidence types are mandatory vs. optional to transition a delivery to `DELIVERED` (digital signature, shop stamp photo, recipient name, OTP, GPS coordinates)?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#16), `docs/domains/DELIVERY_AND_POD.md` (lines 17–29), `docs/reference/ROLES.md` (line 158: `proof_image_url` or signature vector).
- **Business & Architectural Impact:** Governs mobile/web courier UI gates, backend `DELIVERED` precondition validation, and private object storage uploads (`pod_records`).
- **Safe Configurable V1 Default:** Require `recipient_name` + at least one server-validated private object artifact (digital signature PNG or counter-stamp photo); keep recipient OTP and GPS capture configurable/optional.
- **Authorized Approver:** `SUPER_ADMIN` / `ADMIN`.

#### `DR-OPS-05` — Chemist Availability Indicator Thresholds & Free-Goods Batch Accounting
- **Priority / Phases Blocked:** `P0` · Phase 3 (Catalogue & Inventory)
- **Question:** What quantity threshold separates `IN_STOCK`, `LOW_STOCK`, and `OUT_OF_STOCK` for chemist-safe availability flags, and are promotional `free_quantity` units stored in separate batch pools or pooled with billed units?
- **Source & Conflicting Docs:** `docs/domains/INVENTORY_AND_BATCHES.md` (line 15), `docs/domains/CATALOGUE_AND_PRICING.md`, `docs/reference/PROJECT.md` (line 90: `< 100 packs`), `backend/app/graphql/schema.py` (line 64 returns only `"IN_STOCK"`/`"OUT_OF_STOCK"`).
- **Business & Architectural Impact:** Affects chemist catalog conversion vs. exact-stock confidentiality invariant (`AGENTS.md` line 22) and valuation/cost-of-goods math when free goods are received or given.
- **Safe Configurable V1 Default:** Configurable `low_stock_threshold` per SKU (default `100` packs where unspecified) mapping to `IN_STOCK` / `LOW_STOCK` / `OUT_OF_STOCK` enum only for chemists; track `free_quantity` explicitly on receipt lines and order/invoice lines while pooling physical salable lot units unless separate valuation is mandated.
- **Authorized Approver:** `ADMIN` + Warehouse Lead.

#### `DR-OPS-06` — Stock Adjustment & Write-Off Approval Thresholds
- **Priority / Phases Blocked:** `P1` · Phase 3 (Inventory & Audits)
- **Question:** Can `WAREHOUSE` staff unilaterally commit physical stock adjustments, write-offs, and audit variance reconciliations, or must `ADMIN`/`SUPER_ADMIN` approve above a threshold?
- **Source & Conflicting Docs:** `docs/reference/ROLES.md` (line 156: complete autonomous CRUD for `WAREHOUSE`) vs. `docs/domains/INVENTORY_AND_BATCHES.md` (lines 36–38, 46: "where appropriate, approval").
- **Business & Architectural Impact:** Balances warehouse floor speed against inventory shrinkage/fraud controls.
- **Safe Configurable V1 Default:** Allow `WAREHOUSE` to submit adjustments/audits with mandatory reason code and evidence; auto-apply below configurable unit/value threshold (default `0` if dual-control required, or configurable small threshold) and require `ADMIN`/`SUPER_ADMIN` approval above threshold.
- **Authorized Approver:** `SUPER_ADMIN`.

---

### D. Legal, Statutory Compliance & External Verification

#### `DR-CMP-01` — Mandatory Licences & KYC Documents per Participant & Product Class
- **Priority / Phases Blocked:** `P0` · Phase 1 (Onboarding & KYC), Phase 2 (Supplier Onboarding)
- **Question:** Which exact statutory licences, registration IDs, and document scans (e.g., Form 20B/21B Drug Licence, GSTIN, PAN, FSSAI) are mandatory for wholesaler, suppliers, and retail chemists, and what expiry grace/suspension rules apply?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#17), `docs/domains/COMPLIANCE_CONSIDERATIONS.md` (lines 5–7, 27), `backend/app/db/models.py` (`ShopkeeperProfile.gstin` & `drug_license_no` are currently nullable `String`, no expiry date or document table).
- **Business & Architectural Impact:** Prevents shipping pharmaceuticals to unlicensed entities; drives KYC schema (`chemist_licences`, document object keys, expiry reminders) and order-blocking checks.
- **Safe Configurable V1 Default:** Require non-empty Drug Licence number, licence expiry date, and GSTIN (or explicit statutory exemption flag) + uploaded verification document before `ADMIN` can approve `ShopkeeperProfile` or `Supplier`; block ordering if licence is recorded as expired.
- **Authorized Approver:** Qualified Pharmaceutical Compliance Counsel + `SUPER_ADMIN`.

#### `DR-CMP-02` — Statutory Registers & Data Retention / Archival Periods
- **Priority / Phases Blocked:** `P1` · Phase 1 (Audit Schema), Phase 10 (Compliance & Archival)
- **Question:** What exact statutory registers (e.g., Schedule H1, Purchase/Sales, Recall/Batch traceability) and retention periods (e.g., 7 vs. 8 years under GST / Drugs & Cosmetics rules) govern invoices, audit logs, PODs, and KYC files?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#18), `docs/domains/COMPLIANCE_CONSIDERATIONS.md` (lines 21–24), `docs/security/DATA_HANDLING.md` (lines 17, 23), `docs/reference/DATABASE.md` (lines 277–278: 7-year cold storage archival).
- **Business & Architectural Impact:** Governs DB partitioning/archival, soft-delete exemptions, legal holds, and personal data deletion workflow responses.
- **Safe Configurable V1 Default:** Never hard-delete financial, batch, POD, or audit records; retain all posted financial/traceability/audit rows indefinitely in V1 (minimum configurable retention policy ≥8 financial years for GST/pharma records pending legal sign-off).
- **Authorized Approver:** Qualified Legal & Tax Counsel + `SUPER_ADMIN`.

#### `DR-CMP-03` — GST, E-Invoice (IRN) & E-Way Bill Launch Applicability
- **Priority / Phases Blocked:** `P0` · Phase 5 (GST Invoicing), Phase 10 (Compliance)
- **Question:** Based on the business's annual turnover and West Bengal intra-state/inter-state rules, are automated NIC E-Invoicing (IRN/QR) and E-Way Bill generation (>₹50,000 threshold) required at V1 launch or deferred?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#19), `docs/KNOWN_LIMITATIONS.md`, `docs/PRODUCT_REQUIREMENTS.md` (§8 out of scope unless approved), `docs/reference/PROJECT.md` (lines 203–206), `docs/pages_stich/..._pages.md` (`#114`).
- **Business & Architectural Impact:** Determines whether `invoices` and `delivery_challans` require `irn`, `ack_no`, `ewb_number`, and GSP/NIC integration before commercial go-live.
- **Safe Configurable V1 Default:** `EINVOICE_API_ENABLED = false`, `EWAY_BILL_API_ENABLED = false`; store nullable `ewb_number`/`irn` metadata fields and highlight invoices exceeding configurable `EWAY_BILL_THRESHOLD` (default `Decimal("50000.00")`) for manual statutory compliance.
- **Authorized Approver:** Chartered Accountant / GST Counsel + `SUPER_ADMIN`.

#### `DR-CMP-04` — Supplier Verification & Periodic Re-Verification Policy
- **Priority / Phases Blocked:** `P1` · Phase 2 (Supplier Portal), Phase 10 (Compliance)
- **Question:** What verification checks are required before a `SUPPLIER` may upload offers or receive POs, and at what cadence/trigger (e.g., annual or on licence expiry) must re-verification occur?
- **Source & Conflicting Docs:** `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (#20), `docs/domains/SUPPLIERS_AND_PROCUREMENT.md`, `docs/user-guides/supplier/SUPPLIER_PORTAL_GUIDE.md`.
- **Business & Architectural Impact:** Controls supplier status state machine (`PENDING_VERIFICATION → VERIFIED → SUSPENDED`), licence expiry reminders, and PO/offer blocking.
- **Safe Configurable V1 Default:** Require `ADMIN`/`SUPER_ADMIN` KYC verification of supplier GSTIN & Drug Licence prior to `VERIFIED` status; alert 30 days prior to licence expiry and auto-flag expired suppliers for re-verification before issuing new POs.
- **Authorized Approver:** `SUPER_ADMIN` / Compliance Lead.

#### `DR-CMP-05` — Chemist & Delivery Self-Registration vs. Admin-Invited Onboarding
- **Priority / Phases Blocked:** `P0` · Phase 1 (Auth & Onboarding)
- **Question:** Confirm that `SHOPKEEPER` self-registration strictly creates `PENDING_VERIFICATION` (zero ordering/token privileges until approved), and decide whether `DELIVERY` personnel may self-register or must be admin-provisioned.
- **Source & Conflicting Docs:** `docs/reference/pages.md` (line 31) and `docs/reference/ROLES.md` (lines 65, 76, 95) claim instant self-service access for `SHOPKEEPER` and `DELIVERY`; `docs/reference/API.md` (lines 65–95) returns JWT tokens on `register`; conversely `AGENTS.md` (line 17), `docs/BUSINESS_WORKFLOWS.md` (lines 5–12), `docs/pages_stich/..._pages.md` (line 115–116), and `backend/app/graphql/schema.py` (lines 90–110) enforce `PENDING` verification without tokens for `SHOPKEEPER`.
- **Business & Architectural Impact:** Allowing instant self-registration for `DELIVERY` or unverified `SHOPKEEPER` breaks physical chain-of-custody and drug-distribution security boundaries.
- **Safe Configurable V1 Default:** Allow public self-registration **only** for `SHOPKEEPER` in `PENDING` state (no ordering until `APPROVED`; optionally restrict login/catalogue pricing until approved); require `ADMIN`/`SUPER_ADMIN` creation (`createUser`) for all internal staff roles (`ADMIN`, `WAREHOUSE`, `DELIVERY`).
- **Authorized Approver:** `SUPER_ADMIN` + Security Lead.

---

### E. Technical, Security, Frontend & Operations

#### `DR-TEC-01` — Frontend CSS Baseline (Pure Semantic CSS vs. Stitch Tailwind) & Design Token Alignment
- **Priority / Phases Blocked:** `P0` · Phase 7 (GraphQL & Next.js Frontend)
- **Question:** Should the Next.js frontend retain the Pure Semantic CSS token baseline (`globals.css`, Zero Tailwind) or adopt Tailwind CSS via a new ADR—and which design tokens govern (`frontend/src/app/globals.css` `#087f5b`/`DM Sans` vs. `docs/pages_stich/pharmacy_fantasy_design_system.md` `#047857`/`Inter`+`Noto Sans Bengali`+`Source Code Pro`)?
- **Source & Conflicting Docs:** `CONTRIBUTING.md` (line 35), `docs/DESIGN_SYSTEM.md` (line 13), `docs/DECISIONS_AND_OPEN_QUESTIONS.md` (line 18), `docs/reference/frontend.md` (line 10) prohibit Tailwind; `frontend/src/app/globals.css` uses `DM Sans`/`Manrope` and `#087f5b`/`#f5f7f6`; meanwhile all `318` HTML prototypes in `docs/pages_stich/*/code.html` (and `qa_01` line 216) use Tailwind CSS CDN + Emerald/Slate `#047857`/`#0B1120` WCAG AA tokens + Lucide SVG icons (replacing the 25+ structural emojis flagged in `docs/reference/ui_ux_audit.md`).
- **Business & Architectural Impact:** Blocks frontend component library creation, dark-mode contrast fixes, and responsive refactoring.
- **Safe Configurable V1 Default:** Enforce `CONTRIBUTING.md` / `DESIGN_SYSTEM.md` (**Zero Tailwind / Pure Semantic CSS**) unless an accepted ADR adopts Tailwind; immediately align `frontend/src/app/globals.css` tokens to the WCAG 2.1 AA Emerald/Slate palette, `Inter` + `Noto Sans Bengali` + `Source Code Pro` fonts, Lucide icons, and responsive breakpoints from `docs/pages_stich/pharmacy_fantasy_design_system.md`.
- **Authorized Approver:** Tech Lead + `SUPER_ADMIN` (via ADR in `docs/adr/`).

#### `DR-TEC-02` — V1 Web Screen Scope (`13` vs `116` vs `173`) & Missing External Supplier Portal UI
- **Priority / Phases Blocked:** `P0` · Phase 2 (Supplier Portal), Phase 7 (Next.js Frontend)
- **Question:** Which route set defines V1 web delivery—`docs/reference/pages.md` (`13` routes), the `20` broken 0-byte `(workspace)/(auth)/(public)` scaffold dirs in `frontend/src/app/`, or `docs/pages_stich/pharmacy_fantasy_complete_pages_specification_pages.md` (`116` routes / `24` drawers)—and what routes/UI compose the external `SUPPLIER` Portal?
- **Source & Conflicting Docs:** `docs/reference/pages.md` (13 routes; `frontend.md` calls it 16; `ui_ux_audit.md` counts 14), `frontend/src/app/` (9 stub pages + 20 0-byte files inside literal-quoted dirs `'(auth)'`, `'(public)'`, `'(workspace)'`, `'[deliveryId]'`, `'[invoiceId]'`, `'[orderId]'`), `docs/pages_stich/pharmacy_fantasy_complete_pages_specification_pages.md` (116 routes), `docs/pages_stich/qa_01_complete_screen_coverage_checklist/code.html` (173 logical screens). **Neither** `pages.md` **nor** `pages_stich/` defines external `SUPPLIER` Portal screens (`PRODUCT_REQUIREMENTS.md` §4, `SUPPLIER_PORTAL_GUIDE.md`, `IMPLEMENTATION_STATUS.md`).
- **Business & Architectural Impact:** Prevents wasted effort building 116+ routes before V1 core order-to-cash works, while ensuring the required Supplier Portal is not omitted.
- **Safe Configurable V1 Default:** Remove broken literal-quoted directories; implement core V1 Phase 1–7 operational routes (Auth, Role Dashboards, Catalogue, Inventory/Batches/Inward/FEFO/Expiry, Orders, Deliveries/POD, Invoices/Challans/Returns/Advances/Ledger, Shopkeepers/KYC, Users/RBAC, Audit/Reports) plus a dedicated scoped Supplier Portal slice (`/supplier/*` or `/dashboard/supplier/*`), deferring Phase 9–10 compliance/multi-branch routes (`#52–#53`, `#103`, `#111–#116`) unless prioritized.
- **Authorized Approver:** Product Owner (`SUPER_ADMIN`) + Tech Lead.

#### `DR-TEC-03` — Chemist Native Android App V1 Launch Scope
- **Priority / Phases Blocked:** `P1` · Phase 8 (Android Chemist App)
- **Question:** Is the Kotlin + Jetpack Compose chemist Android app (`apps/chemist-android/`) part of the V1 commercial release or deferred until after the web portal and GraphQL API stabilize?
- **Source & Conflicting Docs:** `docs/ARCHITECTURE.md` (line 38) lists `"native Android client"` under **Explicitly deferred**, whereas `README.md` (lines 16, 24, 42), `docs/ANDROID_APP.md`, `docs/IMPLEMENTATION_PLAN.md` (line 14), and `apps/chemist-android/` treat it as an active V1 deliverable (currently 1 static `MainActivity.kt` screen, missing Gradle wrapper and GraphQL dependencies).
- **Business & Architectural Impact:** Determines whether Phase 8 Android client implementation is a V1 release blocker (`RELEASE_CHECKLIST.md` line 25) and whether `SHOPKEEPER` orders launch on Web + Android or Web-first.
- **Safe Configurable V1 Default:** Keep `SHOPKEEPER` ordering fully functional on responsive Web (`320px+`) first so backend GraphQL contract stabilizes, and build `apps/chemist-android/` against the finalized GraphQL schema in Phase 8 (updating `ARCHITECTURE.md` or writing an ADR to reconcile the contradiction).
- **Authorized Approver:** Product Owner (`SUPER_ADMIN`) + Tech Lead (via ADR).

#### `DR-TEC-04` — Web/Mobile Auth Transport, Access Token TTL, Refresh Rotation & Revocation
- **Priority / Phases Blocked:** `P0` · Phase 1 (Auth & Security), Phase 7 (Frontend), Phase 8 (Android)
- **Question:** Should web clients authenticate via `HttpOnly; Secure; SameSite` cookies or `Authorization: Bearer` headers, what is the canonical access token TTL (`30m` vs `60m`), and how is refresh-token rotation + immediate revocation persisted (PostgreSQL + Redis)?
- **Source & Conflicting Docs:** `frontend/src/lib/apollo-client.ts` (line 6 sends `credentials: "include"` with no `Authorization` header), `docs/reference/frontend.md` (line 148 reads `localStorage.getItem("token")`), `backend/app/graphql/context.py` (line 14 accepts **only** `Authorization: Bearer <token>` and ignores cookies), `.env.example` (line 6 sets `ACCESS_TOKEN_EXPIRE_MINUTES=30`), `docs/reference/DEPLOYMENT.md` (line 52 sets `60`), `backend/app/core/security.py` (no refresh tokens or `jti` revocation despite `refresh_token_expire_days=7` in `config.py`), `SECURITY.md` (lines 5, 16).
- **Business & Architectural Impact:** Current `frontend` and `backend` cannot authenticate each other; `localStorage` tokens expose JWTs to XSS; lack of refresh/revocation prevents invalidating suspended users or role changes (`AUTH-09`).
- **Safe Configurable V1 Default:** Standardize `ACCESS_TOKEN_EXPIRE_MINUTES = 30` (`.env.example`), `REFRESH_TOKEN_EXPIRE_DAYS = 7` stored hashed in DB (`refresh_tokens`/`sessions`) with rotation + reuse detection + Redis revocation list checked on role change/deactivation; support `HttpOnly` cookie session for Next.js web (or explicit BFF) alongside Bearer header for Android/API clients.
- **Authorized Approver:** Security Lead + Tech Lead.

#### `DR-TEC-05` — Admin/SuperAdmin MFA, Login Lockout & Demo Quick-Login Removal
- **Priority / Phases Blocked:** `P0` · Phase 1 (Auth), Phase 7 (Frontend), Phase 10 (Security Audit)
- **Question:** What login rate-limit / brute-force lockout thresholds apply, is TOTP MFA mandatory for `SUPER_ADMIN`/`ADMIN`, and must Demo Quick-Login pills / pre-filled credentials be permanently removed from `/login`?
- **Source & Conflicting Docs:** `SECURITY.md` (lines 6, 16), `docs/IMPLEMENTATION_PLAN.md` (line 19: "Rate limiting, login lockout, password reset and optional admin MFA"), `docs/reference/pages.md` (line 22: Demo Quick-Login pills), `docs/reference/ui_ux_audit.md` (line 354 flags pre-filled login creds as a security risk), `backend/app/graphql/schema.py` (no rate limiting, no lockout, synchronous `scrypt` DoS risk).
- **Business & Architectural Impact:** Prevents credential stuffing, brute-force attacks, and accidental shipment of demo credential buttons to production.
- **Safe Configurable V1 Default:** Enforce IP + account rate limiting and exponential lockout after configurable failed attempts (e.g., `5` failures / `15m` lock), run `scrypt` in worker thread (`anyio.to_thread.run_sync`), require TOTP MFA configuration capability for `SUPER_ADMIN`/`ADMIN` before production (`MFA_REQUIRED_FOR_ADMINS` configurable), and forbid pre-filled/quick-login credentials completely in non-dev environments.
- **Authorized Approver:** Security Lead + `SUPER_ADMIN`.

#### `DR-TEC-06` — Role Code Canonicalization & GraphQL Contract Alignment
- **Priority / Phases Blocked:** `P0` · Phase 1 (Core/Schema), Phase 7 (Frontend), Phase 8 (Android)
- **Question:** Reconcile `docs/reference/API.md` and `docs/pages_stich/` terminology against `backend/app/core/permissions.py` and `backend/app/graphql/schema.py` as the single canonical API & role contract.
- **Source & Conflicting Docs:**
  - Role codes: `backend/app/core/permissions.py` & `docs/reference/ROLES.md` use `ADMIN` and `SHOPKEEPER`; `docs/pages_stich/..._pages.md` (lines 20, 23) uses `OPS_ADMIN` and `RETAILER`.
  - GraphQL mismatches (`reference/API.md` vs `backend/app/graphql/schema.py` & `GRAPHQL_CONVENTIONS.md`): `login(email:)` vs `login(identifier:)`; `register` (returns tokens) vs `registerShopkeeper` (returns `PENDING` message); `products` `availableStock` int vs `availability` coarse string; `placeOrder(shopkeeperId)`, `myDeliveries(deliveryBoyId)`, `assignDelivery(assignedBy)` client-supplied actor IDs (IDOR hazard); `Float` vs `Decimal`; missing idempotency keys and pagination; HTTP `HTTPException` raised inside GraphQL resolvers (`schema.py` lines 42, 49, 51, 85, 97, 100, 109) instead of typed GraphQL errors.
- **Business & Architectural Impact:** Frontend and Android clients cannot bind reliably until role enums, field names, `Decimal` scalars, pagination, idempotency keys, and typed error contracts are frozen.
- **Safe Configurable V1 Default:** Keep `SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER` (+ separate external `SUPPLIER` tenant role) as canonical backend enum values (`"Operations Admin"` / `"Retail Shopkeeper"` as UI display labels); fix `schema.py` unannotated `info: strawberry.Info` crash, derive all actor IDs strictly from JWT context, keep coarse `availability` for `SHOPKEEPER`, use `Decimal` scalars, require `idempotencyKey` on mutating commands, and update `docs/reference/API.md` (with `API_CHANGE_POLICY.md` notice) to match the hardened contract.
- **Authorized Approver:** Tech Lead + `SUPER_ADMIN`.

#### `DR-TEC-07` — Private Object Storage, Upload Validation, Malware Scanning & Signed URLs
- **Priority / Phases Blocked:** `P0` · Phase 1 (Infra/Storage), Phase 6 (Delivery & POD)
- **Question:** Which S3-compatible object storage service is used in dev/prod (MinIO vs. AWS S3/R2), what MIME/size limits apply to KYC & POD uploads, and how is malware scanning enforced?
- **Source & Conflicting Docs:** `SECURITY.md` (lines 11, 16), `docs/security/DATA_HANDLING.md` (line 15), `docs/domains/DELIVERY_AND_POD.md` (lines 21–29), `docs/database/ERD.md` (line 39), vs. `docs/reference/API.md` (line 500: Base64 data URL in `proofImageUrl`), `docs/reference/DATABASE.md` (lines 212, 259: static/public URLs), and `docker-compose.yml` (no object storage service; `backend/app/integrations/storage/__init__.py` is 0B).
- **Business & Architectural Impact:** Storing Base64 images in PostgreSQL bloats DB backups; public URLs expose sensitive Drug Licences and shopkeeper signatures.
- **Safe Configurable V1 Default:** Add private S3-compatible bucket (MinIO in Docker dev, S3/R2 in prod) via `storage` integration; validate magic-bytes MIME allowlist (`image/jpeg`, `image/png`, `application/pdf`) and max size (e.g., `5 MB`) server-side; store only protected object keys in DB (`pod_records`, KYC docs) and serve via short-lived presigned URLs after object-ownership authorization; wire ClamAV/provider scan hook where enabled.
- **Authorized Approver:** Infrastructure Lead + Security Lead.

#### `DR-TEC-08` — Real-Time Order Queue & Notification Channel Strategy
- **Priority / Phases Blocked:** `P1` · Phase 9 (Realtime & Notifications)
- **Question:** Should V1 warehouse live order queues use polling or WebSocket subscriptions, and which SMS/Email/Push/WhatsApp providers are approved for launch?
- **Source & Conflicting Docs:** `docs/ARCHITECTURE.md` (line 38 defers GraphQL subscriptions), `docs/IMPLEMENTATION_PLAN.md` (line 36: "polling initially; subscriptions later"), `docs/domains/NOTIFICATIONS.md` (transactional outbox, in-app + email/SMS, WhatsApp future), vs. `docs/reference/PROJECT.md` (line 97, 220), `docs/reference/API.md` (lines 520–536), and `backend/app/workers/notification_worker.py` (0B).
- **Business & Architectural Impact:** Prevents overbuilding WebSocket/Redis pub-sub complexity in early V1 while ensuring reliable, idempotent async alerts without blocking DB commits.
- **Safe Configurable V1 Default:** Implement PostgreSQL `notification_outbox` + Redis worker (`notification_worker.py`) for in-app notifications and configurable Email/SMS adapters; use `15–30s` polling + manual refresh on `/dashboard/orders` queue; defer GraphQL WebSocket subscriptions & WhatsApp Business API until post-V1.
- **Authorized Approver:** Tech Lead + `ADMIN`.

#### `DR-TEC-09` — Verified-Purchase Product Ratings Eligibility & Moderation
- **Priority / Phases Blocked:** `P2` · Phase 12 (Advanced Operational Features)
- **Question:** What eligibility rules (`DELIVERED` order check, rating window, editability) and moderation controls apply to chemist product ratings?
- **Source & Conflicting Docs:** `docs/PRODUCT_REQUIREMENTS.md` (§4: "Rate products only after verified purchase"), `docs/user-guides/chemist/GETTING_STARTED.md` (§6), `backend/app/domain/ratings/__init__.py` (0B, no `product_ratings` table in `models.py`).
- **Business & Architectural Impact:** Prevents fake reviews and PII/medical-data leakage in free-text reviews.
- **Safe Configurable V1 Default:** Restrict ratings to 1–5 stars (+ optional moderated text) strictly for SKUs appearing in the shopkeeper's `DELIVERED` orders (`1` rating per SKU per order line), visible only to authenticated users with admin hide/moderation flag.
- **Authorized Approver:** `ADMIN` / Product Owner.

#### `DR-TEC-10` — Production Ingress, Internal Ports, Secret Validation & Immutable CI/CD Rollout
- **Priority / Phases Blocked:** `P0` · Phase 1 (Backend Config/Docker), Phase 14 (CI/CD & Deployment)
- **Question:** Confirm production container hardening (non-root users, internal-only backend/frontend ports behind Nginx TLS, `graphiql=False` in prod, strict `validate_production_secrets` blocking `.env.example` placeholder, and CI artifact deployment replacing EC2 `git reset --hard`).
- **Source & Conflicting Docs:** `docs/reference/DEPLOYMENT.md` (exposes `:8000`/`:3000` in Compose, auto-runs `seed_superadmin`, puts sample secrets in doc, uses `git reset --hard origin/main`), `.env.example` (`SECRET_KEY=replace-with-openssl-rand-hex-32` bypasses `backend/app/core/config.py` line 19 check; `POSTGRES_PASSWORD=change-me-local-only` mismatches `DATABASE_URL` password `change-me`), `backend/app/graphql/schema.py` (line 113 `graphiql=True` unconditionally), `infra/nginx/pharmacy-fantasy.conf` (0B), `backend/alembic/versions/0001_initial_schema.py` (uses `Base.metadata.create_all` instead of frozen DDL).
- **Business & Architectural Impact:** High-severity deployment/security failure risk if placeholder secrets, exposed GraphiQL/ports, or mutable `create_all` migrations reach production.
- **Safe Configurable V1 Default:** Reject known placeholder substrings (`change-me`, `replace-with`, `dev-only`) in `validate_production_secrets`, align `.env.example` `POSTGRES_PASSWORD` & `DATABASE_URL`, disable `graphiql` when `environment != "development"`, freeze `0001_initial_schema.py` to explicit `op.create_table` DDL, configure Nginx TLS + security headers in `infra/nginx/pharmacy-fantasy.conf`, and keep backend/frontend ports internal in prod Compose.
- **Authorized Approver:** DevOps Lead + Security Lead.

#### `DR-TEC-11` — Database Backup RPO/RTO, Encryption & Restore Drill Cadence
- **Priority / Phases Blocked:** `P1` · Phase 10 (Security/Ops Audit), Phase 14 (Production Deployment)
- **Question:** What are the formal Recovery Point Objective (RPO), Recovery Time Objective (RTO), off-site KMS/GPG encryption standard, and restore verification test cadence?
- **Source & Conflicting Docs:** `docs/runbooks/DATABASE_BACKUP_RESTORE.md` (lines 5–8: requires owner-defined RPO/RTO, encrypted off-site backups, restore tests) vs. `docs/reference/DEPLOYMENT.md` (lines 201–204: unencrypted local `pg_dump | gzip` with 30-day retention).
- **Business & Architectural Impact:** Protects transactional financial/order history against host failure or ransomware.
- **Safe Configurable V1 Default:** Automated daily encrypted `pg_dump --format=custom` uploaded to private off-site S3/object storage + WAL archiving (`RPO <= 24h` baseline / `RTO <= 4h` target) with documented monthly restore verification into an isolated test DB.
- **Authorized Approver:** `SUPER_ADMIN` + Operations Lead.

---

## 4. Reference-vs-Normalized & Codebase Conflicts Requiring Formal Sign-Off or ADR

| Conflict Area | `docs/reference/*` or `docs/pages_stich/` | Normalized `docs/*` & Observed Codebase | Resolution Path (`DR-*` / Action) |
|---|---|---|---|
| **Chemist Registration Activation** | `reference/pages.md` L31, `ROLES.md` L76/95, `API.md` L65-77: instant self-service access & JWT tokens on register. | `AGENTS.md` L17, `BUSINESS_WORKFLOWS.md` L7-12, `schema.py` L90-110: `PENDING` verification required before ordering; no tokens issued. | Affirm normalized invariant (`DR-CMP-05`); retire instant-activation text in `reference/*` via pointer note. |
| **Hardcoded 2.5% SGST/CGST vs. Configurable GST** | `reference/PROJECT.md` L64-66, `DATABASE.md` L108-109/209-210, `backend.md` L120-124: hardcodes 2.5% + 2.5% GST; omits IGST. | `AGENTS.md` L39, `FINANCE_AND_LEDGER.md` L13-15, `gst.py`: effective-dated configurable tax slabs, never hardcoded. | Tax Counsel sign-off (`DR-FIN-06`); add IGST + effective-dated tax config tables. |
| **Monetary Arithmetic (`Float` vs `Decimal`)** | `reference/API.md` (`Float` inputs), `backend.md` L131-132 (`float(profile.credit_limit)`). | `AGENTS.md` L24, `DATABASE_GUIDE.md` L7/51, `models.py`, `gst.py`, `order_service.py`: `Decimal`/`NUMERIC`. | Engineering standard (`DR-FIN-06`, `DR-TEC-06`); replace `Float` with `Decimal` in API schema. |
| **FEFO Locking & Reservation Model** | `reference/backend.md` L99-110, L188-195: omits `.with_for_update()`, defers locks to Future Works, mutates `quantity_available` directly. | `AGENTS.md` L21, `adr/0003`, `ERD.md` L19-20/37, `inventory_service.py` L29: transactional `FOR UPDATE` + separate `OrderAllocation` / `StockReservation` / `StockMovement`. | Enforced by `ADR 0003`; upgrade `inventory_service.py` to lock in sorted `product_id` order and track reservations + movements (`DR-FIN-08`). |
| **Database Schema Completeness (`DATABASE.md` vs `ERD.md`)** | `reference/DATABASE.md` lacks `suppliers`, `supplier_users`, `supplier_offers`, `purchase_orders`, `goods_receipts`, `warehouses`, `locations`, `stock_movements`, `stock_reservations`, `ledger_entries`, `pod_records`, `audit_events`, `notification_outbox`; omits Section 2 specs for `order_items`, `invoice_lines`, `payments`; uses `TIMESTAMP` (no TZ); FKs `orders.shopkeeper_id` → `users.id`. | `database/ERD.md`, `DATABASE_GUIDE.md` require all domain tables, UTC `TIMESTAMPTZ`, immutable line snapshots, append-only `ledger_entries`, `CHEMIST_PROFILE` links, private `pod_records`. (`models.py` currently has only 9 partial tables.) | Phase 1–6 Alembic schema design (`DR-FIN-08`, `DR-TEC-07`) governed by `DATABASE_GUIDE.md` & `ERD.md`; freeze `0001_initial_schema.py` DDL. |
| **External `SUPPLIER` Actor & Portal** | `reference/ROLES.md` & `pages.md` & `pages_stich/` omit external `SUPPLIER` portal screens (`sup_*` = Support, `wh_15` = internal directory). | `README.md` L33, `PRODUCT_REQUIREMENTS.md` §4, `SUPPLIERS_AND_PROCUREMENT.md`, `SUPPLIER_PORTAL_GUIDE.md` require isolated external `SUPPLIER` portal & auth. | Product + Security sign-off (`DR-COM-01`, `DR-TEC-02`, `DR-CMP-05`) + Phase 2 Supplier Portal design. |
| **Role Codes & Permissions (`ADMIN`/`SHOPKEEPER` vs `OPS_ADMIN`/`RETAILER`; `DELIVERY` Cash; `WAREHOUSE` Restock)** | `pages_stich/..._pages.md` uses `OPS_ADMIN`/`RETAILER`; `reference/ROLES.md` allows `DELIVERY` cash collection, `ADMIN`/`WAREHOUSE` pickup marking, and unilateral `WAREHOUSE` restock (`API.md` `restock: Boolean!`). | `permissions.py`/`ROLES.md` use `ADMIN`/`SHOPKEEPER`; `DELIVERY_AND_POD.md` omits courier cash; `RETURNS_AND_CREDIT_NOTES.md` requires quarantine by default. | Resolve in `DR-TEC-06`, `DR-FIN-04`, `DR-OPS-02`, `DR-OPS-06`. |
| **GraphQL Auth, IDOR & Error Handling** | `reference/API.md` passes client `shopkeeperId`/`deliveryBoyId`/`assignedBy`, exposes `availableStock` & `purchaseRate`, omits idempotency/pagination; `frontend/apollo-client.ts` sends `credentials: "include"` while `context.py` reads only `Bearer`. | `GRAPHQL_CONVENTIONS.md` requires server-derived actor, tenant isolation, availability flags for chemists, idempotency keys, typed GraphQL errors. (`schema.py` raises FastAPI `HTTPException` & crashes on unannotated `info`.) | Resolve in `DR-TEC-04`, `DR-TEC-06`; update `API.md` contract after fix. |
| **Frontend CSS (Zero Tailwind vs. Stitch Tailwind) & UI Audit** | `pages_stich/` (318 HTML files) uses Tailwind CDN + Lucide icons + `#047857`/`#0B1120` WCAG AA tokens; `reference/frontend.md` uses `localStorage` JWT + `#059669` + inverted muted tokens; `reference/{INDEX,ROLES,pages}.md` use 25+ structural emojis; `ui_ux_audit.md` flags F responsiveness & D a11y. | `CONTRIBUTING.md` L35, `DESIGN_SYSTEM.md` L13, `DECISIONS_AND_OPEN_QUESTIONS.md` L18 mandate Zero Tailwind (`globals.css`); `globals.css` currently uses `DM Sans`/`#087f5b`, while 20 `(workspace)` routes are 0B in quoted dirs `'(workspace)'`. | **ADR Required** (`DR-TEC-01`) + route scope sign-off (`DR-TEC-02`). |
| **Native Android V1 Scope** | `ARCHITECTURE.md` L38 lists "native Android client" under Explicitly deferred. | `README.md` L16/24/42, `ANDROID_APP.md`, `IMPLEMENTATION_PLAN.md` L14, `apps/chemist-android/` treat Android as active V1/Step-1 target. | **ADR / Scope Sign-Off Required** (`DR-TEC-03`). |
| **POD Evidence Storage** | `reference/API.md` L500 accepts Base64 data URL; `DATABASE.md` L212/259 uses static/public URLs. | `SECURITY.md` L11, `DELIVERY_AND_POD.md` L22-29, `ERD.md` L39 mandate private object storage, protected keys & short-lived signed URLs. | Resolve in `DR-TEC-07`. |
| **Deployment, Secrets & Backup Posture** | `reference/DEPLOYMENT.md` exposes `:8000`/`:3000`, uses `postgres:15-alpine`, runs `seed_superadmin`, sets `ACCESS_TOKEN_EXPIRE_MINUTES=60`, uses unencrypted 30d local `pg_dump`, and `git reset --hard`; `.env.example` placeholder bypasses `config.py`. | `docker-compose.yml` (`postgres:16-alpine`), `.env.example` (`30` min), `LOCAL_DEVELOPMENT.md` (`create_superadmin.py`), `DATABASE_BACKUP_RESTORE.md` (encrypted off-site, restore drills), `SECURITY.md`. | Resolve in `DR-TEC-10`, `DR-TEC-11`. |
| **Manifests, Links & Root Docs Drift** | `MARKDOWN_MANIFEST.md` lists `63` MD files (omits 3 MD specs in `pages_stich/`, actual = `66`); `CODEBASE_SCAFFOLD_MANIFEST.txt` predates normalized `domains/` & `pages_stich/`; `README.md` L123-128 has stray `git init/push`; `reference/INDEX.md` links omit `reference/`. | `AGENTS.md` L50 requires docs/manifests to remain synchronized with actual repo state. | Track as Phase 1/Phase 14 doc-hygiene cleanup task. |

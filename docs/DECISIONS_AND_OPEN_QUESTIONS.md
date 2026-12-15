# Decisions and Open Questions

## Accepted baseline decisions

| Topic | Baseline |
|---|---|
| Product | B2B pharmaceutical wholesale platform |
| Initial geography | Durgapur / West Bengal, India |
| Internal roles | Super Admin, Operations Admin, Warehouse Staff, Delivery Boy, Retail Shopkeeper |
| Supplier actor | External business partner, separate from internal five-role hierarchy |
| Chemist activation | Admin verification required before order placement |
| Fulfilment model | Hybrid central warehouse + approved stockists |
| Inventory truth | Only physically received and accepted stock is sellable |
| Allocation | FEFO, transactionally protected |
| Backend | FastAPI + Strawberry GraphQL + SQLAlchemy async |
| Database | PostgreSQL primary source of truth |
| Cache/queue | Redis supporting role only |
| Web | Next.js + TypeScript + Apollo Client + custom CSS |
| Chemist app | Kotlin + Jetpack Compose |
| Architecture | Modular monolith for V1 |
| Money | Decimal/NUMERIC; explicit rounding |
| Financial history | Append-only posting and reversal/credit-note correction |

## Decisions requiring product-owner confirmation

### Commercial and fulfilment
1. Can suppliers ship directly to chemists, or must all goods pass through the central warehouse?
2. Who owns customer invoicing and collections for supplier-direct fulfilment?
3. How are supplier settlements, commissions and purchase returns handled?
4. Are partial shipments allowed? If yes, how are backorders and partial invoices represented?
5. What is the minimum order value and delivery charge policy?
6. What are the service zones, delivery cut-off times and warehouse operating hours?
7. What happens when a chemist submits an order outside dispatch hours?

### Pricing and credit
8. Which discount/scheme rules can be combined, and who approves overrides?
9. What is the exact credit calculation basis (tax-inclusive total, pending orders, overdue amount)?
10. Who approves credit limits and temporary overrides?
11. What payment modes are accepted and how are payment proofs reconciled?
12. What is the invoice posting point: confirmation, packing, dispatch or delivery?

### Returns and quality
13. What is the return window and eligibility by product/temperature class?
14. Who approves restocking and what quality checks are mandatory?
15. How are near-expiry, recalled and controlled products handled?
16. Which POD evidence types are accepted (signature, stamp photo, recipient OTP, GPS)?

### Compliance and operations
17. Which exact licences and documents are required for each participant and product class?
18. Which statutory registers and retention periods apply to this specific business?
19. Which GST, e-invoice and e-way bill rules apply to each transaction type at launch?
20. Which supplier verification and periodic re-verification policy is required?

## Policy

Do not resolve these questions by embedding assumptions in code. Use configuration only where policy is genuinely configurable; otherwise obtain an explicit business decision and record it here or in an ADR.

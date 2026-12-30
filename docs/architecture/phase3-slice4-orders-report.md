# Phase 3 – Slice 4 report: cart, quote and orders

Gate status: **NOT PASS / IN PROGRESS** (Phase 3 is 87 of 164 operations). This report covers the Orders module only. Slices 3b and 3c are still awaiting your approval; I continued on the defaults in their reports because you said "continue with next".

## 1. Deliverables

### Operations implemented (10; 77 → 87 of 164, orders 10 of 10)
| FR | Operations |
|---|---|
| FR-ORD-03 cart | `cartItems`, `setCartItem` |
| FR-ORD-04 quote | `quoteOrder` |
| FR-ORD-05 placing, FR-CRD-03 credit check | `createOrder` |
| FR-ORD-06 listing | `orders` |
| FR-ORD-07 cancel and amend | `cancelOrder`, `amendOrder` |
| FR-ORD-08 confirm and exceptions | `confirmOrder`, `resolveOrderException` |
| FR-ORD-09 reorder | `reorderFromOrder` |

### Files
- New services: `backend/app/services/{pricing,allocation,cart,orders}.py`.
- Changed: `services/credit.py` (added `credit_position` and `adjust_exposure`), `services/audit.py` (event ordering, see section 5), `handlers/__init__.py`.
- New handler: `backend/app/graphql/handlers/orders.py`. It holds 10 thin operation handlers and the nested field resolvers for Cart, CartItem, Quote, QuoteLine, Order, OrderItem, OrderStatusEvent and OrderException.
- New tests: `backend/tests/order_helpers.py`, `test_cart_quote_integration.py` (6 tests), `test_orders_integration.py` (21 tests).
- No schema or migration changes. The contract was not changed.

## 2. Behaviour

### Cart and quote
- **Who:** a SHOPKEEPER uses their own shop. ADMIN gives `shopId` and must have the shop in scope: read gives NOT_FOUND, write gives SCOPE_VIOLATION. Other roles are FORBIDDEN. A shop that may not trade (KYC, trade hold, expired licence) has no cart: `KYC_NOT_VERIFIED`, `TRADE_HOLD`, `LICENCE_EXPIRED`.
- **Cart:** one OPEN cart per shop (a unique partial index guarantees it). `setCartItem` sets a quantity (0 removes the line; 1..100,000; at most 200 lines; the product must be ACTIVE). Setting the same quantity changes nothing.
- **Quote:** it is priced on the server and the client never sends prices. It is valid for 10 minutes. A new quote replaces the previous one, which becomes EXPIRED. Quotes are not audited, as the manifest says.
  - It picks the serving warehouse: the shop's home warehouse, otherwise the delivery PIN code's service area.
  - It prices each line from the current trade price and GST rate. The best applicable scheme applies: a percentage discount or bonus units. A warehouse-specific scheme beats a general one and schemes never stack.
  - A product with no price, no tax rate or not ACTIVE gives `PRODUCT_NOT_AVAILABLE` with `details.products[{productId, reason}]`.
  - It splits GST into CGST/SGST (delivery state = warehouse state) or IGST, rounds the grand total to whole rupees and shows the round-off.
  - It lists stock shortages in the snapshot but does not block. It also shows available credit and the credit decision (`OK`, `NOT_REQUIRED`, `NO_TERMS`, `CREDIT_HOLD`, `LIMIT_EXCEEDED`).
- All money is `Decimal`. Rounding on sales is HALF_UP; the purchase side uses HALF_EVEN (see decision 2).
- Worked example, checked by a test: A at 100.00, 12% GST, 10% scheme, qty 10 gives taxable 900.00, tax 108.00, line 1008.00. B at 33.33, 5% GST, bonus 1 per 3, qty 7 gives 2 bonus units, tax 11.67, line 244.98. Header: subtotal 1233.31, discount 100.00, tax 119.67, round-off 0.02, grand 1253.00. CGST 59.84 plus SGST 59.83 equals 119.67.

### Placing an order (`createOrder`, idempotency REQUIRED)
One transaction. The quote and credit account are locked.
1. A shopkeeper may not give a reason. Staff must give `onBehalfReason`; the order records `onBehalf` and the audit carries the reason.
2. The quote must be this shop's, not used, and match the payment mode, address and serving warehouse (`QUOTE_MISMATCH`).
3. An expired quote is re-priced. If the total changed, the order is refused with `QUOTE_EXPIRED` and both totals, unless `acceptChangedTotals` is true.
4. It checks credit with the account locked, so two orders for one shop cannot both spend the same credit.
5. If credit is blocked, the order is saved `ON_HOLD` with a `CREDIT_HOLD` exception. Nothing is reserved.
6. Otherwise it reserves FEFO stock for the whole order. Only batches with enough shelf life left (`min_dispatch_shelf_life_days`) are eligible. If any line is short, **nothing** is reserved: the order is `ON_HOLD` with a `SHORT_STOCK` exception.
7. If nothing blocks, the order is `CONFIRMED`, and for CREDIT the order total is added to the reserved credit exposure.
8. It writes the status history, events (`OrderPlaced`, `OrderConfirmed` or `OrderExceptionOpened`) and the audit row. The quote becomes CONSUMED and the cart CHECKED_OUT.
- A retry with the same key returns the same order. The same key with different input gives `IDEMPOTENCY_KEY_REUSED`. A used quote gives `INVALID_STATE_TRANSITION`.

### Confirm and exceptions
- `resolveOrderException` (ADMIN, or WAREHOUSE for `SHORT_STOCK` only) records who resolved it and why, in the audit log. Resolving twice changes nothing.
- `confirmOrder` (ADMIN or WAREHOUSE in scope):
  - It refuses while any exception is open, and it names them.
  - For CREDIT it re-checks credit. If credit is still insufficient, it is allowed only when a `CREDIT_HOLD` exception was resolved by a person (the override is recorded in `creditCheck.overridden` and the audit).
  - It reserves stock. Under the warehouse's `allow_partial_fulfilment` policy it may reserve part; otherwise it needs all. If nothing can be reserved it fails with `INSUFFICIENT_STOCK`. A failed confirm changes nothing.
  - It reserves the full order value as exposure. Confirming twice reserves nothing twice.

### Cancel, amend, list, reorder
- **Cancel** (PLACED, CONFIRMED or ON_HOLD only; idempotency REQUIRED). It releases every reservation and the credit exposure, closes open exceptions, and records the reason. Repeating changes nothing. From PICKING onwards it gives `INVALID_STATE_TRANSITION`.
- **Amend** (same states; optimistic `expectedVersion`; idempotency REQUIRED).
  - It can only reduce a line or remove it. An increase is refused (`INCREASE_NOT_ALLOWED`).
  - It re-evaluates the scheme at the new quantity (the discount goes if the minimum is no longer met; bonus units are recalculated), recomputes the totals, releases the extra reserved units and adjusts the exposure.
  - Removing every line is refused: cancel instead. An amendment that changes nothing creates no new version.
- **List:** a shop sees its own orders. Staff are limited to their warehouse scope. Filters: status, shop, warehouse, ids, order number search, dates.
- **Reorder** (SHOPKEEPER): copies products and quantities into the open cart, merging with what is there. Old prices are never reused. A product that can no longer be sold stays in the cart, and the next quote names it.

## 3. Verification (actual output)
```
powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q      -> 401 passed, 2 warnings in 191.50s (an earlier identical run: 208.23s)
cd backend; python -m ruff check .                                -> All checks passed!
python scripts\phase2\p2_99_validate.py                          -> Phase 2 validator: 51/51 checks passed
python scripts\phase3\p3_90_status.py                            -> 87 of 164 operations have handlers (orders 10/10)
the credit race test, run three more times on its own            -> 1 passed, 1 passed, 1 passed
```
The first run of the new tests failed. The full list is in section 5. Output of the last full run is in `docs/architecture/phase3-evidence/02-pytest-output.txt`.

| Risk | Test |
|---|---|
| Cart persistence, validation, access rules, KYC/hold/licence | `test_cart_lines_persist_and_validate`, `test_cart_access_rules` |
| Exact pricing, schemes, GST split, inter-state IGST, expiry | `test_quote_prices_schemes_and_gst_exactly`, `test_scheme_edges_and_warehouse_specific_scheme` |
| Quote refusals, supersession, address, serving warehouse by PIN, credit view | `test_quote_refusals_and_supersession`, `test_quote_serving_warehouse_credit_and_availability` |
| Happy path: FEFO, exposure, history, events, audit, quote and cart state | `test_order_is_confirmed_with_fefo_stock_and_credit_exposure` |
| Idempotent replay, key reuse, single-use quote | `test_placing_is_idempotent_and_quotes_are_single_use` |
| Quote mismatch, expired quote re-pricing and changed totals, trade access | `test_quote_must_match_the_order`, `test_expired_quote_is_repriced_and_changed_totals_need_acceptance`, `test_trade_access_is_checked_when_placing` |
| On-behalf rules and scope | `test_staff_place_orders_on_behalf_with_a_reason` |
| Credit hold, no terms, limit exceeded, override, concurrent orders | `test_credit_limit_exceeded_holds_the_order_until_a_person_decides`, `test_credit_hold_and_missing_terms_block_credit_orders`, `test_two_orders_cannot_both_spend_the_same_credit` |
| Short stock, partial policy, shelf-life eligibility | `test_short_stock_holds_the_order_and_confirm_waits_for_stock`, `test_partial_fulfilment_policy_decides_what_confirm_may_reserve`, `test_only_stock_that_may_be_dispatched_is_reserved` |
| Cancel, locked states, amend, listing, reorder | `test_cancel_releases_stock_and_credit`, `test_cancelling_a_held_order_closes_its_exceptions_and_late_orders_cannot_be_cancelled`, `test_orders_past_confirmation_are_locked`, `test_amend_reduces_lines_and_reprices_the_order`, `test_amend_rules`, `test_amending_a_held_order_reserves_nothing`, `test_orders_are_listed_within_scope_and_filtered`, `test_reorder_copies_products_not_prices` |

Traceability: the 10 operations map to the manifest rows for `orders` (`.tools/ops.py orders`). Tables touched match the manifest (`carts`, `cart_items`, `quotes`, `quote_lines`, `orders`, `order_items`, `order_status_history`, `order_exceptions`, `stock_reservations`, `credit_accounts`, plus the stock ledger, audit and outbox).

## 4. Decisions I made (please confirm or change)
1. **Bonus schemes (OQ-07):** a bonus scheme gives `qty // min_qty × bonus_qty` free units, and the free units are stock-reserved but not charged. Confirm this reading.
2. **Rounding:** sales use HALF_UP to 2 places, and the grand total is rounded to whole rupees. Purchases use HALF_EVEN. Confirm that the two may differ.
3. **Delivery charge** is fixed at 0.00 (no policy exists; see CR-P3-27).
4. **Credit exposure is reserved only when an order is confirmed.** An order on hold reserves neither stock nor credit.
5. **Credit override:** a resolved `CREDIT_HOLD` exception lets an ADMIN confirm an order that is over the limit. There is no second approver. `credit.dual_control_threshold` is still unset.
6. **Reservation timeout** is stored (default 24 h, from the warehouse policy) but there is no job that releases expired reservations (CR-P3-28).
7. **Cancel and amend** are allowed only in PLACED, CONFIRMED and ON_HOLD, until pick/pack exists.
8. **Delivery address:** any address of the shop that is not INACTIVE is accepted, including unconfirmed ones.
9. **A SHOPKEEPER team member** (not only the owner) may shop for the shop.
10. **Placing is all-or-nothing on stock.** Partial fulfilment is only considered at confirmation, and only if the warehouse policy allows it. A warehouse with no policy row counts as "not allowed".

## 5. Defects found while building, and what I did
| Found by | Defect | Fix |
|---|---|---|
| First test run | `setCartItem` returned `INTERNAL_ERROR`: the `ON CONFLICT` predicate for the one-open-cart index was sent as a bind parameter, so PostgreSQL could not match the partial index. | The predicate is now a literal (`status = 'OPEN'`). Fixed in `services/cart.py`. |
| Review of the test results | Rows written in one transaction get the same `now()`, and the id is random. The order status history and the outbox events could therefore be returned in the wrong order. | Both now use `clock_timestamp()`. The change to `emit_event` affects every module's events; the full suite passes with it. |
| My own test errors | Wrong expectations (FEFO batch choice in one test, address mismatch reported as `QUOTE_MISMATCH`, column names). | Tests corrected, no code change. |

Not fixed: `audit_logs` and `stock_movements` rows in one transaction still share a timestamp. The stock ledger was reconciled by sums, not order. The finance ledger will need the same treatment.

## 6. Contract gaps and proposed change requests (the contract was NOT changed)
- **CR-P3-23:** `Order` has no `exceptions` field and there is no exception query, so staff cannot find an exception id through the API. The tests read it from the database. Add `Order.exceptions` and a query.
- **CR-P3-24:** there are no pack-multiple or min/max columns on products, so FR-ORD-03 AC2 (quantity rules) cannot be enforced.
- **CR-P3-25:** the `OrderStatus` enum lacks INVOICED and CLOSED.
- **CR-P3-26:** PREPAID and PAY_ON_DELIVERY have no payment flow. A PREPAID order is confirmed with no money collected.
- **CR-P3-27:** there is no delivery-charge policy.
- **CR-P3-28:** there is no operation or job for expiring reservations, and no field that shows a reservation's expiry to staff.

## 7. Risks
- Carried over: the expiry job (FR-INV-06 AC1) is not built; no malware engine; OTP provider (OQ-03) undecided; `credit.dual_control_threshold` unset; no Redis rate limiting; single-node filesystem storage; no performance evidence; the finance ledger will need ordered timestamps; warehouses created outside `createWarehouse` have no policy row.
- New: expired reservations hold stock until released, because there is no job. Pricing was only tested with the fixtures above; the real price list and scheme data are unseen. The concurrency check covers two orders for one shop, not many shops competing for the same stock.

## 8. Phase 3 progress and what is left
| Module | Done | Total |
|---|---|---|
| identity | 14 | 22 |
| onboarding | 13 | 13 |
| credit | 7 | 7 |
| catalogue | 11 | 11 |
| inventory | 24 | 27 |
| procurement | 8 | 10 |
| orders | 10 | 10 |
| delivery, finance, returns, comms, governance | 0 | 64 |

Remaining inventory: `allocateFefoAndPackOrder`, `recordPick`, `verifyAndPackOrder`. They need the order status to move into PICKING, which belongs to the next slice. Remaining procurement: `importSupplierPurchases`, `addStockBatch` (need CR-P3-11/12). Also remaining in identity: OTP password reset, role permission editing, shop team, rate limiting; and the outbox publisher worker and subscription gateway.

## 9. Gate decision
**NOT PASS / IN PROGRESS.** The Orders module is verified. Phase 3 stays open at 87 of 164.

**STOPPED for your approval.** Please confirm slices 3b, 3c and 4, answer the decisions here and in the earlier reports (or accept my defaults), and say what comes next. My suggestion is pick/pack and delivery, because confirmed orders now have nowhere to go.

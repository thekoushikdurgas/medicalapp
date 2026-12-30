# Idempotency and concurrency contract v1

Status: PROPOSED (Phase 2 contract; ADR-0106). Implementation and tests are Phase 3+.

## Classes

Every mutation is classified in the operation catalogue (`idempotency` column). Counts: NATURAL 58, PROTOCOL 1, REQUIRED 42, SAFE_REPEAT 1, VERSIONED 6.

| Class | Meaning | Client behaviour |
|---|---|---|
| `REQUIRED` | Creates or moves something that must not happen twice (order, payment, stock posting, trip handover). The generated mutation has a mandatory `idempotencyKey: String!` argument. | Generate a UUID once per user intent, keep it until the response is known, resend the same key on retry. |
| `NATURAL` | A natural unique key or replace-semantics makes repetition harmless (unique code, single-use challenge, set-the-state operations). | Retry freely. |
| `VERSIONED` | Updates guarded by `expectedVersion`. A retry after success fails with `VERSION_CONFLICT` and changes nothing. | Reload, then decide. |
| `SAFE_REPEAT` | Repetition creates an equivalent new state (sign-in creates a new session). | Retry freely. |
| `PROTOCOL` | Governed by its own protocol (refresh-token rotation, ADR-0112). | Single-flight refresh; never retry a rotated token. |

## REQUIRED operations: key handling

- Key format: 8 to 128 characters, `[A-Za-z0-9._:-]`. UUID v4 recommended. Missing key returns `IDEMPOTENCY_KEY_REQUIRED`.
- Scope: table `idempotency_keys`, unique on (`actor_user_id`, `operation`, `idempotency_key`); `actor_user_id` is NOT NULL, so the mechanism applies to authenticated operations only. The one public mutation, `registerChemist`, is classified `NATURAL` (unique phone) instead.
- Request fingerprint: SHA-256 of the canonical JSON of the arguments excluding the key, stored in `request_hash`. The same key with a different fingerprint returns `IDEMPOTENCY_KEY_REUSED` and does nothing.
- Lifecycle (statuses `IN_PROGRESS`, `COMPLETED`, `FAILED`):
  1. In its own short transaction the server inserts the key row as `IN_PROGRESS` (`ON CONFLICT DO NOTHING`) and commits.
  2. If the row already existed: `COMPLETED` with the same fingerprint returns the stored response (replay); a different fingerprint returns `IDEMPOTENCY_KEY_REUSED`; `IN_PROGRESS` younger than 60 seconds returns `IDEMPOTENCY_IN_PROGRESS` (retryable); `IN_PROGRESS` older than 60 seconds or `FAILED` is re-claimed and executed again.
  3. The business transaction does its work and, in the same transaction, sets the key row to `COMPLETED` and stores the response. The business change and the `COMPLETED` mark commit or roll back together, so a crash can never leave an effect without its mark.
  4. If the business transaction fails, the server marks the row `FAILED` with the error code in a separate transaction. A retry with the same key and fingerprint executes again.
- Replay: the stored response is returned unchanged with `extensions.idempotentReplay = true`. No audit, outbox or ledger row is written again.
- Retention: `expires_at` is set to at least 24 hours after creation. A housekeeping job purges expired rows (to be added to the job list of ADR-0113 in Phase 3). After expiry a retry is a new request, so clients must not reuse a key for a different intent.

## Mutations that carry their own natural key

- `createOrder`: unique (`shop_id`, `placement_key`) on `orders`, in addition to the idempotency key.
- `recordPayment`: unique (`shop_id`, `idempotency_key`) on `payments`, and a partial unique index on `utr` (payments that are not REJECTED) which surfaces as `PAYMENT_DUPLICATE_UTR`.
- Offline delivery events: `client_event_id` is unique on `delivery_milestones`, `proof_of_delivery` and `delivery_collections`; `syncQueue` reports `DUPLICATE` instead of failing.
- Goods receipt posting: partial unique index on (`supplier_id`, `supplier_invoice_no`) for receipts that are not CANCELLED.

## Optimistic concurrency

Mutable aggregates carry `version`. `VERSIONED` mutations take `expectedVersion`; the update is `WHERE id = :id AND version = :expected`. Zero rows updated returns `VERSION_CONFLICT` (retryable after reload).

## Lock order (deadlock avoidance)

When one transaction touches several rows it locks in this order: `credit_accounts`, then `stock_balances` ordered by (warehouse, batch), then order and invoice rows. Retry on serialization or deadlock failure up to 3 times with jitter before returning `STOCK_CONFLICT` or `DEPENDENCY_UNAVAILABLE`.

## REQUIRED operations in this catalogue

- `createUser`
- `inviteShopMember`
- `uploadOnboardingDocument`
- `requestShopProfileChange`
- `upsertDeliveryAddress`
- `submitCreditApplication`
- `updateRetailerCreditLimit`
- `setProductPrice`
- `createPurchaseOrder`
- `createSupplierPurchase`
- `importSupplierPurchases`
- `recordReceiptDiscrepancy`
- `createWarehouse`
- `createStockAdjustment`
- `quarantineStock`
- `createStockTransfer`
- `receiveTransferReceipt`
- `startStockAudit`
- `allocateFefoAndPackOrder`
- `verifyAndPackOrder`
- `createOrder`
- `cancelOrder`
- `amendOrder`
- `generateGstInvoice`
- `generateDeliveryChallan`
- `recordPayment`
- `allocatePayment`
- `reconcilePaymentUtr`
- `updateTaxAndSystemSettings`
- `assignDeliveryBoy`
- `confirmHandover`
- `submitDeliveryPod`
- `confirmCashHandover`
- `createChallanReturn`
- `createSalesReturn`
- `createReturnRequest`
- `dispositionReturn`
- `issueCreditNote`
- `createSupportTicket`
- `replyToTicket`
- `createExport`
- `bulkSeedImport`

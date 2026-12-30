# Event contract v1

Status: PROPOSED (Phase 2 contract; ADR-0113). GENERATED from `api_events.py`. JSON Schema (draft 2020-12): `events.schema.json`, validated with sample payloads by `p2_04_contracts.py`.

## Delivery semantics

- Events are rows in `outbox_events`, inserted in the same database transaction as the change (no dual write). A relay publishes them at least once; consumers must be idempotent on `eventId`.
- Ordering is guaranteed per `aggregateId` only (relay claims rows with `FOR UPDATE SKIP LOCKED` ordered by sequence per aggregate).
- `eventVersion` increases only on a breaking payload change; additive fields do not bump it. Consumers ignore unknown fields only inside `data`; the envelope is closed.
- Failed handlers retry with exponential backoff, then park the row as `DEAD` for the dead-letter report (`systemHealth.outboxPending`).
- Payloads carry identifiers and the minimum business facts. They never contain secrets, OTP codes, tokens, or free-text personal data beyond what the audience already may see.

## Envelope

`eventId`, `eventType`, `eventVersion`, `occurredAt` (timestamptz), `correlationId`, `aggregateType`, `aggregateId`, `actor {type, userId?, role?}`, `data`.

## Catalogue (61 events)

| Event | Aggregate | Producers | Payload | Notifies (audience:category) |
|---|---|---|---|---|
| `UserCreated` | user | createUser, inviteShopMember | userId:id, roleCode:text, createdBy:id |  |
| `UserDeactivated` | user | deactivateUser | userId:id, reason:text |  |
| `UserScopeChanged` | user | assignUserScope | userId:id, scopes:json | SUPER_ADMIN:SYSTEM |
| `RolePermissionsChanged` | role | updateRolePermissions | roleId:id, changedBy:id, addedCount:int, removedCount:int | SUPER_ADMIN:SYSTEM |
| `TokenReuseDetected` | session | refreshAccessToken | userId:id, sessionFamilyId:id | SUPER_ADMIN:SYSTEM |
| `ShopRegistered` | shop | registerChemist | shopId:id, ownerUserId:id | ADMIN:KYC |
| `KycSubmitted` | kyc_case | submitOnboarding | kycCaseId:id, shopId:id, attemptNo:int | ADMIN:KYC |
| `KycDecided` | kyc_case | reviewRetailerKyc | kycCaseId:id, shopId:id, decision:text, reason:text | SHOPKEEPER:KYC |
| `RiderVerificationDecided` | rider_profile | reviewRiderVerification | riderProfileId:id, userId:id, decision:text | DELIVERY:KYC |
| `ShopProfileChangeRequested` | shop | requestShopProfileChange | requestId:id, shopId:id, changeGroup:text | ADMIN:KYC |
| `ShopProfileChangeDecided` | shop | reviewShopProfileChange | requestId:id, shopId:id, decision:text | SHOPKEEPER:KYC |
| `TradeHoldPlaced` | shop | job:licenceExpiryHold | shopId:id, reason:text | SHOPKEEPER:KYC, ADMIN:KYC |
| `TradeHoldReleased` | shop | reviewRetailerKyc, reviewShopProfileChange | shopId:id | SHOPKEEPER:KYC |
| `CreditApplicationSubmitted` | credit_application | submitCreditApplication | applicationId:id, shopId:id, requestedLimit:money | ADMIN:CREDIT |
| `CreditTermsChanged` | shop | reviewCreditApplication, updateRetailerCreditLimit | shopId:id, creditLimit:money, paymentTermsDays:int, applicationId:id | SHOPKEEPER:CREDIT |
| `CreditHoldPlaced` | shop | placeCreditHold | shopId:id, holdType:text, reason:text | SHOPKEEPER:CREDIT |
| `CreditHoldReleased` | shop | releaseCreditHold | shopId:id, holdType:text | SHOPKEEPER:CREDIT |
| `PurchaseOrderApproved` | purchase_order | approvePurchaseOrder | purchaseOrderId:id, warehouseId:id, supplierId:id, grandTotal:money | WAREHOUSE:STOCK |
| `GoodsReceiptPosted` | goods_receipt | createSupplierPurchase, importSupplierPurchases | goodsReceiptId:id, warehouseId:id, supplierId:id, lineCount:int | WAREHOUSE:STOCK |
| `ReceiptDiscrepancyRecorded` | goods_receipt | recordReceiptDiscrepancy | goodsReceiptId:id, discrepancyId:id, discrepancyType:text, quantity:int | ADMIN:STOCK |
| `StockAdjusted` | stock_adjustment | createStockAdjustment, approveStockAdjustment, approveStockAudit | adjustmentId:id, warehouseId:id, batchId:id, qtyDelta:int, reasonCode:text | ADMIN:STOCK |
| `StockQuarantined` | quarantine_hold | quarantineStock | holdId:id, warehouseId:id, batchId:id, quantity:int, reason:text | ADMIN:STOCK |
| `StockQuarantineReleased` | quarantine_hold | releaseQuarantine | holdId:id, warehouseId:id, batchId:id, outcome:text |  |
| `StockTransferDispatched` | stock_transfer | dispatchStockTransfer | transferId:id, fromWarehouseId:id, toWarehouseId:id | WAREHOUSE:STOCK |
| `StockTransferReceived` | stock_transfer | receiveTransferReceipt | transferId:id, hasDiscrepancy:bool | WAREHOUSE:STOCK, ADMIN:STOCK |
| `LowStockDetected` | warehouse | job:lowStockCheck | warehouseId:id, productId:id, availableQty:int, floorQty:int | WAREHOUSE:STOCK |
| `BatchNearExpiry` | stock_batch | job:expiryCheck | warehouseId:id, batchId:id, expiryDate:date, quantity:int | WAREHOUSE:STOCK |
| `OrderPlaced` | order | createOrder | orderId:id, shopId:id, warehouseId:id, grandTotal:money, paymentMode:text | SHOPKEEPER:ORDER, WAREHOUSE:ORDER |
| `OrderConfirmed` | order | createOrder, confirmOrder | orderId:id, shopId:id, warehouseId:id | SHOPKEEPER:ORDER |
| `OrderCancelled` | order | cancelOrder | orderId:id, shopId:id, reason:text, cancelledBy:id | SHOPKEEPER:ORDER, WAREHOUSE:ORDER |
| `OrderAmended` | order | amendOrder | orderId:id, shopId:id, reason:text | SHOPKEEPER:ORDER |
| `OrderExceptionOpened` | order | createOrder, allocateFefoAndPackOrder | orderId:id, exceptionId:id, exceptionType:text | ADMIN:ORDER, WAREHOUSE:ORDER |
| `OrderExceptionResolved` | order | resolveOrderException | orderId:id, exceptionId:id | SHOPKEEPER:ORDER |
| `StockAllocated` | order | allocateFefoAndPackOrder | orderId:id, warehouseId:id, reservedUnits:int, shortUnits:int | WAREHOUSE:ORDER |
| `StockReservationExpired` | order | job:reservationTimeout | reservationId:id, orderId:id, warehouseId:id | WAREHOUSE:ORDER |
| `OrderPacked` | order | verifyAndPackOrder | orderId:id, warehouseId:id, packageCount:int | SHOPKEEPER:ORDER |
| `InvoiceGenerated` | invoice | generateGstInvoice | invoiceId:id, orderId:id, shopId:id, invoiceNumber:text, grandTotal:money | SHOPKEEPER:PAYMENT |
| `ChallanGenerated` | challan | generateDeliveryChallan | challanId:id, orderId:id, shopId:id, challanNumber:text |  |
| `PaymentRecorded` | payment | recordPayment | paymentId:id, shopId:id, amount:money, method:text, source:text, status:text | ADMIN:PAYMENT |
| `PaymentConfirmed` | payment | confirmPayment, reconcilePaymentUtr | paymentId:id, shopId:id, amount:money | SHOPKEEPER:PAYMENT |
| `PaymentRejected` | payment | confirmPayment | paymentId:id, shopId:id, reason:text | SHOPKEEPER:PAYMENT |
| `PaymentAllocated` | payment | allocatePayment, recordPayment | paymentId:id, shopId:id, invoiceId:id, amount:money |  |
| `UtrReconciled` | utr_reconciliation_batch | reconcilePaymentUtr | batchId:id, matchedRows:int, unmatchedRows:int | ADMIN:PAYMENT |
| `TripAssigned` | delivery_trip | assignDeliveryBoy | tripId:id, warehouseId:id, riderUserId:id, stopCount:int | DELIVERY:DELIVERY |
| `TripOffered` | delivery_trip | assignDeliveryBoy | tripId:id, riderUserId:id, expiresAt:ts | DELIVERY:DELIVERY |
| `TripOfferResponded` | delivery_trip | respondToTripOffer | tripId:id, riderUserId:id, response:text | WAREHOUSE:DELIVERY |
| `TripHandedOver` | delivery_trip | confirmHandover | tripId:id, warehouseId:id, riderUserId:id | DELIVERY:DELIVERY |
| `DeliveryMilestoneRecorded` | delivery_trip | recordMilestone, syncQueue | tripId:id, stopId:id, milestoneType:text, occurredAt:ts | SHOPKEEPER:DELIVERY |
| `DeliveryCompleted` | delivery_stop | submitDeliveryPod | stopId:id, orderId:id, tripId:id, deliveredAt:ts | SHOPKEEPER:DELIVERY, ADMIN:DELIVERY |
| `DeliveryFailed` | delivery_stop | recordFailedDelivery | stopId:id, orderId:id, tripId:id, reason:text | SHOPKEEPER:DELIVERY, ADMIN:DELIVERY, WAREHOUSE:DELIVERY |
| `CollectionRecorded` | delivery_collection | recordPayment | collectionId:id, stopId:id, shopId:id, amount:money, method:text | ADMIN:PAYMENT |
| `CashHandoverConfirmed` | cash_handover | confirmCashHandover | handoverId:id, warehouseId:id, riderUserId:id, declaredAmount:money, receivedAmount:money, status:text | DELIVERY:PAYMENT, ADMIN:PAYMENT |
| `ChallanReturnRequested` | challan_return | createChallanReturn | challanReturnId:id, challanId:id, shopId:id, warehouseId:id | WAREHOUSE:ORDER |
| `SalesReturnRequested` | sales_return | createSalesReturn | salesReturnId:id, invoiceId:id, shopId:id, warehouseId:id | ADMIN:ORDER, WAREHOUSE:ORDER |
| `SalesReturnDecided` | sales_return | reviewSalesReturn | salesReturnId:id, shopId:id, decision:text, reason:text | SHOPKEEPER:ORDER |
| `ReturnInspected` | sales_return | dispositionReturn | returnId:id, returnKind:text, warehouseId:id, acceptedUnits:int | ADMIN:ORDER |
| `CreditNoteIssued` | credit_note | issueCreditNote | creditNoteId:id, salesReturnId:id, shopId:id, grandTotal:money | SHOPKEEPER:PAYMENT |
| `TicketCreated` | support_ticket | createSupportTicket | ticketId:id, category:text, priority:text | ADMIN:SUPPORT |
| `TicketReplied` | support_ticket | replyToTicket | ticketId:id, authorUserId:id, isInternal:bool | SHOPKEEPER:SUPPORT |
| `AnnouncementPublished` | announcement | upsertAnnouncement | announcementId:id, audienceRoles:json | ALL_AUDIENCE:ANNOUNCEMENT |
| `ExportCompleted` | export_job | createExport | exportJobId:id, requestedBy:id, rowCount:int | ALL_REQUESTER:SYSTEM |

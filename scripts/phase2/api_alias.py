"""Mapping of operation names declared by source screens (Phase 0 `screen-data-api-db-matrix.csv`) to canonical v1 operations.
value = (catalogue operations separated by '|', note).  Operations named DROPPED/DEFERRED/REST carry a reason instead of a catalogue op."""

ALIAS: dict[str, tuple[str, str]] = {
    # identity
    "listUsers": ("users", ""), "getUserById": ("users", "filter.ids"), "toggleUserStatus": ("updateUser|deactivateUser", "reactivation is updateUser with status"),
    "listRoles": ("rolesWithPermissions", ""), "getRolePermissions": ("rolesWithPermissions", ""), "listUserSessions": ("activeSessions", ""),
    "revokeUserSession": ("revokeSession", ""), "assignWarehouseStaff": ("assignUserScope", ""), "removeWarehouseStaff": ("assignUserScope", "replace scope set"),
    "listWarehouseStaff": ("users", "filter.warehouseId"), "setActiveWarehouseContext": ("scopePolicy", "activeWarehouseId is a client-held selection validated against scopePolicy; no server state"),
    "listMyAssignedWarehouses": ("scopePolicy|warehouses", ""),
    # organisation
    "createOrganization": ("upsertOrganization", "single organisation (OQ-11)"), "updateOrganization": ("upsertOrganization", ""), "getOrganization": ("organizationProfile", ""),
    "listOrganizations": ("organizationProfile", "single organisation; list collapses to one record"), "createBranch": ("upsertBranch", ""), "updateBranchStatus": ("upsertBranch", ""),
    "listBranches": ("branches", ""), "listWarehouses": ("warehouses", ""), "getWarehouseDetail": ("warehouses", "filter.ids"), "getWarehouseSettings": ("warehousePolicies", ""),
    "updateWarehouseSettings": ("updateWarehousePolicy", ""), "getWarehousePerformanceMetrics": ("dashboardMetrics", "dashboard=OPERATIONS with warehouseId"),
    # onboarding / kyc / credit
    "getKycQueue": ("retailers", "filter.statuses"), "approveRetailerKyc": ("reviewRetailerKyc", "decision=APPROVE"), "rejectRetailerKyc": ("reviewRetailerKyc", "decision=REJECT"),
    "verifyKycDocument": ("reviewRetailerKyc", "documentDecisions"), "listShopkeeperDocuments": ("retailers", "KycCase.documents"), "listVerificationHistory": ("retailers", "KycCase.events"),
    "getRetailerProfile": ("retailers", "filter.ids"), "listRetailers": ("retailers", ""), "updateRetailerAddress": ("upsertDeliveryAddress|requestShopProfileChange", "delivery address vs regulated profile data"),
    "listCreditReviews": ("creditApplications", ""), "approveCreditReview": ("reviewCreditApplication", "decision=APPROVE"),
    "listDeliveryProfiles": ("riderProfiles", ""), "updateDeliveryVehicle": ("submitRiderOnboarding", "vehicle change re-enters verification"),
    # catalogue
    "createProduct": ("upsertProduct", ""), "updateProduct": ("upsertProduct", "input.id and expectedVersion"), "updateTradePrice": ("setProductPrice", ""),
    "listProductPrices": ("products", "Product.prices"), "getProductPricingHistory": ("products", "Product.prices (effective-dated rows)"),
    "listProductChangeHistory": ("auditLogs", "entityType=product"), "createCategory": ("upsertCategory", ""), "listCategories": ("categoriesAndManufacturers", ""),
    "createBrand": ("upsertManufacturer", "brands are nested under the manufacturer input"), "listBrands": ("categoriesAndManufacturers", ""), "listManufacturers": ("categoriesAndManufacturers", ""),
    "createProductScheme": ("upsertScheme", ""), "listProductSchemes": ("schemes", ""),
    "importProductCsv": ("DEFERRED", "No approved requirement for catalogue CSV import in V1 (FR-PRC-04 covers supplier invoice import only). Candidate for a later release."),
    # procurement
    "createSupplier": ("upsertSupplier", ""), "updateSupplier": ("upsertSupplier", ""), "listSuppliers": ("suppliers", ""), "getSupplierDetail": ("suppliers", "filter.ids"),
    "listPurchaseOrders": ("purchaseOrders", ""), "getPurchaseOrder": ("purchaseOrders", "filter.ids"), "recordPurchaseEntry": ("createSupplierPurchase", ""),
    "receiveGrnItems": ("addStockBatch|createSupplierPurchase", "lines on a DRAFT goods receipt, then post"), "getGoodsReceiptDetail": ("purchaseOrders|createSupplierPurchase", "GoodsReceipt is a child of the posting result"),
    "matchPurchaseInvoice": ("createSupplierPurchase", "three-way match checks are part of posting"), "listPurchaseDiscrepancies": ("discrepancyReport", ""),
    "resolvePurchaseDiscrepancy": ("recordReceiptDiscrepancy", "resolution status update"),
    # inventory
    "getInventorySummary": ("warehouseInventorySummary", ""), "listWarehouseInventory": ("warehouseInventorySummary|batchesFefo", ""), "stockBatches": ("batchesFefo", ""),
    "getBatchDetail": ("batchesFefo", "filter.ids"), "flagExpiringBatches": ("batchesFefo|dashboardMetrics", "near-expiry is a filter and a metric; no mutation needed"),
    "listLowStockItems": ("reorderFloors", ""), "listDamagedInventory": ("quarantineHolds", ""), "listStockMovements": ("stockMovements", ""),
    "listStockAudits": ("stockAudits", ""), "submitStockAudit": ("startStockAudit|submitStockCount|approveStockAudit", ""),
    "initiateStockTransfer": ("createStockTransfer", ""), "listStockTransfers": ("stockTransfers", ""), "listIncomingTransfers": ("stockTransfers", "direction filter"),
    "receiveStockTransfer": ("receiveTransferReceipt", ""), "allocateFefoStock": ("allocateFefoAndPackOrder", ""),
    # orders
    "placeOrder": ("createOrder", ""), "dashboardStats": ("dashboardMetrics", ""), "getOrderItems": ("orders", "Order.items"), "getOrderStatusHistory": ("orders", "Order.statusHistory"),
    "allocateOrderWarehouse": ("createOrder|confirmOrder", "warehouse is chosen server-side at placement"), "allocateOrderFefoBatches": ("allocateFefoAndPackOrder", ""),
    "listOrderAllocations": ("orders", "Order.reservations"), "listOrderItemBatches": ("orders", "Order.items.reservations"), "updateOrderStatus": ("cancelOrder|confirmOrder|amendOrder|recordPick|verifyAndPackOrder", "no generic status setter: each transition has its own operation"),
    # billing / finance
    "createInvoice": ("generateGstInvoice", ""), "listInvoices": ("invoices", ""), "getInvoiceDetail": ("invoices", "filter.ids"), "generateInvoicePdf": ("REST", "GET /v1/invoices/{invoiceId}/document"),
    "createDeliveryChallan": ("generateDeliveryChallan", ""), "listDeliveryChallans": ("challans", ""), "getChallanDetail": ("challans", "filter.ids"), "listChallanItems": ("challans", "Challan.lines"),
    "listChallanReturns": ("challanReturns", ""), "getChallanReturnDetail": ("challanReturns", "filter.ids"), "approveChallanReturn": ("dispositionReturn", "challan returns are inspected, not approved (FR-RET-01/03)"),
    # returns
    "createInvoiceReturn": ("createSalesReturn", ""), "listInvoiceReturns": ("returnRequests", ""), "getReturnDetail": ("returnRequests", "filter.ids"), "submitReturnInspection": ("dispositionReturn", ""),
    "approveRestockDecision": ("dispositionReturn", "disposition=RESTOCK"), "approveQuarantineDecision": ("dispositionReturn", "disposition=QUARANTINE"), "listCreditNotes": ("creditNotes", ""),
    "getCreditNoteDetail": ("creditNotes", "filter.ids"), "previewGstReversal": ("reviewSalesReturn", "returns the computed reversal in the result before issue; no separate preview operation"),
    # delivery
    "assignDelivery": ("assignDeliveryBoy", ""), "listDeliveryTrips": ("deliveryTrips", ""), "myDeliveries": ("riderTripsAndEarnings", ""), "getTripStops": ("deliveryTrips", "DeliveryTrip.stops"),
    "updateDeliveryStatus": ("recordMilestone|recordDeliveryVerification|recordFailedDelivery|submitDeliveryPod", "no generic status setter"), "verifyRecipientOtp": ("recordDeliveryVerification", "otpChallengeId and otpCode"),
    "submitProofOfDelivery": ("submitDeliveryPod", ""), "getProofOfDelivery": ("deliveryTrips", "DeliveryStop.proof"), "settleDeliveryCollection": ("confirmCashHandover", ""),
    "onDriverLocationUpdated": ("DEFERRED", "Live rider GPS streaming is not an approved V1 requirement (OQ-14 pending). Milestones carry coordinates; the subscription deliveryStatusUpdated covers status."),
}

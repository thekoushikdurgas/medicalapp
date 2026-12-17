import { gql } from "@apollo/client";

export const LOGIN_MUTATION = gql`
  mutation Login($identifier: String!, $password: String!) {
    login(identifier: $identifier, password: $password) {
      ... on AuthPayload {
        accessToken
        refreshToken
        tokenType
        user {
          id
          fullName
          role
          email
          phone
          isActive
        }
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const REGISTER_SHOPKEEPER_MUTATION = gql`
  mutation RegisterShopkeeper(
    $fullName: String!
    $phone: String!
    $password: String!
    $shopName: String!
    $shopAddress: String!
    $email: String
    $gstin: String
    $drugLicenseNo: String
    $area: String
  ) {
    registerShopkeeper(
      fullName: $fullName
      phone: $phone
      password: $password
      shopName: $shopName
      shopAddress: $shopAddress
      email: $email
      gstin: $gstin
      drugLicenseNo: $drugLicenseNo
      area: $area
    ) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const REQUEST_PASSWORD_RESET_MUTATION = gql`
  mutation RequestPasswordReset($identifier: String!) {
    requestPasswordReset(identifier: $identifier) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const RESET_PASSWORD_MUTATION = gql`
  mutation ResetPassword($token: String!, $newPassword: String!) {
    resetPassword(token: $token, newPassword: $newPassword) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const ME_QUERY = gql`
  query Me {
    me {
      ... on UserType {
        id
        fullName
        role
        email
        phone
        isActive
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const PRODUCTS_QUERY = gql`
  query Products($search: String, $category: String, $page: Int, $perPage: Int) {
    products(search: $search, category: $category, page: $page, perPage: $perPage) {
      id
      name
      composition
      manufacturer
      packSize
      hsnCode
      category
      mrp
      availability
    }
  }
`;

export const EXPIRY_ALERTS_QUERY = gql`
  query ExpiryAlerts($daysAhead: Int = 90) {
    expiryAlerts(daysAhead: $daysAhead) {
      id
      productId
      batchNumber
      expiryDate
      quantityAvailable
      quantityReserved
      qualityStatus
    }
  }
`;

export const LOW_STOCK_ALERTS_QUERY = gql`
  query LowStockAlerts($threshold: Int = 20) {
    lowStockAlerts(threshold: $threshold) {
      id
      productId
      batchNumber
      expiryDate
      quantityAvailable
      quantityReserved
      qualityStatus
    }
  }
`;

export const ORDERS_QUERY = gql`
  query Orders {
    orders {
      id
      orderNumber
      shopkeeperId
      shopName
      area
      status
      netAmount
      placedAt
      confirmedAt
    }
  }
`;

export const ORDER_QUERY = gql`
  query Order($id: ID!) {
    order(id: $id) {
      id
      orderNumber
      shopkeeperId
      shopName
      area
      status
      netAmount
      placedAt
      confirmedAt
      itemCount
    }
  }
`;

export const SHOPKEEPER_QUERY = gql`
  query Shopkeeper($id: ID!) {
    shopkeeper(id: $id) {
      id
      userId
      shopName
      ownerName
      phone
      email
      shopAddress
      area
      gstin
      drugLicenseNo
      verificationStatus
      creditLimit
      outstandingBalance
      isActive
    }
  }
`;

export const ASSIGN_DELIVERY_MUTATION = gql`
  mutation AssignDelivery($orderId: ID!, $deliveryBoyId: ID!) {
    assignDelivery(orderId: $orderId, deliveryBoyId: $deliveryBoyId) {
      ... on DeliveryAssignmentType {
        id
        orderId
        deliveryBoyId
        status
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const WAREHOUSE_QUEUE_QUERY = gql`
  query WarehouseQueue {
    warehouseQueue {
      id
      orderNumber
      shopkeeperId
      status
      netAmount
      placedAt
      confirmedAt
    }
  }
`;

export const INVOICES_QUERY = gql`
  query Invoices {
    invoices {
      id
      invoiceNumber
      orderId
      shopkeeperId
      grandTotal
      status
    }
  }
`;

export const MY_DELIVERIES_QUERY = gql`
  query MyDeliveries {
    myDeliveries {
      id
      orderId
      deliveryBoyId
      status
      runSequence
      deliveryNotes
      failureReason
      assignedAt
      pickedUpAt
      inTransitAt
      deliveredAt
      failedAt
      orderNumber
      netAmount
      shopkeeperProfileId
      shopName
      shopAddress
      shopPhone
      area
      hasValidatedPod
    }
  }
`;

export const DELIVERY_QUERY = gql`
  query Delivery($id: ID!) {
    delivery(id: $id) {
      id
      orderId
      deliveryBoyId
      status
      runSequence
      deliveryNotes
      failureReason
      dispositionAction
      assignedAt
      pickedUpAt
      inTransitAt
      deliveredAt
      failedAt
      orderNumber
      netAmount
      shopkeeperProfileId
      shopName
      shopAddress
      shopPhone
      area
      hasValidatedPod
    }
  }
`;

export const CONFIRM_DELIVERY_PICKUP_MUTATION = gql`
  mutation ConfirmDeliveryPickup($assignmentId: ID!) {
    confirmDeliveryPickup(assignmentId: $assignmentId) {
      ... on DeliveryAssignmentType {
        id
        status
        pickedUpAt
        orderNumber
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const UPDATE_DELIVERY_STATUS_MUTATION = gql`
  mutation UpdateDeliveryStatus($assignmentId: ID!, $status: String!) {
    updateDeliveryStatus(assignmentId: $assignmentId, status: $status) {
      ... on DeliveryAssignmentType {
        id
        status
        inTransitAt
        deliveredAt
        hasValidatedPod
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const SUBMIT_PROOF_OF_DELIVERY_MUTATION = gql`
  mutation SubmitProofOfDelivery(
    $assignmentId: ID!
    $evidenceType: String!
    $recipientName: String!
    $documentId: ID
  ) {
    submitProofOfDelivery(
      assignmentId: $assignmentId
      evidenceType: $evidenceType
      recipientName: $recipientName
      documentId: $documentId
    ) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const MARK_DELIVERY_FAILED_MUTATION = gql`
  mutation MarkDeliveryFailed(
    $assignmentId: ID!
    $failureReason: String!
    $dispositionAction: String
  ) {
    markDeliveryFailed(
      assignmentId: $assignmentId
      failureReason: $failureReason
      dispositionAction: $dispositionAction
    ) {
      ... on DeliveryAssignmentType {
        id
        status
        failureReason
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const DELIVERIES_QUERY = gql`
  query Deliveries($status: String, $limit: Int) {
    deliveries(status: $status, limit: $limit) {
      id
      orderId
      deliveryBoyId
      status
    }
  }
`;

export const SUPPLIER_OFFERS_QUERY = gql`
  query SupplierOffers($supplierId: ID!) {
    supplierOffers(supplierId: $supplierId) {
      id
      supplierId
      productId
      packSize
      quotedRate
      minOrderQty
      reviewStatus
    }
  }
`;

export const PURCHASE_ORDERS_QUERY = gql`
  query PurchaseOrders($supplierId: ID) {
    purchaseOrders(supplierId: $supplierId) {
      id
      poNumber
      supplierId
      warehouseId
      status
      totalAmount
    }
  }
`;

export const SHOPKEEPERS_QUERY = gql`
  query Shopkeepers($status: String, $search: String, $limit: Int) {
    shopkeepers(status: $status, search: $search, limit: $limit) {
      id
      userId
      shopName
      ownerName
      phone
      email
      area
      gstin
      drugLicenseNo
      verificationStatus
      creditLimit
      outstandingBalance
      isActive
    }
  }
`;

export const USERS_QUERY = gql`
  query Users($role: String, $search: String, $limit: Int) {
    users(role: $role, search: $search, limit: $limit) {
      id
      fullName
      role
      email
      phone
      isActive
    }
  }
`;

export const SUPPLIERS_QUERY = gql`
  query Suppliers($status: String, $search: String, $limit: Int) {
    suppliers(status: $status, search: $search, limit: $limit) {
      id
      code
      businessName
      verificationStatus
      isActive
    }
  }
`;

export const STOCK_BATCHES_QUERY = gql`
  query StockBatches($productId: ID, $includeUnallocatable: Boolean, $limit: Int) {
    stockBatches(productId: $productId, includeUnallocatable: $includeUnallocatable, limit: $limit) {
      id
      productId
      warehouseId
      batchNumber
      expiryDate
      quantityAvailable
      quantityReserved
      qualityStatus
    }
  }
`;

export const PAYMENTS_QUERY = gql`
  query Payments($shopkeeperProfileId: ID, $limit: Int) {
    payments(shopkeeperProfileId: $shopkeeperProfileId, limit: $limit) {
      id
      paymentNumber
      shopkeeperProfileId
      amount
      paymentMethod
      status
      referenceNo
      paidAt
    }
  }
`;

export const CUSTOMER_OUTSTANDING_QUERY = gql`
  query CustomerOutstanding($limit: Int) {
    customerOutstanding(limit: $limit) {
      id
      shopName
      ownerName
      area
      creditLimit
      outstandingBalance
      verificationStatus
    }
  }
`;

export const OPERATIONS_DASHBOARD_QUERY = gql`
  query OperationsDashboard {
    operationsDashboard {
      pendingOrders
      pendingChemists
      openDeliveries
      creditExceptions
    }
  }
`;

export const MY_NOTIFICATIONS_QUERY = gql`
  query MyNotifications {
    myNotifications {
      id
      title
      message
      eventType
      category
      isRead
      createdAt
    }
  }
`;

export const NOTIFICATION_QUERY = gql`
  query Notification($id: ID!) {
    notification(id: $id) {
      id
      title
      message
      eventType
      category
      isRead
      createdAt
    }
  }
`;

export const ACTIVITY_TIMELINE_QUERY = gql`
  query ActivityTimeline($limit: Int) {
    activityTimeline(limit: $limit) {
      id
      action
      entityType
      entityId
      reason
      actorRole
      occurredAt
    }
  }
`;

export const CHANGE_PASSWORD_MUTATION = gql`
  mutation ChangePassword($currentPassword: String!, $newPassword: String!) {
    changePassword(currentPassword: $currentPassword, newPassword: $newPassword) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const UPDATE_MY_PROFILE_MUTATION = gql`
  mutation UpdateMyProfile($fullName: String!) {
    updateMyProfile(fullName: $fullName) {
      ... on UserType {
        id
        fullName
        role
        email
        phone
        isActive
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const VERIFY_CONTACT_OTP_MUTATION = gql`
  mutation VerifyContactOtp($phone: String!, $code: String!) {
    verifyContactOtp(phone: $phone, code: $code) {
      ... on OtpVerifyPayload {
        message
        status
        userId
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const LOGOUT_MUTATION = gql`
  mutation Logout {
    logout {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const MARK_NOTIFICATION_READ_MUTATION = gql`
  mutation MarkNotificationRead($notificationId: ID!) {
    markNotificationRead(notificationId: $notificationId) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const SALES_SUMMARY_REPORT_QUERY = gql`
  query SalesSummaryReport {
    salesSummaryReport
  }
`;

export const INVENTORY_HEALTH_REPORT_QUERY = gql`
  query InventoryHealthReport {
    inventoryHealthReport
  }
`;

export const USER_QUERY = gql`
  query User($id: ID!) {
    user(id: $id) {
      id
      fullName
      role
      email
      phone
      isActive
    }
  }
`;

export const CREATE_USER_MUTATION = gql`
  mutation CreateUser($fullName: String!, $phone: String!, $password: String!, $role: String!, $email: String) {
    createUser(fullName: $fullName, phone: $phone, password: $password, role: $role, email: $email) {
      ... on UserType {
        id
        fullName
        role
        email
        phone
        isActive
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const UPDATE_USER_ROLE_MUTATION = gql`
  mutation UpdateUserRole($userId: ID!, $role: String!) {
    updateUserRole(userId: $userId, role: $role) {
      ... on UserType {
        id
        fullName
        role
        email
        phone
        isActive
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const WAREHOUSES_QUERY = gql`
  query Warehouses($limit: Int) {
    warehouses(limit: $limit) {
      id
      code
      name
      city
      state
      gstin
      isDefault
      isActive
    }
  }
`;

export const TAX_CONFIGURATIONS_QUERY = gql`
  query TaxConfigurations($limit: Int) {
    taxConfigurations(limit: $limit) {
      id
      name
      hsnCode
      cgstRate
      sgstRate
      igstRate
      cessRate
      effectiveFrom
      effectiveTo
      isActive
    }
  }
`;

export const SYSTEM_CONFIGS_QUERY = gql`
  query SystemConfigs($limit: Int) {
    systemConfigs(limit: $limit) {
      id
      configKey
      configValue
      description
      isSensitive
    }
  }
`;

export const CHEMIST_STATEMENT_REPORT_QUERY = gql`
  query ChemistStatementReport($shopkeeperProfileId: ID!) {
    chemistStatementReport(shopkeeperProfileId: $shopkeeperProfileId)
  }
`;

export const MY_SHOPKEEPER_PROFILE_QUERY = gql`
  query MyShopkeeperProfile {
    myShopkeeperProfile {
      id
      userId
      shopName
      ownerName
      phone
      email
      shopAddress
      area
      gstin
      drugLicenseNo
      verificationStatus
      creditLimit
      outstandingBalance
      isActive
    }
  }
`;

export const SCHEMES_QUERY = gql`
  query Schemes($limit: Int) {
    schemes(limit: $limit) {
      id
      code
      name
      productId
      schemeType
      minQty
      freeQty
      extraDiscountPct
      validFrom
      validTo
      isActive
    }
  }
`;

export const PRODUCT_PRICING_QUERY = gql`
  query ProductPricing($productId: ID!, $quantity: Int) {
    productPricing(productId: $productId, quantity: $quantity) {
      productId
      quantity
      freeQuantity
      mrp
      unitTradeRate
      taxableAmount
      totalTax
      grandTotal
    }
  }
`;

export const PLACE_ORDER_MUTATION = gql`
  mutation PlaceOrder($lines: [OrderLineGqlInput!]!, $idempotencyKey: String, $remarks: String) {
    placeOrder(lines: $lines, idempotencyKey: $idempotencyKey, remarks: $remarks) {
      ... on OrderType {
        id
        orderNumber
        status
        netAmount
        placedAt
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const REVIEW_CHEMIST_MUTATION = gql`
  mutation ReviewChemist($profileId: ID!, $approve: Boolean!, $rejectionReason: String) {
    reviewChemist(profileId: $profileId, approve: $approve, rejectionReason: $rejectionReason) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const UPDATE_CREDIT_LIMIT_MUTATION = gql`
  mutation UpdateChemistCreditLimit($profileId: ID!, $creditLimit: Decimal!, $reason: String!) {
    updateChemistCreditLimit(profileId: $profileId, creditLimit: $creditLimit, reason: $reason) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const PRODUCT_QUERY = gql`
  query Product($id: ID!) {
    product(id: $id) {
      id
      name
      composition
      manufacturer
      packSize
      hsnCode
      category
      mrp
      availability
    }
  }
`;

export const CREATE_PRODUCT_MUTATION = gql`
  mutation CreateProduct(
    $name: String!
    $packSize: String!
    $skuCode: String
    $hsnCode: String
    $defaultMrp: Decimal
    $defaultTradeRate: Decimal
  ) {
    createProduct(
      name: $name
      packSize: $packSize
      skuCode: $skuCode
      hsnCode: $hsnCode
      defaultMrp: $defaultMrp
      defaultTradeRate: $defaultTradeRate
    ) {
      ... on ProductType {
        id
        name
        packSize
        mrp
        availability
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const UPDATE_PRODUCT_MUTATION = gql`
  mutation UpdateProduct(
    $productId: ID!
    $name: String
    $packSize: String
    $hsnCode: String
    $defaultMrp: Decimal
    $manufacturer: String
    $category: String
    $composition: String
    $isActive: Boolean
  ) {
    updateProduct(
      productId: $productId
      name: $name
      packSize: $packSize
      hsnCode: $hsnCode
      defaultMrp: $defaultMrp
      manufacturer: $manufacturer
      category: $category
      composition: $composition
      isActive: $isActive
    ) {
      ... on ProductType {
        id
        name
        packSize
        manufacturer
        category
        mrp
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const CATEGORIES_QUERY = gql`
  query Categories($limit: Int) {
    categories(limit: $limit) {
      id
      name
      description
      displayOrder
      isActive
    }
  }
`;

export const MANUFACTURERS_QUERY = gql`
  query Manufacturers($limit: Int) {
    manufacturers(limit: $limit) {
      id
      name
      shortCode
      country
      isActive
    }
  }
`;

export const STOCK_BATCH_QUERY = gql`
  query StockBatch($id: ID!) {
    stockBatch(id: $id) {
      id
      productId
      warehouseId
      batchNumber
      expiryDate
      quantityAvailable
      quantityReserved
      qualityStatus
    }
  }
`;

export const STOCK_MOVEMENTS_QUERY = gql`
  query StockMovements($limit: Int) {
    stockMovements(limit: $limit) {
      id
      stockBatchId
      warehouseId
      movementType
      quantityDelta
      beforeQty
      afterQty
      reason
      createdAt
    }
  }
`;

export const GOODS_RECEIPTS_QUERY = gql`
  query GoodsReceipts {
    goodsReceipts {
      id
      grnNumber
      supplierId
      warehouseId
      status
    }
  }
`;

export const PURCHASE_ORDER_QUERY = gql`
  query PurchaseOrder($id: ID!) {
    purchaseOrder(id: $id) {
      id
      poNumber
      supplierId
      warehouseId
      status
      totalAmount
    }
  }
`;

export const ADJUST_STOCK_MUTATION = gql`
  mutation AdjustStock($batchId: ID!, $quantityDelta: Int!, $reason: String!) {
    adjustStock(batchId: $batchId, quantityDelta: $quantityDelta, reason: $reason) {
      ... on StockBatchType {
        id
        batchNumber
        quantityAvailable
        qualityStatus
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const CONFIRM_ORDER_MUTATION = gql`
  mutation ConfirmOrder($orderId: ID!, $warehouseId: ID) {
    confirmOrder(orderId: $orderId, warehouseId: $warehouseId) {
      ... on OrderType {
        id
        orderNumber
        status
        netAmount
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const PACK_ORDER_MUTATION = gql`
  mutation PackOrder($orderId: ID!, $totalCartons: Int) {
    packOrder(orderId: $orderId, totalCartons: $totalCartons) {
      ... on OrderType {
        id
        orderNumber
        status
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const GENERATE_DELIVERY_CHALLAN_MUTATION = gql`
  mutation GenerateDeliveryChallan(
    $orderId: ID!
    $totalCartons: Int
    $transporterName: String
    $vehicleNumber: String
  ) {
    generateDeliveryChallan(
      orderId: $orderId
      totalCartons: $totalCartons
      transporterName: $transporterName
      vehicleNumber: $vehicleNumber
    ) {
      ... on DeliveryChallanType {
        id
        challanNumber
        orderId
        totalCartons
        status
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const GENERATE_INVOICE_MUTATION = gql`
  mutation GenerateInvoice($orderId: ID!) {
    generateInvoice(orderId: $orderId) {
      ... on InvoiceType {
        id
        invoiceNumber
        orderId
        grandTotal
        status
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const RECORD_PAYMENT_MUTATION = gql`
  mutation RecordPayment(
    $shopkeeperProfileId: ID!
    $amount: Decimal!
    $paymentMethod: String!
    $referenceNumber: String
    $idempotencyKey: String
  ) {
    recordPayment(
      shopkeeperProfileId: $shopkeeperProfileId
      amount: $amount
      paymentMethod: $paymentMethod
      referenceNumber: $referenceNumber
      idempotencyKey: $idempotencyKey
    ) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const DELIVERY_CHALLANS_QUERY = gql`
  query DeliveryChallans($limit: Int) {
    deliveryChallans(limit: $limit) {
      id
      challanNumber
      orderId
      totalCartons
      status
      transporterName
      vehicleNumber
      challanDate
    }
  }
`;

export const DELIVERY_CHALLAN_QUERY = gql`
  query DeliveryChallan($id: ID!) {
    deliveryChallan(id: $id) {
      id
      challanNumber
      orderId
      totalCartons
      status
      warehouseId
      transporterName
      vehicleNumber
      challanDate
    }
  }
`;

export const CHALLAN_RETURNS_QUERY = gql`
  query ChallanReturns($limit: Int) {
    challanReturns(limit: $limit) {
      id
      returnNumber
      challanId
      reason
      dispositionStatus
      returnDate
    }
  }
`;

export const INVOICE_RETURNS_QUERY = gql`
  query InvoiceReturns($limit: Int) {
    invoiceReturns(limit: $limit) {
      id
      returnNumber
      creditNoteNumber
      restockStatus
      grandRefund
      invoiceId
      reason
    }
  }
`;

export const CREDIT_NOTES_QUERY = gql`
  query CreditNotes($limit: Int) {
    creditNotes(limit: $limit) {
      id
      creditNoteNumber
      invoiceId
      shopkeeperId
      grandTotal
      reason
      issueDate
    }
  }
`;

export const ADVANCE_PAYMENTS_QUERY = gql`
  query AdvancePayments($limit: Int) {
    advancePayments(limit: $limit) {
      id
      receiptNumber
      shopkeeperProfileId
      amount
      unappliedAmount
      paymentMethod
      referenceNo
      paidAt
    }
  }
`;

export const INVOICE_QUERY = gql`
  query Invoice($id: ID!) {
    invoice(id: $id) {
      id
      invoiceNumber
      orderId
      shopkeeperId
      grandTotal
      status
    }
  }
`;

export const CREATE_PURCHASE_ORDER_MUTATION = gql`
  mutation CreatePurchaseOrder(
    $supplierId: ID!
    $warehouseId: ID!
    $items: [PurchaseOrderItemInput!]!
  ) {
    createPurchaseOrder(supplierId: $supplierId, warehouseId: $warehouseId, items: $items) {
      ... on PurchaseOrderType {
        id
        poNumber
        status
        totalAmount
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const RECEIVE_GOODS_MUTATION = gql`
  mutation ReceiveGoods(
    $supplierId: ID!
    $warehouseId: ID!
    $lines: [GoodsReceiptLineInput!]!
    $purchaseOrderId: ID
  ) {
    receiveGoods(
      supplierId: $supplierId
      warehouseId: $warehouseId
      lines: $lines
      purchaseOrderId: $purchaseOrderId
    ) {
      ... on GoodsReceiptType {
        id
        grnNumber
        status
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const BILL_DOCUMENTS_QUERY = gql`
  query BillDocuments($limit: Int) {
    billDocuments(limit: $limit) {
      id
      originalFilename
      contentType
      storagePath
      docClass
      parseStatus
      parsedJson
      committedRefType
      committedRefId
      errorMessage
    }
  }
`;

export const CONFIRM_BILL_IMPORT_MUTATION = gql`
  mutation ConfirmBillImport($input: ConfirmBillImportInput!) {
    confirmBillImport(input: $input) {
      ... on BillDocumentType {
        id
        parseStatus
        committedRefType
        committedRefId
        docClass
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const RECORD_ADVANCE_PAYMENT_MUTATION = gql`
  mutation RecordAdvancePayment(
    $shopkeeperProfileId: ID!
    $amount: Decimal!
    $paymentMethod: String!
    $referenceNumber: String
    $notes: String
    $idempotencyKey: String
  ) {
    recordAdvancePayment(
      shopkeeperProfileId: $shopkeeperProfileId
      amount: $amount
      paymentMethod: $paymentMethod
      referenceNumber: $referenceNumber
      notes: $notes
      idempotencyKey: $idempotencyKey
    ) {
      ... on AdvancePaymentType {
        id
        receiptNumber
        amount
        unappliedAmount
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

export const TRIGGER_USER_PASSWORD_RESET_MUTATION = gql`
  mutation TriggerUserPasswordReset($identifier: String!) {
    triggerUserPasswordReset(identifier: $identifier) {
      ... on MessagePayload {
        message
      }
      ... on AuthErrorType {
        code
        message
      }
    }
  }
`;

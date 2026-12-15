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
      isQuarantined
      isRecalled
      isDamaged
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
    }
  }
`;

export const ORDERS_QUERY = gql`
  query Orders {
    orders {
      id
      orderNumber
      status
      netAmount
      placedAt
      confirmedAt
    }
  }
`;

export const WAREHOUSE_QUEUE_QUERY = gql`
  query WarehouseQueue {
    warehouseQueue {
      id
      orderNumber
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
      invoiceDate
      taxableValue
      totalTax
      grandTotal
      isPosted
    }
  }
`;

export const MY_DELIVERIES_QUERY = gql`
  query MyDeliveries {
    myDeliveries {
      id
      orderId
      status
      assignedAt
      deliveredAt
      failureReason
    }
  }
`;

export const SUPPLIER_OFFERS_QUERY = gql`
  query SupplierOffers($supplierId: ID!) {
    supplierOffers(supplierId: $supplierId) {
      id
      supplierId
      productId
      quotedPrice
      packSize
      minQuantity
      availableQuantityClaim
      status
    }
  }
`;

export const PURCHASE_ORDERS_QUERY = gql`
  query PurchaseOrders($supplierId: ID) {
    purchaseOrders(supplierId: $supplierId) {
      id
      poNumber
      supplierId
      status
      expectedDeliveryDate
    }
  }
`;

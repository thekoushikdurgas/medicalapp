import { graphqlRequest } from "./api";
import type { OrderStatus } from "../../../packages/contracts/src/index";

export interface WarehouseItem {
  id: string;
  code: string;
  name: string;
  stateCode: string;
  status: string;
}

export interface InventorySummaryItem {
  product: {
    id: string;
    sku: string;
    name: string;
  };
  onHand: number;
  reserved: number;
  quarantined: number;
  available: number;
  nearExpiryQty: number;
}

export interface OrderSummaryItem {
  id: string;
  orderNumber: string;
  status: OrderStatus;
  paymentMode: string;
  grandTotal: string;
  placedAt: string;
}

const WAREHOUSES_QUERY = `
  query WarehousesList($first: Int) {
    warehouses(first: $first) {
      nodes {
        id
        code
        name
        stateCode
        status
      }
    }
  }
`;

const INVENTORY_SUMMARY_QUERY = `
  query WarehouseInventorySummary($warehouseId: ID!, $first: Int) {
    warehouseInventorySummary(warehouseId: $warehouseId, first: $first) {
      nodes {
        product {
          id
          sku
          name
        }
        onHand
        reserved
        quarantined
        available
        nearExpiryQty
      }
    }
  }
`;

const ORDERS_QUERY = `
  query RecentOrders($first: Int) {
    orders(first: $first) {
      totalCount
      nodes {
        id
        orderNumber
        status
        paymentMode
        grandTotal
        placedAt
      }
    }
  }
`;

export interface BatchBalanceItem {
  id: string;
  warehouseId: string;
  batchId: string;
  productId: string;
  qtyOnHand: number;
  qtyReserved: number;
  qtyQuarantined: number;
  batch?: {
    id: string;
    batchNo: string;
    expiryDate: string;
    mrp?: string | null;
    firstReceivedOn: string;
  } | null;
}

const BATCHES_FEFO_QUERY = `
  query BatchesFefo($warehouseId: ID!, $productId: ID!) {
    batchesFefo(warehouseId: $warehouseId, productId: $productId) {
      id
      warehouseId
      batchId
      productId
      qtyOnHand
      qtyReserved
      qtyQuarantined
      batch {
        id
        batchNo
        expiryDate
        mrp
        firstReceivedOn
      }
    }
  }
`;

const CONFIRM_ORDER_MUTATION = `
  mutation ConfirmOrder($orderId: ID!) {
    confirmOrder(orderId: $orderId) {
      id
      orderNumber
      status
    }
  }
`;

const ALLOCATE_FEFO_MUTATION = `
  mutation AllocateFefoAndPackOrder($orderId: ID!, $idempotencyKey: String!) {
    allocateFefoAndPackOrder(orderId: $orderId, idempotencyKey: $idempotencyKey) {
      id
      pickNumber
      status
    }
  }
`;

export async function fetchBatchesFefo(
  warehouseId: string,
  productId: string,
  token: string
): Promise<BatchBalanceItem[]> {
  const data = await graphqlRequest<{ batchesFefo: BatchBalanceItem[] }>(
    BATCHES_FEFO_QUERY,
    { warehouseId, productId },
    { operationName: "BatchesFefo", token }
  );
  return data.batchesFefo;
}

export async function confirmOrder(orderId: string, token: string): Promise<{ id: string; status: OrderStatus }> {
  const data = await graphqlRequest<{ confirmOrder: { id: string; status: OrderStatus } }>(
    CONFIRM_ORDER_MUTATION,
    { orderId },
    { operationName: "ConfirmOrder", token }
  );
  return data.confirmOrder;
}

export async function allocateFefoOrder(
  orderId: string,
  token: string
): Promise<{ id: string; pickNumber: string; status: string }> {
  const idempotencyKey =
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `${orderId}-${Date.now()}`;
  const data = await graphqlRequest<{
    allocateFefoAndPackOrder: { id: string; pickNumber: string; status: string };
  }>(
    ALLOCATE_FEFO_MUTATION,
    { orderId, idempotencyKey },
    { operationName: "AllocateFefoAndPackOrder", token }
  );
  return data.allocateFefoAndPackOrder;
}

export interface PaymentItem {
  id: string;
  paymentNumber: string;
  shopId: string;
  amount: string;
  method: string;
  utr?: string | null;
  receivedOn: string;
  source: string;
  status: string;
}

const PAYMENTS_QUERY = `
  query PaymentsList($first: Int) {
    payments(first: $first) {
      nodes {
        id
        paymentNumber
        shopId
        amount
        method
        utr
        receivedOn
        source
        status
      }
    }
  }
`;

const RECORD_PAYMENT_MUTATION = `
  mutation RecordPayment($input: RecordPaymentInput!, $idempotencyKey: String!) {
    recordPayment(input: $input, idempotencyKey: $idempotencyKey) {
      id
      paymentNumber
      status
    }
  }
`;

const CONFIRM_PAYMENT_MUTATION = `
  mutation ConfirmPayment($paymentId: ID!, $decision: ReviewDecision!, $reason: String) {
    confirmPayment(paymentId: $paymentId, decision: $decision, reason: $reason) {
      id
      status
    }
  }
`;

export async function fetchPayments(token: string): Promise<PaymentItem[]> {
  const data = await graphqlRequest<{ payments: { nodes: PaymentItem[] } }>(
    PAYMENTS_QUERY,
    { first: 25 },
    { operationName: "PaymentsList", token }
  );
  return data.payments.nodes;
}

export async function recordWarehousePayment(
  input: {
    shopId: string;
    amount: string;
    method: "CASH" | "UPI" | "NEFT" | "IMPS" | "RTGS" | "CHEQUE";
    utr?: string | null;
    receivedOn: string;
    source: "ADMIN_ENTRY" | "RIDER_COLLECTION" | "SHOP_SUBMITTED" | "BANK_IMPORT";
    note?: string | null;
  },
  token: string
): Promise<{ id: string; paymentNumber: string; status: string }> {
  const idempotencyKey =
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `pay-${Date.now()}`;
  const data = await graphqlRequest<{
    recordPayment: { id: string; paymentNumber: string; status: string };
  }>(
    RECORD_PAYMENT_MUTATION,
    { input, idempotencyKey },
    { operationName: "RecordPayment", token }
  );
  return data.recordPayment;
}

export async function confirmWarehousePayment(
  paymentId: string,
  decision: "APPROVE" | "REJECT",
  reason: string | null,
  token: string
): Promise<{ id: string; status: string }> {
  const data = await graphqlRequest<{ confirmPayment: { id: string; status: string } }>(
    CONFIRM_PAYMENT_MUTATION,
    { paymentId, decision, reason },
    { operationName: "ConfirmPayment", token }
  );
  return data.confirmPayment;
}

export interface ReturnSummaryItem {
  id: string;
  returnNumber: string;
  status: string;
  reasonCode: string;
  createdAt: string;
}

const SALES_RETURNS_QUERY = `
  query SalesReturnsList($first: Int) {
    returnRequests(first: $first) {
      nodes {
        id
        returnNumber
        status
        reasonCode
        createdAt
      }
    }
  }
`;

const CHALLAN_RETURNS_QUERY = `
  query ChallanReturnsList($first: Int) {
    challanReturns(first: $first) {
      nodes {
        id
        returnNumber
        status
        reasonCode
        createdAt
      }
    }
  }
`;

const REVIEW_SALES_RETURN_MUTATION = `
  mutation ReviewSalesReturn($salesReturnId: ID!, $decision: ReviewDecision!, $reason: String) {
    reviewSalesReturn(salesReturnId: $salesReturnId, decision: $decision, reason: $reason) {
      id
      status
    }
  }
`;

export async function fetchSalesReturns(token: string): Promise<ReturnSummaryItem[]> {
  const data = await graphqlRequest<{ returnRequests: { nodes: ReturnSummaryItem[] } }>(
    SALES_RETURNS_QUERY,
    { first: 25 },
    { operationName: "SalesReturnsList", token }
  );
  return data.returnRequests.nodes;
}

export async function fetchChallanReturns(token: string): Promise<ReturnSummaryItem[]> {
  const data = await graphqlRequest<{ challanReturns: { nodes: ReturnSummaryItem[] } }>(
    CHALLAN_RETURNS_QUERY,
    { first: 25 },
    { operationName: "ChallanReturnsList", token }
  );
  return data.challanReturns.nodes;
}

export async function reviewSalesReturn(
  salesReturnId: string,
  decision: "APPROVE" | "REJECT",
  reason: string | null,
  token: string
): Promise<{ id: string; status: string }> {
  const data = await graphqlRequest<{ reviewSalesReturn: { id: string; status: string } }>(
    REVIEW_SALES_RETURN_MUTATION,
    { salesReturnId, decision, reason },
    { operationName: "ReviewSalesReturn", token }
  );
  return data.reviewSalesReturn;
}

const ISSUE_CREDIT_NOTE_MUTATION = `
  mutation IssueCreditNote($salesReturnId: ID!, $idempotencyKey: String!) {
    issueCreditNote(salesReturnId: $salesReturnId, idempotencyKey: $idempotencyKey) {
      id
      creditNoteNumber
      grandTotal
    }
  }
`;

export async function issueReturnCreditNote(
  salesReturnId: string,
  token: string
): Promise<{ id: string; creditNoteNumber: string; grandTotal: string }> {
  const idempotencyKey =
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `cn-${Date.now()}`;
  const data = await graphqlRequest<{
    issueCreditNote: { id: string; creditNoteNumber: string; grandTotal: string };
  }>(
    ISSUE_CREDIT_NOTE_MUTATION,
    { salesReturnId, idempotencyKey },
    { operationName: "IssueCreditNote", token }
  );
  return data.issueCreditNote;
}

export interface InvoiceSummaryItem {
  id: string;
  invoiceNumber: string;
  invoiceDate: string;
  placeOfSupplyState: string;
  taxableTotal: string;
  cgstTotal: string;
  sgstTotal: string;
  igstTotal: string;
  grandTotal: string;
}

export interface ChallanSummaryItem {
  id: string;
  challanNumber: string;
  orderId: string;
  createdAt: string;
}

const INVOICES_QUERY = `
  query InvoicesList($first: Int) {
    invoices(first: $first) {
      nodes {
        id
        invoiceNumber
        invoiceDate
        placeOfSupplyState
        taxableTotal
        cgstTotal
        sgstTotal
        igstTotal
        grandTotal
      }
    }
  }
`;

const CHALLANS_QUERY = `
  query ChallansList($first: Int) {
    challans(first: $first) {
      nodes {
        id
        challanNumber
        orderId
        createdAt
      }
    }
  }
`;

const GENERATE_CHALLAN_MUTATION = `
  mutation GenerateDeliveryChallan($orderId: ID!, $idempotencyKey: String!) {
    generateDeliveryChallan(orderId: $orderId, idempotencyKey: $idempotencyKey) {
      id
      challanNumber
    }
  }
`;

const GENERATE_INVOICE_MUTATION = `
  mutation GenerateGstInvoice($orderId: ID!, $idempotencyKey: String!) {
    generateGstInvoice(orderId: $orderId, idempotencyKey: $idempotencyKey) {
      id
      invoiceNumber
      grandTotal
    }
  }
`;

export async function fetchInvoices(token: string): Promise<InvoiceSummaryItem[]> {
  const data = await graphqlRequest<{ invoices: { nodes: InvoiceSummaryItem[] } }>(
    INVOICES_QUERY,
    { first: 25 },
    { operationName: "InvoicesList", token }
  );
  return data.invoices.nodes;
}

export async function fetchChallans(token: string): Promise<ChallanSummaryItem[]> {
  const data = await graphqlRequest<{ challans: { nodes: ChallanSummaryItem[] } }>(
    CHALLANS_QUERY,
    { first: 25 },
    { operationName: "ChallansList", token }
  );
  return data.challans.nodes;
}

export async function generateChallanForOrder(
  orderId: string,
  token: string
): Promise<{ id: string; challanNumber: string }> {
  const idempotencyKey =
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `ch-${Date.now()}`;
  const data = await graphqlRequest<{
    generateDeliveryChallan: { id: string; challanNumber: string };
  }>(GENERATE_CHALLAN_MUTATION, { orderId, idempotencyKey }, { operationName: "GenerateDeliveryChallan", token });
  return data.generateDeliveryChallan;
}

export async function generateInvoiceForOrder(
  orderId: string,
  token: string
): Promise<{ id: string; invoiceNumber: string; grandTotal: string }> {
  const idempotencyKey =
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `inv-${Date.now()}`;
  const data = await graphqlRequest<{
    generateGstInvoice: { id: string; invoiceNumber: string; grandTotal: string };
  }>(GENERATE_INVOICE_MUTATION, { orderId, idempotencyKey }, { operationName: "GenerateGstInvoice", token });
  return data.generateGstInvoice;
}

export interface StockAuditItem {
  id: string;
  auditNumber: string;
  warehouseId: string;
  auditType: "CYCLE_COUNT" | "FULL";
  status: string;
  createdAt: string;
}

const STOCK_AUDITS_QUERY = `
  query StockAuditsList($first: Int) {
    stockAudits(first: $first) {
      nodes {
        id
        auditNumber
        warehouseId
        auditType
        status
        createdAt
      }
    }
  }
`;

const START_STOCK_AUDIT_MUTATION = `
  mutation StartStockAudit($warehouseId: ID!, $auditType: AuditType!, $idempotencyKey: String!) {
    startStockAudit(warehouseId: $warehouseId, auditType: $auditType, idempotencyKey: $idempotencyKey) {
      id
      auditNumber
      status
    }
  }
`;

const APPROVE_STOCK_AUDIT_MUTATION = `
  mutation ApproveStockAudit($auditId: ID!, $decision: ReviewDecision!, $reason: String) {
    approveStockAudit(auditId: $auditId, decision: $decision, reason: $reason) {
      id
      status
    }
  }
`;

export async function fetchStockAudits(token: string): Promise<StockAuditItem[]> {
  const data = await graphqlRequest<{ stockAudits: { nodes: StockAuditItem[] } }>(
    STOCK_AUDITS_QUERY,
    { first: 25 },
    { operationName: "StockAuditsList", token }
  );
  return data.stockAudits.nodes;
}

export async function startWarehouseAudit(
  warehouseId: string,
  auditType: "CYCLE_COUNT" | "FULL",
  token: string
): Promise<{ id: string; auditNumber: string; status: string }> {
  const idempotencyKey =
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `aud-${Date.now()}`;
  const data = await graphqlRequest<{
    startStockAudit: { id: string; auditNumber: string; status: string };
  }>(
    START_STOCK_AUDIT_MUTATION,
    { warehouseId, auditType, idempotencyKey },
    { operationName: "StartStockAudit", token }
  );
  return data.startStockAudit;
}

export async function decideWarehouseAudit(
  auditId: string,
  decision: "APPROVE" | "REJECT",
  reason: string | null,
  token: string
): Promise<{ id: string; status: string }> {
  const data = await graphqlRequest<{ approveStockAudit: { id: string; status: string } }>(
    APPROVE_STOCK_AUDIT_MUTATION,
    { auditId, decision, reason },
    { operationName: "ApproveStockAudit", token }
  );
  return data.approveStockAudit;
}

export async function fetchWarehouses(token: string): Promise<WarehouseItem[]> {
  const data = await graphqlRequest<{ warehouses: { nodes: WarehouseItem[] } }>(
    WAREHOUSES_QUERY,
    { first: 25 },
    { operationName: "WarehousesList", token }
  );
  return data.warehouses.nodes;
}

export async function fetchWarehouseInventorySummary(
  warehouseId: string,
  token: string
): Promise<InventorySummaryItem[]> {
  const data = await graphqlRequest<{
    warehouseInventorySummary: { nodes: InventorySummaryItem[] };
  }>(
    INVENTORY_SUMMARY_QUERY,
    { warehouseId, first: 25 },
    { operationName: "WarehouseInventorySummary", token }
  );
  return data.warehouseInventorySummary.nodes;
}

export async function fetchRecentOrders(
  token: string
): Promise<{ totalCount: number; nodes: OrderSummaryItem[] }> {
  const data = await graphqlRequest<{
    orders: { totalCount?: number | null; nodes: OrderSummaryItem[] };
  }>(ORDERS_QUERY, { first: 10 }, { operationName: "RecentOrders", token });
  return {
    totalCount: data.orders.totalCount ?? data.orders.nodes.length,
    nodes: data.orders.nodes,
  };
}

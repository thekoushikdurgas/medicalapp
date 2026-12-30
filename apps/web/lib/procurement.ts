import { graphqlRequest } from "./api";

export interface SupplierItem {
  id: string;
  code: string;
  name: string;
  gstin?: string | null;
  drugLicenceNo?: string | null;
  contactName?: string | null;
  phone?: string | null;
  email?: string | null;
  city?: string | null;
  stateCode?: string | null;
  paymentTermsDays: number;
  status: string;
}

export interface GoodsReceiptLineInput {
  productId: string;
  batchNo: string;
  manufacturedOn?: string | null;
  expiryDate: string;
  mrp?: string | null;
  receivedQty: number;
  acceptedQty: number;
  rejectedQty: number;
  unitCost?: string | null;
  note?: string | null;
}

export interface GoodsReceiptResult {
  id: string;
  grnNumber: string;
  status: string;
  warehouseId: string;
  supplierId: string;
  items: Array<{
    id: string;
    productId: string;
    batchId: string;
    receivedQty: number;
    acceptedQty: number;
    rejectedQty: number;
  }>;
}

export interface ImportJobResult {
  id: string;
  importType: string;
  fileId: string;
  status: string;
  totalRows: number;
  successRows: number;
  errorRows: number;
  errors?: unknown;
  createdAt: string;
}

export interface UtrReconciliationBatchResult {
  id: string;
  batchNo: string;
  fileId: string;
  status: string;
  totalRows: number;
  matchedRows: number;
  unmatchedRows: number;
  createdAt: string;
}

export interface PaymentAllocationResult {
  id: string;
  paymentId: string;
  allocationType: string;
  invoiceId?: string | null;
  amount: string;
  createdAt: string;
}

export interface CreditNoteItem {
  id: string;
  creditNoteNumber: string;
  salesReturnId: string;
  invoiceId: string;
  shopId: string;
  issueDate: string;
  isInterstate: boolean;
  taxableTotal: string;
  cgstTotal: string;
  sgstTotal: string;
  igstTotal: string;
  grandTotal: string;
  reason?: string | null;
  shop?: { id: string; legalName: string; code: string } | null;
  invoice?: { id: string; invoiceNumber: string } | null;
}

const SUPPLIERS_QUERY = `
  query SuppliersList($first: Int) {
    suppliers(first: $first) {
      nodes {
        id
        code
        name
        gstin
        drugLicenceNo
        contactName
        phone
        email
        city
        stateCode
        paymentTermsDays
        status
      }
    }
  }
`;

const ADD_STOCK_BATCH_MUTATION = `
  mutation AddStockBatch($goodsReceiptId: ID!, $line: GoodsReceiptLineInput!) {
    addStockBatch(goodsReceiptId: $goodsReceiptId, line: $line) {
      id
      grnNumber
      status
      warehouseId
      supplierId
      items {
        id
        productId
        batchId
        receivedQty
        acceptedQty
        rejectedQty
      }
    }
  }
`;

const IMPORT_SUPPLIER_PURCHASES_MUTATION = `
  mutation ImportSupplierPurchases($fileId: ID!, $warehouseId: ID!, $idempotencyKey: String!) {
    importSupplierPurchases(fileId: $fileId, warehouseId: $warehouseId, idempotencyKey: $idempotencyKey) {
      id
      importType
      fileId
      status
      totalRows
      successRows
      errorRows
      errors
      createdAt
    }
  }
`;

const RECONCILE_PAYMENT_UTR_MUTATION = `
  mutation ReconcilePaymentUtr($fileId: ID!, $idempotencyKey: String!) {
    reconcilePaymentUtr(fileId: $fileId, idempotencyKey: $idempotencyKey) {
      id
      batchNo
      fileId
      status
      totalRows
      matchedRows
      unmatchedRows
      createdAt
    }
  }
`;

const ALLOCATE_PAYMENT_MUTATION = `
  mutation AllocatePayment($paymentId: ID!, $allocations: [AllocationInput!]!, $idempotencyKey: String!) {
    allocatePayment(paymentId: $paymentId, allocations: $allocations, idempotencyKey: $idempotencyKey) {
      id
      paymentId
      allocationType
      invoiceId
      amount
      createdAt
    }
  }
`;

const CREDIT_NOTES_QUERY = `
  query CreditNotesList($first: Int) {
    creditNotes(first: $first) {
      nodes {
        id
        creditNoteNumber
        salesReturnId
        invoiceId
        shopId
        issueDate
        isInterstate
        taxableTotal
        cgstTotal
        sgstTotal
        igstTotal
        grandTotal
        reason
        shop {
          id
          legalName
          code
        }
        invoice {
          id
          invoiceNumber
        }
      }
    }
  }
`;

function makeIdempotencyKey(prefix: string): string {
  return typeof crypto !== "undefined" && crypto.randomUUID
    ? crypto.randomUUID()
    : `${prefix}-${Date.now()}`;
}

export async function fetchSuppliers(token: string): Promise<SupplierItem[]> {
  const data = await graphqlRequest<{ suppliers: { nodes: SupplierItem[] } }>(
    SUPPLIERS_QUERY,
    { first: 50 },
    { operationName: "SuppliersList", token }
  );
  return data.suppliers.nodes;
}

export async function addStockBatch(
  goodsReceiptId: string,
  line: GoodsReceiptLineInput,
  token: string
): Promise<GoodsReceiptResult> {
  const data = await graphqlRequest<{ addStockBatch: GoodsReceiptResult }>(
    ADD_STOCK_BATCH_MUTATION,
    { goodsReceiptId, line },
    { operationName: "AddStockBatch", token }
  );
  return data.addStockBatch;
}

export async function importSupplierPurchases(
  fileId: string,
  warehouseId: string,
  token: string
): Promise<ImportJobResult> {
  const data = await graphqlRequest<{ importSupplierPurchases: ImportJobResult }>(
    IMPORT_SUPPLIER_PURCHASES_MUTATION,
    { fileId, warehouseId, idempotencyKey: makeIdempotencyKey("imp") },
    { operationName: "ImportSupplierPurchases", token }
  );
  return data.importSupplierPurchases;
}

export async function reconcilePaymentUtr(
  fileId: string,
  token: string
): Promise<UtrReconciliationBatchResult> {
  const data = await graphqlRequest<{ reconcilePaymentUtr: UtrReconciliationBatchResult }>(
    RECONCILE_PAYMENT_UTR_MUTATION,
    { fileId, idempotencyKey: makeIdempotencyKey("utr") },
    { operationName: "ReconcilePaymentUtr", token }
  );
  return data.reconcilePaymentUtr;
}

export async function allocatePayment(
  paymentId: string,
  allocations: Array<{ invoiceId: string; amount: string }>,
  token: string
): Promise<PaymentAllocationResult[]> {
  const data = await graphqlRequest<{ allocatePayment: PaymentAllocationResult[] }>(
    ALLOCATE_PAYMENT_MUTATION,
    { paymentId, allocations, idempotencyKey: makeIdempotencyKey("alloc") },
    { operationName: "AllocatePayment", token }
  );
  return data.allocatePayment;
}

export async function fetchCreditNotes(token: string): Promise<CreditNoteItem[]> {
  const data = await graphqlRequest<{ creditNotes: { nodes: CreditNoteItem[] } }>(
    CREDIT_NOTES_QUERY,
    { first: 50 },
    { operationName: "CreditNotesList", token }
  );
  return data.creditNotes.nodes;
}

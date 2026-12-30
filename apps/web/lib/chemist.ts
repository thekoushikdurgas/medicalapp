import { graphqlRequest } from "./api";

export function formatInr(value: string | number | null | undefined): string {
  if (value === null || value === undefined || value === "") return "₹0.00";
  const num = typeof value === "number" ? value : Number(value);
  if (Number.isNaN(num)) return `₹${value}`;
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
}

export interface ChemistProductItem {
  id: string;
  sku: string;
  name: string;
  genericName?: string | null;
  packLabel?: string | null;
  unitsPerPack?: number | null;
  mrp?: string | null;
  hsnCode?: string | null;
  currentTradePrice?: string | null;
  available?: number | null;
}

export interface ChemistCartItem {
  id: string;
  productId: string;
  quantity: number;
  product?: {
    id: string;
    sku: string;
    name: string;
    packLabel?: string | null;
    mrp?: string | null;
    currentTradePrice?: string | null;
  } | null;
}

export interface ChemistAddress {
  id: string;
  line1?: string | null;
  addressLine1?: string | null;
  city?: string | null;
}

export interface ChemistCartData {
  id: string;
  shopId: string;
  shop?: {
    addresses?: ChemistAddress[] | null;
  } | null;
  items: ChemistCartItem[];
}

export interface ChemistQuoteData {
  id: string;
  subtotal: string;
  discountTotal: string;
  taxTotal: string;
  roundOff: string;
  grandTotal: string;
  availableCredit?: string | null;
  creditOk: boolean;
  expiresAt: string;
}

export type ChemistPaymentMode = "CREDIT" | "PREPAID" | "PAY_ON_DELIVERY";

export interface ChemistOrderItem {
  id: string;
  orderNumber: string;
  status: string;
  paymentMode: string;
  subtotal?: string;
  discountTotal?: string;
  taxTotal?: string;
  grandTotal: string;
  placedAt: string;
}

export interface ChemistLedgerEntry {
  id: string;
  entryType: string;
  entryDate: string;
  debit: string;
  credit: string;
  balanceAfter: string;
  currency: string;
  referenceType: string;
  referenceId: string;
  narration?: string | null;
}

export interface ChemistLedgerData {
  entries: ChemistLedgerEntry[];
  currentBalance: string;
  reservedAmount: string;
  creditLimit?: string | null;
  availableCredit?: string | null;
  paymentTermsDays?: number | null;
}

export interface ChemistInvoiceLine {
  id: string;
  lineNo: number;
  productId: string;
  batchId?: string | null;
  description: string;
  batchNo?: string | null;
  quantity: number;
  unitPrice: string;
  lineTotal: string;
}

export interface ChemistInvoiceItem {
  id: string;
  invoiceNumber: string;
  invoiceDate: string;
  dueDate?: string | null;
  grandTotal: string;
  balance?: {
    invoiceTotal: string;
    amountPaid: string;
    amountCredited: string;
  } | null;
  lines: ChemistInvoiceLine[];
}

export type ReturnReasonCode =
  | "DAMAGED"
  | "EXPIRED"
  | "WRONG_ITEM"
  | "QUALITY"
  | "SHORT_SHELF_LIFE"
  | "NOT_ORDERED"
  | "OTHER";

export interface SalesReturnRequestItem {
  id: string;
  returnNumber: string;
  invoiceId: string;
  status: string;
  reasonCode: ReturnReasonCode;
  eligibleUntil: string;
  note?: string | null;
  createdAt: string;
  invoice?: { invoiceNumber: string } | null;
  items: Array<{
    id: string;
    requestedQty: number;
    approvedQty?: number | null;
    acceptedQty?: number | null;
  }>;
}

export interface ShopTeamMemberItem {
  id: string;
  shopId: string;
  userId: string;
  memberRole: string;
  status: string;
  createdAt: string;
  user?: {
    id: string;
    displayName: string;
    email?: string | null;
    phone?: string | null;
  } | null;
}

const CHEMIST_PRODUCTS_QUERY = `
  query ChemistProducts($filter: ListFilter, $first: Int) {
    products(filter: $filter, first: $first) {
      nodes {
        id
        sku
        name
        genericName
        packLabel
        unitsPerPack
        mrp
        hsnCode
        currentTradePrice
        available
      }
    }
  }
`;

const CHEMIST_CART_QUERY = `
  query ChemistCart {
    cartItems {
      id
      shopId
      shop {
        addresses {
          id
          line1
          city
        }
      }
      items {
        id
        productId
        quantity
        product {
          id
          sku
          name
          packLabel
          mrp
          currentTradePrice
        }
      }
    }
  }
`;

const SET_CART_ITEM_MUTATION = `
  mutation SetCartItem($productId: ID!, $quantity: Int!) {
    setCartItem(productId: $productId, quantity: $quantity) {
      id
      shopId
      shop {
        addresses {
          id
          line1
          city
        }
      }
      items {
        id
        productId
        quantity
        product {
          id
          sku
          name
          packLabel
          mrp
          currentTradePrice
        }
      }
    }
  }
`;

const QUOTE_ORDER_MUTATION = `
  mutation QuoteOrder($paymentMode: PaymentMode!, $deliveryAddressId: ID) {
    quoteOrder(paymentMode: $paymentMode, deliveryAddressId: $deliveryAddressId) {
      id
      subtotal
      discountTotal
      taxTotal
      roundOff
      grandTotal
      availableCredit
      creditOk
      expiresAt
    }
  }
`;

const CREATE_ORDER_MUTATION = `
  mutation CreateOrder($input: CreateOrderInput!, $idempotencyKey: String!) {
    createOrder(input: $input, idempotencyKey: $idempotencyKey) {
      id
      orderNumber
      status
      grandTotal
    }
  }
`;

const CHEMIST_ORDERS_QUERY = `
  query ChemistOrders($first: Int) {
    orders(first: $first) {
      nodes {
        id
        orderNumber
        status
        paymentMode
        subtotal
        discountTotal
        taxTotal
        grandTotal
        placedAt
      }
    }
  }
`;

const CHEMIST_LEDGER_AND_INVOICES_QUERY = `
  query ChemistLedgerAndInvoices($first: Int) {
    retailerLedger(first: $first) {
      currentBalance
      reservedAmount
      creditLimit
      availableCredit
      paymentTermsDays
      entries {
        id
        entryType
        entryDate
        debit
        credit
        balanceAfter
        currency
        referenceType
        referenceId
        narration
      }
    }
    invoices(first: $first) {
      nodes {
        id
        invoiceNumber
        invoiceDate
        dueDate
        grandTotal
        balance {
          invoiceTotal
          amountPaid
          amountCredited
        }
        lines {
          id
          lineNo
          productId
          batchId
          description
          batchNo
          quantity
          unitPrice
          lineTotal
        }
      }
    }
  }
`;

const CHEMIST_RETURN_REQUESTS_QUERY = `
  query ChemistReturnRequests($first: Int) {
    returnRequests(first: $first) {
      nodes {
        id
        returnNumber
        invoiceId
        status
        reasonCode
        eligibleUntil
        note
        createdAt
        invoice {
          invoiceNumber
        }
        items {
          id
          requestedQty
          approvedQty
          acceptedQty
        }
      }
    }
  }
`;

const CREATE_SALES_RETURN_MUTATION = `
  mutation CreateSalesReturn($input: SalesReturnInput!, $idempotencyKey: String!) {
    createSalesReturn(input: $input, idempotencyKey: $idempotencyKey) {
      id
      returnNumber
      status
    }
  }
`;

const SHOP_TEAM_MEMBERS_QUERY = `
  query ShopTeamMembers {
    shopTeamMembers {
      id
      shopId
      userId
      memberRole
      status
      createdAt
      user {
        id
        displayName
        email
        phone
      }
    }
  }
`;

const INVITE_SHOP_MEMBER_MUTATION = `
  mutation InviteShopMember($input: InviteShopMemberInput!, $idempotencyKey: String!) {
    inviteShopMember(input: $input, idempotencyKey: $idempotencyKey) {
      id
      shopId
      userId
      memberRole
      status
      createdAt
      user {
        id
        displayName
        email
        phone
      }
    }
  }
`;

const REMOVE_SHOP_MEMBER_MUTATION = `
  mutation RemoveShopMember($userId: ID!) {
    removeShopMember(userId: $userId)
  }
`;

export async function fetchChemistCatalogue(
  token: string,
  search?: string,
  first = 50
): Promise<ChemistProductItem[]> {
  const filter = search && search.trim() ? { search: search.trim() } : undefined;
  const data = await graphqlRequest<{ products: { nodes: ChemistProductItem[] } }>(
    CHEMIST_PRODUCTS_QUERY,
    { ...(filter ? { filter } : {}), first },
    { operationName: "ChemistProducts", token }
  );
  return data.products.nodes;
}

export async function fetchChemistCart(token: string): Promise<ChemistCartData> {
  const data = await graphqlRequest<{ cartItems: ChemistCartData }>(
    CHEMIST_CART_QUERY,
    {},
    { operationName: "ChemistCart", token }
  );
  return data.cartItems;
}

export async function setCartItemQty(
  productId: string,
  quantity: number,
  token: string
): Promise<ChemistCartData> {
  const data = await graphqlRequest<{ setCartItem: ChemistCartData }>(
    SET_CART_ITEM_MUTATION,
    { productId, quantity },
    { operationName: "SetCartItem", token }
  );
  return data.setCartItem;
}

export async function quoteChemistOrder(
  paymentMode: ChemistPaymentMode,
  token: string,
  deliveryAddressId?: string
): Promise<ChemistQuoteData> {
  const data = await graphqlRequest<{ quoteOrder: ChemistQuoteData }>(
    QUOTE_ORDER_MUTATION,
    { paymentMode, ...(deliveryAddressId ? { deliveryAddressId } : {}) },
    { operationName: "QuoteOrder", token }
  );
  return data.quoteOrder;
}

export async function placeChemistOrder(
  quoteId: string,
  paymentMode: ChemistPaymentMode,
  deliveryAddressId: string,
  token: string,
  notes?: string
): Promise<{ id: string; orderNumber: string; status: string; grandTotal: string }> {
  const idempotencyKey = `web-ord-${quoteId}-${Date.now()}`;
  const data = await graphqlRequest<{
    createOrder: { id: string; orderNumber: string; status: string; grandTotal: string };
  }>(
    CREATE_ORDER_MUTATION,
    {
      input: {
        quoteId,
        paymentMode,
        deliveryAddressId,
        ...(notes && notes.trim() ? { notes: notes.trim() } : {}),
      },
      idempotencyKey,
    },
    { operationName: "CreateOrder", token }
  );
  return data.createOrder;
}

export async function fetchChemistOrders(token: string, first = 50): Promise<ChemistOrderItem[]> {
  const data = await graphqlRequest<{ orders: { nodes: ChemistOrderItem[] } }>(
    CHEMIST_ORDERS_QUERY,
    { first },
    { operationName: "ChemistOrders", token }
  );
  return data.orders.nodes;
}

export async function fetchChemistLedgerAndInvoices(
  token: string,
  first = 50
): Promise<{ ledger: ChemistLedgerData; invoices: ChemistInvoiceItem[] }> {
  const data = await graphqlRequest<{
    retailerLedger: ChemistLedgerData;
    invoices: { nodes: ChemistInvoiceItem[] };
  }>(
    CHEMIST_LEDGER_AND_INVOICES_QUERY,
    { first },
    { operationName: "ChemistLedgerAndInvoices", token }
  );
  return {
    ledger: data.retailerLedger,
    invoices: data.invoices.nodes,
  };
}

export async function fetchChemistReturnRequests(
  token: string,
  first = 50
): Promise<SalesReturnRequestItem[]> {
  const data = await graphqlRequest<{
    returnRequests: { nodes: SalesReturnRequestItem[] };
  }>(
    CHEMIST_RETURN_REQUESTS_QUERY,
    { first },
    { operationName: "ChemistReturnRequests", token }
  );
  return data.returnRequests.nodes;
}

export async function createChemistSalesReturn(
  input: {
    invoiceId: string;
    reasonCode: ReturnReasonCode;
    note?: string;
    items: Array<{ lineId: string; quantity: number; batchId?: string | null }>;
  },
  token: string
): Promise<{ id: string; returnNumber: string; status: string }> {
  const idempotencyKey = `web-ret-${input.invoiceId}-${Date.now()}`;
  const data = await graphqlRequest<{
    createSalesReturn: { id: string; returnNumber: string; status: string };
  }>(
    CREATE_SALES_RETURN_MUTATION,
    {
      input: {
        invoiceId: input.invoiceId,
        reasonCode: input.reasonCode,
        ...(input.note && input.note.trim() ? { note: input.note.trim() } : {}),
        items: input.items.map((item) => ({
          lineId: item.lineId,
          quantity: item.quantity,
          ...(item.batchId ? { batchId: item.batchId } : {}),
        })),
      },
      idempotencyKey,
    },
    { operationName: "CreateSalesReturn", token }
  );
  return data.createSalesReturn;
}

export async function fetchShopTeamMembers(token: string): Promise<ShopTeamMemberItem[]> {
  const data = await graphqlRequest<{ shopTeamMembers: ShopTeamMemberItem[] }>(
    SHOP_TEAM_MEMBERS_QUERY,
    {},
    { operationName: "ShopTeamMembers", token }
  );
  return data.shopTeamMembers;
}

export async function inviteShopTeamMember(
  input: { displayName: string; phone?: string; email?: string },
  token: string
): Promise<ShopTeamMemberItem> {
  const idempotencyKey = `web-inv-${Date.now()}`;
  const data = await graphqlRequest<{ inviteShopMember: ShopTeamMemberItem }>(
    INVITE_SHOP_MEMBER_MUTATION,
    {
      input: {
        displayName: input.displayName.trim(),
        ...(input.phone && input.phone.trim() ? { phone: input.phone.trim() } : {}),
        ...(input.email && input.email.trim() ? { email: input.email.trim() } : {}),
      },
      idempotencyKey,
    },
    { operationName: "InviteShopMember", token }
  );
  return data.inviteShopMember;
}

export async function removeShopTeamMember(userId: string, token: string): Promise<boolean> {
  const data = await graphqlRequest<{ removeShopMember: boolean }>(
    REMOVE_SHOP_MEMBER_MUTATION,
    { userId },
    { operationName: "RemoveShopMember", token }
  );
  return data.removeShopMember;
}

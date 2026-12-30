import type { RoleCode } from "../../../../packages/contracts/src/index";

declare const process: { env?: Record<string, string | undefined> } | undefined;

const DEFAULT_API_BASE = "http://localhost:8000";

export function getMobileApiBaseUrl(): string {
  const envUrl =
    typeof process !== "undefined" ? process.env?.EXPO_PUBLIC_API_URL : undefined;
  return (envUrl || DEFAULT_API_BASE).replace(/\/+$/, "");
}

export interface MobileAuthSession {
  accessToken: string;
  user: {
    id: string;
    displayName: string;
    roleCode: RoleCode;
  };
}

let currentSession: MobileAuthSession | null = null;

export function setMobileSession(session: MobileAuthSession | null): void {
  currentSession = session;
}

export function getMobileSession(): MobileAuthSession | null {
  return currentSession;
}

export class MobileApiError extends Error {
  readonly code: string;
  constructor(message: string, code = "API_ERROR") {
    super(message);
    this.name = "MobileApiError";
    this.code = code;
  }
}

export async function mobileGraphql<TData>(
  query: string,
  variables?: Record<string, unknown>,
  token?: string
): Promise<TData> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;

  let res: Response;
  try {
    res = await fetch(`${getMobileApiBaseUrl()}/graphql`, {
      method: "POST",
      headers,
      body: JSON.stringify({ query, variables: variables ?? {} }),
    });
  } catch (err) {
    throw new MobileApiError(
      err instanceof Error ? err.message : "Network unavailable. Working offline.",
      "OFFLINE"
    );
  }

  const payload = (await res.json()) as {
    data?: TData | null;
    errors?: Array<{ message: string; extensions?: { code?: string } }>;
  };

  if (!res.ok || (payload.errors && payload.errors.length > 0)) {
    const first = payload.errors?.[0];
    throw new MobileApiError(
      first?.message ?? `Request failed (${res.status})`,
      first?.extensions?.code ?? "GRAPHQL_ERROR"
    );
  }
  if (!payload.data) {
    throw new MobileApiError("Empty response from server.", "EMPTY_DATA");
  }
  return payload.data;
}

export async function mobileLogin(
  identifier: string,
  password: string
): Promise<MobileAuthSession> {
  const data = await mobileGraphql<{ loginWithCredentials: MobileAuthSession }>(
    `mutation MobileLogin($identifier: String!, $password: String!) {
      loginWithCredentials(identifier: $identifier, password: $password, deviceLabel: "expo-mobile") {
        accessToken
        user {
          id
          displayName
          roleCode
        }
      }
    }`,
    { identifier, password }
  );
  setMobileSession(data.loginWithCredentials);
  return data.loginWithCredentials;
}

export interface DeliveryStopItem {
  id: string;
  sequence: number;
  status: string;
  addressSnapshot?: Record<string, unknown> | null;
  order?: {
    orderNumber: string;
    grandTotal: string;
    paymentMode?: string | null;
  } | null;
}

export interface RiderEarningItem {
  id: string;
  tripId?: string | null;
  earningType: string;
  amount: string;
  status: string;
  paidAt?: string | null;
  note?: string | null;
  createdAt: string;
}

export interface RiderDashboardData {
  profile: {
    id: string;
    userId: string;
    vehicleType: string;
    vehicleNumber?: string | null;
    verificationStatus: string;
    isOnDuty: boolean;
  } | null;
  offers: Array<{ id: string; status: string }>;
  currentTrip: {
    id: string;
    tripNumber: string;
    status: string;
    plannedDate: string;
    stops: DeliveryStopItem[];
  } | null;
  earnings?: RiderEarningItem[];
  totalAccrued: string;
  totalPaid: string;
}

export async function fetchRiderDashboard(token: string): Promise<RiderDashboardData> {
  const data = await mobileGraphql<{ riderTripsAndEarnings: RiderDashboardData }>(
    `query RiderDashboard {
      riderTripsAndEarnings {
        profile {
          id
          userId
          vehicleType
          vehicleNumber
          verificationStatus
          isOnDuty
        }
        offers {
          id
          status
        }
        currentTrip {
          id
          tripNumber
          status
          plannedDate
          stops {
            id
            sequence
            status
            addressSnapshot
            order {
              orderNumber
              grandTotal
              paymentMode
            }
          }
        }
        earnings {
          id
          tripId
          earningType
          amount
          status
          paidAt
          note
          createdAt
        }
        totalAccrued
        totalPaid
      }
    }`,
    {},
    token
  );
  return data.riderTripsAndEarnings;
}

export async function respondToOffer(
  offerId: string,
  response: "ACCEPT" | "DECLINE",
  token: string
): Promise<{ id: string; tripNumber: string; status: string }> {
  const data = await mobileGraphql<{
    respondToTripOffer: { id: string; tripNumber: string; status: string };
  }>(
    `mutation RespondToTripOffer($offerId: ID!, $response: OfferResponse!) {
      respondToTripOffer(offerId: $offerId, response: $response) {
        id
        tripNumber
        status
      }
    }`,
    { offerId, response },
    token
  );
  return data.respondToTripOffer;
}

export async function recordTripMilestone(
  tripId: string,
  milestoneType: "TRIP_STARTED" | "ARRIVED" | "TRIP_COMPLETED",
  token: string,
  stopId?: string
): Promise<void> {
  const clientEventId = `${tripId}-${milestoneType}-${Date.now()}`;
  await mobileGraphql<{ recordMilestone: { id: string } }>(
    `mutation RecordMilestone($input: MilestoneInput!) {
      recordMilestone(input: $input) {
        id
      }
    }`,
    {
      input: {
        tripId,
        ...(stopId ? { stopId } : {}),
        milestoneType,
        occurredAt: new Date().toISOString(),
        clientEventId,
      },
    },
    token
  );
}

export async function recordStopVerification(
  input: {
    stopId: string;
    recipientName: string;
    recipientRole: "OWNER" | "STAFF" | "OTHER";
    itemsVerified: boolean;
    discrepancyNote?: string;
  },
  token: string
): Promise<{ id: string }> {
  const data = await mobileGraphql<{ recordDeliveryVerification: { id: string } }>(
    `mutation RecordDeliveryVerification($input: DeliveryVerificationInput!) {
      recordDeliveryVerification(input: $input) {
        id
      }
    }`,
    {
      input: {
        ...input,
        items: [],
      },
    },
    token
  );
  return data.recordDeliveryVerification;
}

export async function submitStopPod(
  input: {
    stopId: string;
    photoFileId: string;
    signatureFileId?: string;
    otpVerified: boolean;
    evidenceSha256: string;
    collectionAmount?: string;
    collectionMethod?: "CASH" | "UPI" | "CHEQUE";
  },
  token: string
): Promise<{ id: string }> {
  const now = Date.now();
  const clientEventId = `${input.stopId}-pod-${now}`;
  const idempotencyKey = `pod-${input.stopId}-${now}`;
  const podInput: Record<string, unknown> = {
    stopId: input.stopId,
    photoFileId: input.photoFileId,
    ...(input.signatureFileId ? { signatureFileId: input.signatureFileId } : {}),
    otpVerified: input.otpVerified,
    deliveredAt: new Date().toISOString(),
    evidenceSha256: input.evidenceSha256,
    clientEventId,
  };
  if (input.collectionAmount && Number(input.collectionAmount) > 0) {
    podInput.collection = {
      amount: input.collectionAmount,
      method: input.collectionMethod ?? "CASH",
      clientEventId: `${input.stopId}-col-${now}`,
    };
  }
  const data = await mobileGraphql<{ submitDeliveryPod: { id: string } }>(
    `mutation SubmitDeliveryPod($input: PodInput!, $idempotencyKey: String!) {
      submitDeliveryPod(input: $input, idempotencyKey: $idempotencyKey) {
        id
      }
    }`,
    { input: podInput, idempotencyKey },
    token
  );
  return data.submitDeliveryPod;
}

export async function markStopFailed(
  stopId: string,
  reason: string,
  token: string
): Promise<void> {
  const clientEventId = `${stopId}-fail-${Date.now()}`;
  await mobileGraphql<{ recordFailedDelivery: { id: string; status: string } }>(
    `mutation RecordFailedDelivery($stopId: ID!, $reason: String!, $clientEventId: ID!) {
      recordFailedDelivery(stopId: $stopId, reason: $reason, clientEventId: $clientEventId) {
        id
        status
      }
    }`,
    { stopId, reason, clientEventId },
    token
  );
}

export async function toggleRiderDuty(onDuty: boolean, token: string): Promise<boolean> {
  const data = await mobileGraphql<{ setRiderDuty: { isOnDuty: boolean } }>(
    `mutation SetRiderDuty($onDuty: Boolean!) {
      setRiderDuty(onDuty: $onDuty) {
        isOnDuty
      }
    }`,
    { onDuty },
    token
  );
  return data.setRiderDuty.isOnDuty;
}

export interface ChemistProductItem {
  id: string;
  sku: string;
  name: string;
  genericName?: string | null;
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
    currentTradePrice?: string | null;
  } | null;
}

export interface ChemistCartData {
  id: string;
  shopId: string;
  shop?: {
    addresses?: Array<{ id: string; addressLine1?: string | null; city?: string | null }> | null;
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

export async function fetchChemistCart(token: string): Promise<ChemistCartData> {
  const data = await mobileGraphql<{ cartItems: ChemistCartData }>(
    `query ChemistCart {
      cartItems {
        id
        shopId
        shop {
          addresses {
            id
            addressLine1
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
            currentTradePrice
          }
        }
      }
    }`,
    {},
    token
  );
  return data.cartItems;
}

export async function setCartItemQty(
  productId: string,
  quantity: number,
  token: string
): Promise<ChemistCartData> {
  const data = await mobileGraphql<{ setCartItem: ChemistCartData }>(
    `mutation SetCartItem($productId: ID!, $quantity: Int!) {
      setCartItem(productId: $productId, quantity: $quantity) {
        id
        shopId
        items {
          id
          productId
          quantity
          product {
            id
            sku
            name
            currentTradePrice
          }
        }
      }
    }`,
    { productId, quantity },
    token
  );
  return data.setCartItem;
}

export async function quoteChemistOrder(
  paymentMode: "CREDIT" | "PREPAID" | "PAY_ON_DELIVERY",
  token: string,
  deliveryAddressId?: string
): Promise<ChemistQuoteData> {
  const data = await mobileGraphql<{ quoteOrder: ChemistQuoteData }>(
    `mutation QuoteOrder($paymentMode: PaymentMode!, $deliveryAddressId: ID) {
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
    }`,
    { paymentMode, ...(deliveryAddressId ? { deliveryAddressId } : {}) },
    token
  );
  return data.quoteOrder;
}

export async function placeChemistOrder(
  quoteId: string,
  paymentMode: "CREDIT" | "PREPAID" | "PAY_ON_DELIVERY",
  deliveryAddressId: string,
  token: string
): Promise<{ id: string; orderNumber: string; status: string; grandTotal: string }> {
  const idempotencyKey = `mob-ord-${quoteId}-${Date.now()}`;
  const data = await mobileGraphql<{
    createOrder: { id: string; orderNumber: string; status: string; grandTotal: string };
  }>(
    `mutation CreateOrder($input: CreateOrderInput!, $idempotencyKey: String!) {
      createOrder(input: $input, idempotencyKey: $idempotencyKey) {
        id
        orderNumber
        status
        grandTotal
      }
    }`,
    { input: { quoteId, paymentMode, deliveryAddressId }, idempotencyKey },
    token
  );
  return data.createOrder;
}

export interface ChemistOrderItem {
  id: string;
  orderNumber: string;
  status: string;
  paymentMode: string;
  grandTotal: string;
  placedAt: string;
}

export async function fetchChemistOrders(token: string): Promise<ChemistOrderItem[]> {
  const data = await mobileGraphql<{ orders: { nodes: ChemistOrderItem[] } }>(
    `query ChemistOrders($first: Int) {
      orders(first: $first) {
        nodes {
          id
          orderNumber
          status
          paymentMode
          grandTotal
          placedAt
        }
      }
    }`,
    { first: 25 },
    token
  );
  return data.orders.nodes;
}

export async function fetchChemistCatalogue(token: string): Promise<ChemistProductItem[]> {
  const data = await mobileGraphql<{ products: { nodes: ChemistProductItem[] } }>(
    `query ChemistProducts($first: Int) {
      products(first: $first) {
        nodes {
          id
          sku
          name
          genericName
          currentTradePrice
          available
        }
      }
    }`,
    { first: 20 },
    token
  );
  return data.products.nodes;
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

export async function fetchChemistLedgerAndInvoices(
  token: string
): Promise<{ ledger: ChemistLedgerData; invoices: ChemistInvoiceItem[] }> {
  const data = await mobileGraphql<{
    retailerLedger: ChemistLedgerData;
    invoices: { nodes: ChemistInvoiceItem[] };
  }>(
    `query ChemistLedgerAndInvoices($first: Int) {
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
    }`,
    { first: 25 },
    token
  );
  return {
    ledger: data.retailerLedger,
    invoices: data.invoices.nodes,
  };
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

export async function fetchChemistReturnRequests(
  token: string
): Promise<SalesReturnRequestItem[]> {
  const data = await mobileGraphql<{
    returnRequests: { nodes: SalesReturnRequestItem[] };
  }>(
    `query ChemistReturnRequests($first: Int) {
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
    }`,
    { first: 25 },
    token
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
  const idempotencyKey = `mob-ret-${input.invoiceId}-${Date.now()}`;
  const data = await mobileGraphql<{
    createSalesReturn: { id: string; returnNumber: string; status: string };
  }>(
    `mutation CreateSalesReturn($input: SalesReturnInput!, $idempotencyKey: String!) {
      createSalesReturn(input: $input, idempotencyKey: $idempotencyKey) {
        id
        returnNumber
        status
      }
    }`,
    {
      input: {
        invoiceId: input.invoiceId,
        reasonCode: input.reasonCode,
        ...(input.note ? { note: input.note } : {}),
        items: input.items.map((item) => ({
          lineId: item.lineId,
          quantity: item.quantity,
          ...(item.batchId ? { batchId: item.batchId } : {}),
        })),
      },
      idempotencyKey,
    },
    token
  );
  return data.createSalesReturn;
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

export async function fetchShopTeamMembers(
  token: string
): Promise<ShopTeamMemberItem[]> {
  const data = await mobileGraphql<{ shopTeamMembers: ShopTeamMemberItem[] }>(
    `query ShopTeamMembers {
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
    }`,
    {},
    token
  );
  return data.shopTeamMembers;
}

export async function inviteShopTeamMember(
  input: { displayName: string; phone?: string; email?: string },
  token: string
): Promise<ShopTeamMemberItem> {
  const idempotencyKey = `mob-inv-${Date.now()}`;
  const data = await mobileGraphql<{ inviteShopMember: ShopTeamMemberItem }>(
    `mutation InviteShopMember($input: InviteShopMemberInput!, $idempotencyKey: String!) {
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
    }`,
    {
      input: {
        displayName: input.displayName,
        ...(input.phone ? { phone: input.phone } : {}),
        ...(input.email ? { email: input.email } : {}),
      },
      idempotencyKey,
    },
    token
  );
  return data.inviteShopMember;
}

export async function removeShopTeamMember(
  userId: string,
  token: string
): Promise<boolean> {
  const data = await mobileGraphql<{ removeShopMember: boolean }>(
    `mutation RemoveShopMember($userId: ID!) {
      removeShopMember(userId: $userId)
    }`,
    { userId },
    token
  );
  return data.removeShopMember;
}

export interface CashHandoverResult {
  id: string;
  declaredAmount: string;
  receivedAmount?: string | null;
  status: string;
  confirmedAt?: string | null;
  note?: string | null;
}

export async function confirmRiderCashHandover(
  input: {
    riderUserId: string;
    collectionIds: string[];
    receivedAmount: string;
    note?: string;
  },
  token: string
): Promise<CashHandoverResult> {
  const idempotencyKey = `mob-handover-${input.riderUserId}-${Date.now()}`;
  const data = await mobileGraphql<{ confirmCashHandover: CashHandoverResult }>(
    `mutation ConfirmCashHandover(
      $riderUserId: ID!
      $collectionIds: [ID!]!
      $receivedAmount: Decimal!
      $note: String
      $idempotencyKey: String!
    ) {
      confirmCashHandover(
        riderUserId: $riderUserId
        collectionIds: $collectionIds
        receivedAmount: $receivedAmount
        note: $note
        idempotencyKey: $idempotencyKey
      ) {
        id
        declaredAmount
        receivedAmount
        status
        confirmedAt
        note
      }
    }`,
    {
      riderUserId: input.riderUserId,
      collectionIds: input.collectionIds,
      receivedAmount: input.receivedAmount,
      ...(input.note ? { note: input.note } : {}),
      idempotencyKey,
    },
    token
  );
  return data.confirmCashHandover;
}

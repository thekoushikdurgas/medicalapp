import { graphqlRequest } from "./api";

export type VehicleType = "BIKE" | "SCOOTER" | "VAN" | "MINI_TRUCK" | "OTHER";
export type RiderVerificationStatus = "DRAFT" | "SUBMITTED" | "VERIFIED" | "REJECTED" | "SUSPENDED";
export type TripStatus =
  | "PLANNED"
  | "OFFERED"
  | "ASSIGNED"
  | "HANDED_OVER"
  | "IN_PROGRESS"
  | "COMPLETED"
  | "CANCELLED";
export type OfferStatus = "OFFERED" | "ACCEPTED" | "DECLINED" | "EXPIRED";
export type OfferResponse = "ACCEPT" | "DECLINE";
export type StopStatus =
  | "PENDING"
  | "ARRIVED"
  | "DELIVERED"
  | "PARTIALLY_DELIVERED"
  | "FAILED"
  | "RETURNED_TO_WAREHOUSE";
export type MilestoneType =
  | "DEPARTED_WAREHOUSE"
  | "TRIP_STARTED"
  | "ARRIVED"
  | "VERIFICATION_STARTED"
  | "DELIVERED"
  | "FAILED"
  | "TRIP_COMPLETED";
export type RecipientRole = "OWNER" | "STAFF" | "OTHER";
export type CollectionMethod = "CASH" | "UPI" | "CHEQUE";
export type EarningType = "TRIP_FEE" | "BONUS" | "DEDUCTION";
export type EarningStatus = "ACCRUED" | "PAID";
export type HandoverStatus = "PENDING" | "CONFIRMED" | "SHORT";

export interface RiderProfileItem {
  id: string;
  userId: string;
  homeWarehouseId?: string | null;
  vehicleType: VehicleType;
  vehicleNumber?: string | null;
  drivingLicenceNo?: string | null;
  verificationStatus: RiderVerificationStatus;
  isOnDuty: boolean;
  dutyChangedAt?: string | null;
  decisionReason?: string | null;
  homeWarehouse?: {
    id: string;
    code: string;
    name: string;
  } | null;
}

export interface DeliveryStopItemLine {
  id: string;
  stopId: string;
  orderItemId: string;
  batchId: string;
  qtyDispatched: number;
  qtyDelivered: number;
  qtyRejected: number;
  rejectReason?: string | null;
  orderItem?: {
    id: string;
    productId: string;
    orderedQty: number;
    lineTotal: string;
    product?: {
      id: string;
      sku: string;
      name: string;
    } | null;
  } | null;
  batch?: {
    id: string;
    batchNo: string;
    expiryDate: string;
  } | null;
}

export interface DeliveryStopNode {
  id: string;
  tripId: string;
  orderId: string;
  invoiceId?: string | null;
  challanId?: string | null;
  sequence: number;
  status: StopStatus;
  addressSnapshot: Record<string, unknown>;
  eta?: string | null;
  arrivedAt?: string | null;
  completedAt?: string | null;
  failureReason?: string | null;
  order?: {
    id: string;
    orderNumber: string;
    status: string;
    paymentMode: string;
    grandTotal: string;
    shopId: string;
  } | null;
  items: DeliveryStopItemLine[];
}

export interface DeliveryTripNode {
  id: string;
  tripNumber: string;
  warehouseId: string;
  riderUserId?: string | null;
  status: TripStatus;
  plannedDate: string;
  vehicleNumber?: string | null;
  handoverConfirmedAt?: string | null;
  riderAcknowledgedAt?: string | null;
  startedAt?: string | null;
  completedAt?: string | null;
  warehouse?: {
    id: string;
    code: string;
    name: string;
  } | null;
  stops: DeliveryStopNode[];
}

export interface TripOfferNode {
  id: string;
  tripId: string;
  riderUserId: string;
  status: OfferStatus;
  offeredAt: string;
  expiresAt: string;
  respondedAt?: string | null;
  trip?: DeliveryTripNode | null;
}

export interface RiderEarningNode {
  id: string;
  riderUserId: string;
  tripId?: string | null;
  earningType: EarningType;
  amount: string;
  status: EarningStatus;
  paidAt?: string | null;
  note?: string | null;
  createdAt: string;
  trip?: {
    id: string;
    tripNumber: string;
    plannedDate: string;
  } | null;
}

export interface RiderDashboardData {
  profile?: RiderProfileItem | null;
  offers: TripOfferNode[];
  currentTrip?: DeliveryTripNode | null;
  earnings: RiderEarningNode[];
  totalAccrued: string;
  totalPaid: string;
}

export interface DeliveryMilestoneResult {
  id: string;
  tripId: string;
  stopId?: string | null;
  milestoneType: MilestoneType;
  latitude?: string | null;
  longitude?: string | null;
  occurredAt: string;
  clientEventId: string;
  createdAt: string;
}

export interface DeliveryVerificationResult {
  id: string;
  stopId: string;
  recipientName: string;
  recipientRole: RecipientRole;
  itemsVerified: boolean;
  discrepancyNote?: string | null;
  otpVerifiedAt?: string | null;
  createdAt: string;
}

export interface ProofOfDeliveryResult {
  id: string;
  stopId: string;
  signatureFileId?: string | null;
  photoFileId: string;
  otpVerified: boolean;
  deliveredAt: string;
  latitude?: string | null;
  longitude?: string | null;
  evidenceSha256: string;
  clientEventId: string;
  createdAt: string;
}

export interface CashHandoverResult {
  id: string;
  warehouseId: string;
  riderUserId: string;
  declaredAmount: string;
  receivedAmount?: string | null;
  status: HandoverStatus;
  confirmedBy?: string | null;
  confirmedAt?: string | null;
  note?: string | null;
  createdAt: string;
}

const STOP_FIELDS = `
  id
  tripId
  orderId
  invoiceId
  challanId
  sequence
  status
  addressSnapshot
  eta
  arrivedAt
  completedAt
  failureReason
  order {
    id
    orderNumber
    status
    paymentMode
    grandTotal
    shopId
  }
  items {
    id
    stopId
    orderItemId
    batchId
    qtyDispatched
    qtyDelivered
    qtyRejected
    rejectReason
    orderItem {
      id
      productId
      orderedQty
      lineTotal
      product {
        id
        sku
        name
      }
    }
    batch {
      id
      batchNo
      expiryDate
    }
  }
`;

const TRIP_FIELDS = `
  id
  tripNumber
  warehouseId
  riderUserId
  status
  plannedDate
  vehicleNumber
  handoverConfirmedAt
  riderAcknowledgedAt
  startedAt
  completedAt
  warehouse {
    id
    code
    name
  }
  stops {
    ${STOP_FIELDS}
  }
`;

const RIDER_TRIPS_AND_EARNINGS_QUERY = `
  query RiderTripsAndEarnings($dateFrom: Date, $dateTo: Date) {
    riderTripsAndEarnings(dateFrom: $dateFrom, dateTo: $dateTo) {
      profile {
        id
        userId
        homeWarehouseId
        vehicleType
        vehicleNumber
        drivingLicenceNo
        verificationStatus
        isOnDuty
        dutyChangedAt
        decisionReason
        homeWarehouse {
          id
          code
          name
        }
      }
      offers {
        id
        tripId
        riderUserId
        status
        offeredAt
        expiresAt
        respondedAt
        trip {
          ${TRIP_FIELDS}
        }
      }
      currentTrip {
        ${TRIP_FIELDS}
      }
      earnings {
        id
        riderUserId
        tripId
        earningType
        amount
        status
        paidAt
        note
        createdAt
        trip {
          id
          tripNumber
          plannedDate
        }
      }
      totalAccrued
      totalPaid
    }
  }
`;

const DELIVERY_TRIPS_QUERY = `
  query DeliveryTrips($first: Int) {
    deliveryTrips(first: $first) {
      totalCount
      nodes {
        ${TRIP_FIELDS}
      }
    }
  }
`;

const SET_RIDER_DUTY_MUTATION = `
  mutation SetRiderDuty($onDuty: Boolean!) {
    setRiderDuty(onDuty: $onDuty) {
      id
      userId
      verificationStatus
      isOnDuty
      dutyChangedAt
    }
  }
`;

const RESPOND_TO_TRIP_OFFER_MUTATION = `
  mutation RespondToTripOffer($offerId: ID!, $response: OfferResponse!) {
    respondToTripOffer(offerId: $offerId, response: $response) {
      ${TRIP_FIELDS}
    }
  }
`;

const ACKNOWLEDGE_HANDOVER_MUTATION = `
  mutation AcknowledgeHandover($tripId: ID!) {
    acknowledgeHandover(tripId: $tripId) {
      ${TRIP_FIELDS}
    }
  }
`;

const RECORD_MILESTONE_MUTATION = `
  mutation RecordMilestone($input: MilestoneInput!) {
    recordMilestone(input: $input) {
      id
      tripId
      stopId
      milestoneType
      latitude
      longitude
      occurredAt
      clientEventId
      createdAt
    }
  }
`;

const RECORD_FAILED_DELIVERY_MUTATION = `
  mutation RecordFailedDelivery($stopId: ID!, $reason: String!, $clientEventId: ID!) {
    recordFailedDelivery(stopId: $stopId, reason: $reason, clientEventId: $clientEventId) {
      id
      tripId
      orderId
      sequence
      status
      failureReason
      completedAt
    }
  }
`;

const RECORD_DELIVERY_VERIFICATION_MUTATION = `
  mutation RecordDeliveryVerification($input: DeliveryVerificationInput!) {
    recordDeliveryVerification(input: $input) {
      id
      stopId
      recipientName
      recipientRole
      itemsVerified
      discrepancyNote
      otpVerifiedAt
      createdAt
    }
  }
`;

const SUBMIT_DELIVERY_POD_MUTATION = `
  mutation SubmitDeliveryPod($input: PodInput!, $idempotencyKey: String!) {
    submitDeliveryPod(input: $input, idempotencyKey: $idempotencyKey) {
      id
      stopId
      signatureFileId
      photoFileId
      otpVerified
      deliveredAt
      latitude
      longitude
      evidenceSha256
      clientEventId
      createdAt
    }
  }
`;

const CONFIRM_CASH_HANDOVER_MUTATION = `
  mutation ConfirmCashHandover(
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
      warehouseId
      riderUserId
      declaredAmount
      receivedAmount
      status
      confirmedBy
      confirmedAt
      note
      createdAt
    }
  }
`;

export function generateClientId(prefix = "dlv"): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  const ts = Date.now().toString(16);
  const rand = Math.random().toString(16).slice(2, 10);
  return `${prefix}-${ts}-${rand}`;
}

export async function fetchRiderDashboard(
  token: string,
  options: { dateFrom?: string; dateTo?: string; signal?: AbortSignal } = {}
): Promise<RiderDashboardData> {
  const data = await graphqlRequest<{ riderTripsAndEarnings: RiderDashboardData }>(
    RIDER_TRIPS_AND_EARNINGS_QUERY,
    {
      ...(options.dateFrom ? { dateFrom: options.dateFrom } : {}),
      ...(options.dateTo ? { dateTo: options.dateTo } : {}),
    },
    { operationName: "RiderTripsAndEarnings", token, signal: options.signal }
  );
  return data.riderTripsAndEarnings;
}

export async function fetchDeliveryTrips(
  token: string,
  first = 20,
  signal?: AbortSignal
): Promise<{ totalCount: number; nodes: DeliveryTripNode[] }> {
  const data = await graphqlRequest<{
    deliveryTrips: { totalCount?: number | null; nodes: DeliveryTripNode[] };
  }>(
    DELIVERY_TRIPS_QUERY,
    { first },
    { operationName: "DeliveryTrips", token, signal }
  );
  return {
    totalCount: data.deliveryTrips.totalCount ?? data.deliveryTrips.nodes.length,
    nodes: data.deliveryTrips.nodes,
  };
}

export async function setRiderDuty(onDuty: boolean, token: string): Promise<RiderProfileItem> {
  const data = await graphqlRequest<{ setRiderDuty: RiderProfileItem }>(
    SET_RIDER_DUTY_MUTATION,
    { onDuty },
    { operationName: "SetRiderDuty", token }
  );
  return data.setRiderDuty;
}

export async function respondToTripOffer(
  offerId: string,
  response: OfferResponse,
  token: string
): Promise<DeliveryTripNode> {
  const data = await graphqlRequest<{ respondToTripOffer: DeliveryTripNode }>(
    RESPOND_TO_TRIP_OFFER_MUTATION,
    { offerId, response },
    { operationName: "RespondToTripOffer", token }
  );
  return data.respondToTripOffer;
}

export async function acknowledgeHandover(tripId: string, token: string): Promise<DeliveryTripNode> {
  const data = await graphqlRequest<{ acknowledgeHandover: DeliveryTripNode }>(
    ACKNOWLEDGE_HANDOVER_MUTATION,
    { tripId },
    { operationName: "AcknowledgeHandover", token }
  );
  return data.acknowledgeHandover;
}

export interface RecordMilestoneInput {
  tripId: string;
  stopId: string;
  milestoneType: MilestoneType;
  latitude?: string | null;
  longitude?: string | null;
  occurredAt: string;
  clientEventId: string;
}

export async function recordMilestone(
  input: RecordMilestoneInput,
  token: string
): Promise<DeliveryMilestoneResult> {
  const data = await graphqlRequest<{ recordMilestone: DeliveryMilestoneResult }>(
    RECORD_MILESTONE_MUTATION,
    { input },
    { operationName: "RecordMilestone", token }
  );
  return data.recordMilestone;
}

export async function recordFailedDelivery(
  stopId: string,
  reason: string,
  clientEventId: string,
  token: string
): Promise<DeliveryStopNode> {
  const data = await graphqlRequest<{ recordFailedDelivery: DeliveryStopNode }>(
    RECORD_FAILED_DELIVERY_MUTATION,
    { stopId, reason, clientEventId },
    { operationName: "RecordFailedDelivery", token }
  );
  return data.recordFailedDelivery;
}

export interface VerifiedItemPayload {
  orderItemId: string;
  batchId: string;
  qtyDelivered: number;
  qtyRejected: number;
  rejectReason?: string | null;
}

export interface RecordDeliveryVerificationInput {
  stopId: string;
  recipientName: string;
  recipientRole: RecipientRole;
  itemsVerified: boolean;
  discrepancyNote?: string | null;
  otpChallengeId?: string | null;
  otpCode?: string | null;
  items: VerifiedItemPayload[];
}

export async function recordDeliveryVerification(
  input: RecordDeliveryVerificationInput,
  token: string
): Promise<DeliveryVerificationResult> {
  const data = await graphqlRequest<{ recordDeliveryVerification: DeliveryVerificationResult }>(
    RECORD_DELIVERY_VERIFICATION_MUTATION,
    { input },
    { operationName: "RecordDeliveryVerification", token }
  );
  return data.recordDeliveryVerification;
}

export interface SubmitDeliveryPodInput {
  stopId: string;
  signatureFileId?: string | null;
  photoFileId: string;
  otpVerified: boolean;
  deliveredAt: string;
  latitude?: string | null;
  longitude?: string | null;
  evidenceSha256: string;
  clientEventId: string;
  collection?: {
    amount: string;
    method: CollectionMethod;
    clientEventId: string;
  } | null;
}

export async function submitDeliveryPod(
  input: SubmitDeliveryPodInput,
  token: string,
  idempotencyKey = generateClientId("pod-idem")
): Promise<ProofOfDeliveryResult> {
  const data = await graphqlRequest<{ submitDeliveryPod: ProofOfDeliveryResult }>(
    SUBMIT_DELIVERY_POD_MUTATION,
    { input, idempotencyKey },
    { operationName: "SubmitDeliveryPod", token }
  );
  return data.submitDeliveryPod;
}

export interface ConfirmCashHandoverInput {
  riderUserId: string;
  collectionIds: string[];
  receivedAmount: string;
  note?: string | null;
}

export async function confirmCashHandover(
  input: ConfirmCashHandoverInput,
  token: string,
  idempotencyKey = generateClientId("handover-idem")
): Promise<CashHandoverResult> {
  const data = await graphqlRequest<{ confirmCashHandover: CashHandoverResult }>(
    CONFIRM_CASH_HANDOVER_MUTATION,
    {
      riderUserId: input.riderUserId,
      collectionIds: input.collectionIds,
      receivedAmount: input.receivedAmount,
      note: input.note ?? null,
      idempotencyKey,
    },
    { operationName: "ConfirmCashHandover", token }
  );
  return data.confirmCashHandover;
}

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

export function formatStopAddress(snapshot: Record<string, unknown> | null | undefined): string {
  if (!snapshot) return "Address snapshot unavailable";
  const parts = [
    snapshot.shopName ?? snapshot.recipientName ?? snapshot.label,
    snapshot.addressLine1 ?? snapshot.line1,
    snapshot.addressLine2 ?? snapshot.line2,
    snapshot.city,
    snapshot.stateCode ?? snapshot.state,
    snapshot.pincode,
  ]
    .filter((v): v is string => typeof v === "string" && v.trim().length > 0);
  return parts.length > 0 ? parts.join(", ") : "Address snapshot unavailable";
}

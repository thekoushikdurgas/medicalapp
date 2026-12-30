import { graphqlRequest } from "./api";
import type { KycStatus, RoleCode, UserStatus } from "../../../packages/contracts/src/index";

export interface RetailerItem {
  id: string;
  code: string;
  legalName: string;
  tradeName?: string | null;
  kycStatus: KycStatus;
  status: string;
  gstin?: string | null;
  phone?: string | null;
  tradeHold: boolean;
}

export interface AdminUserItem {
  id: string;
  displayName: string;
  email?: string | null;
  phone?: string | null;
  status: UserStatus;
  roleCode: RoleCode;
  lastLoginAt?: string | null;
}

export interface RiderProfileItem {
  id: string;
  userId: string;
  vehicleType: string;
  vehicleNumber?: string | null;
  verificationStatus: string;
  isOnDuty: boolean;
  user?: {
    displayName: string;
    phone?: string | null;
  } | null;
}

const RETAILERS_QUERY = `
  query RetailersList($first: Int) {
    retailers(first: $first) {
      totalCount
      nodes {
        id
        code
        legalName
        tradeName
        kycStatus
        status
        gstin
        phone
        tradeHold
      }
    }
  }
`;

const USERS_QUERY = `
  query UsersList($first: Int, $search: String) {
    users(filter: { search: $search }, first: $first) {
      totalCount
      nodes {
        id
        displayName
        email
        phone
        status
        role {
          code
        }
        lastLoginAt
      }
    }
  }
`;

const RIDER_PROFILES_QUERY = `
  query RiderProfilesList($first: Int) {
    riderProfiles(first: $first) {
      totalCount
      nodes {
        id
        userId
        vehicleType
        vehicleNumber
        verificationStatus
        isOnDuty
        user {
          displayName
          phone
        }
      }
    }
  }
`;

const CREATE_USER_MUTATION = `
  mutation CreateUser($input: CreateUserInput!, $idempotencyKey: String!) {
    createUser(input: $input, idempotencyKey: $idempotencyKey) {
      id
      displayName
      email
      phone
      status
      role {
        code
      }
    }
  }
`;

const DEACTIVATE_USER_MUTATION = `
  mutation DeactivateUser($id: ID!, $reason: String!) {
    deactivateUser(id: $id, reason: $reason) {
      id
      status
    }
  }
`;

const REVIEW_RIDER_MUTATION = `
  mutation ReviewRiderVerification($riderProfileId: ID!, $decision: ReviewDecision!, $reason: String) {
    reviewRiderVerification(riderProfileId: $riderProfileId, decision: $decision, reason: $reason) {
      id
      verificationStatus
    }
  }
`;

export interface CreateUserInput {
  displayName: string;
  email?: string | null;
  phone?: string | null;
  roleCode: RoleCode;
}

type RawAdminUserItem = Omit<AdminUserItem, "roleCode"> & {
  roleCode?: RoleCode;
  role?: { code: RoleCode } | null;
};

function normalizeAdminUser(raw: RawAdminUserItem): AdminUserItem {
  return {
    id: raw.id,
    displayName: raw.displayName,
    email: raw.email,
    phone: raw.phone,
    status: raw.status,
    roleCode: raw.roleCode ?? raw.role?.code ?? "SHOPKEEPER",
    lastLoginAt: raw.lastLoginAt,
  };
}

export async function createStaffUser(
  input: CreateUserInput,
  token: string
): Promise<AdminUserItem> {
  const idempotencyKey =
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `user-${Date.now()}`;
  const data = await graphqlRequest<{ createUser: RawAdminUserItem }>(
    CREATE_USER_MUTATION,
    { input, idempotencyKey },
    { operationName: "CreateUser", token }
  );
  return normalizeAdminUser(data.createUser);
}

export async function deactivateStaffUser(
  id: string,
  reason: string,
  token: string
): Promise<{ id: string; status: UserStatus }> {
  const data = await graphqlRequest<{ deactivateUser: { id: string; status: UserStatus } }>(
    DEACTIVATE_USER_MUTATION,
    { id, reason },
    { operationName: "DeactivateUser", token }
  );
  return data.deactivateUser;
}

export async function reviewRiderVerification(
  riderProfileId: string,
  decision: "APPROVE" | "REJECT",
  reason: string | null,
  token: string
): Promise<{ id: string; verificationStatus: string }> {
  const data = await graphqlRequest<{
    reviewRiderVerification: { id: string; verificationStatus: string };
  }>(
    REVIEW_RIDER_MUTATION,
    { riderProfileId, decision, reason },
    { operationName: "ReviewRiderVerification", token }
  );
  return data.reviewRiderVerification;
}

export interface GstSummaryRow {
  hsnCode: string;
  lineCount: number;
  taxableValue: string;
  cgstAmount: string;
  sgstAmount: string;
  igstAmount: string;
  totalTax: string;
}

export interface GstSummaryReport {
  rows: GstSummaryRow[];
  generatedAt: string;
  truncated: boolean;
}

const GST_SUMMARY_QUERY = `
  query GstSummaryReport($dateFrom: Date!, $dateTo: Date!, $warehouseId: ID) {
    gstSummaryReport(dateFrom: $dateFrom, dateTo: $dateTo, warehouseId: $warehouseId) {
      rows
      generatedAt
      truncated
    }
  }
`;

export async function fetchGstSummaryReport(
  dateFrom: string,
  dateTo: string,
  warehouseId: string | null,
  token: string
): Promise<GstSummaryReport> {
  const data = await graphqlRequest<{ gstSummaryReport: GstSummaryReport }>(
    GST_SUMMARY_QUERY,
    { dateFrom, dateTo, ...(warehouseId ? { warehouseId } : {}) },
    { operationName: "GstSummaryReport", token }
  );
  return data.gstSummaryReport;
}

export interface AuditLogItem {
  id: string;
  actorRole?: string | null;
  action: string;
  entityType: string;
  outcome: string;
  reason?: string | null;
  createdAt: string;
}

export interface SystemHealthData {
  components: Array<{ name: string; ok: boolean; detail?: string | null; checkedAt: string }>;
  recentJobs: Array<{ id: string; jobName: string; status: string; startedAt: string }>;
  outboxPending: number;
  outboxOldestAgeSeconds?: number | null;
  securityEvents24h: Record<string, number>;
}

const AUDIT_LOGS_QUERY = `
  query AuditLogs($search: String, $first: Int) {
    auditLogs(filter: { search: $search }, first: $first) {
      nodes {
        id
        actorRole
        action
        entityType
        outcome
        reason
        createdAt
      }
    }
  }
`;

const SYSTEM_HEALTH_QUERY = `
  query SystemHealth {
    systemHealth {
      components {
        name
        ok
        detail
        checkedAt
      }
      recentJobs {
        id
        jobName
        status
        startedAt
      }
      outboxPending
      outboxOldestAgeSeconds
      securityEvents24h
    }
  }
`;

export async function fetchAuditLogs(search: string, token: string): Promise<AuditLogItem[]> {
  const data = await graphqlRequest<{ auditLogs: { nodes: AuditLogItem[] } }>(
    AUDIT_LOGS_QUERY,
    { search: search.trim() ? search.trim() : null, first: 30 },
    { operationName: "AuditLogs", token }
  );
  return data.auditLogs.nodes;
}

export async function fetchSystemHealth(token: string): Promise<SystemHealthData> {
  const data = await graphqlRequest<{ systemHealth: SystemHealthData }>(
    SYSTEM_HEALTH_QUERY,
    {},
    { operationName: "SystemHealth", token }
  );
  return data.systemHealth;
}

export interface CreditApplicationItem {
  id: string;
  shopId: string;
  requestedLimit: string;
  requestedTermsDays: number;
  status: string;
  approvedLimit?: string | null;
  approvedTermsDays?: number | null;
  createdAt: string;
}

const CREDIT_APPS_QUERY = `
  query CreditApplicationsList($first: Int) {
    creditApplications(first: $first) {
      nodes {
        id
        shopId
        requestedLimit
        requestedTermsDays
        status
        approvedLimit
        approvedTermsDays
        createdAt
      }
    }
  }
`;

const REVIEW_CREDIT_APP_MUTATION = `
  mutation ReviewCreditApplication(
    $applicationId: ID!
    $decision: ReviewDecision!
    $approvedLimit: Decimal
    $approvedTermsDays: Int
    $note: String
  ) {
    reviewCreditApplication(
      applicationId: $applicationId
      decision: $decision
      approvedLimit: $approvedLimit
      approvedTermsDays: $approvedTermsDays
      note: $note
    ) {
      id
      status
      approvedLimit
    }
  }
`;

const UPDATE_CREDIT_LIMIT_MUTATION = `
  mutation UpdateRetailerCreditLimit(
    $shopId: ID!
    $creditLimit: Decimal!
    $paymentTermsDays: Int!
    $reason: String!
    $idempotencyKey: String!
  ) {
    updateRetailerCreditLimit(
      shopId: $shopId
      creditLimit: $creditLimit
      paymentTermsDays: $paymentTermsDays
      reason: $reason
      idempotencyKey: $idempotencyKey
    ) {
      id
      creditLimit
      paymentTermsDays
    }
  }
`;

export async function fetchCreditApplications(token: string): Promise<CreditApplicationItem[]> {
  const data = await graphqlRequest<{
    creditApplications: { nodes: CreditApplicationItem[] };
  }>(CREDIT_APPS_QUERY, { first: 25 }, { operationName: "CreditApplicationsList", token });
  return data.creditApplications.nodes;
}

export async function reviewCreditApp(
  applicationId: string,
  decision: "APPROVE" | "REJECT",
  approvedLimit: string | null,
  approvedTermsDays: number | null,
  note: string | null,
  token: string
): Promise<{ id: string; status: string }> {
  const data = await graphqlRequest<{
    reviewCreditApplication: { id: string; status: string };
  }>(
    REVIEW_CREDIT_APP_MUTATION,
    { applicationId, decision, approvedLimit, approvedTermsDays, note },
    { operationName: "ReviewCreditApplication", token }
  );
  return data.reviewCreditApplication;
}

export async function updateRetailerCredit(
  shopId: string,
  creditLimit: string,
  paymentTermsDays: number,
  reason: string,
  token: string
): Promise<{ id: string; creditLimit: string; paymentTermsDays: number }> {
  const idempotencyKey =
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `crd-${Date.now()}`;
  const data = await graphqlRequest<{
    updateRetailerCreditLimit: { id: string; creditLimit: string; paymentTermsDays: number };
  }>(
    UPDATE_CREDIT_LIMIT_MUTATION,
    { shopId, creditLimit, paymentTermsDays, reason, idempotencyKey },
    { operationName: "UpdateRetailerCreditLimit", token }
  );
  return data.updateRetailerCreditLimit;
}

export async function fetchRetailers(
  token: string
): Promise<{ totalCount: number; nodes: RetailerItem[] }> {
  const data = await graphqlRequest<{
    retailers: { totalCount?: number | null; nodes: RetailerItem[] };
  }>(RETAILERS_QUERY, { first: 20 }, { operationName: "RetailersList", token });
  return {
    totalCount: data.retailers.totalCount ?? data.retailers.nodes.length,
    nodes: data.retailers.nodes,
  };
}

export async function fetchUsers(
  token: string,
  options?: { search?: string; first?: number }
): Promise<{ totalCount: number; nodes: AdminUserItem[] }> {
  const search = options?.search?.trim() || null;
  const first = options?.first ?? 50;
  const data = await graphqlRequest<{
    users: { totalCount?: number | null; nodes: RawAdminUserItem[] };
  }>(USERS_QUERY, { first, search }, { operationName: "UsersList", token });
  return {
    totalCount: data.users.totalCount ?? data.users.nodes.length,
    nodes: data.users.nodes.map(normalizeAdminUser),
  };
}

export async function fetchRiderProfiles(
  token: string
): Promise<{ totalCount: number; nodes: RiderProfileItem[] }> {
  const data = await graphqlRequest<{
    riderProfiles: { totalCount?: number | null; nodes: RiderProfileItem[] };
  }>(RIDER_PROFILES_QUERY, { first: 20 }, { operationName: "RiderProfilesList", token });
  return {
    totalCount: data.riderProfiles.totalCount ?? data.riderProfiles.nodes.length,
    nodes: data.riderProfiles.nodes,
  };
}

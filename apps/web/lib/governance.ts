import type { ActiveStatus, OrderStatus, RoleCode } from "../../../packages/contracts/src/index";
import { graphqlRequest } from "./api";

export interface OrganizationItem {
  id: string;
  legalName: string;
  tradeName?: string | null;
  pan?: string | null;
  drugLicenceNo?: string | null;
  email?: string | null;
  phone?: string | null;
  website?: string | null;
  addressLine1?: string | null;
  addressLine2?: string | null;
  city?: string | null;
  stateCode?: string | null;
  pincode?: string | null;
  version: number;
}

export interface OrganizationInput {
  expectedVersion?: number | null;
  legalName: string;
  tradeName?: string | null;
  pan?: string | null;
  drugLicenceNo?: string | null;
  email?: string | null;
  phone?: string | null;
  website?: string | null;
  addressLine1?: string | null;
  addressLine2?: string | null;
  city?: string | null;
  stateCode?: string | null;
  pincode?: string | null;
}

export interface BranchItem {
  id: string;
  organizationId: string;
  code: string;
  name: string;
  status: ActiveStatus;
  phone?: string | null;
  addressLine1?: string | null;
  city?: string | null;
  stateCode?: string | null;
  pincode?: string | null;
  version: number;
}

export interface BranchInput {
  id?: string | null;
  expectedVersion?: number | null;
  code: string;
  name: string;
  status?: ActiveStatus | null;
  phone?: string | null;
  addressLine1?: string | null;
  city?: string | null;
  stateCode?: string | null;
  pincode?: string | null;
}

export interface TaxRateInput {
  id?: string | null;
  code: string;
  name: string;
  rate: string;
  effectiveFrom: string;
  effectiveTo?: string | null;
}

export interface SettingInput {
  key: string;
  value: unknown;
  expectedVersion?: number | null;
}

export interface SettingsPayloadResult {
  taxRates: Array<{
    id: string;
    code: string;
    name: string;
    rate: string;
    effectiveFrom: string;
    effectiveTo?: string | null;
    version: number;
  }>;
  settings: Array<{
    id: string;
    key: string;
    value: unknown;
    valueType: string;
    description?: string | null;
    isPublic: boolean;
    version: number;
  }>;
}

export type ScopeRule = "ALL" | "ASSIGNED_SCOPE" | "OWN_SHOP" | "SELF" | "ASSIGNED_ONLY" | "PUBLIC_SUBSET";

export interface RoleWithPermissionsItem {
  role: {
    id: string;
    code: RoleCode;
    name: string;
    description?: string | null;
  };
  permissions: Array<{
    permission: {
      id: string;
      code: string;
      capabilityId: string;
      access: string;
      description?: string | null;
    };
    scopeRule: ScopeRule;
  }>;
  groups: Array<{
    id: string;
    code: string;
    name: string;
    description?: string | null;
  }>;
}

export interface DeliveryMonitorResult {
  activeTrips: Array<{
    id: string;
    tripNumber: string;
    status: string;
    plannedDate: string;
    vehicleNumber?: string | null;
    riderUser?: { displayName: string; phone?: string | null } | null;
    stops: Array<{ id: string; orderId: string; status: string }>;
  }>;
  lateStops: Array<{
    id: string;
    orderId: string;
    status: string;
    eta?: string | null;
  }>;
  failedStops: Array<{
    id: string;
    orderId: string;
    status: string;
    failureReason?: string | null;
  }>;
  counts: Record<string, unknown>;
}

export interface OrderListItem {
  id: string;
  orderNumber: string;
  status: OrderStatus;
  paymentMode: string;
  grandTotal: string;
  placedAt: string;
  warehouseId: string;
  shop?: { id: string; legalName: string; code: string } | null;
}

export type DashboardKind = "OPERATIONS" | "FINANCE" | "INVENTORY" | "DELIVERY" | "RETAIL";

export interface DashboardMetricsResult {
  kind: DashboardKind;
  generatedAt: string;
  tiles: Array<{
    key: string;
    label: string;
    value: string;
    unit?: string | null;
    trend?: string | null;
  }>;
  series: Array<{
    key: string;
    label: string;
    points: Array<{ x: string; y: string }>;
  }>;
}

export interface ReportTableResult {
  columns: Array<{ key: string; label: string; type: string }>;
  rows: Array<Record<string, unknown>>;
  generatedAt: string;
  truncated: boolean;
}

const ORG_PROFILE_QUERY = `
  query OrganizationProfile {
    organizationProfile {
      id
      legalName
      tradeName
      pan
      drugLicenceNo
      email
      phone
      website
      addressLine1
      addressLine2
      city
      stateCode
      pincode
      version
    }
  }
`;

const UPSERT_ORG_MUTATION = `
  mutation UpsertOrganization($input: OrganizationInput!) {
    upsertOrganization(input: $input) {
      id
      legalName
      tradeName
      pan
      drugLicenceNo
      email
      phone
      website
      addressLine1
      addressLine2
      city
      stateCode
      pincode
      version
    }
  }
`;

const BRANCHES_QUERY = `
  query BranchesList($first: Int) {
    branches(first: $first) {
      nodes {
        id
        organizationId
        code
        name
        status
        phone
        addressLine1
        city
        stateCode
        pincode
        version
      }
    }
  }
`;

const UPSERT_BRANCH_MUTATION = `
  mutation UpsertBranch($input: BranchInput!) {
    upsertBranch(input: $input) {
      id
      organizationId
      code
      name
      status
      phone
      addressLine1
      city
      stateCode
      pincode
      version
    }
  }
`;

const UPDATE_TAX_SETTINGS_MUTATION = `
  mutation UpdateTaxAndSystemSettings($input: SettingsUpdateInput!, $idempotencyKey: String!) {
    updateTaxAndSystemSettings(input: $input, idempotencyKey: $idempotencyKey) {
      taxRates {
        id
        code
        name
        rate
        effectiveFrom
        effectiveTo
        version
      }
      settings {
        id
        key
        value
        valueType
        description
        isPublic
        version
      }
    }
  }
`;

const ROLES_WITH_PERMISSIONS_QUERY = `
  query RolesWithPermissions {
    rolesWithPermissions {
      role {
        id
        code
        name
        description
      }
      permissions {
        permission {
          id
          code
          capabilityId
          access
          description
        }
        scopeRule
      }
      groups {
        id
        code
        name
        description
      }
    }
  }
`;

const UPDATE_ROLE_PERMISSIONS_MUTATION = `
  mutation UpdateRolePermissions($roleId: ID!, $grants: [PermissionGrantInput!]!, $reason: String!) {
    updateRolePermissions(roleId: $roleId, grants: $grants, reason: $reason) {
      role {
        id
        code
        name
        description
      }
      permissions {
        permission {
          id
          code
          capabilityId
          access
          description
        }
        scopeRule
      }
      groups {
        id
        code
        name
        description
      }
    }
  }
`;

const OA_ORDERS_QUERY = `
  query OaOrders($filter: ListFilter, $first: Int) {
    orders(filter: $filter, first: $first) {
      nodes {
        id
        orderNumber
        status
        paymentMode
        grandTotal
        placedAt
        warehouseId
        shop {
          id
          legalName
          code
        }
      }
    }
  }
`;

const DELIVERY_MONITOR_QUERY = `
  query DeliveryMonitor($warehouseId: ID, $dateFrom: Date, $dateTo: Date) {
    deliveryMonitor(warehouseId: $warehouseId, dateFrom: $dateFrom, dateTo: $dateTo) {
      activeTrips {
        id
        tripNumber
        status
        plannedDate
        vehicleNumber
        riderUser {
          displayName
          phone
        }
        stops {
          id
          orderId
          status
        }
      }
      lateStops {
        id
        orderId
        status
        eta
      }
      failedStops {
        id
        orderId
        status
        failureReason
      }
      counts
    }
  }
`;

const ASSIGN_DELIVERY_BOY_MUTATION = `
  mutation AssignDeliveryBoy($input: AssignTripInput!, $idempotencyKey: String!) {
    assignDeliveryBoy(input: $input, idempotencyKey: $idempotencyKey) {
      id
      tripNumber
      status
      plannedDate
      vehicleNumber
    }
  }
`;

const DASHBOARD_METRICS_QUERY = `
  query DashboardMetrics($dashboard: DashboardKind!, $warehouseId: ID, $dateFrom: Date, $dateTo: Date) {
    dashboardMetrics(dashboard: $dashboard, warehouseId: $warehouseId, dateFrom: $dateFrom, dateTo: $dateTo) {
      kind
      generatedAt
      tiles {
        key
        label
        value
        unit
        trend
      }
      series {
        key
        label
        points {
          x
          y
        }
      }
    }
  }
`;

const PAYMENT_COLLECTION_REPORTS_QUERY = `
  query PaymentCollectionReports($asOf: Date, $shopId: ID, $warehouseId: ID) {
    paymentCollectionReports(asOf: $asOf, shopId: $shopId, warehouseId: $warehouseId) {
      columns {
        key
        label
        type
      }
      rows
      generatedAt
      truncated
    }
  }
`;

function makeIdempotencyKey(prefix: string): string {
  return typeof crypto !== "undefined" && crypto.randomUUID
    ? crypto.randomUUID()
    : `${prefix}-${Date.now()}`;
}

export async function fetchOrganizationProfile(token: string): Promise<OrganizationItem> {
  const data = await graphqlRequest<{ organizationProfile: OrganizationItem }>(
    ORG_PROFILE_QUERY,
    {},
    { operationName: "OrganizationProfile", token }
  );
  return data.organizationProfile;
}

export async function upsertOrganization(
  input: OrganizationInput,
  token: string
): Promise<OrganizationItem> {
  const data = await graphqlRequest<{ upsertOrganization: OrganizationItem }>(
    UPSERT_ORG_MUTATION,
    { input },
    { operationName: "UpsertOrganization", token }
  );
  return data.upsertOrganization;
}

export async function fetchBranches(token: string): Promise<BranchItem[]> {
  const data = await graphqlRequest<{ branches: { nodes: BranchItem[] } }>(
    BRANCHES_QUERY,
    { first: 50 },
    { operationName: "BranchesList", token }
  );
  return data.branches.nodes;
}

export async function upsertBranch(input: BranchInput, token: string): Promise<BranchItem> {
  const data = await graphqlRequest<{ upsertBranch: BranchItem }>(
    UPSERT_BRANCH_MUTATION,
    { input },
    { operationName: "UpsertBranch", token }
  );
  return data.upsertBranch;
}

export async function updateTaxAndSystemSettings(
  input: { taxRates?: TaxRateInput[]; settings?: SettingInput[]; reason: string },
  token: string
): Promise<SettingsPayloadResult> {
  const data = await graphqlRequest<{ updateTaxAndSystemSettings: SettingsPayloadResult }>(
    UPDATE_TAX_SETTINGS_MUTATION,
    { input, idempotencyKey: makeIdempotencyKey("settings") },
    { operationName: "UpdateTaxAndSystemSettings", token }
  );
  return data.updateTaxAndSystemSettings;
}

export async function fetchRolesWithPermissions(token: string): Promise<RoleWithPermissionsItem[]> {
  const data = await graphqlRequest<{ rolesWithPermissions: RoleWithPermissionsItem[] }>(
    ROLES_WITH_PERMISSIONS_QUERY,
    {},
    { operationName: "RolesWithPermissions", token }
  );
  return data.rolesWithPermissions;
}

export async function updateRolePermissions(
  roleId: string,
  grants: Array<{ permissionId: string; scopeRule: ScopeRule }>,
  reason: string,
  token: string
): Promise<RoleWithPermissionsItem> {
  const data = await graphqlRequest<{ updateRolePermissions: RoleWithPermissionsItem }>(
    UPDATE_ROLE_PERMISSIONS_MUTATION,
    { roleId, grants, reason },
    { operationName: "UpdateRolePermissions", token }
  );
  return data.updateRolePermissions;
}

export async function fetchOaOrders(
  statuses: OrderStatus[] | null,
  warehouseId: string | null,
  token: string
): Promise<OrderListItem[]> {
  const filter: Record<string, unknown> = {};
  if (statuses && statuses.length > 0) filter.statuses = statuses;
  if (warehouseId) filter.warehouseId = warehouseId;
  const data = await graphqlRequest<{ orders: { nodes: OrderListItem[] } }>(
    OA_ORDERS_QUERY,
    { filter: Object.keys(filter).length > 0 ? filter : null, first: 50 },
    { operationName: "OaOrders", token }
  );
  return data.orders.nodes;
}

export async function fetchDeliveryMonitor(
  warehouseId: string | null,
  token: string
): Promise<DeliveryMonitorResult> {
  const data = await graphqlRequest<{ deliveryMonitor: DeliveryMonitorResult }>(
    DELIVERY_MONITOR_QUERY,
    { warehouseId: warehouseId || null },
    { operationName: "DeliveryMonitor", token }
  );
  return data.deliveryMonitor;
}

export async function assignDeliveryBoy(
  input: {
    warehouseId: string;
    orderIds: string[];
    riderUserId?: string | null;
    plannedDate: string;
    vehicleNumber?: string | null;
    offerExpiresInMinutes?: number | null;
  },
  token: string
): Promise<{ id: string; tripNumber: string; status: string; plannedDate: string; vehicleNumber?: string | null }> {
  const data = await graphqlRequest<{
    assignDeliveryBoy: { id: string; tripNumber: string; status: string; plannedDate: string; vehicleNumber?: string | null };
  }>(
    ASSIGN_DELIVERY_BOY_MUTATION,
    { input, idempotencyKey: makeIdempotencyKey("trip") },
    { operationName: "AssignDeliveryBoy", token }
  );
  return data.assignDeliveryBoy;
}

export async function fetchDashboardMetrics(
  dashboard: DashboardKind,
  warehouseId: string | null,
  dateFrom: string | null,
  dateTo: string | null,
  token: string
): Promise<DashboardMetricsResult> {
  const data = await graphqlRequest<{ dashboardMetrics: DashboardMetricsResult }>(
    DASHBOARD_METRICS_QUERY,
    {
      dashboard,
      warehouseId: warehouseId || null,
      dateFrom: dateFrom || null,
      dateTo: dateTo || null,
    },
    { operationName: "DashboardMetrics", token }
  );
  return data.dashboardMetrics;
}

export async function fetchPaymentCollectionReports(
  asOf: string | null,
  warehouseId: string | null,
  token: string
): Promise<ReportTableResult> {
  const data = await graphqlRequest<{ paymentCollectionReports: ReportTableResult }>(
    PAYMENT_COLLECTION_REPORTS_QUERY,
    { asOf: asOf || null, warehouseId: warehouseId || null },
    { operationName: "PaymentCollectionReports", token }
  );
  return data.paymentCollectionReports;
}

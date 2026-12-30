export type UserRole = "SUPER_ADMIN" | "ADMIN" | "WAREHOUSE" | "DELIVERY" | "SHOPKEEPER";
export type RoleCode = UserRole;
export type ActiveStatus = "ACTIVE" | "INACTIVE";
export type UserStatus = "INVITED" | "ACTIVE" | "SUSPENDED" | "DEACTIVATED";
export type RecordStatus = "VERIFIED" | "IMPLEMENTED_NOT_VERIFIED" | "DOCUMENTED_ONLY" | "MISSING" | "PROPOSED" | "FUTURE";
export type KycStatus = "DRAFT" | "SUBMITTED" | "UNDER_REVIEW" | "VERIFIED" | "REJECTED" | "ON_HOLD" | "PENDING" | "IN_REVIEW" | "APPROVED" | "SUSPENDED";
export type ThemeMode = "light" | "dark" | "system";
export type LocaleCode = "en" | "bn";

export type OrderStatus =
  | "PLACED"
  | "CONFIRMED"
  | "PICKING"
  | "PACKED"
  | "DISPATCHED"
  | "DELIVERED"
  | "PARTIALLY_DELIVERED"
  | "FAILED_DELIVERY"
  | "CANCELLED"
  | "ON_HOLD";

export type FilePurpose =
  | "KYC_DOCUMENT"
  | "RIDER_DOCUMENT"
  | "POD_PHOTO"
  | "POD_SIGNATURE"
  | "SUPPLIER_INVOICE"
  | "IMPORT"
  | "EXPORT"
  | "ATTACHMENT";

export interface ApiHealth {
  status: "ok" | "degraded";
  database: "ok" | "unavailable" | "not_checked";
}

export interface ApiReady {
  status: "ready" | "not_ready";
  database: string;
  cache?: string;
  storage?: string;
}

export interface GraphQLErrorItem {
  message: string;
  extensions?: {
    code?: string;
    correlationId?: string;
    [key: string]: unknown;
  };
}

export interface GraphQLResponse<TData = unknown> {
  data?: TData | null;
  errors?: GraphQLErrorItem[];
}

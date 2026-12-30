import type { RoleCode } from "../../../packages/contracts/src/index";
import { graphqlRequest } from "./api";

export interface AuthUser {
  id: string;
  displayName: string;
  email?: string | null;
  phone?: string | null;
  roleCode: RoleCode;
}

export interface AuthPayload {
  accessToken: string;
  accessTokenExpiresAt: string;
  refreshToken?: string | null;
  user: AuthUser;
  permissions: string[];
  mustChangePassword: boolean;
}

const LOGIN_MUTATION = `
  mutation LoginWithCredentials($identifier: String!, $password: String!, $deviceLabel: String) {
    loginWithCredentials(identifier: $identifier, password: $password, deviceLabel: $deviceLabel) {
      accessToken
      accessTokenExpiresAt
      refreshToken
      mustChangePassword
      permissions
      user {
        id
        displayName
        email
        phone
        role {
          code
        }
      }
    }
  }
`;

type RawAuthPayload = Omit<AuthPayload, "user"> & {
  user: Omit<AuthUser, "roleCode"> & { roleCode?: RoleCode; role?: { code: RoleCode } | null };
};

function normalizeAuthPayload(raw: RawAuthPayload): AuthPayload {
  return {
    ...raw,
    user: {
      id: raw.user.id,
      displayName: raw.user.displayName,
      email: raw.user.email,
      phone: raw.user.phone,
      roleCode: raw.user.roleCode ?? raw.user.role?.code ?? "SHOPKEEPER",
    },
  };
}

export async function loginWithCredentials(
  identifier: string,
  password: string,
  deviceLabel = "web-browser"
): Promise<AuthPayload> {
  const data = await graphqlRequest<{ loginWithCredentials: RawAuthPayload }>(
    LOGIN_MUTATION,
    { identifier, password, deviceLabel },
    { operationName: "LoginWithCredentials" }
  );
  return normalizeAuthPayload(data.loginWithCredentials);
}

const SESSION_KEY = "pf-auth-session";

export function saveAuthSession(payload: AuthPayload): void {
  try {
    sessionStorage.setItem(SESSION_KEY, JSON.stringify(payload));
  } catch {
    // Ignore storage quota / privacy mode errors
  }
}

export function loadAuthSession(): AuthPayload | null {
  try {
    const raw = sessionStorage.getItem(SESSION_KEY);
    return raw ? (JSON.parse(raw) as AuthPayload) : null;
  } catch {
    return null;
  }
}

export function clearAuthSession(): void {
  try {
    sessionStorage.removeItem(SESSION_KEY);
  } catch {
    // Ignore storage errors
  }
}

export interface RegistrationPayload {
  challengeId: string;
  shopId: string;
  destinationMasked: string;
}

export interface RegisterChemistInput {
  ownerName: string;
  phone: string;
  email?: string | null;
  password: string;
  shopLegalName: string;
  acceptedTermsVersion: string;
}

const REGISTER_CHEMIST_MUTATION = `
  mutation RegisterChemist($input: RegisterChemistInput!) {
    registerChemist(input: $input) {
      challengeId
      shopId
      destinationMasked
    }
  }
`;

const VERIFY_OTP_MUTATION = `
  mutation VerifyOtp($challengeId: ID!, $code: String!) {
    verifyOtp(challengeId: $challengeId, code: $code) {
      accessToken
      accessTokenExpiresAt
      refreshToken
      mustChangePassword
      permissions
      user {
        id
        displayName
        email
        phone
        role {
          code
        }
      }
    }
  }
`;

export async function registerChemist(input: RegisterChemistInput): Promise<RegistrationPayload> {
  const data = await graphqlRequest<{ registerChemist: RegistrationPayload }>(
    REGISTER_CHEMIST_MUTATION,
    { input },
    { operationName: "RegisterChemist" }
  );
  return data.registerChemist;
}

export async function verifyOtp(challengeId: string, code: string): Promise<AuthPayload> {
  const data = await graphqlRequest<{ verifyOtp: RawAuthPayload }>(
    VERIFY_OTP_MUTATION,
    { challengeId, code },
    { operationName: "VerifyOtp" }
  );
  return normalizeAuthPayload(data.verifyOtp);
}

const PENDING_OTP_KEY = "pf-pending-otp";

export function savePendingOtp(payload: RegistrationPayload): void {
  try {
    sessionStorage.setItem(PENDING_OTP_KEY, JSON.stringify(payload));
  } catch {
    // Ignore storage errors
  }
}

export function loadPendingOtp(): RegistrationPayload | null {
  try {
    const raw = sessionStorage.getItem(PENDING_OTP_KEY);
    return raw ? (JSON.parse(raw) as RegistrationPayload) : null;
  } catch {
    return null;
  }
}

export function clearPendingOtp(): void {
  try {
    sessionStorage.removeItem(PENDING_OTP_KEY);
  } catch {
    // Ignore storage errors
  }
}

const REQUEST_PASSWORD_RESET_MUTATION = `
  mutation RequestPasswordReset($identifier: String!) {
    requestPasswordReset(identifier: $identifier)
  }
`;

const COMPLETE_PASSWORD_RESET_MUTATION = `
  mutation CompletePasswordReset($token: String!, $newPassword: String!) {
    completePasswordReset(token: $token, newPassword: $newPassword)
  }
`;

export async function requestPasswordReset(identifier: string): Promise<boolean> {
  const data = await graphqlRequest<{ requestPasswordReset: boolean }>(
    REQUEST_PASSWORD_RESET_MUTATION,
    { identifier },
    { operationName: "RequestPasswordReset" }
  );
  return data.requestPasswordReset;
}

export async function completePasswordReset(token: string, newPassword: string): Promise<boolean> {
  const data = await graphqlRequest<{ completePasswordReset: boolean }>(
    COMPLETE_PASSWORD_RESET_MUTATION,
    { token, newPassword },
    { operationName: "CompletePasswordReset" }
  );
  return data.completePasswordReset;
}

export function getRoleHomeRoute(role: RoleCode): string {
  switch (role) {
    case "SUPER_ADMIN":
      return "/sa";
    case "ADMIN":
      return "/oa";
    case "WAREHOUSE":
      return "/wh";
    case "DELIVERY":
      return "/delivery";
    case "SHOPKEEPER":
      return "/chemist";
    default:
      return "/health";
  }
}

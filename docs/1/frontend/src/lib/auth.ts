"use client";
import { setAccessToken } from "@/lib/apollo-client";

export type UserRole =
  | "SUPER_ADMIN"
  | "ADMIN"
  | "WAREHOUSE"
  | "DELIVERY"
  | "SHOPKEEPER"
  | "SUPPLIER";

export interface AuthUser {
  id: string;
  fullName: string;
  role: UserRole | string;
  email?: string | null;
  phone?: string | null;
  isActive: boolean;
}

const TOKEN_KEY = "access_token";
const USER_KEY = "auth_user";

export function saveAuthSession(accessToken: string, user: AuthUser): void {
  setAccessToken(accessToken);
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(TOKEN_KEY, accessToken);
    window.sessionStorage.setItem(USER_KEY, JSON.stringify(user));
  } catch {
    // Ignore storage errors in restricted browser contexts.
  }
}

export function clearAuthSession(): void {
  setAccessToken(null);
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.removeItem(TOKEN_KEY);
    window.sessionStorage.removeItem(USER_KEY);
    window.localStorage.removeItem(TOKEN_KEY);
    window.localStorage.removeItem("token");
  } catch {
    // Ignore storage errors in restricted browser contexts.
  }
}

export function getStoredUser(): AuthUser | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.sessionStorage.getItem(USER_KEY);
    return raw ? (JSON.parse(raw) as AuthUser) : null;
  } catch {
    return null;
  }
}

export function getRoleLabel(role: string): string {
  const labels: Record<string, string> = {
    SUPER_ADMIN: "Super Admin",
    ADMIN: "Operations Admin",
    WAREHOUSE: "Warehouse Staff",
    DELIVERY: "Delivery Staff",
    SHOPKEEPER: "Retail Shopkeeper",
    SUPPLIER: "Supplier Partner",
  };
  return labels[role] ?? role;
}

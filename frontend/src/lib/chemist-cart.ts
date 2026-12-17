"use client";

export type CartLine = {
  productId: string;
  name: string;
  packSize: string;
  quantity: number;
  unitTradeRate?: string;
};

const KEY = "pf_chemist_cart";

export function readCart(): CartLine[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = window.sessionStorage.getItem(KEY);
    return raw ? (JSON.parse(raw) as CartLine[]) : [];
  } catch {
    return [];
  }
}

export function writeCart(lines: CartLine[]): void {
  if (typeof window === "undefined") return;
  window.sessionStorage.setItem(KEY, JSON.stringify(lines));
}

export function upsertCartLine(line: CartLine): CartLine[] {
  const next = readCart().filter((l) => l.productId !== line.productId);
  if (line.quantity > 0) next.push(line);
  writeCart(next);
  return next;
}

export function clearCart(): void {
  writeCart([]);
}

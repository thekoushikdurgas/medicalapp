"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  CheckCircle2,
  Minus,
  Plus,
  RefreshCw,
  ShoppingCart,
  Trash2,
  WifiOff,
} from "lucide-react";
import { AppShell } from "../../../components/AppShell";
import { CHEMIST_NAV_GROUPS } from "../../../components/chemistNav";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  fetchChemistCart,
  formatInr,
  placeChemistOrder,
  quoteChemistOrder,
  setCartItemQty,
  type ChemistCartData,
  type ChemistPaymentMode,
  type ChemistQuoteData,
} from "../../../lib/chemist";

function ChemistCartContent({ session }: { session: AuthPayload }) {
  const [cart, setCart] = useState<ChemistCartData | null>(null);
  const [paymentMode, setPaymentMode] = useState<ChemistPaymentMode>("CREDIT");
  const [deliveryAddressId, setDeliveryAddressId] = useState<string>("");
  const [notes, setNotes] = useState("");
  const [quote, setQuote] = useState<ChemistQuoteData | null>(null);
  const [placedOrder, setPlacedOrder] = useState<{
    id: string;
    orderNumber: string;
    status: string;
    grandTotal: string;
  } | null>(null);

  const [loading, setLoading] = useState(true);
  const [busyKey, setBusyKey] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);
  const [isOnline, setIsOnline] = useState(true);

  useEffect(() => {
    setIsOnline(typeof navigator !== "undefined" ? navigator.onLine : true);
    const onOnline = () => setIsOnline(true);
    const onOffline = () => setIsOnline(false);
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    return () => {
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
    };
  }, []);

  const loadCart = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const data = await fetchChemistCart(session.accessToken);
      setCart(data);
      const firstAddressId = data.shop?.addresses?.[0]?.id ?? "";
      setDeliveryAddressId((prev) => prev || firstAddressId);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load wholesale cart.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadCart();
  }, [loadCart]);

  const estimatedSubtotal = useMemo(() => {
    return (cart?.items ?? []).reduce((sum, item) => {
      const ptr = Number(item.product?.currentTradePrice ?? 0);
      return sum + (Number.isNaN(ptr) ? 0 : ptr * item.quantity);
    }, 0);
  }, [cart]);

  async function handleQtyChange(productId: string, nextQty: number) {
    setBusyKey(`qty-${productId}`);
    setErrorMessage(null);
    setActionMessage(null);
    setQuote(null);
    try {
      const updated = await setCartItemQty(productId, Math.max(0, nextQty), session.accessToken);
      setCart(updated);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to update cart quantity.");
    } finally {
      setBusyKey(null);
    }
  }

  async function handleQuote() {
    setBusyKey("quote");
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const q = await quoteChemistOrder(
        paymentMode,
        session.accessToken,
        deliveryAddressId || undefined
      );
      setQuote(q);
      setActionMessage("Live wholesale quote calculated.");
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to generate order quote.");
    } finally {
      setBusyKey(null);
    }
  }

  async function handlePlaceOrder() {
    if (!quote) {
      setErrorMessage("Please generate a live quote before placing your order.");
      return;
    }
    const addrId = deliveryAddressId || cart?.shop?.addresses?.[0]?.id || "";
    if (!addrId) {
      setErrorMessage("No delivery address found for your shop. Please contact support.");
      return;
    }
    setBusyKey("place");
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const order = await placeChemistOrder(
        quote.id,
        paymentMode,
        addrId,
        session.accessToken,
        notes
      );
      setPlacedOrder(order);
      setQuote(null);
      setNotes("");
      await loadCart();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to place wholesale order.");
    } finally {
      setBusyKey(null);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading wholesale cart" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && !cart) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Wholesale Cart</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadCart()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  const items = cart?.items ?? [];
  const addresses = cart?.shop?.addresses ?? [];

  return (
    <div className="pf-section-stack">
      {!isOnline && (
        <div role="status" className="pf-alert pf-alert--warning">
          <WifiOff size={16} aria-hidden="true" />
          <span>You are offline. Quoting and order placement require an active connection.</span>
        </div>
      )}

      {errorMessage && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{errorMessage}</span>
        </div>
      )}

      {actionMessage && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{actionMessage}</span>
        </div>
      )}

      {placedOrder && (
        <section role="status" className="pf-alert pf-alert--success">
          <CheckCircle2 size={18} aria-hidden="true" />
          <div>
            <strong>Order {placedOrder.orderNumber} placed</strong> ({placedOrder.status}) — Grand Total{" "}
            <span className="pf-tabular-nums">{formatInr(placedOrder.grandTotal)}</span>.{" "}
            <Link href="/chemist/orders" className="pf-link">
              View Order History
            </Link>
          </div>
        </section>
      )}

      <section className="pf-table-card" aria-label="Cart Line Items">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <h2 className="pf-card__title">Wholesale Cart Items</h2>
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{items.length} SKUs</span>
          </div>
          <div className="pf-table-toolbar__actions">
            <Link href="/chemist" className="pf-btn pf-btn--secondary pf-btn--sm">
              <span>Add More Medicines</span>
            </Link>
            <button type="button" className="pf-btn pf-btn--ghost pf-btn--sm" onClick={() => void loadCart()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {items.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <ShoppingCart size={28} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">Your Wholesale Cart is Empty</h3>
            <p className="pf-state-panel__desc">
              Browse the wholesale catalog to add medicines and request a GST quote.
            </p>
            <Link href="/chemist" className="pf-btn pf-btn--primary">
              <span>Browse Catalog</span>
            </Link>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">SKU</th>
                  <th className="pf-table__th">Medicine</th>
                  <th className="pf-table__th pf-table__th--numeric">Unit PTR</th>
                  <th className="pf-table__th pf-table__th--numeric">Quantity</th>
                  <th className="pf-table__th pf-table__th--numeric">Line Subtotal</th>
                  <th className="pf-table__th pf-table__th--actions">Actions</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => {
                  const ptr = Number(item.product?.currentTradePrice ?? 0);
                  const lineTotal = Number.isNaN(ptr) ? 0 : ptr * item.quantity;
                  const isBusy = busyKey === `qty-${item.productId}`;
                  return (
                    <tr key={item.id} className="pf-table__row">
                      <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">
                        {item.product?.sku ?? item.productId}
                      </td>
                      <td className="pf-table__td">
                        <strong>{item.product?.name ?? "Product"}</strong>
                        {item.product?.packLabel && (
                          <div className="pf-text-muted">{item.product.packLabel}</div>
                        )}
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        {formatInr(item.product?.currentTradePrice ?? 0)}
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        <div className="pf-table__actions">
                          <button
                            type="button"
                            className="pf-icon-btn pf-icon-btn--sm"
                            disabled={isBusy}
                            aria-label={`Decrease ${item.product?.name ?? "item"} quantity`}
                            onClick={() => void handleQtyChange(item.productId, item.quantity - 1)}
                          >
                            <Minus size={14} aria-hidden="true" />
                          </button>
                          <span className="pf-badge pf-badge--primary pf-tabular-nums">{item.quantity}</span>
                          <button
                            type="button"
                            className="pf-icon-btn pf-icon-btn--sm"
                            disabled={isBusy}
                            aria-label={`Increase ${item.product?.name ?? "item"} quantity`}
                            onClick={() => void handleQtyChange(item.productId, item.quantity + 1)}
                          >
                            <Plus size={14} aria-hidden="true" />
                          </button>
                        </div>
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        <strong>{formatInr(lineTotal)}</strong>
                      </td>
                      <td className="pf-table__td pf-table__td--actions">
                        <button
                          type="button"
                          className="pf-btn pf-btn--soft-danger pf-btn--sm"
                          disabled={isBusy}
                          onClick={() => void handleQtyChange(item.productId, 0)}
                        >
                          <Trash2 size={14} aria-hidden="true" />
                          <span>Remove</span>
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {items.length > 0 && (
        <section className="pf-card pf-card--padded" aria-label="Order Quote and Checkout">
          <div className="pf-card__header">
            <h2 className="pf-card__title">Checkout &amp; Live GST Quote</h2>
            <p className="pf-card__subtitle">
              Estimated pre-tax subtotal: <strong className="pf-tabular-nums">{formatInr(estimatedSubtotal)}</strong>
            </p>
          </div>

          <div className="pf-card__body pf-stack-md">
            <div className="pf-form-grid">
              <div className="pf-field">
                <label htmlFor="chemist-payment-mode" className="pf-label">
                  Payment Mode
                </label>
                <select
                  id="chemist-payment-mode"
                  className="pf-select"
                  value={paymentMode}
                  onChange={(e) => {
                    setPaymentMode(e.target.value as ChemistPaymentMode);
                    setQuote(null);
                  }}
                >
                  <option value="CREDIT">Credit Terms</option>
                  <option value="PREPAID">Prepaid (UPI / NEFT)</option>
                  <option value="PAY_ON_DELIVERY">Pay on Delivery</option>
                </select>
              </div>

              <div className="pf-field">
                <label htmlFor="chemist-delivery-address" className="pf-label">
                  Delivery Address
                </label>
                <select
                  id="chemist-delivery-address"
                  className="pf-select"
                  value={deliveryAddressId}
                  onChange={(e) => {
                    setDeliveryAddressId(e.target.value);
                    setQuote(null);
                  }}
                >
                  {addresses.length === 0 ? (
                    <option value="">No registered address</option>
                  ) : (
                    addresses.map((addr) => (
                      <option key={addr.id} value={addr.id}>
                        {[addr.line1 || addr.addressLine1, addr.city].filter(Boolean).join(", ") || addr.id}
                      </option>
                    ))
                  )}
                </select>
              </div>
            </div>

            <div className="pf-field">
              <label htmlFor="chemist-order-notes" className="pf-label">
                Delivery Notes (Optional)
              </label>
              <input
                id="chemist-order-notes"
                type="text"
                className="pf-input"
                placeholder="E.g. Call pharmacist on arrival, morning slot preferred"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
              />
            </div>

            <div className="pf-table-toolbar__actions">
              <button
                type="button"
                className="pf-btn pf-btn--secondary"
                disabled={busyKey !== null || !isOnline}
                onClick={() => void handleQuote()}
              >
                {busyKey === "quote" ? "Calculating Quote..." : "Get Live Quote"}
              </button>
              <button
                type="button"
                className="pf-btn pf-btn--primary"
                disabled={!quote || !quote.creditOk || busyKey !== null || !isOnline}
                onClick={() => void handlePlaceOrder()}
              >
                {busyKey === "place" ? "Placing Order..." : "Place Wholesale Order"}
              </button>
            </div>

            {quote && (
              <div className="pf-card pf-card--subtle pf-card--padded" aria-live="polite">
                <div className="pf-stack-xs">
                  <div className="pf-table-toolbar">
                    <span>Subtotal</span>
                    <strong className="pf-tabular-nums">{formatInr(quote.subtotal)}</strong>
                  </div>
                  <div className="pf-table-toolbar">
                    <span>Discount</span>
                    <strong className="pf-tabular-nums">-{formatInr(quote.discountTotal)}</strong>
                  </div>
                  <div className="pf-table-toolbar">
                    <span>GST Tax</span>
                    <strong className="pf-tabular-nums">{formatInr(quote.taxTotal)}</strong>
                  </div>
                  <div className="pf-table-toolbar">
                    <span>Round Off</span>
                    <strong className="pf-tabular-nums">{formatInr(quote.roundOff)}</strong>
                  </div>
                  <div className="pf-table-toolbar">
                    <strong>Grand Total</strong>
                    <strong className="pf-tabular-nums">{formatInr(quote.grandTotal)}</strong>
                  </div>
                  <div className="pf-table-toolbar">
                    <span>Credit Eligibility</span>
                    <span className={`pf-badge ${quote.creditOk ? "pf-badge--success" : "pf-badge--danger"}`}>
                      {quote.creditOk
                        ? `Approved (Avail: ${formatInr(quote.availableCredit ?? 0)})`
                        : "Insufficient Credit"}
                    </span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>
      )}
    </div>
  );
}

export default function ChemistCartPage() {
  return (
    <AppShell
      roleLabel="Retail Chemist"
      allowedRoles={["SHOPKEEPER", "ADMIN", "SUPER_ADMIN"]}
      navGroups={CHEMIST_NAV_GROUPS}
      pageTitle="Wholesale Cart & Checkout"
      breadcrumbs={[
        { label: "Retail Chemist", href: "/chemist" },
        { label: "Wholesale Cart" },
      ]}
    >
      {(session) => <ChemistCartContent session={session} />}
    </AppShell>
  );
}

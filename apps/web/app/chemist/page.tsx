"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  ClipboardList,
  CreditCard,
  IndianRupee,
  Inbox,
  Minus,
  Package,
  Plus,
  RefreshCw,
  Search,
  ShoppingCart,
  WifiOff,
} from "lucide-react";
import { AppShell } from "../../components/AppShell";
import { CHEMIST_NAV_GROUPS } from "../../components/chemistNav";
import { ApiClientError } from "../../lib/api";
import type { AuthPayload } from "../../lib/auth";
import {
  fetchChemistCart,
  fetchChemistCatalogue,
  fetchChemistLedgerAndInvoices,
  fetchChemistOrders,
  formatInr,
  setCartItemQty,
  type ChemistCartData,
  type ChemistLedgerData,
  type ChemistOrderItem,
  type ChemistProductItem,
} from "../../lib/chemist";

function orderStatusBadgeClass(status: string): string {
  switch (status) {
    case "DELIVERED":
    case "PACKED":
      return "pf-badge pf-badge--success";
    case "DISPATCHED":
      return "pf-badge pf-badge--primary";
    case "CONFIRMED":
    case "PICKING":
      return "pf-badge pf-badge--warning";
    case "CANCELLED":
    case "FAILED_DELIVERY":
    case "ON_HOLD":
      return "pf-badge pf-badge--danger";
    default:
      return "pf-badge pf-badge--info";
  }
}

function ChemistDashboardContent({ session }: { session: AuthPayload }) {
  const [products, setProducts] = useState<ChemistProductItem[]>([]);
  const [cart, setCart] = useState<ChemistCartData | null>(null);
  const [orders, setOrders] = useState<ChemistOrderItem[]>([]);
  const [ledger, setLedger] = useState<ChemistLedgerData | null>(null);

  const [searchQuery, setSearchQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [busyProductId, setBusyProductId] = useState<string | null>(null);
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

  const loadData = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [catalogRes, cartRes, ordersRes, ledgerRes] = await Promise.all([
        fetchChemistCatalogue(session.accessToken),
        fetchChemistCart(session.accessToken),
        fetchChemistOrders(session.accessToken, 10),
        fetchChemistLedgerAndInvoices(session.accessToken, 10),
      ]);
      setProducts(catalogRes);
      setCart(cartRes);
      setOrders(ordersRes);
      setLedger(ledgerRes.ledger);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load chemist dashboard.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const cartQtyByProduct = useMemo(() => {
    const map = new Map<string, number>();
    for (const item of cart?.items ?? []) {
      map.set(item.productId, item.quantity);
    }
    return map;
  }, [cart]);

  const totalCartUnits = useMemo(
    () => (cart?.items ?? []).reduce((sum, item) => sum + item.quantity, 0),
    [cart]
  );

  const activeOrdersCount = useMemo(
    () => orders.filter((o) => !["DELIVERED", "CANCELLED"].includes(o.status)).length,
    [orders]
  );

  const filteredProducts = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return products;
    return products.filter(
      (p) =>
        p.name.toLowerCase().includes(q) ||
        p.sku.toLowerCase().includes(q) ||
        (p.genericName && p.genericName.toLowerCase().includes(q))
    );
  }, [products, searchQuery]);

  async function handleUpdateCart(product: ChemistProductItem, nextQty: number) {
    setBusyProductId(product.id);
    setActionMessage(null);
    setErrorMessage(null);
    try {
      const updated = await setCartItemQty(product.id, Math.max(0, nextQty), session.accessToken);
      setCart(updated);
      setActionMessage(
        nextQty <= 0
          ? `Removed ${product.name} from cart.`
          : `Updated ${product.name} quantity to ${nextQty}.`
      );
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to update cart item.");
    } finally {
      setBusyProductId(null);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading chemist dashboard" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
          <div className="pf-skel-bar pf-skel-bar--md" />
        </div>
      </section>
    );
  }

  if (errorMessage && products.length === 0 && !cart) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Chemist Dashboard</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadData()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      {!isOnline && (
        <div role="status" className="pf-alert pf-alert--warning">
          <WifiOff size={16} aria-hidden="true" />
          <span>Offline mode detected. Catalog prices and cart mutations require connectivity.</span>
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

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Chemist Account KPIs">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Available Credit</span>
            <CreditCard size={16} strokeWidth={1.75} aria-hidden="true" />
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">
            {formatInr(ledger?.availableCredit ?? 0)}
          </div>
          <div className="pf-stat-card__meta">
            <span>Limit: {formatInr(ledger?.creditLimit ?? 0)}</span>
          </div>
        </article>

        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Outstanding Balance</span>
            <IndianRupee size={16} strokeWidth={1.75} aria-hidden="true" />
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">
            {formatInr(ledger?.currentBalance ?? 0)}
          </div>
          <div className="pf-stat-card__meta">
            <span>Terms: {ledger?.paymentTermsDays ?? 0} days</span>
          </div>
        </article>

        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Wholesale Cart</span>
            <ShoppingCart size={16} strokeWidth={1.75} aria-hidden="true" />
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{totalCartUnits}</div>
          <div className="pf-stat-card__meta">
            <Link href="/chemist/cart" className="pf-link">
              {cart?.items.length ?? 0} SKUs in cart
            </Link>
          </div>
        </article>

        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Active Orders</span>
            <ClipboardList size={16} strokeWidth={1.75} aria-hidden="true" />
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{activeOrdersCount}</div>
          <div className="pf-stat-card__meta">
            <Link href="/chemist/orders" className="pf-link">
              View all {orders.length} recent
            </Link>
          </div>
        </article>
      </section>

      <section className="pf-table-card" aria-label="Wholesale Medicine Catalog">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <h2 className="pf-card__title">Wholesale Catalog</h2>
            <div className="pf-search">
              <Search size={15} className="pf-search__icon" aria-hidden="true" />
              <input
                type="search"
                className="pf-input"
                aria-label="Search wholesale catalog"
                placeholder="Search medicine, generic name, or SKU..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
          </div>
          <div className="pf-table-toolbar__actions">
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">
              {filteredProducts.length} SKUs
            </span>
            <Link href="/chemist/cart" className="pf-btn pf-btn--primary pf-btn--sm">
              <ShoppingCart size={15} aria-hidden="true" />
              <span>Go to Cart ({totalCartUnits})</span>
            </Link>
          </div>
        </div>

        {filteredProducts.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Package size={26} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Matching Medicines</h3>
            <p className="pf-state-panel__desc">
              Try a different product name, generic composition, or SKU code.
            </p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">SKU</th>
                  <th className="pf-table__th">Medicine &amp; Pack</th>
                  <th className="pf-table__th pf-table__th--numeric">MRP</th>
                  <th className="pf-table__th pf-table__th--numeric">PTR (Trade)</th>
                  <th className="pf-table__th pf-table__th--numeric">Available</th>
                  <th className="pf-table__th pf-table__th--actions">Cart Action</th>
                </tr>
              </thead>
              <tbody>
                {filteredProducts.map((product) => {
                  const inCartQty = cartQtyByProduct.get(product.id) ?? 0;
                  const available = product.available ?? 0;
                  const isBusy = busyProductId === product.id;

                  return (
                    <tr key={product.id} className="pf-table__row">
                      <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">
                        {product.sku}
                      </td>
                      <td className="pf-table__td">
                        <div>
                          <strong>{product.name}</strong>
                        </div>
                        {(product.genericName || product.packLabel) && (
                          <div className="pf-text-muted">
                            {[product.genericName, product.packLabel].filter(Boolean).join(" · ")}
                          </div>
                        )}
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        {product.mrp ? formatInr(product.mrp) : "—"}
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        <strong>
                          {product.currentTradePrice ? formatInr(product.currentTradePrice) : "—"}
                        </strong>
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        <span
                          className={`pf-badge ${
                            available > 20
                              ? "pf-badge--success"
                              : available > 0
                                ? "pf-badge--warning"
                                : "pf-badge--danger"
                          }`}
                        >
                          {available > 0 ? `${available} in stock` : "Out of stock"}
                        </span>
                      </td>
                      <td className="pf-table__td pf-table__td--actions">
                        <div className="pf-table__actions">
                          {inCartQty > 0 ? (
                            <>
                              <button
                                type="button"
                                className="pf-icon-btn pf-icon-btn--sm"
                                disabled={isBusy}
                                aria-label={`Decrease quantity of ${product.name}`}
                                onClick={() => void handleUpdateCart(product, inCartQty - 1)}
                              >
                                <Minus size={14} aria-hidden="true" />
                              </button>
                              <span className="pf-badge pf-badge--primary pf-tabular-nums">
                                {inCartQty}
                              </span>
                              <button
                                type="button"
                                className="pf-icon-btn pf-icon-btn--sm"
                                disabled={isBusy || (available > 0 && inCartQty >= available)}
                                aria-label={`Increase quantity of ${product.name}`}
                                onClick={() => void handleUpdateCart(product, inCartQty + 1)}
                              >
                                <Plus size={14} aria-hidden="true" />
                              </button>
                            </>
                          ) : (
                            <button
                              type="button"
                              className="pf-btn pf-btn--primary pf-btn--sm"
                              disabled={isBusy || available <= 0}
                              onClick={() => void handleUpdateCart(product, 1)}
                            >
                              <ShoppingCart size={14} aria-hidden="true" />
                              <span>{isBusy ? "Adding..." : "Add to Cart"}</span>
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="pf-table-card" aria-label="Recent Orders">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <h2 className="pf-card__title">Recent Orders</h2>
          </div>
          <div className="pf-table-toolbar__actions">
            <Link href="/chemist/orders" className="pf-btn pf-btn--secondary pf-btn--sm">
              <span>View All Orders</span>
            </Link>
          </div>
        </div>

        {orders.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={26} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Orders Placed Yet</h3>
            <p className="pf-state-panel__desc">
              Add medicines from the wholesale catalog above to place your first order.
            </p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Order #</th>
                  <th className="pf-table__th">Status</th>
                  <th className="pf-table__th">Payment</th>
                  <th className="pf-table__th pf-table__th--numeric">Grand Total</th>
                  <th className="pf-table__th">Placed</th>
                </tr>
              </thead>
              <tbody>
                {orders.slice(0, 5).map((order) => (
                  <tr key={order.id} className="pf-table__row">
                    <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">
                      {order.orderNumber}
                    </td>
                    <td className="pf-table__td">
                      <span className={orderStatusBadgeClass(order.status)}>{order.status}</span>
                    </td>
                    <td className="pf-table__td">
                      <span className="pf-badge pf-badge--neutral">{order.paymentMode}</span>
                    </td>
                    <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                      <strong>{formatInr(order.grandTotal)}</strong>
                    </td>
                    <td className="pf-table__td pf-tabular-nums">
                      {new Date(order.placedAt).toLocaleDateString("en-IN")}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default function ChemistDashboardPage() {
  return (
    <AppShell
      roleLabel="Retail Chemist"
      allowedRoles={["SHOPKEEPER", "ADMIN", "SUPER_ADMIN"]}
      navGroups={CHEMIST_NAV_GROUPS}
      pageTitle="Chemist Dashboard & Catalog"
      breadcrumbs={[{ label: "Retail Chemist" }, { label: "Dashboard & Catalog" }]}
    >
      {(session) => <ChemistDashboardContent session={session} />}
    </AppShell>
  );
}

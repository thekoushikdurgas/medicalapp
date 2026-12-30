"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { Inbox, RefreshCw, Search, ShoppingCart, WifiOff } from "lucide-react";
import { AppShell } from "../../../components/AppShell";
import { CHEMIST_NAV_GROUPS } from "../../../components/chemistNav";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import { fetchChemistOrders, formatInr, type ChemistOrderItem } from "../../../lib/chemist";

const ORDER_TABS = [
  { key: "ALL", label: "All Orders" },
  { key: "PLACED", label: "Placed" },
  { key: "CONFIRMED", label: "Confirmed" },
  { key: "PICKING", label: "Picking / Packed" },
  { key: "DISPATCHED", label: "Dispatched" },
  { key: "DELIVERED", label: "Delivered" },
];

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

function ChemistOrdersContent({ session }: { session: AuthPayload }) {
  const [orders, setOrders] = useState<ChemistOrderItem[]>([]);
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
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

  const loadOrders = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const data = await fetchChemistOrders(session.accessToken, 50);
      setOrders(data);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load order history.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadOrders();
  }, [loadOrders]);

  const kpis = useMemo(() => {
    const active = orders.filter((o) => !["DELIVERED", "CANCELLED"].includes(o.status)).length;
    const delivered = orders.filter((o) => o.status === "DELIVERED").length;
    const totalSpend = orders
      .filter((o) => o.status !== "CANCELLED")
      .reduce((sum, o) => sum + (Number(o.grandTotal) || 0), 0);
    return { total: orders.length, active, delivered, totalSpend };
  }, [orders]);

  const visibleOrders = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return orders.filter((o) => {
      if (statusFilter === "PICKING") {
        if (o.status !== "PICKING" && o.status !== "PACKED") return false;
      } else if (statusFilter !== "ALL" && o.status !== statusFilter) {
        return false;
      }
      if (!q) return true;
      return (
        o.orderNumber.toLowerCase().includes(q) ||
        o.paymentMode.toLowerCase().includes(q) ||
        o.status.toLowerCase().includes(q)
      );
    });
  }, [orders, searchQuery, statusFilter]);

  if (loading) {
    return (
      <section aria-label="Loading order history" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && orders.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Order History</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadOrders()}>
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
          <span>Offline mode detected. Showing last fetched orders if available.</span>
        </div>
      )}

      {errorMessage && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{errorMessage}</span>
        </div>
      )}

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Order History KPIs">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Total Orders</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.total}</div>
          <div className="pf-stat-card__meta"><span>All wholesale orders</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">In Fulfilment</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.active}</div>
          <div className="pf-stat-card__meta"><span>Placed through dispatched</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Delivered</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.delivered}</div>
          <div className="pf-stat-card__meta"><span>Completed deliveries</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Order Volume</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{formatInr(kpis.totalSpend)}</div>
          <div className="pf-stat-card__meta"><span>Excludes cancelled orders</span></div>
        </article>
      </section>

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Order status filter">
        {ORDER_TABS.map((tab) => {
          const active = statusFilter === tab.key;
          return (
            <button
              key={tab.key}
              type="button"
              role="tab"
              aria-selected={active}
              className={`pf-tabs__tab ${active ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setStatusFilter(tab.key)}
            >
              {tab.label}
            </button>
          );
        })}
      </div>

      <section className="pf-table-card" aria-label="Chemist Orders Table">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <h2 className="pf-card__title">Order History</h2>
            <div className="pf-search">
              <Search size={15} className="pf-search__icon" aria-hidden="true" />
              <input
                type="search"
                className="pf-input"
                aria-label="Search orders"
                placeholder="Search order # or payment mode..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
          </div>
          <div className="pf-table-toolbar__actions">
            <Link href="/chemist/cart" className="pf-btn pf-btn--primary pf-btn--sm">
              <ShoppingCart size={15} aria-hidden="true" />
              <span>New Order</span>
            </Link>
            <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadOrders()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {visibleOrders.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={26} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Matching Orders</h3>
            <p className="pf-state-panel__desc">
              No wholesale orders match your current status or search filter.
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
                  <th className="pf-table__th pf-table__th--numeric">Subtotal</th>
                  <th className="pf-table__th pf-table__th--numeric">GST Tax</th>
                  <th className="pf-table__th pf-table__th--numeric">Grand Total</th>
                  <th className="pf-table__th">Placed</th>
                </tr>
              </thead>
              <tbody>
                {visibleOrders.map((order) => (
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
                      {order.subtotal ? formatInr(order.subtotal) : "—"}
                    </td>
                    <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                      {order.taxTotal ? formatInr(order.taxTotal) : "—"}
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

export default function ChemistOrdersPage() {
  return (
    <AppShell
      roleLabel="Retail Chemist"
      allowedRoles={["SHOPKEEPER", "ADMIN", "SUPER_ADMIN"]}
      navGroups={CHEMIST_NAV_GROUPS}
      pageTitle="Order History"
      breadcrumbs={[
        { label: "Retail Chemist", href: "/chemist" },
        { label: "Order History" },
      ]}
    >
      {(session) => <ChemistOrdersContent session={session} />}
    </AppShell>
  );
}

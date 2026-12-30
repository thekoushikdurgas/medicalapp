"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Boxes,
  ClipboardCheck,
  ClipboardList,
  FileText,
  Inbox,
  IndianRupee,
  LayoutDashboard,
  PackagePlus,
  RefreshCw,
  RotateCcw,
  Scale,
  Search,
  X,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  allocateFefoOrder,
  confirmOrder,
  fetchRecentOrders,
  type OrderSummaryItem,
} from "../../../lib/warehouse";

const WH_NAV_GROUPS: NavGroup[] = [
  {
    title: "Warehouse Hub",
    items: [
      { label: "Warehouse Dashboard", href: "/wh", icon: <LayoutDashboard size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Batch Inventory (FEFO)", href: "/wh/batches", icon: <Boxes size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Procurement & GRN", href: "/wh/procurement", icon: <PackagePlus size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Stock Audit", href: "/wh/audit", icon: <ClipboardCheck size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Orders Queue", href: "/wh/orders", icon: <ClipboardList size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
  {
    title: "Dispatch & Finance",
    items: [
      { label: "Invoices & Challans", href: "/wh/invoices", icon: <FileText size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Payment Collection", href: "/wh/payments", icon: <IndianRupee size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "UTR & Allocation", href: "/wh/reconcile", icon: <Scale size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Returns & Credit Notes", href: "/wh/returns", icon: <RotateCcw size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
];

const ORDER_TABS = [
  { key: "ALL", label: "All Orders" },
  { key: "PLACED", label: "Newly Placed" },
  { key: "CONFIRMED", label: "Confirmed (FEFO Ready)" },
  { key: "PICKING", label: "Picking" },
  { key: "PACKED", label: "Packed" },
  { key: "DISPATCHED", label: "Dispatched" },
];

function formatInr(value: string | number): string {
  const num = typeof value === "number" ? value : Number(value);
  if (Number.isNaN(num)) return `₹${value}`;
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
}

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
      return "pf-badge pf-badge--danger";
    default:
      return "pf-badge pf-badge--info";
  }
}

function OrdersQueueContent({ session }: { session: AuthPayload }) {
  const [orders, setOrders] = useState<OrderSummaryItem[]>([]);
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [inspectedOrder, setInspectedOrder] = useState<OrderSummaryItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [busyOrderId, setBusyOrderId] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const loadOrders = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const res = await fetchRecentOrders(session.accessToken);
      setOrders(res.nodes);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load warehouse orders queue.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadOrders();
  }, [loadOrders]);

  const kpis = useMemo(() => {
    const placed = orders.filter((o) => o.status === "PLACED").length;
    const confirmed = orders.filter((o) => o.status === "CONFIRMED").length;
    const pickingOrPacked = orders.filter((o) => o.status === "PICKING" || o.status === "PACKED").length;
    return { total: orders.length, placed, confirmed, pickingOrPacked };
  }, [orders]);

  const visibleOrders = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return orders.filter((o) => {
      if (statusFilter !== "ALL" && o.status !== statusFilter) return false;
      if (!q) return true;
      return (
        o.orderNumber.toLowerCase().includes(q) ||
        o.paymentMode.toLowerCase().includes(q) ||
        o.status.toLowerCase().includes(q)
      );
    });
  }, [orders, searchQuery, statusFilter]);

  async function handleConfirm(orderId: string) {
    setBusyOrderId(orderId);
    setActionMessage(null);
    setErrorMessage(null);
    try {
      await confirmOrder(orderId, session.accessToken);
      setActionMessage("Order confirmed.");
      setInspectedOrder(null);
      await loadOrders();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to confirm order.");
    } finally {
      setBusyOrderId(null);
    }
  }

  async function handleAllocate(orderId: string) {
    setBusyOrderId(orderId);
    setActionMessage(null);
    setErrorMessage(null);
    try {
      const pick = await allocateFefoOrder(orderId, session.accessToken);
      setActionMessage(`FEFO allocated: Pick List ${pick.pickNumber} (${pick.status}).`);
      setInspectedOrder(null);
      await loadOrders();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to allocate FEFO batches.");
    } finally {
      setBusyOrderId(null);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading orders queue" aria-busy="true" className="pf-state-panel">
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
        <h2 className="pf-state-panel__title">Unable to Load Orders Queue</h2>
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

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Orders Queue KPIs">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Total Orders Queue</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.total}</div>
          <div className="pf-stat-card__meta"><span>Active warehouse feed</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Newly Placed</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.placed}</div>
          <div className="pf-stat-card__meta"><span>Awaiting confirmation</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">FEFO Ready</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.confirmed}</div>
          <div className="pf-stat-card__meta"><span>Confirmed for allocation</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Picking &amp; Packed</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.pickingOrPacked}</div>
          <div className="pf-stat-card__meta"><span>In fulfilment pipeline</span></div>
        </article>
      </section>

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Order queue lifecycle stages">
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

      <section className="pf-table-card">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <h2 className="pf-card__title">Warehouse Fulfilment Queue</h2>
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
            <select
              id="orders-status-filter"
              aria-label="Filter by order status"
              className="pf-select"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="ALL">All Statuses</option>
              <option value="PLACED">PLACED</option>
              <option value="CONFIRMED">CONFIRMED</option>
              <option value="PICKING">PICKING</option>
              <option value="PACKED">PACKED</option>
              <option value="DISPATCHED">DISPATCHED</option>
            </select>
          </div>
          <div className="pf-table-toolbar__actions">
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{visibleOrders.length} orders</span>
            <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadOrders()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh Queue</span>
            </button>
          </div>
        </div>

        {visibleOrders.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={26} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Matching Orders</h3>
            <p className="pf-state-panel__desc">No orders match the selected status or search filter.</p>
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
                  <th className="pf-table__th pf-table__th--actions">Action</th>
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
                      <strong>{formatInr(order.grandTotal)}</strong>
                    </td>
                    <td className="pf-table__td pf-tabular-nums">
                      {new Date(order.placedAt).toLocaleDateString("en-IN")}
                    </td>
                    <td className="pf-table__td pf-table__td--actions">
                      <div className="pf-table__actions">
                        {order.status === "PLACED" && (
                          <button
                            type="button"
                            disabled={busyOrderId === order.id}
                            className="pf-btn pf-btn--secondary pf-btn--sm"
                            onClick={() => void handleConfirm(order.id)}
                          >
                            {busyOrderId === order.id ? "Confirming..." : "Confirm"}
                          </button>
                        )}
                        {order.status === "CONFIRMED" && (
                          <button
                            type="button"
                            disabled={busyOrderId === order.id}
                            className="pf-btn pf-btn--primary pf-btn--sm"
                            onClick={() => void handleAllocate(order.id)}
                          >
                            {busyOrderId === order.id ? "Allocating..." : "Allocate FEFO"}
                          </button>
                        )}
                        <button
                          type="button"
                          className="pf-btn pf-btn--ghost pf-btn--sm"
                          onClick={() => setInspectedOrder(order)}
                        >
                          Inspect
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {inspectedOrder && (
        <div
          className="pf-drawer-backdrop"
          role="presentation"
          onClick={(e) => {
            if (e.target === e.currentTarget) setInspectedOrder(null);
          }}
        >
          <aside className="pf-drawer" role="dialog" aria-modal="true" aria-labelledby="wh-order-drawer-title">
            <div className="pf-drawer__header">
              <div>
                <h2 id="wh-order-drawer-title" className="pf-drawer__title pf-font-mono">
                  {inspectedOrder.orderNumber}
                </h2>
                <p className="pf-card__subtitle">Warehouse Fulfilment Order</p>
              </div>
              <button
                type="button"
                className="pf-icon-btn pf-icon-btn--ghost"
                aria-label="Close order details"
                onClick={() => setInspectedOrder(null)}
              >
                <X size={16} aria-hidden="true" />
              </button>
            </div>
            <div className="pf-drawer__body">
              <div className="pf-detail-card__kv-grid">
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Status</span>
                  <span className={orderStatusBadgeClass(inspectedOrder.status)}>{inspectedOrder.status}</span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Payment Mode</span>
                  <span className="pf-detail-card__kv-value">{inspectedOrder.paymentMode}</span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Grand Total</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {formatInr(inspectedOrder.grandTotal)}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Placed At</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {new Date(inspectedOrder.placedAt).toLocaleString("en-IN")}
                  </span>
                </div>
              </div>
            </div>
            <div className="pf-drawer__footer">
              {inspectedOrder.status === "PLACED" && (
                <button
                  type="button"
                  disabled={busyOrderId === inspectedOrder.id}
                  className="pf-btn pf-btn--primary"
                  onClick={() => void handleConfirm(inspectedOrder.id)}
                >
                  {busyOrderId === inspectedOrder.id ? "Confirming..." : "Confirm Order"}
                </button>
              )}
              {inspectedOrder.status === "CONFIRMED" && (
                <button
                  type="button"
                  disabled={busyOrderId === inspectedOrder.id}
                  className="pf-btn pf-btn--primary"
                  onClick={() => void handleAllocate(inspectedOrder.id)}
                >
                  {busyOrderId === inspectedOrder.id ? "Allocating..." : "Allocate FEFO"}
                </button>
              )}
              <button type="button" className="pf-btn pf-btn--secondary" onClick={() => setInspectedOrder(null)}>
                Close
              </button>
            </div>
          </aside>
        </div>
      )}
    </div>
  );
}

export default function WarehouseOrdersPage() {
  return (
    <AppShell
      roleLabel="Warehouse Operator"
      allowedRoles={["WAREHOUSE", "ADMIN", "SUPER_ADMIN"]}
      navGroups={WH_NAV_GROUPS}
      pageTitle="Orders Queue"
      breadcrumbs={[{ label: "Warehouse Hub", href: "/wh" }, { label: "WH-22 Orders Queue" }]}
    >
      {(session) => <OrdersQueueContent session={session} />}
    </AppShell>
  );
}

"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  Boxes,
  ClipboardCheck,
  ClipboardList,
  FileText,
  IndianRupee,
  LayoutDashboard,
  PackageCheck,
  PackagePlus,
  RefreshCw,
  RotateCcw,
  Scale,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../components/AppShell";
import { ApiClientError } from "../../lib/api";
import type { AuthPayload } from "../../lib/auth";
import {
  fetchRecentOrders,
  fetchWarehouseInventorySummary,
  fetchWarehouses,
  type InventorySummaryItem,
  type OrderSummaryItem,
  type WarehouseItem,
} from "../../lib/warehouse";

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

function getOrderStageBadgeClass(status: string): string {
  if (status === "PACKED" || status === "DISPATCHED" || status === "DELIVERED") {
    return "pf-badge--success";
  }
  if (status === "PICKING" || status === "CONFIRMED") {
    return "pf-badge--warning";
  }
  if (status === "CANCELLED" || status === "FAILED_DELIVERY" || status === "ON_HOLD") {
    return "pf-badge--danger";
  }
  return "pf-badge--info";
}

function WarehouseDashboardContent({ session }: { session: AuthPayload }) {
  const [warehouses, setWarehouses] = useState<WarehouseItem[]>([]);
  const [selectedWhId, setSelectedWhId] = useState<string>("");
  const [inventory, setInventory] = useState<InventorySummaryItem[]>([]);
  const [orders, setOrders] = useState<OrderSummaryItem[]>([]);
  const [totalOrders, setTotalOrders] = useState<number>(0);

  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadDashboard = useCallback(
    async (explicitWhId?: string) => {
      setLoading(true);
      setErrorMessage(null);
      try {
        const [whList, orderData] = await Promise.all([
          fetchWarehouses(session.accessToken),
          fetchRecentOrders(session.accessToken),
        ]);
        setWarehouses(whList);
        setOrders(orderData.nodes);
        setTotalOrders(orderData.totalCount);

        const activeWhId = explicitWhId || selectedWhId || whList[0]?.id || "";
        if (activeWhId) {
          setSelectedWhId(activeWhId);
          const inv = await fetchWarehouseInventorySummary(activeWhId, session.accessToken);
          setInventory(inv);
        } else {
          setInventory([]);
        }
      } catch (err) {
        if (err instanceof ApiClientError) {
          setErrorMessage(err.message);
        } else {
          setErrorMessage("Failed to load warehouse telemetry. Please retry.");
        }
      } finally {
        setLoading(false);
      }
    },
    [selectedWhId, session.accessToken]
  );

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard]);

  const totalOnHand = inventory.reduce((sum, item) => sum + item.onHand, 0);
  const totalReserved = inventory.reduce((sum, item) => sum + item.reserved, 0);
  const totalAvailable = inventory.reduce((sum, item) => sum + item.available, 0);
  const totalNearExpiry = inventory.reduce((sum, item) => sum + item.nearExpiryQty, 0);
  const totalQuarantined = inventory.reduce((sum, item) => sum + item.quarantined, 0);

  const newOrdersCount = orders.filter((o) => o.status === "PLACED" || o.status === "CONFIRMED").length;
  const pickingOrdersCount = orders.filter((o) => o.status === "PICKING").length;
  const healthySkuCount = inventory.filter((item) => item.available > 0 && item.nearExpiryQty === 0).length;
  const alertSkus = inventory
    .filter((item) => item.available <= 50 || item.nearExpiryQty > 0)
    .slice(0, 5);
  const selectedWarehouse = warehouses.find((wh) => wh.id === selectedWhId) ?? warehouses[0];

  if (loading) {
    return (
      <section aria-label="Loading warehouse dashboard" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
          <div className="pf-skel-bar pf-skel-bar--md" />
        </div>
      </section>
    );
  }

  if (errorMessage) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Warehouse Dashboard</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadDashboard()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  if (warehouses.length === 0) {
    return (
      <section className="pf-state-panel pf-state-panel--centered">
        <h2 className="pf-state-panel__title">No Assigned Warehouses</h2>
        <p className="pf-state-panel__desc">
          No active warehouses are scoped to your account yet. Contact a Super Admin to assign a warehouse scope.
        </p>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      <div className="pf-toolbar-group">
        <div className="pf-toolbar-group__filters">
          <div className="pf-field">
            <label htmlFor="wh-selector" className="pf-label">
              Active Warehouse Hub
            </label>
            <select
              id="wh-selector"
              className="pf-select"
              value={selectedWhId}
              onChange={(e) => void loadDashboard(e.target.value)}
            >
              {warehouses.map((wh) => (
                <option key={wh.id} value={wh.id}>
                  {wh.code} — {wh.name} ({wh.stateCode})
                </option>
              ))}
            </select>
          </div>
        </div>
        <div className="pf-toolbar-group__actions">
          <Link href="/wh/batches" className="pf-btn pf-btn--secondary pf-btn--sm">
            <Boxes size={15} strokeWidth={1.75} aria-hidden="true" />
            <span>FEFO Batches</span>
          </Link>
          <Link href="/wh/procurement" className="pf-btn pf-btn--primary pf-btn--sm">
            <PackagePlus size={15} strokeWidth={1.75} aria-hidden="true" />
            <span>Inward GRN</span>
          </Link>
          <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadDashboard()}>
            <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Warehouse KPI summary">
        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Orders Queue</span>
            <span className="pf-badge pf-badge--info">{newOrdersCount} New</span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{totalOrders.toLocaleString("en-IN")}</p>
          <div className="pf-dash-card-meta">
            <span>Loaded: {orders.length}</span>
            <span>Picking: {pickingOrdersCount}</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/wh/orders" className="pf-link">
              Orders Queue →
            </Link>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Available Units (FEFO)</span>
            <span className="pf-badge pf-badge--success">
              <PackageCheck size={13} aria-hidden="true" />
              <span>On Hand: {totalOnHand.toLocaleString("en-IN")}</span>
            </span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{totalAvailable.toLocaleString("en-IN")}</p>
          <div className="pf-dash-card-meta">
            <span>Reserved: {totalReserved.toLocaleString("en-IN")}</span>
            <span>SKUs: {inventory.length}</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/wh/batches" className="pf-link">
              Batch Inventory →
            </Link>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Near-Expiry Units</span>
            <span className={`pf-badge ${totalNearExpiry > 0 ? "pf-badge--warning" : "pf-badge--success"}`}>
              <AlertTriangle size={13} aria-hidden="true" />
              <span>{totalNearExpiry > 0 ? "Watch FEFO" : "All Safe"}</span>
            </span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{totalNearExpiry.toLocaleString("en-IN")}</p>
          <div className="pf-dash-card-meta">
            <span>Prioritize early-expiry dispatch</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/wh/batches" className="pf-link">
              Review Batches →
            </Link>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Quarantined Units</span>
            <span className={`pf-badge ${totalQuarantined > 0 ? "pf-badge--danger" : "pf-badge--neutral"}`}>
              <span>{totalQuarantined > 0 ? "Excluded" : "None Held"}</span>
            </span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{totalQuarantined.toLocaleString("en-IN")}</p>
          <div className="pf-dash-card-meta">
            <span>Hub: {selectedWarehouse?.code ?? "—"}</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/wh/audit" className="pf-link">
              Stock Audit →
            </Link>
          </div>
        </article>
      </section>

      <div className="pf-grid-7-5">
        <section id="orders" className="pf-card">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">Fulfilment Queue</h2>
              <p className="pf-card__subtitle">Recent chemist orders, payment mode, and FEFO stage</p>
            </div>
            <div className="pf-cluster-sm">
              <span className="pf-badge pf-badge--success">FEFO Active</span>
              <Link href="/wh/orders" className="pf-link pf-link--sm">
                View All
              </Link>
            </div>
          </div>
          {orders.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <p className="pf-state-panel__desc">No orders found in the queue.</p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table pf-table-std pf-tabular-nums">
                <thead>
                  <tr>
                    <th>Order #</th>
                    <th>Stage</th>
                    <th>Payment</th>
                    <th className="pf-num-cell">Grand Total</th>
                    <th className="pf-num-cell">Placed At</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map((order) => (
                    <tr key={order.id}>
                      <td className="pf-font-mono">{order.orderNumber}</td>
                      <td>
                        <span className={`pf-badge ${getOrderStageBadgeClass(order.status)}`}>
                          {order.status.replace(/_/g, " ")}
                        </span>
                      </td>
                      <td>{order.paymentMode}</td>
                      <td className="pf-num-cell">{formatInr(order.grandTotal)}</td>
                      <td className="pf-num-cell">
                        {new Date(order.placedAt).toLocaleDateString("en-IN")}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <section className="pf-stack-lg" aria-label="Warehouse alerts and batch health">
          <div className="pf-card pf-card-std">
            <div className="pf-split-row">
              <h2 className="pf-card__title">Expiry &amp; Stock Health</h2>
              <Link href="/wh/batches" className="pf-link pf-link--sm">
                Batches
              </Link>
            </div>
            <div className="pf-grid-3 pf-grid-gap-sm">
              <div
                className="pf-card pf-card-compact"
                style={{
                  background: "var(--color-warning-container)",
                  color: "var(--color-on-warning-container)",
                  borderColor: "transparent",
                }}
              >
                <span className="pf-dash-card-eyebrow" style={{ color: "inherit" }}>Near Expiry</span>
                <strong className="pf-dash-card-value pf-tabular-nums" style={{ color: "inherit" }}>
                  {totalNearExpiry.toLocaleString("en-IN")}
                </strong>
              </div>
              <div
                className="pf-card pf-card-compact"
                style={{
                  background: "var(--color-danger-container)",
                  color: "var(--color-on-danger-container)",
                  borderColor: "transparent",
                }}
              >
                <span className="pf-dash-card-eyebrow" style={{ color: "inherit" }}>Quarantined</span>
                <strong className="pf-dash-card-value pf-tabular-nums" style={{ color: "inherit" }}>
                  {totalQuarantined.toLocaleString("en-IN")}
                </strong>
              </div>
              <div
                className="pf-card pf-card-compact"
                style={{
                  background: "var(--color-success-container)",
                  color: "var(--color-on-success-container)",
                  borderColor: "transparent",
                }}
              >
                <span className="pf-dash-card-eyebrow" style={{ color: "inherit" }}>Healthy SKUs</span>
                <strong className="pf-dash-card-value pf-tabular-nums" style={{ color: "inherit" }}>
                  {healthySkuCount.toLocaleString("en-IN")}
                </strong>
              </div>
            </div>
          </div>

          <div className="pf-card pf-card-std">
            <div className="pf-split-row">
              <h2 className="pf-card__title">Low Stock &amp; Expiry Alerts</h2>
              <Link href="/wh/procurement" className="pf-link pf-link--sm">
                Procurement
              </Link>
            </div>
            {alertSkus.length === 0 ? (
              <p className="pf-state-panel__desc">All active SKUs are above threshold with no near-expiry alerts.</p>
            ) : (
              <ul className="pf-list-stack" style={{ listStyle: "none", margin: 0, padding: 0 }}>
                {alertSkus.map((item) => (
                  <li key={item.product.id} className="pf-split-row">
                    <span>{item.product.name}</span>
                    <span className={`pf-badge ${item.available === 0 ? "pf-badge--danger" : "pf-badge--warning"} pf-tabular-nums`}>
                      {item.available.toLocaleString("en-IN")} avail
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </section>
      </div>

      <section id="inventory" className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Warehouse Inventory Summary</h2>
            <p className="pf-card__subtitle">Live SKU balances for {selectedWarehouse?.name ?? "active hub"}</p>
          </div>
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">{inventory.length} SKUs</span>
        </div>
        {inventory.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <p className="pf-state-panel__desc">No stock balances recorded for this warehouse yet.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table-std pf-tabular-nums">
              <thead>
                <tr>
                  <th>SKU</th>
                  <th>Product</th>
                  <th className="pf-num-cell">On Hand</th>
                  <th className="pf-num-cell">Reserved</th>
                  <th className="pf-num-cell">Available</th>
                  <th className="pf-num-cell">Near Expiry</th>
                </tr>
              </thead>
              <tbody>
                {inventory.map((row) => (
                  <tr key={row.product.id}>
                    <td className="pf-font-mono">{row.product.sku}</td>
                    <td>{row.product.name}</td>
                    <td className="pf-num-cell">{row.onHand.toLocaleString("en-IN")}</td>
                    <td className="pf-num-cell">{row.reserved.toLocaleString("en-IN")}</td>
                    <td className="pf-num-cell">{row.available.toLocaleString("en-IN")}</td>
                    <td className="pf-num-cell">
                      <span className={`pf-badge ${row.nearExpiryQty > 0 ? "pf-badge--warning" : "pf-badge--success"}`}>
                        {row.nearExpiryQty.toLocaleString("en-IN")}
                      </span>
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

export default function WarehouseDashboardPage() {
  return (
    <AppShell
      roleLabel="Warehouse Operator"
      allowedRoles={["WAREHOUSE", "ADMIN", "SUPER_ADMIN"]}
      navGroups={WH_NAV_GROUPS}
      pageTitle="Warehouse Dashboard"
      breadcrumbs={[{ label: "Warehouse Hub" }, { label: "WH-01 Dashboard" }]}
    >
      {(session) => <WarehouseDashboardContent session={session} />}
    </AppShell>
  );
}

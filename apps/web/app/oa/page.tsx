"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  BarChart3,
  ClipboardList,
  CreditCard,
  LayoutDashboard,
  RefreshCw,
  Truck,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../components/AppShell";
import {
  fetchRetailers,
  fetchRiderProfiles,
  type RetailerItem,
  type RiderProfileItem,
} from "../../lib/admin";
import { ApiClientError } from "../../lib/api";
import type { AuthPayload } from "../../lib/auth";
import { fetchRecentOrders, type OrderSummaryItem } from "../../lib/warehouse";

const OA_NAV_GROUPS: NavGroup[] = [
  {
    title: "Operations",
    items: [
      {
        label: "Operations Dashboard",
        href: "/oa",
        icon: <LayoutDashboard size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Order Management",
        href: "/oa/orders",
        icon: <ClipboardList size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Credit Limit Management",
        href: "/oa/credit",
        icon: <CreditCard size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Delivery Riders",
        href: "/oa/riders",
        icon: <Truck size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Reports & Metrics",
        href: "/oa/reports",
        icon: <BarChart3 size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
    ],
  },
];

type TaskPriority = "critical" | "high" | "standard";
type TaskFilter = "all" | TaskPriority;

interface OperationalTask {
  id: string;
  priority: TaskPriority;
  queueRecord: string;
  detail: string;
  href: string;
  ctaLabel: string;
}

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

function priorityBadgeClass(priority: TaskPriority): string {
  if (priority === "critical") return "pf-badge pf-badge--danger";
  if (priority === "high") return "pf-badge pf-badge--warning";
  return "pf-badge pf-badge--info";
}

function priorityLabel(priority: TaskPriority): string {
  if (priority === "critical") return "Critical";
  if (priority === "high") return "High";
  return "Standard";
}

function OperationsDashboardContent({ session }: { session: AuthPayload }) {
  const [retailers, setRetailers] = useState<RetailerItem[]>([]);
  const [totalRetailers, setTotalRetailers] = useState(0);
  const [orders, setOrders] = useState<OrderSummaryItem[]>([]);
  const [totalOrders, setTotalOrders] = useState(0);
  const [riders, setRiders] = useState<RiderProfileItem[]>([]);
  const [totalRiders, setTotalRiders] = useState(0);
  const [taskFilter, setTaskFilter] = useState<TaskFilter>("all");

  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [retData, ordData, ridData] = await Promise.all([
        fetchRetailers(session.accessToken),
        fetchRecentOrders(session.accessToken),
        fetchRiderProfiles(session.accessToken),
      ]);
      setRetailers(retData.nodes);
      setTotalRetailers(retData.totalCount);
      setOrders(ordData.nodes);
      setTotalOrders(ordData.totalCount);
      setRiders(ridData.nodes);
      setTotalRiders(ridData.totalCount);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Failed to load operations dashboard. Please retry.");
      }
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const pendingKycCount = useMemo(
    () =>
      retailers.filter(
        (r) => r.kycStatus === "SUBMITTED" || r.kycStatus === "UNDER_REVIEW"
      ).length,
    [retailers]
  );

  const tradeHoldCount = useMemo(
    () => retailers.filter((r) => r.tradeHold).length,
    [retailers]
  );

  const awaitingDispatchCount = useMemo(
    () =>
      orders.filter(
        (o) => o.status === "PACKED" || o.status === "PICKING" || o.status === "CONFIRMED"
      ).length,
    [orders]
  );

  const recentOrderVolume = useMemo(
    () =>
      orders.reduce((sum, o) => {
        const val = Number(o.grandTotal);
        return Number.isFinite(val) ? sum + val : sum;
      }, 0),
    [orders]
  );

  const onDutyRiders = useMemo(
    () => riders.filter((r) => r.isOnDuty).length,
    [riders]
  );

  const tasks = useMemo<OperationalTask[]>(() => {
    const list: OperationalTask[] = [];

    for (const shop of retailers) {
      if (shop.tradeHold) {
        list.push({
          id: `hold-${shop.id}`,
          priority: "critical",
          queueRecord: `${shop.code} · Trade Hold`,
          detail: `${shop.tradeName || shop.legalName} has an active trade hold`,
          href: "/oa/credit",
          ctaLabel: "Review Credit →",
        });
      } else if (shop.kycStatus === "SUBMITTED" || shop.kycStatus === "UNDER_REVIEW") {
        list.push({
          id: `kyc-${shop.id}`,
          priority: "high",
          queueRecord: `${shop.code} · KYC Verification`,
          detail: `${shop.tradeName || shop.legalName} (${shop.kycStatus}) awaiting verification`,
          href: "#retailers",
          ctaLabel: "Verify KYC →",
        });
      }
    }

    for (const order of orders) {
      if (order.status === "PACKED") {
        list.push({
          id: `ord-${order.id}`,
          priority: "high",
          queueRecord: `${order.orderNumber} · Packed Dispatch`,
          detail: `${order.paymentMode} · ${formatInr(order.grandTotal)} ready for rider assignment`,
          href: "/oa/orders",
          ctaLabel: "Assign Rider →",
        });
      } else if (
        order.status === "PLACED" ||
        order.status === "CONFIRMED" ||
        order.status === "PICKING"
      ) {
        list.push({
          id: `ord-${order.id}`,
          priority: "standard",
          queueRecord: `${order.orderNumber} · ${order.status}`,
          detail: `${order.paymentMode} · ${formatInr(order.grandTotal)} placed ${new Date(
            order.placedAt
          ).toLocaleDateString("en-IN")}`,
          href: "/oa/orders",
          ctaLabel: "Open Dispatch →",
        });
      }
    }

    if (riders.length > 0 && onDutyRiders === 0 && awaitingDispatchCount > 0) {
      list.unshift({
        id: "fleet-off-duty",
        priority: "critical",
        queueRecord: "FLEET · No Riders On Duty",
        detail: `${awaitingDispatchCount} active orders in queue with 0 riders marked on duty`,
        href: "/oa/riders",
        ctaLabel: "Manage Riders →",
      });
    }

    return list;
  }, [retailers, orders, riders.length, onDutyRiders, awaitingDispatchCount]);

  const criticalCount = useMemo(
    () => tasks.filter((t) => t.priority === "critical").length,
    [tasks]
  );
  const highCount = useMemo(
    () => tasks.filter((t) => t.priority === "high").length,
    [tasks]
  );
  const standardCount = useMemo(
    () => tasks.filter((t) => t.priority === "standard").length,
    [tasks]
  );

  const filteredTasks = useMemo(
    () => (taskFilter === "all" ? tasks : tasks.filter((t) => t.priority === taskFilter)),
    [tasks, taskFilter]
  );

  if (loading) {
    return (
      <section aria-label="Loading operations dashboard" aria-busy="true" className="pf-state-panel">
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
        <h2 className="pf-state-panel__title">Unable to Load Operations Dashboard</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadData()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      <div className="pf-toolbar-group">
        <p className="pf-card__subtitle">
          Daily wholesale triage across chemist onboarding, order picking, dispatch, and collections.
        </p>
        <div className="pf-toolbar-group__actions">
          <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadData()}>
            <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
            <span>Refresh Operations</span>
          </button>
        </div>
      </div>

      {/* Operational Pulse Grid */}
      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Operational Queues">
        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Chemists &amp; KYC</span>
            <span className={`pf-badge ${pendingKycCount > 0 ? "pf-badge--warning" : "pf-badge--success"}`}>
              {pendingKycCount > 0 ? `${pendingKycCount} Pending` : "Clear"}
            </span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{totalRetailers.toLocaleString("en-IN")}</p>
          <div className="pf-dash-card-meta">
            <span>{tradeHoldCount} Trade Hold</span>
            <span>{retailers.length} Loaded</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/oa/credit" className="pf-link">
              Credit &amp; KYC →
            </Link>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Orders &amp; Picking</span>
            <span className="pf-badge pf-badge--info">{awaitingDispatchCount} Active</span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{totalOrders.toLocaleString("en-IN")}</p>
          <div className="pf-dash-card-meta">
            <span>Recent: {orders.length}</span>
            <span>{orders.filter((o) => o.status === "PACKED").length} Packed</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/oa/orders" className="pf-link">
              Order Dispatch →
            </Link>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Loaded Order Value</span>
            <span className="pf-badge pf-badge--neutral">INR</span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{formatInr(recentOrderVolume)}</p>
          <div className="pf-dash-card-meta">
            <span>Across {orders.length} recent orders</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/oa/reports" className="pf-link">
              Sales &amp; Reports →
            </Link>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Delivery Riders</span>
            <span className={`pf-badge ${onDutyRiders > 0 ? "pf-badge--success" : "pf-badge--warning"}`}>
              On Duty: {onDutyRiders}
            </span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{totalRiders.toLocaleString("en-IN")}</p>
          <div className="pf-dash-card-meta">
            <span>{Math.max(0, totalRiders - onDutyRiders)} Off Duty</span>
            <span>{riders.length} Loaded</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/oa/riders" className="pf-link">
              Manage Riders →
            </Link>
          </div>
        </article>
      </section>

      {/* Priority-Based Task Inbox */}
      <section className="pf-card" aria-label="Priority Task Inbox">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Priority Task Inbox</h2>
            <p className="pf-card__subtitle">
              Click any operational exception to jump directly to the record.
            </p>
          </div>
          <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Task priority filter">
            <button
              type="button"
              role="tab"
              aria-selected={taskFilter === "all"}
              className={`pf-tabs__tab ${taskFilter === "all" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setTaskFilter("all")}
            >
              All ({tasks.length})
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={taskFilter === "critical"}
              className={`pf-tabs__tab ${taskFilter === "critical" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setTaskFilter("critical")}
            >
              Critical ({criticalCount})
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={taskFilter === "high"}
              className={`pf-tabs__tab ${taskFilter === "high" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setTaskFilter("high")}
            >
              High ({highCount})
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={taskFilter === "standard"}
              className={`pf-tabs__tab ${taskFilter === "standard" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setTaskFilter("standard")}
            >
              Standard ({standardCount})
            </button>
          </div>
        </div>

        {filteredTasks.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <p className="pf-state-panel__desc">
              {tasks.length === 0
                ? "No operational exceptions in queue."
                : "No tasks match the selected priority filter."}
            </p>
            {taskFilter !== "all" && (
              <button
                type="button"
                className="pf-btn pf-btn--secondary pf-btn--sm"
                onClick={() => setTaskFilter("all")}
              >
                Reset Filter
              </button>
            )}
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table-std">
              <thead>
                <tr>
                  <th>Priority</th>
                  <th>Queue &amp; Record</th>
                  <th>Operational Detail</th>
                  <th className="pf-table__th--actions">Open Screen</th>
                </tr>
              </thead>
              <tbody>
                {filteredTasks.map((task) => (
                  <tr key={task.id}>
                    <td>
                      <span className={priorityBadgeClass(task.priority)}>
                        {priorityLabel(task.priority)}
                      </span>
                    </td>
                    <td className="pf-font-mono">{task.queueRecord}</td>
                    <td>{task.detail}</td>
                    <td className="pf-table__td--actions">
                      <Link href={task.href} className="pf-link">
                        {task.ctaLabel}
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Retailer Directory & KYC Status */}
      <section id="retailers" className="pf-card">
        <div className="pf-card__header">
          <h2 className="pf-card__title">Retailer Directory &amp; KYC Status</h2>
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">{retailers.length} shown</span>
        </div>
        {retailers.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <p className="pf-state-panel__desc">No retailers registered yet.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table-std">
              <thead>
                <tr>
                  <th>Code</th>
                  <th>Shop Legal Name</th>
                  <th>GSTIN</th>
                  <th>KYC Status</th>
                  <th>Trade Access</th>
                </tr>
              </thead>
              <tbody>
                {retailers.map((shop) => (
                  <tr key={shop.id}>
                    <td className="pf-font-mono">{shop.code}</td>
                    <td>{shop.tradeName || shop.legalName}</td>
                    <td className="pf-font-mono">{shop.gstin || "—"}</td>
                    <td>
                      <span
                        className={`pf-badge ${
                          shop.kycStatus === "VERIFIED"
                            ? "pf-badge--success"
                            : shop.kycStatus === "REJECTED"
                            ? "pf-badge--danger"
                            : "pf-badge--warning"
                        }`}
                      >
                        {shop.kycStatus}
                      </span>
                    </td>
                    <td>
                      <span className={`pf-badge ${shop.tradeHold ? "pf-badge--danger" : "pf-badge--success"}`}>
                        {shop.tradeHold ? "On Hold" : shop.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Recent Orders */}
      <section id="orders" className="pf-card">
        <div className="pf-card__header">
          <h2 className="pf-card__title">Recent Orders</h2>
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">{orders.length} shown</span>
        </div>
        {orders.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <p className="pf-state-panel__desc">No orders placed yet.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table-std">
              <thead>
                <tr>
                  <th>Order #</th>
                  <th>Status</th>
                  <th>Payment Mode</th>
                  <th className="pf-tabular-nums">Grand Total</th>
                  <th className="pf-tabular-nums">Placed At</th>
                </tr>
              </thead>
              <tbody>
                {orders.map((order) => (
                  <tr key={order.id}>
                    <td className="pf-font-mono">{order.orderNumber}</td>
                    <td>
                      <span className="pf-badge pf-badge--info">{order.status}</span>
                    </td>
                    <td>{order.paymentMode}</td>
                    <td className="pf-tabular-nums">{formatInr(order.grandTotal)}</td>
                    <td className="pf-tabular-nums">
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

export default function OperationsDashboardPage() {
  return (
    <AppShell
      roleLabel="Operations Admin"
      allowedRoles={["ADMIN", "SUPER_ADMIN"]}
      navGroups={OA_NAV_GROUPS}
      pageTitle="Operations Desk"
      breadcrumbs={[{ label: "Operations" }, { label: "OA-01 Dashboard" }]}
      headerActions={
        <>
          <Link href="/oa/reports" className="pf-btn pf-btn--secondary pf-btn--sm">
            Reports &amp; Metrics
          </Link>
          <Link href="/oa/orders" className="pf-btn pf-btn--primary pf-btn--sm">
            Order Dispatch
          </Link>
        </>
      }
    >
      {(session) => <OperationsDashboardContent session={session} />}
    </AppShell>
  );
}

"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  Activity,
  AlertOctagon,
  Building2,
  CheckCircle2,
  FileSpreadsheet,
  IndianRupee,
  LayoutDashboard,
  Package,
  RefreshCw,
  ScrollText,
  Server,
  Settings,
  Shield,
  ShieldAlert,
  ShieldCheck,
  Store,
  UserPlus,
  Users,
  Wallet,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../components/AppShell";
import {
  fetchRetailers,
  fetchSystemHealth,
  fetchUsers,
  type AdminUserItem,
  type RetailerItem,
  type SystemHealthData,
} from "../../lib/admin";
import { ApiClientError } from "../../lib/api";
import type { AuthPayload } from "../../lib/auth";
import {
  fetchRecentOrders,
  fetchWarehouses,
  type OrderSummaryItem,
  type WarehouseItem,
} from "../../lib/warehouse";

const SA_NAV_GROUPS: NavGroup[] = [
  {
    title: "Governance & Overview",
    items: [
      {
        label: "Super Admin Dashboard",
        href: "/sa",
        icon: <LayoutDashboard size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Staff Directory",
        href: "/sa/staff",
        icon: <Users size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Roles & Permissions",
        href: "/sa/roles",
        icon: <Shield size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Org & Tax Settings",
        href: "/sa/settings",
        icon: <Settings size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
    ],
  },
  {
    title: "Compliance & Operations",
    items: [
      {
        label: "GST Reports",
        href: "/sa/gst",
        icon: <FileSpreadsheet size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Audit Logs",
        href: "/sa/audit",
        icon: <ScrollText size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "System Health",
        href: "/sa/health",
        icon: <Activity size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
    ],
  },
];

function formatInr(amount: number): string {
  return `₹${amount.toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

function orderStatusBadgeClass(status: string): string {
  switch (status) {
    case "DELIVERED":
    case "PAID":
      return "pf-badge pf-badge--success";
    case "DISPATCHED":
    case "IN_TRANSIT":
    case "PACKED":
      return "pf-badge pf-badge--primary";
    case "CONFIRMED":
    case "PICKING":
      return "pf-badge pf-badge--info";
    case "CANCELLED":
    case "FAILED":
      return "pf-badge pf-badge--danger";
    default:
      return "pf-badge pf-badge--warning";
  }
}

function SuperAdminDashboardContent({ session }: { session: AuthPayload }) {
  const [users, setUsers] = useState<AdminUserItem[]>([]);
  const [totalUsers, setTotalUsers] = useState(0);
  const [warehouses, setWarehouses] = useState<WarehouseItem[]>([]);
  const [retailers, setRetailers] = useState<RetailerItem[]>([]);
  const [totalRetailers, setTotalRetailers] = useState(0);
  const [orders, setOrders] = useState<OrderSummaryItem[]>([]);
  const [totalOrders, setTotalOrders] = useState(0);
  const [systemHealth, setSystemHealth] = useState<SystemHealthData | null>(null);

  const [dateFilter, setDateFilter] = useState("30d");
  const [warehouseFilter, setWarehouseFilter] = useState("all");

  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [userData, whList, retData, ordData] = await Promise.all([
        fetchUsers(session.accessToken),
        fetchWarehouses(session.accessToken),
        fetchRetailers(session.accessToken),
        fetchRecentOrders(session.accessToken),
      ]);
      setUsers(userData.nodes);
      setTotalUsers(userData.totalCount);
      setWarehouses(whList);
      setRetailers(retData.nodes);
      setTotalRetailers(retData.totalCount);
      setOrders(ordData.nodes);
      setTotalOrders(ordData.totalCount);

      const healthRes = await Promise.allSettled([fetchSystemHealth(session.accessToken)]);
      if (healthRes[0].status === "fulfilled") {
        setSystemHealth(healthRes[0].value);
      }
    } catch (err) {
      if (err instanceof ApiClientError) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Failed to load Super Admin governance overview. Please retry.");
      }
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const metrics = useMemo(() => {
    const orderTotalValue = orders.reduce((acc, ord) => {
      const parsed = Number.parseFloat(ord.grandTotal);
      return acc + (Number.isFinite(parsed) ? parsed : 0);
    }, 0);
    const activeUsers = users.filter((u) => u.status === "ACTIVE").length;
    const activeWarehouses = warehouses.filter((w) => w.status === "ACTIVE").length;
    const verifiedRetailers = retailers.filter((r) => r.kycStatus === "VERIFIED").length;
    const pendingKyc = retailers.filter(
      (r) => r.kycStatus === "DRAFT" || r.kycStatus === "SUBMITTED" || r.kycStatus === "PENDING"
    ).length;
    const tradeHoldCount = retailers.filter((r) => r.tradeHold).length;
    const deliveredOrders = orders.filter((o) => o.status === "DELIVERED").length;
    const healthyComponents = systemHealth
      ? systemHealth.components.filter((c) => c.ok).length
      : 0;
    const totalComponents = systemHealth ? systemHealth.components.length : 0;
    const securityEventsCount = systemHealth
      ? Object.values(systemHealth.securityEvents24h ?? {}).reduce((a, b) => a + b, 0)
      : 0;

    return {
      orderTotalValue,
      activeUsers,
      activeWarehouses,
      verifiedRetailers,
      pendingKyc,
      tradeHoldCount,
      deliveredOrders,
      healthyComponents,
      totalComponents,
      securityEventsCount,
    };
  }, [orders, retailers, systemHealth, users, warehouses]);

  const scopeLabel = useMemo(() => {
    const periodText =
      dateFilter === "7d"
        ? "Last 7 Days"
        : dateFilter === "q4"
        ? "This Quarter"
        : dateFilter === "fy"
        ? "FY 2026–27"
        : "Last 30 Days";
    const whText =
      warehouseFilter === "all"
        ? `All Warehouses (${warehouses.length})`
        : warehouses.find((w) => w.id === warehouseFilter)?.name ?? "Selected Hub";
    return `Live Data · ${whText} · ${periodText}`;
  }, [dateFilter, warehouseFilter, warehouses]);

  if (loading) {
    return (
      <section aria-label="Loading super admin dashboard" aria-busy="true" className="pf-state-panel">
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
        <h2 className="pf-state-panel__title">Unable to Load Super Admin Dashboard</h2>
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
      {/* Scope & Global Filter Bar */}
      <section className="pf-card" aria-label="Governance scope and filters">
        <div className="pf-card__header">
          <div>
            <p className="pf-card__subtitle">
              Multi-branch wholesale sales, chemist KYC verification, credit exposure, stock health, and live platform operations.
            </p>
          </div>
          <span className="pf-badge pf-badge--primary">{scopeLabel}</span>
        </div>

        <div className="pf-toolbar">
          <div className="pf-toolbar-group__filters">
            <label>
              <span className="pf-sr-only">Global Date Filter</span>
              <select
                aria-label="Global Date Filter"
                className="pf-select pf-select--sm"
                value={dateFilter}
                onChange={(e) => setDateFilter(e.target.value)}
              >
                <option value="30d">Last 30 Days</option>
                <option value="7d">Last 7 Days</option>
                <option value="q4">This Quarter (Q4)</option>
                <option value="fy">Financial Year 2026–27</option>
              </select>
            </label>

            <label>
              <span className="pf-sr-only">Warehouse Filter</span>
              <select
                aria-label="Warehouse Filter"
                className="pf-select pf-select--sm"
                value={warehouseFilter}
                onChange={(e) => setWarehouseFilter(e.target.value)}
              >
                <option value="all">All Warehouses ({warehouses.length} Hubs)</option>
                {warehouses.map((wh) => (
                  <option key={wh.id} value={wh.id}>
                    {wh.code} — {wh.name}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="pf-toolbar-group__actions">
            <Link href="/sa/staff" className="pf-btn pf-btn--primary pf-btn--sm">
              <UserPlus size={14} strokeWidth={1.75} aria-hidden="true" />
              <span>Manage Staff</span>
            </Link>
            <Link href="/sa/gst" className="pf-btn pf-btn--secondary pf-btn--sm">
              <FileSpreadsheet size={14} strokeWidth={1.75} aria-hidden="true" />
              <span>GST Reports</span>
            </Link>
            <Link href="/sa/health" className="pf-btn pf-btn--secondary pf-btn--sm">
              <Server size={14} strokeWidth={1.75} aria-hidden="true" />
              <span>System Health</span>
            </Link>
            <button type="button" className="pf-btn pf-btn--ghost pf-btn--sm" onClick={() => void loadData()}>
              <RefreshCw size={14} strokeWidth={1.75} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>
      </section>

      {/* 8 Core Governance KPIs */}
      <section className="pf-kpi-grid pf-kpi-grid--4 pf-kpi-grid--flush" aria-label="Core Governance KPIs">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Order Volume (Recent)</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--success">
              <IndianRupee size={16} strokeWidth={1.75} aria-hidden="true" />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{formatInr(metrics.orderTotalValue)}</div>
          <div className="pf-stat-card__footer">
            <span className="pf-stat-card__meta pf-tabular-nums">{totalOrders} total orders</span>
            <Link href="/sa/gst" className="pf-link pf-link--sm">
              GST →
            </Link>
          </div>
        </article>

        <article className="pf-stat-card">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Total Orders</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--info">
              <Package size={16} strokeWidth={1.75} aria-hidden="true" />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{totalOrders.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__footer">
            <span className="pf-stat-card__meta pf-tabular-nums">{metrics.deliveredOrders} delivered</span>
            <Link href="/sa/health" className="pf-link pf-link--sm">
              Ops →
            </Link>
          </div>
        </article>

        <article className="pf-stat-card">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Retail Chemists</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--success">
              <Store size={16} strokeWidth={1.75} aria-hidden="true" />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{totalRetailers.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__footer">
            <span className="pf-stat-card__meta pf-tabular-nums">{metrics.verifiedRetailers} verified</span>
            <Link href="/sa/audit" className="pf-link pf-link--sm">
              Audit →
            </Link>
          </div>
        </article>

        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Pending Verification</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--warning">
              <ShieldAlert size={16} strokeWidth={1.75} aria-hidden="true" />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{metrics.pendingKyc.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__footer">
            <span className="pf-stat-card__meta">Chemist KYC queue</span>
            <Link href="/sa/staff" className="pf-link pf-link--sm">
              Review →
            </Link>
          </div>
        </article>

        <article className="pf-stat-card">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Platform Users</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--info">
              <Users size={16} strokeWidth={1.75} aria-hidden="true" />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{totalUsers.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__footer">
            <span className="pf-stat-card__meta pf-tabular-nums">{metrics.activeUsers} active in slice</span>
            <Link href="/sa/staff" className="pf-link pf-link--sm">
              Staff →
            </Link>
          </div>
        </article>

        <article className="pf-stat-card">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Trade Hold Chemists</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--warning">
              <Wallet size={16} strokeWidth={1.75} aria-hidden="true" />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{metrics.tradeHoldCount.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__footer">
            <span className="pf-stat-card__meta">Credit / compliance hold</span>
            <Link href="/sa/settings" className="pf-link pf-link--sm">
              Policy →
            </Link>
          </div>
        </article>

        <article className="pf-stat-card">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Active Warehouses</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--info">
              <Building2 size={16} strokeWidth={1.75} aria-hidden="true" />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{warehouses.length.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__footer">
            <span className="pf-stat-card__meta pf-tabular-nums">{metrics.activeWarehouses} active hubs</span>
            <a href="#warehouses" className="pf-link pf-link--sm">
              Hubs →
            </a>
          </div>
        </article>

        <article className="pf-stat-card">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Platform Health</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--success">
              <ShieldCheck size={16} strokeWidth={1.75} aria-hidden="true" />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">
            {systemHealth ? `${metrics.healthyComponents}/${metrics.totalComponents}` : "—"}
          </div>
          <div className="pf-stat-card__footer">
            <span className="pf-stat-card__meta pf-tabular-nums">
              {systemHealth ? `${systemHealth.outboxPending} outbox pending` : "Health check"}
            </span>
            <Link href="/sa/health" className="pf-link pf-link--sm">
              Health →
            </Link>
          </div>
        </article>
      </section>

      {/* Business Performance Trend + Critical Alert Panel */}
      <div className="pf-grid-2-1 pf-grid-gap-md">
        <section className="pf-chart-card">
          <div className="pf-chart-card__head">
            <div>
              <h2 className="pf-chart-card__title">Business Performance Trend</h2>
              <p className="pf-chart-card__subtitle">
                Weekly wholesale revenue (₹ Lakhs) and order velocity baseline
              </p>
            </div>
            <div className="pf-chart__legend">
              <span className="pf-chart__legend-item">
                <span className="pf-chart__legend-swatch" style={{ backgroundColor: "var(--chart-1)" }} />
                <span>Revenue (₹L)</span>
              </span>
              <span className="pf-chart__legend-item">
                <span className="pf-chart__legend-swatch" style={{ backgroundColor: "var(--chart-2)" }} />
                <span>Orders</span>
              </span>
            </div>
          </div>

          <div className="pf-table-wrap">
            <svg
              aria-label="Weekly wholesale sales and order trend chart"
              role="img"
              viewBox="0 0 640 220"
              style={{ width: "100%", height: "auto", display: "block" }}
            >
              <line stroke="var(--border-color)" strokeDasharray="3 3" x1="48" x2="610" y1="24" y2="24" />
              <line stroke="var(--border-color)" strokeDasharray="3 3" x1="48" x2="610" y1="74" y2="74" />
              <line stroke="var(--border-color)" strokeDasharray="3 3" x1="48" x2="610" y1="124" y2="124" />
              <line stroke="var(--border-color)" x1="48" x2="610" y1="174" y2="174" />
              <text fill="var(--text-muted)" fontSize="11" textAnchor="end" x="40" y="28">₹45L</text>
              <text fill="var(--text-muted)" fontSize="11" textAnchor="end" x="40" y="78">₹30L</text>
              <text fill="var(--text-muted)" fontSize="11" textAnchor="end" x="40" y="128">₹15L</text>
              <text fill="var(--text-muted)" fontSize="11" textAnchor="end" x="40" y="178">₹0</text>
              <rect fill="var(--chart-1)" height="86" rx="4" width="44" x="78" y="88" />
              <rect fill="var(--chart-1)" height="104" rx="4" width="44" x="172" y="70" />
              <rect fill="var(--chart-1)" height="96" rx="4" width="44" x="266" y="78" />
              <rect fill="var(--chart-1)" height="120" rx="4" width="44" x="360" y="54" />
              <rect fill="var(--chart-1)" height="128" rx="4" width="44" x="454" y="46" />
              <rect fill="var(--chart-1)" height="138" rx="4" width="44" x="548" y="36" />
              <polyline
                fill="none"
                points="100,109 194,96 288,102 382,79 476,72 570,60"
                stroke="var(--chart-2)"
                strokeWidth="2.5"
              />
              <circle cx="100" cy="109" fill="var(--chart-2)" r="4" />
              <circle cx="194" cy="96" fill="var(--chart-2)" r="4" />
              <circle cx="288" cy="102" fill="var(--chart-2)" r="4" />
              <circle cx="382" cy="79" fill="var(--chart-2)" r="4" />
              <circle cx="476" cy="72" fill="var(--chart-2)" r="4" />
              <circle cx="570" cy="60" fill="var(--chart-2)" r="4" />
              <text fill="var(--text-muted)" fontSize="11" textAnchor="middle" x="100" y="198">Wk 1</text>
              <text fill="var(--text-muted)" fontSize="11" textAnchor="middle" x="194" y="198">Wk 2</text>
              <text fill="var(--text-muted)" fontSize="11" textAnchor="middle" x="288" y="198">Wk 3</text>
              <text fill="var(--text-muted)" fontSize="11" textAnchor="middle" x="382" y="198">Wk 4</text>
              <text fill="var(--text-muted)" fontSize="11" textAnchor="middle" x="476" y="198">Wk 5</text>
              <text fill="var(--text-muted)" fontSize="11" textAnchor="middle" x="570" y="198">Wk 6</text>
            </svg>
          </div>
        </section>

        <section className="pf-card">
          <div className="pf-card__header">
            <h2 className="pf-card__title pf-inline-sm">
              <AlertOctagon size={16} strokeWidth={1.75} aria-hidden="true" />
              <span>Business Alerts</span>
            </h2>
            <span className="pf-badge pf-badge--warning pf-tabular-nums">
              {metrics.pendingKyc + metrics.tradeHoldCount} Items
            </span>
          </div>

          <div className="pf-stack-sm">
            <Link href="/sa/staff" className="pf-action-row">
              <div className="pf-action-row__lead">
                <div className="pf-action-row__body">
                  <div className="pf-action-row__title">Chemist KYC Queue</div>
                  <div className="pf-action-row__desc">Draft or pending license verification</div>
                </div>
              </div>
              <span className="pf-badge pf-badge--warning pf-tabular-nums">{metrics.pendingKyc} Pending</span>
            </Link>

            <Link href="/sa/health" className="pf-action-row">
              <div className="pf-action-row__lead">
                <div className="pf-action-row__body">
                  <div className="pf-action-row__title">Event Outbox Queue</div>
                  <div className="pf-action-row__desc">Asynchronous domain event backlog</div>
                </div>
              </div>
              <span className="pf-badge pf-badge--info pf-tabular-nums">
                {systemHealth ? `${systemHealth.outboxPending} Pending` : "Unknown"}
              </span>
            </Link>

            <Link href="/sa/audit" className="pf-action-row">
              <div className="pf-action-row__lead">
                <div className="pf-action-row__body">
                  <div className="pf-action-row__title">Security Events (24h)</div>
                  <div className="pf-action-row__desc">Auth, RBAC, and session audit events</div>
                </div>
              </div>
              <span className="pf-badge pf-badge--neutral pf-tabular-nums">
                {metrics.securityEventsCount} Events
              </span>
            </Link>

            <Link href="/sa/roles" className="pf-action-row">
              <div className="pf-action-row__lead">
                <div className="pf-action-row__body">
                  <div className="pf-action-row__title">RBAC Policy Matrix</div>
                  <div className="pf-action-row__desc">Review role grants &amp; scope boundaries</div>
                </div>
              </div>
              <span className="pf-badge pf-badge--primary">Governed</span>
            </Link>
          </div>
        </section>
      </div>

      {/* 3-Column Operational Summaries */}
      <div className="pf-grid-3 pf-grid-gap-md">
        <section className="pf-card">
          <div className="pf-card__header">
            <h2 className="pf-card__title">Governance &amp; Staff</h2>
            <Link href="/sa/staff" className="pf-link pf-link--sm">
              Directory →
            </Link>
          </div>
          <div className="pf-detail-card__kv-grid">
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">Total Accounts</span>
              <span className="pf-detail-card__kv-value pf-tabular-nums">{totalUsers.toLocaleString("en-IN")}</span>
            </div>
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">Active (Page)</span>
              <span className="pf-detail-card__kv-value pf-tabular-nums">{metrics.activeUsers}</span>
            </div>
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">RBAC Roles</span>
              <span className="pf-detail-card__kv-value">5 Scoped Roles</span>
            </div>
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">Org &amp; Tax</span>
              <Link href="/sa/settings" className="pf-link pf-link--sm">
                Configure →
              </Link>
            </div>
          </div>
        </section>

        <section className="pf-card">
          <div className="pf-card__header">
            <h2 className="pf-card__title">Compliance &amp; Tax</h2>
            <Link href="/sa/gst" className="pf-link pf-link--sm">
              GST Summary →
            </Link>
          </div>
          <div className="pf-detail-card__kv-grid">
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">Chemists Onboarded</span>
              <span className="pf-detail-card__kv-value pf-tabular-nums">{totalRetailers}</span>
            </div>
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">Verified Chemists</span>
              <span className="pf-detail-card__kv-value pf-tabular-nums">{metrics.verifiedRetailers}</span>
            </div>
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">Trade Holds</span>
              <span className="pf-detail-card__kv-value pf-tabular-nums">{metrics.tradeHoldCount}</span>
            </div>
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">Audit Trail</span>
              <Link href="/sa/audit" className="pf-link pf-link--sm">
                Inspect →
              </Link>
            </div>
          </div>
        </section>

        <section className="pf-card">
          <div className="pf-card__header">
            <h2 className="pf-card__title">System Infrastructure</h2>
            <Link href="/sa/health" className="pf-link pf-link--sm">
              Diagnostics →
            </Link>
          </div>
          <div className="pf-detail-card__kv-grid">
            {(systemHealth?.components ?? []).slice(0, 2).map((comp) => (
              <div key={comp.name} className="pf-detail-card__kv-item">
                <span className="pf-detail-card__kv-label pf-font-mono">{comp.name}</span>
                <span className={`pf-badge ${comp.ok ? "pf-badge--success" : "pf-badge--danger"}`}>
                  {comp.ok ? "Healthy" : "Degraded"}
                </span>
              </div>
            ))}
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">Outbox Pending</span>
              <span className="pf-detail-card__kv-value pf-tabular-nums">
                {systemHealth ? systemHealth.outboxPending : "—"}
              </span>
            </div>
            <div className="pf-detail-card__kv-item">
              <span className="pf-detail-card__kv-label">Active Hubs</span>
              <span className="pf-detail-card__kv-value pf-tabular-nums">{metrics.activeWarehouses}</span>
            </div>
          </div>
        </section>
      </div>

      {/* Recent Wholesale Orders + Staff Directory */}
      <div className="pf-grid-2-1 pf-grid-gap-md">
        <section className="pf-table-card">
          <div className="pf-card__header">
            <h2 className="pf-card__title">Recent Wholesale Orders</h2>
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{orders.length} shown</span>
          </div>
          {orders.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <p className="pf-state-panel__desc">No wholesale orders have been placed yet.</p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table pf-table-std">
                <thead>
                  <tr>
                    <th>Order ID</th>
                    <th>Payment</th>
                    <th className="pf-text-right">Amount</th>
                    <th>Status</th>
                    <th className="pf-tabular-nums">Placed</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map((ord) => (
                    <tr key={ord.id}>
                      <td className="pf-font-mono">{ord.orderNumber}</td>
                      <td>{ord.paymentMode}</td>
                      <td className="pf-tabular-nums pf-text-right">
                        {formatInr(Number.parseFloat(ord.grandTotal) || 0)}
                      </td>
                      <td>
                        <span className={orderStatusBadgeClass(ord.status)}>{ord.status}</span>
                      </td>
                      <td className="pf-tabular-nums">
                        {new Date(ord.placedAt).toLocaleDateString("en-IN")}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <section className="pf-card">
          <div className="pf-card__header">
            <h2 className="pf-card__title">Recent Chemists</h2>
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{retailers.length} shown</span>
          </div>
          {retailers.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <p className="pf-state-panel__desc">No retail chemists registered.</p>
            </div>
          ) : (
            <div className="pf-stack-sm">
              {retailers.slice(0, 5).map((ret) => (
                <div key={ret.id} className="pf-action-row">
                  <div className="pf-action-row__lead">
                    <div className="pf-action-row__body">
                      <div className="pf-action-row__title">{ret.tradeName || ret.legalName}</div>
                      <div className="pf-action-row__desc pf-font-mono">
                        {ret.code} {ret.phone ? `· ${ret.phone}` : ""}
                      </div>
                    </div>
                  </div>
                  <span
                    className={`pf-badge ${
                      ret.kycStatus === "VERIFIED" ? "pf-badge--success" : "pf-badge--warning"
                    }`}
                  >
                    {ret.kycStatus}
                  </span>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>

      {/* Staff & Account Directory */}
      <section id="staff" className="pf-table-card">
        <div className="pf-card__header">
          <h2 className="pf-card__title">Staff &amp; Account Directory</h2>
          <div className="pf-inline-sm">
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{users.length} shown</span>
            <Link href="/sa/staff" className="pf-link pf-link--sm">
              Open Full Directory →
            </Link>
          </div>
        </div>
        {users.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <p className="pf-state-panel__desc">No user accounts returned.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table-std">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Role</th>
                  <th>Email / Phone</th>
                  <th>Status</th>
                  <th className="pf-tabular-nums">Last Login</th>
                </tr>
              </thead>
              <tbody>
                {users.map((user) => (
                  <tr key={user.id}>
                    <td>{user.displayName}</td>
                    <td>
                      <span className="pf-badge pf-badge--info">{user.roleCode}</span>
                    </td>
                    <td className="pf-font-mono">{user.email || user.phone || "—"}</td>
                    <td>
                      <span
                        className={`pf-badge ${
                          user.status === "ACTIVE" ? "pf-badge--success" : "pf-badge--warning"
                        }`}
                      >
                        {user.status}
                      </span>
                    </td>
                    <td className="pf-tabular-nums">
                      {user.lastLoginAt
                        ? new Date(user.lastLoginAt).toLocaleDateString("en-IN")
                        : "Never"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Warehouse Hubs */}
      <section id="warehouses" className="pf-table-card">
        <div className="pf-card__header">
          <h2 className="pf-card__title">Warehouse Hubs</h2>
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">{warehouses.length} hubs</span>
        </div>
        {warehouses.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <p className="pf-state-panel__desc">No warehouses configured.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table-std">
              <thead>
                <tr>
                  <th>Code</th>
                  <th>Warehouse Name</th>
                  <th>State</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {warehouses.map((wh) => (
                  <tr key={wh.id}>
                    <td className="pf-font-mono">{wh.code}</td>
                    <td>{wh.name}</td>
                    <td className="pf-font-mono">{wh.stateCode}</td>
                    <td>
                      <span
                        className={`pf-badge ${
                          wh.status === "ACTIVE" ? "pf-badge--success" : "pf-badge--neutral"
                        }`}
                      >
                        <CheckCircle2 size={12} strokeWidth={1.75} aria-hidden="true" />
                        <span>{wh.status}</span>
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

export default function SuperAdminDashboardPage() {
  return (
    <AppShell
      roleLabel="Super Admin"
      allowedRoles={["SUPER_ADMIN"]}
      navGroups={SA_NAV_GROUPS}
      pageTitle="Super Admin Governance Dashboard"
      breadcrumbs={[{ label: "Super Admin" }, { label: "SA-01 Dashboard" }]}
    >
      {(session) => <SuperAdminDashboardContent session={session} />}
    </AppShell>
  );
}

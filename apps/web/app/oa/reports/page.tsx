"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  BarChart3,
  ClipboardList,
  CreditCard,
  Download,
  Inbox,
  LayoutDashboard,
  RefreshCw,
  Search,
  Truck,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  fetchDashboardMetrics,
  fetchPaymentCollectionReports,
  type DashboardKind,
  type DashboardMetricsResult,
  type ReportTableResult,
} from "../../../lib/governance";
import { fetchWarehouses, type WarehouseItem } from "../../../lib/warehouse";

const OA_NAV_GROUPS: NavGroup[] = [
  {
    title: "Operations",
    items: [
      { label: "Operations Dashboard", href: "/oa", icon: <LayoutDashboard size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Order Management", href: "/oa/orders", icon: <ClipboardList size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Credit Limit Management", href: "/oa/credit", icon: <CreditCard size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Delivery Riders", href: "/oa/riders", icon: <Truck size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Reports & Metrics", href: "/oa/reports", icon: <BarChart3 size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
];

const REPORT_DOMAINS: Array<{ kind: DashboardKind; title: string; desc: string }> = [
  {
    kind: "FINANCE",
    title: "Collections & Ageing",
    desc: "Cash, UPI, and NEFT collections plus overdue receivable buckets.",
  },
  {
    kind: "OPERATIONS",
    title: "Sales & Order Velocity",
    desc: "Net billed sales, chemist order frequency, and fulfillment mix.",
  },
  {
    kind: "INVENTORY",
    title: "Inventory & Batch Valuation",
    desc: "Warehouse-wise stock on hand, slow movers, and near-expiry value.",
  },
  {
    kind: "DELIVERY",
    title: "Delivery SLA & Trips",
    desc: "Trip turnaround, stop completion rates, and rider dispatch metrics.",
  },
  {
    kind: "RETAIL",
    title: "Retail Chemist Network",
    desc: "Active retail accounts, KYC throughput, and credit utilization.",
  },
];

function formatCell(value: unknown, type: string): string {
  if (value === null || value === undefined) return "—";
  if (type === "currency" || type === "decimal") {
    const num = Number(value);
    if (!Number.isNaN(num)) {
      return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        minimumFractionDigits: 2,
      }).format(num);
    }
  }
  return String(value);
}

function downloadCsv(filename: string, content: string) {
  const blob = new Blob([content], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function OaReportsContent({ session }: { session: AuthPayload }) {
  const today = new Date().toISOString().slice(0, 10);
  const monthStart = `${today.slice(0, 8)}01`;

  const [dashboard, setDashboard] = useState<DashboardKind>("FINANCE");
  const [warehouseId, setWarehouseId] = useState("");
  const [dateFrom, setDateFrom] = useState(monthStart);
  const [dateTo, setDateTo] = useState(today);
  const [searchQuery, setSearchQuery] = useState("");
  const [warehouses, setWarehouses] = useState<WarehouseItem[]>([]);
  const [metrics, setMetrics] = useState<DashboardMetricsResult | null>(null);
  const [report, setReport] = useState<ReportTableResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadReports = useCallback(
    async (overrideKind?: DashboardKind) => {
      const targetKind = overrideKind ?? dashboard;
      setLoading(true);
      setErrorMessage(null);
      try {
        const [whList, m, r] = await Promise.all([
          warehouses.length > 0 ? Promise.resolve(warehouses) : fetchWarehouses(session.accessToken),
          fetchDashboardMetrics(targetKind, warehouseId || null, dateFrom, dateTo, session.accessToken),
          fetchPaymentCollectionReports(dateTo, warehouseId || null, session.accessToken),
        ]);
        if (warehouses.length === 0) setWarehouses(whList);
        setMetrics(m);
        setReport(r);
      } catch (err) {
        setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load operational reports.");
      } finally {
        setLoading(false);
      }
    },
    [dashboard, dateFrom, dateTo, session.accessToken, warehouseId, warehouses]
  );

  useEffect(() => {
    void loadReports();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const filteredRows = useMemo(() => {
    if (!report) return [];
    const q = searchQuery.trim().toLowerCase();
    if (!q) return report.rows;
    return report.rows.filter((row) =>
      report.columns.some((col) => String(row[col.key] ?? "").toLowerCase().includes(q))
    );
  }, [report, searchQuery]);

  function handleExportCsv() {
    if (!report || filteredRows.length === 0) return;
    const header = report.columns.map((c) => `"${c.label.replace(/"/g, '""')}"`).join(",");
    const lines = filteredRows.map((row) =>
      report.columns
        .map((c) => `"${String(row[c.key] ?? "").replace(/"/g, '""')}"`)
        .join(",")
    );
    downloadCsv(`oa-payment-collection-${dateTo}.csv`, [header, ...lines].join("\n"));
  }

  if (loading) {
    return (
      <section aria-label="Loading reports" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && !metrics && !report) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Reports</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadReports()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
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

      <section className="pf-card">
        <div className="pf-card__body">
          <div className="pf-toolbar-group">
            <div className="pf-field">
              <label htmlFor="rep-kind" className="pf-label">Metrics Domain</label>
              <select
                id="rep-kind"
                className="pf-select"
                value={dashboard}
                onChange={(e) => setDashboard(e.target.value as DashboardKind)}
              >
                <option value="FINANCE">FINANCE</option>
                <option value="OPERATIONS">OPERATIONS</option>
                <option value="INVENTORY">INVENTORY</option>
                <option value="DELIVERY">DELIVERY</option>
                <option value="RETAIL">RETAIL</option>
              </select>
            </div>
            <div className="pf-field">
              <label htmlFor="rep-wh" className="pf-label">Warehouse</label>
              <select
                id="rep-wh"
                className="pf-select"
                value={warehouseId}
                onChange={(e) => setWarehouseId(e.target.value)}
              >
                <option value="">All Warehouses</option>
                {warehouses.map((wh) => (
                  <option key={wh.id} value={wh.id}>
                    {wh.code} — {wh.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="pf-field">
              <label htmlFor="rep-from" className="pf-label">From</label>
              <input
                id="rep-from"
                type="date"
                className="pf-input pf-tabular-nums"
                value={dateFrom}
                onChange={(e) => setDateFrom(e.target.value)}
              />
            </div>
            <div className="pf-field">
              <label htmlFor="rep-to" className="pf-label">To / As Of</label>
              <input
                id="rep-to"
                type="date"
                className="pf-input pf-tabular-nums"
                value={dateTo}
                onChange={(e) => setDateTo(e.target.value)}
              />
            </div>
            <div className="pf-cluster-sm">
              <button type="button" className="pf-btn pf-btn--primary" onClick={() => void loadReports()}>
                <RefreshCw size={15} aria-hidden="true" />
                <span>Run Reports</span>
              </button>
              <button
                type="button"
                className="pf-btn pf-btn--secondary"
                disabled={!report || filteredRows.length === 0}
                onClick={handleExportCsv}
              >
                <Download size={15} aria-hidden="true" />
                <span>Export CSV</span>
              </button>
            </div>
          </div>
        </div>
      </section>

      {metrics && (
        <section
          className={`pf-kpi-grid ${metrics.tiles.length === 3 ? "pf-kpi-grid--3" : "pf-kpi-grid--4"}`}
          aria-label="Dashboard Metrics"
        >
          {metrics.tiles.length === 0 ? (
            <div className="pf-state-panel">
              <p className="pf-state-panel__desc">No metric tiles returned for {metrics.kind}.</p>
            </div>
          ) : (
            metrics.tiles.map((tile) => (
              <article key={tile.key} className="pf-stat-card pf-stat-card--accent-emerald">
                <div className="pf-stat-card__top">
                  <span className="pf-stat-card__label">{tile.label}</span>
                </div>
                <div className="pf-stat-card__value pf-tabular-nums">
                  {tile.unit === "INR" ? formatCell(tile.value, "currency") : tile.value}
                  {tile.unit && tile.unit !== "INR" ? ` ${tile.unit}` : ""}
                </div>
                {tile.trend && (
                  <div className="pf-stat-card__meta">
                    <span className="pf-stat-card__delta pf-tabular-nums">Trend: {tile.trend}%</span>
                  </div>
                )}
              </article>
            ))
          )}
        </section>
      )}

      <section className="pf-table-card">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <div>
              <h2 className="pf-card__title">Payment Collection &amp; Ageing Report</h2>
              <p className="pf-card__subtitle pf-tabular-nums">
                {report ? `Generated ${new Date(report.generatedAt).toLocaleString("en-IN")}` : "Collection breakdown"}
              </p>
            </div>
          </div>
          <div className="pf-table-toolbar__actions">
            <div className="pf-search">
              <Search size={15} className="pf-search__icon" aria-hidden="true" />
              <input
                type="search"
                className="pf-input"
                aria-label="Search collection rows"
                placeholder="Search collection rows..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
            {report?.truncated && <span className="pf-badge pf-badge--warning">Truncated</span>}
          </div>
        </div>

        {!report || filteredRows.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={28} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Collection Rows</h3>
            <p className="pf-state-panel__desc">No payment collection data was found for the selected period.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  {report.columns.map((col) => (
                    <th
                      key={col.key}
                      className={`pf-table__th ${
                        col.type === "number" || col.type === "currency" || col.type === "decimal"
                          ? "pf-table__th--numeric"
                          : ""
                      }`}
                    >
                      {col.label}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filteredRows.map((row, idx) => (
                  <tr key={idx} className="pf-table__row">
                    {report.columns.map((col) => {
                      const isNumeric =
                        col.type === "number" || col.type === "currency" || col.type === "decimal";
                      return (
                        <td
                          key={col.key}
                          className={`pf-table__td ${isNumeric ? "pf-table__td--numeric pf-tabular-nums" : ""}`}
                        >
                          {formatCell(row[col.key], col.type)}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="pf-stack-md" aria-label="Operational Reports Hub">
        <div className="pf-section-header">
          <h2 className="pf-section-header__title">Operational Reports &amp; Export Hub</h2>
          <p className="pf-section-header__subtitle">
            Switch analytics domain to inspect live operational KPIs across branches and warehouses.
          </p>
        </div>
        <div className="pf-grid-3">
          {REPORT_DOMAINS.map((item) => {
            const active = dashboard === item.kind;
            return (
              <button
                key={item.kind}
                type="button"
                className={`pf-card pf-card--interactive ${active ? "pf-option-card is-selected" : ""}`}
                onClick={() => {
                  setDashboard(item.kind);
                  void loadReports(item.kind);
                }}
              >
                <div className="pf-card__header">
                  <h3 className="pf-card__title">{item.title}</h3>
                  <span className={`pf-badge ${active ? "pf-badge--primary" : "pf-badge--neutral"}`}>
                    {item.kind}
                  </span>
                </div>
                <div className="pf-card__body">
                  <p className="pf-card__subtitle">{item.desc}</p>
                </div>
              </button>
            );
          })}
        </div>
      </section>
    </div>
  );
}

export default function OaReportsPage() {
  return (
    <AppShell
      roleLabel="Operations Admin"
      allowedRoles={["ADMIN", "SUPER_ADMIN"]}
      navGroups={OA_NAV_GROUPS}
      pageTitle="Payment Collection & Reports Hub"
      breadcrumbs={[{ label: "Operations", href: "/oa" }, { label: "Reports" }]}
    >
      {(session) => <OaReportsContent session={session} />}
    </AppShell>
  );
}

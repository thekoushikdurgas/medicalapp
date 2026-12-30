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
  decideWarehouseAudit,
  fetchStockAudits,
  fetchWarehouses,
  startWarehouseAudit,
  type StockAuditItem,
  type WarehouseItem,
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

const AUDIT_STATUS_TABS = [
  { key: "ALL", label: "All Sessions" },
  { key: "SUBMITTED", label: "Submitted (Review)" },
  { key: "IN_PROGRESS", label: "In Progress" },
  { key: "APPROVED", label: "Approved" },
  { key: "CANCELLED", label: "Rejected / Cancelled" },
];

function auditStatusBadgeClass(status: string): string {
  switch (status) {
    case "APPROVED":
    case "CLOSED":
      return "pf-badge pf-badge--success";
    case "SUBMITTED":
      return "pf-badge pf-badge--warning";
    case "CANCELLED":
    case "REJECTED":
      return "pf-badge pf-badge--danger";
    default:
      return "pf-badge pf-badge--info";
  }
}

function StockAuditContent({ session }: { session: AuthPayload }) {
  const [warehouses, setWarehouses] = useState<WarehouseItem[]>([]);
  const [selectedWhId, setSelectedWhId] = useState("");
  const [auditType, setAuditType] = useState<"CYCLE_COUNT" | "FULL">("CYCLE_COUNT");
  const [audits, setAudits] = useState<StockAuditItem[]>([]);
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [inspectedAudit, setInspectedAudit] = useState<StockAuditItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [whList, auditList] = await Promise.all([
        warehouses.length > 0 ? Promise.resolve(warehouses) : fetchWarehouses(session.accessToken),
        fetchStockAudits(session.accessToken),
      ]);
      if (warehouses.length === 0) {
        setWarehouses(whList);
        if (!selectedWhId && whList[0]?.id) setSelectedWhId(whList[0].id);
      }
      setAudits(auditList);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load stock audits.");
    } finally {
      setLoading(false);
    }
  }, [selectedWhId, session.accessToken, warehouses]);

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const kpis = useMemo(() => {
    const submitted = audits.filter((a) => a.status === "SUBMITTED").length;
    const approved = audits.filter((a) => a.status === "APPROVED" || a.status === "CLOSED").length;
    const inProgress = audits.filter((a) => a.status !== "SUBMITTED" && a.status !== "APPROVED" && a.status !== "CLOSED" && a.status !== "CANCELLED").length;
    return { total: audits.length, submitted, approved, inProgress };
  }, [audits]);

  const filteredAudits = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return audits.filter((a) => {
      if (statusFilter !== "ALL" && a.status !== statusFilter) return false;
      if (!q) return true;
      return a.auditNumber.toLowerCase().includes(q) || a.auditType.toLowerCase().includes(q);
    });
  }, [audits, searchQuery, statusFilter]);

  async function handleStartAudit() {
    if (!selectedWhId) {
      setErrorMessage("Select a warehouse to start a stock audit.");
      return;
    }
    setBusy(true);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const res = await startWarehouseAudit(selectedWhId, auditType, session.accessToken);
      setActionMessage(`Started ${auditType} audit ${res.auditNumber} (${res.status}).`);
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to start stock audit.");
    } finally {
      setBusy(false);
    }
  }

  async function handleDecision(id: string, decision: "APPROVE" | "REJECT") {
    setBusy(true);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const res = await decideWarehouseAudit(
        id,
        decision,
        decision === "REJECT" ? "Recount required" : "Variance approved",
        session.accessToken
      );
      setActionMessage(`Stock audit updated to ${res.status}.`);
      setInspectedAudit(null);
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to update stock audit.");
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading stock audits" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && audits.length === 0 && warehouses.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Stock Audits</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void load()}>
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

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Stock Audit KPIs">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Total Audit Sessions</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.total}</div>
          <div className="pf-stat-card__meta"><span>Cycle &amp; full counts</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Submitted for Review</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.submitted}</div>
          <div className="pf-stat-card__meta"><span>Awaiting variance decision</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">In Progress</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.inProgress}</div>
          <div className="pf-stat-card__meta"><span>Active shelf counts</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Approved / Closed</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.approved}</div>
          <div className="pf-stat-card__meta"><span>Reconciled to ledger</span></div>
        </article>
      </section>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Start Physical Stock Audit</h2>
            <p className="pf-card__subtitle">
              Initiate a Cycle Count or Full Warehouse physical shelf audit to reconcile system vs. physical stock.
            </p>
          </div>
        </div>
        <div className="pf-card__body">
          <div className="pf-toolbar-group">
            <div className="pf-field">
              <label htmlFor="audit-wh" className="pf-label">Warehouse</label>
              <select
                id="audit-wh"
                className="pf-select"
                value={selectedWhId}
                onChange={(e) => setSelectedWhId(e.target.value)}
                disabled={busy}
              >
                {warehouses.map((wh) => (
                  <option key={wh.id} value={wh.id}>
                    {wh.code} — {wh.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="pf-field">
              <label htmlFor="audit-type" className="pf-label">Audit Type</label>
              <select
                id="audit-type"
                className="pf-select"
                value={auditType}
                onChange={(e) => setAuditType(e.target.value as "CYCLE_COUNT" | "FULL")}
                disabled={busy}
              >
                <option value="CYCLE_COUNT">CYCLE_COUNT</option>
                <option value="FULL">FULL</option>
              </select>
            </div>

            <button type="button" disabled={busy} className="pf-btn pf-btn--primary" onClick={() => void handleStartAudit()}>
              <ClipboardCheck size={15} aria-hidden="true" />
              <span>Start Audit</span>
            </button>
            <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void load()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>
      </section>

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Audit status filter">
        {AUDIT_STATUS_TABS.map((tab) => {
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
            <h2 className="pf-card__title">Physical Stock Audits</h2>
            <div className="pf-search">
              <Search size={15} className="pf-search__icon" aria-hidden="true" />
              <input
                type="search"
                className="pf-input"
                aria-label="Search audits"
                placeholder="Search audit # or type..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
          </div>
          <div className="pf-table-toolbar__actions">
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{filteredAudits.length} sessions</span>
          </div>
        </div>

        {filteredAudits.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={26} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Stock Audits Found</h3>
            <p className="pf-state-panel__desc">No physical stock audits match the selected filter.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Audit #</th>
                  <th className="pf-table__th">Type</th>
                  <th className="pf-table__th">Status</th>
                  <th className="pf-table__th">Started</th>
                  <th className="pf-table__th pf-table__th--actions">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredAudits.map((a) => (
                  <tr key={a.id} className="pf-table__row">
                    <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">{a.auditNumber}</td>
                    <td className="pf-table__td">
                      <span className="pf-badge pf-badge--neutral">{a.auditType}</span>
                    </td>
                    <td className="pf-table__td">
                      <span className={auditStatusBadgeClass(a.status)}>{a.status}</span>
                    </td>
                    <td className="pf-table__td pf-tabular-nums">
                      {new Date(a.createdAt).toLocaleDateString("en-IN")}
                    </td>
                    <td className="pf-table__td pf-table__td--actions">
                      <div className="pf-table__actions">
                        {a.status === "SUBMITTED" && (
                          <>
                            <button
                              type="button"
                              disabled={busy}
                              className="pf-btn pf-btn--primary pf-btn--sm"
                              onClick={() => void handleDecision(a.id, "APPROVE")}
                            >
                              Approve
                            </button>
                            <button
                              type="button"
                              disabled={busy}
                              className="pf-btn pf-btn--danger pf-btn--sm"
                              onClick={() => void handleDecision(a.id, "REJECT")}
                            >
                              Reject
                            </button>
                          </>
                        )}
                        <button
                          type="button"
                          className="pf-btn pf-btn--ghost pf-btn--sm"
                          onClick={() => setInspectedAudit(a)}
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

      {inspectedAudit && (
        <div
          className="pf-drawer-backdrop"
          role="presentation"
          onClick={(e) => {
            if (e.target === e.currentTarget) setInspectedAudit(null);
          }}
        >
          <aside className="pf-drawer" role="dialog" aria-modal="true" aria-labelledby="wh-audit-drawer-title">
            <div className="pf-drawer__header">
              <div>
                <h2 id="wh-audit-drawer-title" className="pf-drawer__title pf-font-mono">
                  {inspectedAudit.auditNumber}
                </h2>
                <p className="pf-card__subtitle">{inspectedAudit.auditType} Session</p>
              </div>
              <button
                type="button"
                className="pf-icon-btn pf-icon-btn--ghost"
                aria-label="Close audit details"
                onClick={() => setInspectedAudit(null)}
              >
                <X size={16} aria-hidden="true" />
              </button>
            </div>
            <div className="pf-drawer__body">
              <div className="pf-detail-card__kv-grid">
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Status</span>
                  <span className={auditStatusBadgeClass(inspectedAudit.status)}>{inspectedAudit.status}</span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Audit Type</span>
                  <span className="pf-detail-card__kv-value">{inspectedAudit.auditType}</span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Started At</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {new Date(inspectedAudit.createdAt).toLocaleString("en-IN")}
                  </span>
                </div>
              </div>
            </div>
            <div className="pf-drawer__footer">
              {inspectedAudit.status === "SUBMITTED" && (
                <>
                  <button
                    type="button"
                    disabled={busy}
                    className="pf-btn pf-btn--danger"
                    onClick={() => void handleDecision(inspectedAudit.id, "REJECT")}
                  >
                    Reject
                  </button>
                  <button
                    type="button"
                    disabled={busy}
                    className="pf-btn pf-btn--primary"
                    onClick={() => void handleDecision(inspectedAudit.id, "APPROVE")}
                  >
                    Approve Variance
                  </button>
                </>
              )}
              <button type="button" className="pf-btn pf-btn--secondary" onClick={() => setInspectedAudit(null)}>
                Close
              </button>
            </div>
          </aside>
        </div>
      )}
    </div>
  );
}

export default function WarehouseAuditPage() {
  return (
    <AppShell
      roleLabel="Warehouse Operator"
      allowedRoles={["WAREHOUSE", "ADMIN", "SUPER_ADMIN"]}
      navGroups={WH_NAV_GROUPS}
      pageTitle="Stock Audit & Cycle Count"
      breadcrumbs={[{ label: "Warehouse Hub", href: "/wh" }, { label: "WH-18 Stock Audit" }]}
    >
      {(session) => <StockAuditContent session={session} />}
    </AppShell>
  );
}

"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Boxes,
  ClipboardCheck,
  ClipboardList,
  FileText,
  IndianRupee,
  LayoutDashboard,
  PackagePlus,
  RefreshCw,
  RotateCcw,
  Scale,
  Search,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  fetchChallanReturns,
  fetchSalesReturns,
  issueReturnCreditNote,
  reviewSalesReturn,
  type ReturnSummaryItem,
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

type ReturnTab = "sales" | "challan";

function WarehouseReturnsContent({ session }: { session: AuthPayload }) {
  const [activeTab, setActiveTab] = useState<ReturnTab>("sales");
  const [salesReturns, setSalesReturns] = useState<ReturnSummaryItem[]>([]);
  const [challanReturns, setChallanReturns] = useState<ReturnSummaryItem[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [sr, cr] = await Promise.all([
        fetchSalesReturns(session.accessToken),
        fetchChallanReturns(session.accessToken),
      ]);
      setSalesReturns(sr);
      setChallanReturns(cr);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load returns.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleReview(id: string, decision: "APPROVE" | "REJECT") {
    setBusyId(id);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const res = await reviewSalesReturn(
        id,
        decision,
        decision === "REJECT" ? "Rejected by Warehouse" : "Approved for inspection",
        session.accessToken
      );
      setActionMessage(`Return request updated to ${res.status}.`);
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to review return request.");
    } finally {
      setBusyId(null);
    }
  }

  async function handleIssueCreditNote(id: string) {
    setBusyId(id);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const cn = await issueReturnCreditNote(id, session.accessToken);
      setActionMessage(`Issued Credit Note ${cn.creditNoteNumber} (₹${cn.grandTotal}).`);
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to issue credit note.");
    } finally {
      setBusyId(null);
    }
  }

  const rows = activeTab === "sales" ? salesReturns : challanReturns;

  const filteredRows = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return rows;
    return rows.filter(
      (r) =>
        r.returnNumber.toLowerCase().includes(q) ||
        r.reasonCode.toLowerCase().includes(q) ||
        r.status.toLowerCase().includes(q)
    );
  }, [rows, searchQuery]);

  const pendingReviewCount = useMemo(
    () => salesReturns.filter((r) => r.status === "REQUESTED").length,
    [salesReturns]
  );

  const approvedOrCreditedCount = useMemo(
    () => salesReturns.filter((r) => r.status === "APPROVED" || r.status === "INSPECTED" || r.status === "CREDITED").length,
    [salesReturns]
  );

  if (loading) {
    return (
      <section aria-label="Loading returns" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && salesReturns.length === 0 && challanReturns.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Returns</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void load()}>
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
      {actionMessage && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{actionMessage}</span>
        </div>
      )}

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Returns KPI summary">
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Invoice Returns</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{salesReturns.length}</div>
          <div className="pf-stat-card__meta"><span>WH-36 post-invoice workflow</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Challan Returns</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{challanReturns.length}</div>
          <div className="pf-stat-card__meta"><span>WH-32 pre-invoice restock</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Pending Review</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{pendingReviewCount}</div>
          <div className="pf-stat-card__meta"><span>Awaiting warehouse decision</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Approved / Credited</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{approvedOrCreditedCount}</div>
          <div className="pf-stat-card__meta"><span>WH-37 credit note eligible</span></div>
        </article>
      </section>

      <div className={`pf-alert ${activeTab === "challan" ? "pf-alert--warning" : "pf-alert--info"}`}>
        <span>
          {activeTab === "challan"
            ? "Pre-Invoice Challan Returns (WH-32): Returned items adjust billable challan quantities and restock batches without generating a GST credit note."
            : "Post-Invoice Sales Returns (WH-36 / WH-37): Approve returned stock for inspection, then issue a GST Credit Note to credit the retailer ledger."}
        </span>
      </div>

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Return type">
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "sales"}
          className={`pf-tabs__tab ${activeTab === "sales" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("sales")}
        >
          <span>Invoice Returns ({salesReturns.length})</span>
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "challan"}
          className={`pf-tabs__tab ${activeTab === "challan" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("challan")}
        >
          <span>Challan Returns ({challanReturns.length})</span>
        </button>
      </div>

      <section className="pf-table-card">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <div>
              <h2 className="pf-card__title">
                {activeTab === "sales" ? "Post-Invoice Sales Returns" : "Pre-Invoice Challan Returns"}
              </h2>
              <p className="pf-card__subtitle">
                {activeTab === "sales"
                  ? "Review requested returns and issue GST credit notes."
                  : "Doorstep rejections reconciled directly back into batch stock."}
              </p>
            </div>
          </div>
          <div className="pf-table-toolbar__actions">
            <div className="pf-search">
              <Search size={15} className="pf-search__icon" aria-hidden="true" />
              <input
                type="search"
                className="pf-input"
                aria-label="Search returns"
                placeholder="Search return #, reason, status..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{filteredRows.length} records</span>
            <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void load()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>
        {filteredRows.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <h3 className="pf-state-panel__title">No Return Records</h3>
            <p className="pf-state-panel__desc">
              {rows.length === 0 ? "No return records found." : "Try clearing your search filter."}
            </p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Return #</th>
                  <th className="pf-table__th">Reason</th>
                  <th className="pf-table__th">Status</th>
                  <th className="pf-table__th">Created</th>
                  {activeTab === "sales" && <th className="pf-table__th">Actions</th>}
                </tr>
              </thead>
              <tbody>
                {filteredRows.map((r) => (
                  <tr key={r.id} className="pf-table__row">
                    <td className="pf-table__td pf-table__cell-mono">{r.returnNumber}</td>
                    <td className="pf-table__td">{r.reasonCode}</td>
                    <td className="pf-table__td">
                      <span
                        className={`pf-badge ${
                          r.status === "APPROVED" || r.status === "CREDITED"
                            ? "pf-badge--success"
                            : r.status === "REJECTED"
                            ? "pf-badge--danger"
                            : "pf-badge--warning"
                        }`}
                      >
                        {r.status}
                      </span>
                    </td>
                    <td className="pf-table__td pf-tabular-nums">
                      {new Date(r.createdAt).toLocaleDateString("en-IN")}
                    </td>
                    {activeTab === "sales" && (
                      <td className="pf-table__td">
                        {r.status === "REQUESTED" && (
                          <div className="pf-btn-group pf-btn-group--attached">
                            <button
                              type="button"
                              disabled={busyId === r.id}
                              className="pf-btn pf-btn--primary pf-btn--sm"
                              onClick={() => void handleReview(r.id, "APPROVE")}
                            >
                              Approve
                            </button>
                            <button
                              type="button"
                              disabled={busyId === r.id}
                              className="pf-btn pf-btn--danger pf-btn--sm"
                              onClick={() => void handleReview(r.id, "REJECT")}
                            >
                              Reject
                            </button>
                          </div>
                        )}
                        {(r.status === "APPROVED" || r.status === "INSPECTED") && (
                          <button
                            type="button"
                            disabled={busyId === r.id}
                            className="pf-btn pf-btn--primary pf-btn--sm"
                            onClick={() => void handleIssueCreditNote(r.id)}
                          >
                            {busyId === r.id ? "Issuing..." : "Issue Credit Note"}
                          </button>
                        )}
                      </td>
                    )}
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

export default function WarehouseReturnsPage() {
  return (
    <AppShell
      roleLabel="Warehouse Operator"
      allowedRoles={["WAREHOUSE", "ADMIN", "SUPER_ADMIN"]}
      navGroups={WH_NAV_GROUPS}
      pageTitle="Returns Management"
      breadcrumbs={[{ label: "Warehouse Hub", href: "/wh" }, { label: "WH-32 / WH-36 / WH-37 Returns" }]}
    >
      {(session) => <WarehouseReturnsContent session={session} />}
    </AppShell>
  );
}

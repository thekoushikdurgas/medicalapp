"use client";

import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import {
  BarChart3,
  ClipboardList,
  CreditCard,
  Inbox,
  LayoutDashboard,
  RefreshCw,
  Search,
  ShieldCheck,
  Truck,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import {
  fetchCreditApplications,
  fetchRetailers,
  reviewCreditApp,
  updateRetailerCredit,
  type CreditApplicationItem,
  type RetailerItem,
} from "../../../lib/admin";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";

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

function CreditManagementContent({ session }: { session: AuthPayload }) {
  const [apps, setApps] = useState<CreditApplicationItem[]>([]);
  const [retailers, setRetailers] = useState<RetailerItem[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [shopId, setShopId] = useState("");
  const [creditLimit, setCreditLimit] = useState("");
  const [termsDays, setTermsDays] = useState("14");
  const [reason, setReason] = useState("");
  const [policyConfirmed, setPolicyConfirmed] = useState(true);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [appList, retRes] = await Promise.all([
        fetchCreditApplications(session.accessToken),
        fetchRetailers(session.accessToken),
      ]);
      setApps(appList);
      setRetailers(retRes.nodes);
      if (!shopId && retRes.nodes[0]?.id) setShopId(retRes.nodes[0].id);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load credit applications.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken, shopId]);

  useEffect(() => {
    void load();
  }, [load]);

  const filteredRetailers = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return retailers;
    return retailers.filter(
      (r) =>
        (r.tradeName || "").toLowerCase().includes(q) ||
        r.legalName.toLowerCase().includes(q) ||
        r.code.toLowerCase().includes(q) ||
        (r.gstin || "").toLowerCase().includes(q)
    );
  }, [retailers, searchQuery]);

  const selectedRetailer = useMemo(
    () => retailers.find((r) => r.id === shopId) || retailers[0] || null,
    [retailers, shopId]
  );

  const retailerById = useMemo(() => {
    const map = new Map<string, RetailerItem>();
    for (const r of retailers) map.set(r.id, r);
    return map;
  }, [retailers]);

  async function handleUpdateLimit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setActionMessage(null);
    if (!shopId || !creditLimit.trim() || !reason.trim()) {
      setErrorMessage("Retailer shop, credit limit, and audit reason are required.");
      return;
    }
    if (!policyConfirmed) {
      setErrorMessage("Confirm credit policy compliance before applying the limit revision.");
      return;
    }
    setBusy(true);
    try {
      const res = await updateRetailerCredit(
        shopId,
        creditLimit.trim(),
        Number(termsDays) || 14,
        reason.trim(),
        session.accessToken
      );
      setActionMessage(`Updated credit limit to ${formatInr(res.creditLimit)} (${res.paymentTermsDays} days).`);
      setCreditLimit("");
      setReason("");
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to update credit limit.");
    } finally {
      setBusy(false);
    }
  }

  async function handleReviewApp(app: CreditApplicationItem, decision: "APPROVE" | "REJECT") {
    setBusy(true);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const res = await reviewCreditApp(
        app.id,
        decision,
        decision === "APPROVE" ? app.requestedLimit : null,
        decision === "APPROVE" ? app.requestedTermsDays : null,
        decision === "REJECT" ? "Rejected by Operations/Super Admin" : "Approved",
        session.accessToken
      );
      setActionMessage(`Credit application updated to ${res.status}.`);
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to review credit application.");
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading credit management" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && retailers.length === 0 && apps.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Credit Management</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void load()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  const pendingApps = apps.filter((a) => a.status === "SUBMITTED" || a.status === "UNDER_REVIEW").length;
  const approvedApps = apps.filter((a) => a.status === "APPROVED").length;
  const tradeHoldCount = retailers.filter((r) => r.tradeHold).length;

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

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Credit KPI summary">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Retailer Accounts</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{retailers.length}</div>
          <div className="pf-stat-card__meta"><span>Active directory</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Pending Reviews</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{pendingApps}</div>
          <div className="pf-stat-card__meta"><span>Submitted / Under review</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Approved Applications</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{approvedApps}</div>
          <div className="pf-stat-card__meta"><span>Credit lines active</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-danger">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Trade Hold</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{tradeHoldCount}</div>
          <div className="pf-stat-card__meta"><span>Accounts on hold</span></div>
        </article>
      </section>

      <div className="pf-grid-7-5">
        <section className="pf-table-card">
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <div>
                <h2 className="pf-card__title">Retailer Credit Accounts</h2>
                <p className="pf-card__subtitle">Select a retailer row to revise its credit limit.</p>
              </div>
            </div>
            <div className="pf-table-toolbar__actions">
              <div className="pf-search">
                <Search size={15} className="pf-search__icon" aria-hidden="true" />
                <input
                  type="search"
                  className="pf-input"
                  aria-label="Search retailers"
                  placeholder="Search chemist, code, GSTIN..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>
              <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void load()}>
                <RefreshCw size={15} aria-hidden="true" />
                <span>Refresh</span>
              </button>
            </div>
          </div>

          {filteredRetailers.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <Inbox size={28} strokeWidth={1.5} aria-hidden="true" />
              <p className="pf-state-panel__desc">No retailers matched your search.</p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">Retailer</th>
                    <th className="pf-table__th">Code</th>
                    <th className="pf-table__th">KYC</th>
                    <th className="pf-table__th">Trade Hold</th>
                    <th className="pf-table__th pf-table__th--actions">Select</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredRetailers.map((r) => {
                    const isSelected = r.id === shopId;
                    return (
                      <tr
                        key={r.id}
                        className={`pf-table__row ${isSelected ? "pf-table__row--selected" : ""}`}
                      >
                        <td className="pf-table__td">
                          <div className="pf-table__entity">
                            <span className="pf-table__entity-name">{r.tradeName || r.legalName}</span>
                            {r.gstin && <span className="pf-table__entity-meta pf-font-mono">{r.gstin}</span>}
                          </div>
                        </td>
                        <td className="pf-table__td pf-table__cell-mono">{r.code}</td>
                        <td className="pf-table__td">
                          <span
                            className={`pf-badge ${
                              r.kycStatus === "APPROVED"
                                ? "pf-badge--success"
                                : r.kycStatus === "REJECTED"
                                ? "pf-badge--danger"
                                : "pf-badge--warning"
                            }`}
                          >
                            {r.kycStatus}
                          </span>
                        </td>
                        <td className="pf-table__td">
                          <span className={`pf-badge ${r.tradeHold ? "pf-badge--danger" : "pf-badge--success"}`}>
                            {r.tradeHold ? "On Hold" : "Clear"}
                          </span>
                        </td>
                        <td className="pf-table__td pf-table__td--actions">
                          <button
                            type="button"
                            className={`pf-btn pf-btn--sm ${isSelected ? "pf-btn--primary" : "pf-btn--ghost"}`}
                            onClick={() => setShopId(r.id)}
                          >
                            {isSelected ? "Selected" : "Adjust"}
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

        <section className="pf-card">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">
                {selectedRetailer ? selectedRetailer.tradeName || selectedRetailer.legalName : "Credit Limit Revision"}
              </h2>
              <p className="pf-card__subtitle">
                {selectedRetailer
                  ? `${selectedRetailer.code} · KYC ${selectedRetailer.kycStatus}`
                  : "Select a retailer to update limit"}
              </p>
            </div>
            <span className="pf-badge pf-badge--info">Dual-Control Ready</span>
          </div>
          <div className="pf-card__body">
            <form onSubmit={handleUpdateLimit} noValidate className="pf-section-stack">
              <div className="pf-field">
                <label htmlFor="crd-shop" className="pf-label">Retailer Shop</label>
                <select
                  id="crd-shop"
                  className="pf-select"
                  value={shopId}
                  onChange={(e) => setShopId(e.target.value)}
                  disabled={busy}
                >
                  {retailers.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.code} — {r.tradeName || r.legalName}
                    </option>
                  ))}
                </select>
              </div>

              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="crd-limit" className="pf-label">Proposed Credit Limit (₹)</label>
                  <input
                    id="crd-limit"
                    type="number"
                    step="0.01"
                    className="pf-input pf-tabular-nums"
                    placeholder="100000.00"
                    value={creditLimit}
                    onChange={(e) => setCreditLimit(e.target.value)}
                    disabled={busy}
                    required
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="crd-days" className="pf-label">Payment Terms (Days)</label>
                  <input
                    id="crd-days"
                    type="number"
                    className="pf-input pf-tabular-nums"
                    value={termsDays}
                    onChange={(e) => setTermsDays(e.target.value)}
                    disabled={busy}
                  />
                </div>
              </div>

              <div className="pf-field">
                <label htmlFor="crd-reason" className="pf-label">Justification / Audit Note</label>
                <input
                  id="crd-reason"
                  type="text"
                  className="pf-input"
                  placeholder="e.g. Verified GST turnover & 6-month settlement history"
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  disabled={busy}
                  required
                />
              </div>

              <label className="pf-cluster-xs">
                <input
                  type="checkbox"
                  checked={policyConfirmed}
                  onChange={(e) => setPolicyConfirmed(e.target.checked)}
                />
                <span className="pf-card__subtitle">
                  I confirm this revision complies with Operations Admin credit policy.
                </span>
              </label>

              <button type="submit" disabled={busy} className="pf-btn pf-btn--primary pf-btn--full">
                <ShieldCheck size={15} aria-hidden="true" />
                <span>{busy ? "Updating..." : "Confirm & Apply New Limit"}</span>
              </button>
            </form>
          </div>
        </section>
      </div>

      <section className="pf-table-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Credit Limit Applications</h2>
            <p className="pf-card__subtitle">Approve or reject incoming credit limit requests from retail chemists.</p>
          </div>
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">{apps.length} applications</span>
        </div>
        {apps.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={28} strokeWidth={1.5} aria-hidden="true" />
            <p className="pf-state-panel__desc">No credit applications submitted yet.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Shop</th>
                  <th className="pf-table__th pf-table__th--numeric">Requested Limit</th>
                  <th className="pf-table__th pf-table__th--numeric">Terms</th>
                  <th className="pf-table__th">Status</th>
                  <th className="pf-table__th pf-table__th--actions">Actions</th>
                </tr>
              </thead>
              <tbody>
                {apps.map((app) => {
                  const ret = retailerById.get(app.shopId);
                  return (
                    <tr key={app.id} className="pf-table__row">
                      <td className="pf-table__td">
                        <div className="pf-table__entity">
                          <span className="pf-table__entity-name">
                            {ret ? ret.tradeName || ret.legalName : app.shopId}
                          </span>
                          <span className="pf-table__entity-meta pf-font-mono">
                            {ret ? ret.code : app.shopId}
                          </span>
                        </div>
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        <strong>{formatInr(app.requestedLimit)}</strong>
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        {app.requestedTermsDays}d
                      </td>
                      <td className="pf-table__td">
                        <span
                          className={`pf-badge ${
                            app.status === "APPROVED"
                              ? "pf-badge--success"
                              : app.status === "REJECTED"
                              ? "pf-badge--danger"
                              : "pf-badge--warning"
                          }`}
                        >
                          {app.status}
                        </span>
                      </td>
                      <td className="pf-table__td pf-table__td--actions">
                        {(app.status === "SUBMITTED" || app.status === "UNDER_REVIEW") && (
                          <div className="pf-btn-group pf-btn-group--attached">
                            <button
                              type="button"
                              disabled={busy}
                              className="pf-btn pf-btn--primary pf-btn--sm"
                              onClick={() => void handleReviewApp(app, "APPROVE")}
                            >
                              Approve
                            </button>
                            <button
                              type="button"
                              disabled={busy}
                              className="pf-btn pf-btn--danger pf-btn--sm"
                              onClick={() => void handleReviewApp(app, "REJECT")}
                            >
                              Reject
                            </button>
                          </div>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default function CreditManagementPage() {
  return (
    <AppShell
      roleLabel="Operations Admin"
      allowedRoles={["ADMIN", "SUPER_ADMIN"]}
      navGroups={OA_NAV_GROUPS}
      pageTitle="Credit Limit Management"
      breadcrumbs={[{ label: "Operations", href: "/oa" }, { label: "Credit" }]}
    >
      {(session) => <CreditManagementContent session={session} />}
    </AppShell>
  );
}

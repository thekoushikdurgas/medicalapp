"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  BarChart3,
  ClipboardList,
  CreditCard,
  Inbox,
  LayoutDashboard,
  RefreshCw,
  Search,
  Truck,
  X,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import {
  fetchRiderProfiles,
  reviewRiderVerification,
  type RiderProfileItem,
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

function verificationBadgeClass(status: string): string {
  if (status === "VERIFIED") return "pf-badge pf-badge--success";
  if (status === "REJECTED") return "pf-badge pf-badge--danger";
  return "pf-badge pf-badge--warning";
}

function RidersVerificationContent({ session }: { session: AuthPayload }) {
  const [riders, setRiders] = useState<RiderProfileItem[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [verificationFilter, setVerificationFilter] = useState("ALL");
  const [dutyFilter, setDutyFilter] = useState("ALL");
  const [selectedRider, setSelectedRider] = useState<RiderProfileItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [busyRiderId, setBusyRiderId] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const loadRiders = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const res = await fetchRiderProfiles(session.accessToken);
      setRiders(res.nodes);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load rider profiles.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadRiders();
  }, [loadRiders]);

  const filteredRiders = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return riders.filter((rider) => {
      if (verificationFilter !== "ALL" && rider.verificationStatus !== verificationFilter) return false;
      if (dutyFilter === "ON_DUTY" && !rider.isOnDuty) return false;
      if (dutyFilter === "OFF_DUTY" && rider.isOnDuty) return false;
      if (!q) return true;
      return (
        (rider.user?.displayName || "").toLowerCase().includes(q) ||
        rider.userId.toLowerCase().includes(q) ||
        (rider.user?.phone || "").toLowerCase().includes(q) ||
        (rider.vehicleNumber || "").toLowerCase().includes(q) ||
        rider.vehicleType.toLowerCase().includes(q)
      );
    });
  }, [dutyFilter, riders, searchQuery, verificationFilter]);

  async function handleDecision(riderId: string, decision: "APPROVE" | "REJECT") {
    setBusyRiderId(riderId);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const res = await reviewRiderVerification(
        riderId,
        decision,
        decision === "REJECT" ? "Rejected by Operations Admin" : "Verified by Operations Admin",
        session.accessToken
      );
      setActionMessage(`Rider verification updated to ${res.verificationStatus}.`);
      setSelectedRider(null);
      await loadRiders();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to update rider verification.");
    } finally {
      setBusyRiderId(null);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading delivery riders" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && riders.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Delivery Riders</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadRiders()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  const verifiedCount = riders.filter((r) => r.verificationStatus === "VERIFIED").length;
  const onDutyCount = riders.filter((r) => r.isOnDuty).length;
  const pendingCount = riders.filter(
    (r) => r.verificationStatus === "SUBMITTED" || r.verificationStatus === "DRAFT"
  ).length;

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

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Delivery riders KPI summary">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Total Delivery Staff</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{riders.length}</div>
          <div className="pf-stat-card__meta"><span>Registered rider profiles</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Verified Riders</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{verifiedCount}</div>
          <div className="pf-stat-card__meta"><span>Cleared for dispatch</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">On Duty Now</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{onDutyCount}</div>
          <div className="pf-stat-card__meta"><span>Available for trips</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Pending Verification</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{pendingCount}</div>
          <div className="pf-stat-card__meta"><span>Awaiting approval</span></div>
        </article>
      </section>

      <section className="pf-table-card">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <div>
              <h2 className="pf-card__title">Delivery Rider Directory &amp; Verification</h2>
              <p className="pf-card__subtitle">Review rider onboarding documents, duty status, and dispatch eligibility.</p>
            </div>
            <div className="pf-search">
              <Search size={15} className="pf-search__icon" aria-hidden="true" />
              <input
                type="search"
                className="pf-input"
                aria-label="Search riders"
                placeholder="Search name, phone, or vehicle..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
            <select
              aria-label="Filter by verification status"
              className="pf-select"
              value={verificationFilter}
              onChange={(e) => setVerificationFilter(e.target.value)}
            >
              <option value="ALL">All Verification</option>
              <option value="VERIFIED">Verified</option>
              <option value="SUBMITTED">Submitted</option>
              <option value="DRAFT">Draft</option>
              <option value="REJECTED">Rejected</option>
            </select>
            <select
              aria-label="Filter by duty status"
              className="pf-select"
              value={dutyFilter}
              onChange={(e) => setDutyFilter(e.target.value)}
            >
              <option value="ALL">All Duty Status</option>
              <option value="ON_DUTY">On Duty</option>
              <option value="OFF_DUTY">Off Duty</option>
            </select>
          </div>
          <div className="pf-table-toolbar__actions">
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{filteredRiders.length} riders</span>
            <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void loadRiders()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {filteredRiders.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={28} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Matching Riders</h3>
            <p className="pf-state-panel__desc">No delivery rider profiles matched the selected filters.</p>
            <button
              type="button"
              className="pf-btn pf-btn--secondary"
              onClick={() => {
                setSearchQuery("");
                setVerificationFilter("ALL");
                setDutyFilter("ALL");
              }}
            >
              Reset Filters
            </button>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Rider</th>
                  <th className="pf-table__th">Phone</th>
                  <th className="pf-table__th">Vehicle</th>
                  <th className="pf-table__th">Verification</th>
                  <th className="pf-table__th">Duty</th>
                  <th className="pf-table__th pf-table__th--actions">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredRiders.map((rider) => (
                  <tr key={rider.id} className="pf-table__row">
                    <td className="pf-table__td">
                      <div className="pf-table__entity">
                        <span className="pf-table__entity-name">{rider.user?.displayName || rider.userId}</span>
                        <span className="pf-table__entity-meta pf-font-mono">{rider.id}</span>
                      </div>
                    </td>
                    <td className="pf-table__td pf-table__cell-mono pf-tabular-nums">
                      {rider.user?.phone || "—"}
                    </td>
                    <td className="pf-table__td">
                      <span>{rider.vehicleType}</span>
                      {rider.vehicleNumber && (
                        <span className="pf-table__entity-meta pf-font-mono"> · {rider.vehicleNumber}</span>
                      )}
                    </td>
                    <td className="pf-table__td">
                      <span className={verificationBadgeClass(rider.verificationStatus)}>
                        {rider.verificationStatus}
                      </span>
                    </td>
                    <td className="pf-table__td">
                      <span className={`pf-badge ${rider.isOnDuty ? "pf-badge--success" : "pf-badge--neutral"}`}>
                        {rider.isOnDuty ? "On Duty" : "Off Duty"}
                      </span>
                    </td>
                    <td className="pf-table__td pf-table__td--actions">
                      <div className="pf-btn-group pf-btn-group--attached">
                        {(rider.verificationStatus === "SUBMITTED" || rider.verificationStatus === "DRAFT") && (
                          <>
                            <button
                              type="button"
                              disabled={busyRiderId === rider.id}
                              className="pf-btn pf-btn--primary pf-btn--sm"
                              onClick={() => void handleDecision(rider.id, "APPROVE")}
                            >
                              Approve
                            </button>
                            <button
                              type="button"
                              disabled={busyRiderId === rider.id}
                              className="pf-btn pf-btn--danger pf-btn--sm"
                              onClick={() => void handleDecision(rider.id, "REJECT")}
                            >
                              Reject
                            </button>
                          </>
                        )}
                        <button
                          type="button"
                          className="pf-btn pf-btn--ghost pf-btn--sm"
                          onClick={() => setSelectedRider(rider)}
                        >
                          Details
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

      {selectedRider && (
        <div
          className="pf-drawer-backdrop"
          role="presentation"
          onClick={(e) => {
            if (e.target === e.currentTarget) setSelectedRider(null);
          }}
        >
          <aside className="pf-drawer" role="dialog" aria-modal="true" aria-labelledby="oa-rider-drawer-title">
            <div className="pf-drawer__header">
              <div>
                <h2 id="oa-rider-drawer-title" className="pf-drawer__title">
                  {selectedRider.user?.displayName || selectedRider.userId}
                </h2>
                <p className="pf-card__subtitle pf-font-mono">{selectedRider.id}</p>
              </div>
              <button
                type="button"
                className="pf-icon-btn pf-icon-btn--ghost"
                aria-label="Close rider details"
                onClick={() => setSelectedRider(null)}
              >
                <X size={16} aria-hidden="true" />
              </button>
            </div>
            <div className="pf-drawer__body">
              <div className="pf-detail-card__kv-grid">
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Phone</span>
                  <span className="pf-detail-card__kv-value pf-detail-card__kv-value--mono">
                    {selectedRider.user?.phone || "—"}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Vehicle</span>
                  <span className="pf-detail-card__kv-value">
                    {selectedRider.vehicleType} {selectedRider.vehicleNumber ? `· ${selectedRider.vehicleNumber}` : ""}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Verification</span>
                  <span className={verificationBadgeClass(selectedRider.verificationStatus)}>
                    {selectedRider.verificationStatus}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Duty Status</span>
                  <span className={`pf-badge ${selectedRider.isOnDuty ? "pf-badge--success" : "pf-badge--neutral"}`}>
                    {selectedRider.isOnDuty ? "On Duty" : "Off Duty"}
                  </span>
                </div>
              </div>
            </div>
            <div className="pf-drawer__footer">
              {(selectedRider.verificationStatus === "SUBMITTED" || selectedRider.verificationStatus === "DRAFT") && (
                <>
                  <button
                    type="button"
                    disabled={busyRiderId === selectedRider.id}
                    className="pf-btn pf-btn--primary"
                    onClick={() => void handleDecision(selectedRider.id, "APPROVE")}
                  >
                    Approve Rider
                  </button>
                  <button
                    type="button"
                    disabled={busyRiderId === selectedRider.id}
                    className="pf-btn pf-btn--danger"
                    onClick={() => void handleDecision(selectedRider.id, "REJECT")}
                  >
                    Reject
                  </button>
                </>
              )}
              <button type="button" className="pf-btn pf-btn--secondary" onClick={() => setSelectedRider(null)}>
                Close
              </button>
            </div>
          </aside>
        </div>
      )}
    </div>
  );
}

export default function OperationsRidersPage() {
  return (
    <AppShell
      roleLabel="Operations Admin"
      allowedRoles={["ADMIN", "SUPER_ADMIN"]}
      navGroups={OA_NAV_GROUPS}
      pageTitle="Delivery Riders & Verification"
      breadcrumbs={[{ label: "Operations", href: "/oa" }, { label: "Riders" }]}
    >
      {(session) => <RidersVerificationContent session={session} />}
    </AppShell>
  );
}

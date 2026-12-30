"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Banknote,
  Camera,
  CheckCircle2,
  LayoutDashboard,
  RefreshCw,
  Truck,
  WifiOff,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  confirmCashHandover,
  fetchRiderDashboard,
  formatInr,
  type CashHandoverResult,
  type RiderDashboardData,
} from "../../../lib/delivery";

const DELIVERY_NAV_GROUPS: NavGroup[] = [
  {
    title: "Rider Operations",
    items: [
      { label: "Delivery Dashboard", href: "/delivery", icon: <LayoutDashboard size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Trip & Stops", href: "/delivery/trip", icon: <Truck size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Proof of Delivery", href: "/delivery/pod", icon: <Camera size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Cash Handover & Earnings", href: "/delivery/handover", icon: <Banknote size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
];

function getStatusBadgeClass(status: string): string {
  if (status === "PAID" || status === "CONFIRMED") {
    return "pf-badge--success";
  }
  if (status === "ACCRUED" || status === "PENDING") {
    return "pf-badge--warning";
  }
  if (status === "SHORT") {
    return "pf-badge--danger";
  }
  return "pf-badge--info";
}

function HandoverAndEarningsContent({ session }: { session: AuthPayload }) {
  const [dashboard, setDashboard] = useState<RiderDashboardData | null>(null);
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");

  const [riderUserId, setRiderUserId] = useState(session.user.id);
  const [collectionIdsText, setCollectionIdsText] = useState("");
  const [receivedAmount, setReceivedAmount] = useState("");
  const [note, setNote] = useState("");
  const [lastHandover, setLastHandover] = useState<CashHandoverResult | null>(null);

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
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

  const loadData = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const data = await fetchRiderDashboard(session.accessToken, {
        dateFrom: dateFrom || undefined,
        dateTo: dateTo || undefined,
      });
      setDashboard(data);
      if (data.profile?.userId) {
        setRiderUserId(data.profile.userId);
      }
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to load earnings and handover data.");
    } finally {
      setLoading(false);
    }
  }, [dateFrom, dateTo, session.accessToken]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  async function handleConfirmHandover(e: React.FormEvent) {
    e.preventDefault();
    const collectionIds = collectionIdsText
      .split(/[\s,]+/)
      .map((s) => s.trim())
      .filter(Boolean);
    if (!riderUserId.trim()) {
      setActionError("Rider User ID is required.");
      return;
    }
    if (collectionIds.length === 0) {
      setActionError("Enter at least one Delivery Collection ID.");
      return;
    }
    if (!receivedAmount.trim() || Number(receivedAmount) < 0) {
      setActionError("Enter a valid received amount.");
      return;
    }

    setSubmitting(true);
    setActionError(null);
    setActionSuccess(null);
    try {
      const result = await confirmCashHandover(
        {
          riderUserId: riderUserId.trim(),
          collectionIds,
          receivedAmount: receivedAmount.trim(),
          note: note.trim() || null,
        },
        session.accessToken
      );
      setLastHandover(result);
      setCollectionIdsText("");
      setReceivedAmount("");
      setNote("");
      setActionSuccess(
        `Cash handover ${result.id} recorded (${result.status}): received ${formatInr(result.receivedAmount)} against declared ${formatInr(result.declaredAmount)}.`
      );
    } catch (err) {
      setActionError(err instanceof ApiClientError ? err.message : "Failed to confirm cash handover.");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading cash handover and earnings" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Cash Handover &amp; Earnings</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadData()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  const earnings = dashboard?.earnings ?? [];
  const totalAccruedNum = Number(dashboard?.totalAccrued ?? 0);
  const totalPaidNum = Number(dashboard?.totalPaid ?? 0);
  const unpaidBalance = Math.max(0, totalAccruedNum - totalPaidNum);

  return (
    <div className="pf-section-stack">
      {!isOnline && (
        <div role="status" className="pf-alert pf-alert--warning">
          <WifiOff size={16} aria-hidden="true" />
          <span>Offline mode detected. Cash handover confirmation requires connectivity.</span>
        </div>
      )}

      {actionError && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{actionError}</span>
        </div>
      )}

      {actionSuccess && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{actionSuccess}</span>
        </div>
      )}

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Earnings summary">
        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Total Accrued</span>
            <span className="pf-badge pf-badge--warning">ACCRUED</span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{formatInr(dashboard?.totalAccrued)}</p>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Total Paid</span>
            <span className="pf-badge pf-badge--success">PAID</span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{formatInr(dashboard?.totalPaid)}</p>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Unpaid Balance</span>
            <span className="pf-badge pf-badge--info">INR</span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{formatInr(unpaidBalance)}</p>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Ledger Entries</span>
            <span className="pf-badge pf-badge--neutral">{earnings.length}</span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{earnings.length}</p>
        </article>
      </section>

      <div className="pf-grid-7-5">
        <section className="pf-card">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">Rider Earnings Ledger</h2>
              <p className="pf-card__subtitle">Filter trip fees, bonuses, and deductions by date</p>
            </div>
            <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadData()}>
              <RefreshCw size={14} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
          <div className="pf-card__body pf-section-stack">
            <div className="pf-grid-2">
              <div className="pf-field">
                <label htmlFor="earnings-from" className="pf-label">
                  Date From
                </label>
                <input
                  id="earnings-from"
                  type="date"
                  className="pf-input"
                  value={dateFrom}
                  onChange={(e) => setDateFrom(e.target.value)}
                />
              </div>
              <div className="pf-field">
                <label htmlFor="earnings-to" className="pf-label">
                  Date To
                </label>
                <input
                  id="earnings-to"
                  type="date"
                  className="pf-input"
                  value={dateTo}
                  onChange={(e) => setDateTo(e.target.value)}
                />
              </div>
            </div>

            {earnings.length === 0 ? (
              <div className="pf-state-panel pf-state-panel--centered">
                <p className="pf-state-panel__desc">No earning records match the selected date range.</p>
              </div>
            ) : (
              <div className="pf-table-wrap">
                <table className="pf-table">
                  <thead>
                    <tr>
                      <th>Trip</th>
                      <th>Type</th>
                      <th>Amount</th>
                      <th>Status</th>
                      <th>Paid At</th>
                      <th>Note</th>
                    </tr>
                  </thead>
                  <tbody>
                    {earnings.map((item) => (
                      <tr key={item.id}>
                        <td className="pf-font-mono">{item.trip?.tripNumber ?? item.tripId ?? "—"}</td>
                        <td>{item.earningType}</td>
                        <td className="pf-tabular-nums">{formatInr(item.amount)}</td>
                        <td>
                          <span className={`pf-badge ${getStatusBadgeClass(item.status)}`}>{item.status}</span>
                        </td>
                        <td className="pf-tabular-nums">
                          {item.paidAt ? new Date(item.paidAt).toLocaleDateString("en-IN") : "—"}
                        </td>
                        <td>{item.note ?? "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </section>

        <section className="pf-card">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">Cash Handover Settlement</h2>
              <p className="pf-card__subtitle">Confirm cash collections handed over to warehouse</p>
            </div>
            <span className="pf-badge pf-badge--info">Settlement</span>
          </div>
          <div className="pf-card__body pf-section-stack">
            <form onSubmit={(e) => void handleConfirmHandover(e)} className="pf-section-stack">
              <div className="pf-field">
                <label htmlFor="handover-rider-id" className="pf-label">
                  Rider User ID
                </label>
                <input
                  id="handover-rider-id"
                  type="text"
                  className="pf-input pf-font-mono"
                  value={riderUserId}
                  onChange={(e) => setRiderUserId(e.target.value)}
                  required
                />
              </div>

              <div className="pf-field">
                <label htmlFor="handover-collection-ids" className="pf-label">
                  Collection IDs (comma or newline separated)
                </label>
                <textarea
                  id="handover-collection-ids"
                  className="pf-textarea pf-font-mono"
                  rows={3}
                  placeholder="Collection UUIDs from POD stops"
                  value={collectionIdsText}
                  onChange={(e) => setCollectionIdsText(e.target.value)}
                  required
                />
              </div>

              <div className="pf-field">
                <label htmlFor="handover-received-amount" className="pf-label">
                  Received Amount (INR)
                </label>
                <input
                  id="handover-received-amount"
                  type="number"
                  step="0.01"
                  min="0"
                  className="pf-input pf-tabular-nums"
                  placeholder="0.00"
                  value={receivedAmount}
                  onChange={(e) => setReceivedAmount(e.target.value)}
                  required
                />
              </div>

              <div className="pf-field">
                <label htmlFor="handover-note" className="pf-label">
                  Settlement Note (Optional)
                </label>
                <input
                  id="handover-note"
                  type="text"
                  className="pf-input"
                  placeholder="Cashier / variance note"
                  value={note}
                  onChange={(e) => setNote(e.target.value)}
                />
              </div>

              <button
                type="submit"
                className={`pf-btn pf-btn--primary ${submitting ? "is-loading" : ""}`}
                disabled={submitting}
              >
                <CheckCircle2 size={15} aria-hidden="true" />
                <span>Confirm Cash Handover</span>
              </button>
            </form>

            {lastHandover && (
              <div className="pf-card pf-card-compact">
                <div className="pf-card__body pf-section-stack">
                  <div className="pf-toolbar-group">
                    <span className="pf-font-mono">{lastHandover.id}</span>
                    <span className={`pf-badge ${getStatusBadgeClass(lastHandover.status)}`}>
                      {lastHandover.status}
                    </span>
                  </div>
                  <div className="pf-dash-card-meta">
                    <span className="pf-tabular-nums">Declared: {formatInr(lastHandover.declaredAmount)}</span>
                    <span className="pf-tabular-nums">Received: {formatInr(lastHandover.receivedAmount)}</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}

export default function DeliveryHandoverPage() {
  return (
    <AppShell
      roleLabel="Delivery Rider"
      allowedRoles={["DELIVERY", "ADMIN", "SUPER_ADMIN"]}
      navGroups={DELIVERY_NAV_GROUPS}
      pageTitle="Cash Handover & Earnings"
      breadcrumbs={[{ label: "Delivery", href: "/delivery" }, { label: "Cash Handover & Earnings" }]}
    >
      {(session) => <HandoverAndEarningsContent session={session} />}
    </AppShell>
  );
}

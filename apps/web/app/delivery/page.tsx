"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  Banknote,
  Camera,
  CheckCircle2,
  Clock,
  LayoutDashboard,
  MapPin,
  RefreshCw,
  ShieldCheck,
  Truck,
  WifiOff,
  XCircle,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../components/AppShell";
import { ApiClientError } from "../../lib/api";
import type { AuthPayload } from "../../lib/auth";
import {
  acknowledgeHandover,
  fetchRiderDashboard,
  formatInr,
  formatStopAddress,
  respondToTripOffer,
  setRiderDuty,
  type OfferResponse,
  type RiderDashboardData,
} from "../../lib/delivery";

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
  if (status === "VERIFIED" || status === "PAID" || status === "COMPLETED" || status === "DELIVERED" || status === "ACCEPTED") {
    return "pf-badge--success";
  }
  if (status === "OFFERED" || status === "ACCRUED" || status === "HANDED_OVER" || status === "IN_PROGRESS" || status === "SUBMITTED") {
    return "pf-badge--warning";
  }
  if (status === "REJECTED" || status === "SUSPENDED" || status === "FAILED" || status === "CANCELLED" || status === "EXPIRED") {
    return "pf-badge--danger";
  }
  return "pf-badge--info";
}

function DeliveryDashboardContent({ session }: { session: AuthPayload }) {
  const [dashboard, setDashboard] = useState<RiderDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [busyKey, setBusyKey] = useState<string | null>(null);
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

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const data = await fetchRiderDashboard(session.accessToken);
      setDashboard(data);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load rider dashboard.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard]);

  async function handleDutyToggle(nextDuty: boolean) {
    setBusyKey("duty");
    setActionError(null);
    setActionMessage(null);
    try {
      const updated = await setRiderDuty(nextDuty, session.accessToken);
      setDashboard((prev) =>
        prev
          ? {
              ...prev,
              profile: prev.profile
                ? { ...prev.profile, isOnDuty: updated.isOnDuty, dutyChangedAt: updated.dutyChangedAt }
                : prev.profile,
            }
          : prev
      );
      setActionMessage(`Duty status updated to ${updated.isOnDuty ? "On Duty" : "Off Duty"}.`);
    } catch (err) {
      setActionError(err instanceof ApiClientError ? err.message : "Failed to update duty status.");
    } finally {
      setBusyKey(null);
    }
  }

  async function handleOfferResponse(offerId: string, response: OfferResponse) {
    setBusyKey(`offer-${offerId}`);
    setActionError(null);
    setActionMessage(null);
    try {
      const trip = await respondToTripOffer(offerId, response, session.accessToken);
      setActionMessage(
        response === "ACCEPT"
          ? `Accepted trip ${trip.tripNumber}. Proceed to Trip & Stops to begin.`
          : `Declined offer for trip ${trip.tripNumber}.`
      );
      await loadDashboard();
    } catch (err) {
      setActionError(err instanceof ApiClientError ? err.message : "Failed to respond to trip offer.");
    } finally {
      setBusyKey(null);
    }
  }

  async function handleAcknowledgeHandover(tripId: string) {
    setBusyKey("ack-handover");
    setActionError(null);
    setActionMessage(null);
    try {
      const trip = await acknowledgeHandover(tripId, session.accessToken);
      setActionMessage(`Handover acknowledged for trip ${trip.tripNumber}.`);
      await loadDashboard();
    } catch (err) {
      setActionError(err instanceof ApiClientError ? err.message : "Failed to acknowledge handover.");
    } finally {
      setBusyKey(null);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading delivery dashboard" aria-busy="true" className="pf-state-panel">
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
        <h2 className="pf-state-panel__title">Unable to Load Delivery Dashboard</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadDashboard()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  const profile = dashboard?.profile ?? null;
  const offers = dashboard?.offers ?? [];
  const currentTrip = dashboard?.currentTrip ?? null;
  const earnings = dashboard?.earnings ?? [];
  const completedStops = currentTrip
    ? currentTrip.stops.filter((s) => s.status === "DELIVERED" || s.status === "PARTIALLY_DELIVERED").length
    : 0;

  return (
    <div className="pf-section-stack">
      {!isOnline && (
        <div role="status" className="pf-alert pf-alert--warning">
          <WifiOff size={16} aria-hidden="true" />
          <span>Offline mode detected. Queued delivery updates will require connectivity to sync.</span>
        </div>
      )}

      {actionError && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{actionError}</span>
        </div>
      )}

      {actionMessage && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{actionMessage}</span>
        </div>
      )}

      <div className="pf-toolbar-group">
        <div className="pf-toolbar-group__filters">
          <label className="pf-switch">
            <input
              type="checkbox"
              className="pf-switch__input"
              checked={Boolean(profile?.isOnDuty)}
              disabled={!profile || busyKey === "duty" || profile.verificationStatus !== "VERIFIED"}
              onChange={(e) => void handleDutyToggle(e.target.checked)}
            />
            <span className="pf-switch__label">
              {profile?.isOnDuty ? "On Duty (Accepting Trips)" : "Off Duty"}
            </span>
          </label>
          {profile && (
            <span className={`pf-badge ${getStatusBadgeClass(profile.verificationStatus)}`}>
              <ShieldCheck size={13} aria-hidden="true" />
              <span>{profile.verificationStatus}</span>
            </span>
          )}
        </div>
        <div className="pf-toolbar-group__actions">
          <Link href="/delivery/trip" className="pf-btn pf-btn--primary pf-btn--sm">
            <Truck size={15} strokeWidth={1.75} aria-hidden="true" />
            <span>Trip &amp; Stops</span>
          </Link>
          <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadDashboard()}>
            <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Delivery KPI summary">
        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Duty &amp; Vehicle</span>
            <span className={`pf-badge ${profile?.isOnDuty ? "pf-badge--success" : "pf-badge--neutral"}`}>
              {profile?.isOnDuty ? "ON DUTY" : "OFF DUTY"}
            </span>
          </div>
          <p className="pf-dash-card-value">{profile?.vehicleType ?? "N/A"}</p>
          <div className="pf-dash-card-meta">
            <span className="pf-font-mono">{profile?.vehicleNumber || "No plate"}</span>
            <span>{profile?.homeWarehouse?.code ?? "No hub"}</span>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Trip Offers</span>
            <span className={`pf-badge ${offers.length > 0 ? "pf-badge--warning" : "pf-badge--neutral"}`}>
              <Clock size={13} aria-hidden="true" />
              <span>{offers.length} Open</span>
            </span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{offers.length}</p>
          <div className="pf-dash-card-meta">
            <span>{offers[0] ? `Next expires ${new Date(offers[0].expiresAt).toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" })}` : "No pending offers"}</span>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Active Trip</span>
            <span className={`pf-badge ${currentTrip ? getStatusBadgeClass(currentTrip.status) : "pf-badge--neutral"}`}>
              {currentTrip?.status ?? "IDLE"}
            </span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">
            {currentTrip ? `${completedStops}/${currentTrip.stops.length}` : "0/0"}
          </p>
          <div className="pf-dash-card-meta">
            <span className="pf-font-mono">{currentTrip?.tripNumber ?? "No active run"}</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/delivery/trip" className="pf-link">
              Execute Stops →
            </Link>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Accrued Earnings</span>
            <span className="pf-badge pf-badge--info">INR</span>
          </div>
          <p className="pf-dash-card-value pf-tabular-nums">{formatInr(dashboard?.totalAccrued)}</p>
          <div className="pf-dash-card-meta">
            <span className="pf-tabular-nums">Paid: {formatInr(dashboard?.totalPaid)}</span>
          </div>
          <div className="pf-dash-card-foot">
            <Link href="/delivery/handover" className="pf-link">
              Handover &amp; Ledger →
            </Link>
          </div>
        </article>
      </section>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Pending Trip Offers</h2>
            <p className="pf-card__subtitle">Accept or decline warehouse dispatch offers before expiry</p>
          </div>
          <span className="pf-badge pf-badge--info">{offers.length} Active</span>
        </div>
        <div className="pf-card__body">
          {offers.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <p className="pf-state-panel__desc">No pending trip offers right now. Toggle On Duty to receive dispatches.</p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead>
                  <tr>
                    <th>Trip</th>
                    <th>Warehouse</th>
                    <th>Planned Date</th>
                    <th>Stops</th>
                    <th>Expires</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {offers.map((offer) => (
                    <tr key={offer.id}>
                      <td className="pf-font-mono">{offer.trip?.tripNumber ?? offer.tripId}</td>
                      <td>{offer.trip?.warehouse ? `${offer.trip.warehouse.code} — ${offer.trip.warehouse.name}` : "—"}</td>
                      <td className="pf-tabular-nums">{offer.trip?.plannedDate ?? "—"}</td>
                      <td className="pf-tabular-nums">{offer.trip?.stops.length ?? 0}</td>
                      <td className="pf-tabular-nums">{new Date(offer.expiresAt).toLocaleString("en-IN")}</td>
                      <td>
                        <div className="pf-btn-group pf-btn-group--attached">
                          <button
                            type="button"
                            className="pf-btn pf-btn--primary pf-btn--sm"
                            disabled={busyKey === `offer-${offer.id}`}
                            onClick={() => void handleOfferResponse(offer.id, "ACCEPT")}
                          >
                            <CheckCircle2 size={14} aria-hidden="true" />
                            <span>Accept</span>
                          </button>
                          <button
                            type="button"
                            className="pf-btn pf-btn--danger pf-btn--sm"
                            disabled={busyKey === `offer-${offer.id}`}
                            onClick={() => void handleOfferResponse(offer.id, "DECLINE")}
                          >
                            <XCircle size={14} aria-hidden="true" />
                            <span>Decline</span>
                          </button>
                        </div>
                      </td>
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
            <h2 className="pf-card__title">Active Trip Summary</h2>
            <p className="pf-card__subtitle">Current assigned run and stop sequence</p>
          </div>
          {currentTrip && (
            <span className={`pf-badge ${getStatusBadgeClass(currentTrip.status)}`}>{currentTrip.status}</span>
          )}
        </div>
        <div className="pf-card__body">
          {!currentTrip ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <p className="pf-state-panel__desc">No active trip assigned. Accepted trips appear here.</p>
            </div>
          ) : (
            <div className="pf-section-stack">
              <div className="pf-toolbar-group">
                <div className="pf-toolbar-group__filters">
                  <span className="pf-font-mono">{currentTrip.tripNumber}</span>
                  <span>{currentTrip.warehouse?.name ?? currentTrip.warehouseId}</span>
                  <span className="pf-tabular-nums">Date: {currentTrip.plannedDate}</span>
                </div>
                <div className="pf-toolbar-group__actions">
                  {currentTrip.status === "HANDED_OVER" && !currentTrip.riderAcknowledgedAt && (
                    <button
                      type="button"
                      className="pf-btn pf-btn--primary pf-btn--sm"
                      disabled={busyKey === "ack-handover"}
                      onClick={() => void handleAcknowledgeHandover(currentTrip.id)}
                    >
                      <CheckCircle2 size={14} aria-hidden="true" />
                      <span>Acknowledge Handover</span>
                    </button>
                  )}
                  <Link href="/delivery/trip" className="pf-btn pf-btn--secondary pf-btn--sm">
                    <MapPin size={14} aria-hidden="true" />
                    <span>Open Trip Execution</span>
                  </Link>
                </div>
              </div>
              <div className="pf-table-wrap">
                <table className="pf-table">
                  <thead>
                    <tr>
                      <th>Seq</th>
                      <th>Order</th>
                      <th>Payment</th>
                      <th>Amount</th>
                      <th>Destination</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {currentTrip.stops.map((stop) => (
                      <tr key={stop.id}>
                        <td className="pf-tabular-nums">#{stop.sequence}</td>
                        <td className="pf-font-mono">{stop.order?.orderNumber ?? stop.orderId}</td>
                        <td>{stop.order?.paymentMode ?? "—"}</td>
                        <td className="pf-tabular-nums">{formatInr(stop.order?.grandTotal)}</td>
                        <td>{formatStopAddress(stop.addressSnapshot)}</td>
                        <td>
                          <span className={`pf-badge ${getStatusBadgeClass(stop.status)}`}>{stop.status}</span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </section>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Recent Earnings</h2>
            <p className="pf-card__subtitle">Accrued and settled trip fees, bonuses, and deductions</p>
          </div>
          <Link href="/delivery/handover" className="pf-link">
            Full Ledger &amp; Handover →
          </Link>
        </div>
        <div className="pf-card__body">
          {earnings.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <p className="pf-state-panel__desc">No rider earning entries recorded yet.</p>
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
                    <th>Recorded</th>
                  </tr>
                </thead>
                <tbody>
                  {earnings.slice(0, 8).map((item) => (
                    <tr key={item.id}>
                      <td className="pf-font-mono">{item.trip?.tripNumber ?? item.tripId ?? "—"}</td>
                      <td>{item.earningType}</td>
                      <td className="pf-tabular-nums">{formatInr(item.amount)}</td>
                      <td>
                        <span className={`pf-badge ${getStatusBadgeClass(item.status)}`}>{item.status}</span>
                      </td>
                      <td className="pf-tabular-nums">{new Date(item.createdAt).toLocaleDateString("en-IN")}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </section>
    </div>
  );
}

export default function DeliveryDashboardPage() {
  return (
    <AppShell
      roleLabel="Delivery Rider"
      allowedRoles={["DELIVERY", "ADMIN", "SUPER_ADMIN"]}
      navGroups={DELIVERY_NAV_GROUPS}
      pageTitle="Delivery Dashboard"
      breadcrumbs={[{ label: "Delivery" }]}
    >
      {(session) => <DeliveryDashboardContent session={session} />}
    </AppShell>
  );
}

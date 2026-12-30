"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertOctagon,
  Banknote,
  Camera,
  CheckCircle2,
  Compass,
  LayoutDashboard,
  MapPin,
  Navigation,
  RefreshCw,
  Truck,
  WifiOff,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  acknowledgeHandover,
  fetchDeliveryTrips,
  fetchRiderDashboard,
  formatInr,
  formatStopAddress,
  generateClientId,
  recordFailedDelivery,
  recordMilestone,
  type DeliveryStopNode,
  type DeliveryTripNode,
  type MilestoneType,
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

const STOP_MILESTONE_OPTIONS: Array<{ value: MilestoneType; label: string }> = [
  { value: "ARRIVED", label: "Arrived at Shop" },
  { value: "VERIFICATION_STARTED", label: "Verification Started" },
  { value: "DELIVERED", label: "Delivered" },
  { value: "FAILED", label: "Failed" },
];

const TRIP_MILESTONE_OPTIONS: Array<{ value: MilestoneType; label: string }> = [
  { value: "DEPARTED_WAREHOUSE", label: "Departed Warehouse" },
  { value: "TRIP_STARTED", label: "Trip Started" },
  { value: "TRIP_COMPLETED", label: "Trip Completed" },
];

function getStopBadgeClass(status: string): string {
  if (status === "DELIVERED" || status === "PARTIALLY_DELIVERED" || status === "COMPLETED") {
    return "pf-badge--success";
  }
  if (status === "ARRIVED" || status === "IN_PROGRESS" || status === "HANDED_OVER") {
    return "pf-badge--warning";
  }
  if (status === "FAILED" || status === "RETURNED_TO_WAREHOUSE" || status === "CANCELLED") {
    return "pf-badge--danger";
  }
  return "pf-badge--info";
}

function TripExecutionContent({ session }: { session: AuthPayload }) {
  const [trips, setTrips] = useState<DeliveryTripNode[]>([]);
  const [selectedTripId, setSelectedTripId] = useState<string>("");
  const [selectedStopId, setSelectedStopId] = useState<string>("");
  const [milestoneType, setMilestoneType] = useState<MilestoneType>("ARRIVED");
  const [latitude, setLatitude] = useState<string>("");
  const [longitude, setLongitude] = useState<string>("");
  const [failureReason, setFailureReason] = useState<string>("");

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

  const loadTrips = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const dash = await fetchRiderDashboard(session.accessToken);
      let availableTrips: DeliveryTripNode[] = [];
      if (dash.currentTrip) {
        availableTrips = [dash.currentTrip];
      } else {
        const res = await fetchDeliveryTrips(session.accessToken, 15);
        availableTrips = res.nodes;
      }
      setTrips(availableTrips);
      const nextTrip = availableTrips.find((t) => t.id === selectedTripId) ?? availableTrips[0] ?? null;
      if (nextTrip) {
        setSelectedTripId(nextTrip.id);
        const nextStop =
          nextTrip.stops.find((s) => s.id === selectedStopId) ??
          nextTrip.stops.find((s) => s.status === "PENDING" || s.status === "ARRIVED") ??
          nextTrip.stops[0] ??
          null;
        setSelectedStopId(nextStop?.id ?? "");
      } else {
        setSelectedTripId("");
        setSelectedStopId("");
      }
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to load trip execution details.");
    } finally {
      setLoading(false);
    }
  }, [selectedStopId, selectedTripId, session.accessToken]);

  useEffect(() => {
    void loadTrips();
  }, [loadTrips]);

  const activeTrip = trips.find((t) => t.id === selectedTripId) ?? trips[0] ?? null;
  const activeStop: DeliveryStopNode | null =
    activeTrip?.stops.find((s) => s.id === selectedStopId) ?? activeTrip?.stops[0] ?? null;

  function captureGps() {
    setActionError(null);
    if (typeof navigator === "undefined" || !navigator.geolocation) {
      setActionError("Geolocation is not supported in this browser.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLatitude(pos.coords.latitude.toFixed(6));
        setLongitude(pos.coords.longitude.toFixed(6));
      },
      () => {
        setActionError("Unable to read GPS coordinates. You may enter them manually.");
      },
      { enableHighAccuracy: true, timeout: 8000 }
    );
  }

  async function handleAcknowledgeHandover() {
    if (!activeTrip) return;
    setSubmitting(true);
    setActionError(null);
    setActionSuccess(null);
    try {
      const updated = await acknowledgeHandover(activeTrip.id, session.accessToken);
      setActionSuccess(`Handover acknowledged for trip ${updated.tripNumber}.`);
      await loadTrips();
    } catch (err) {
      setActionError(err instanceof ApiClientError ? err.message : "Failed to acknowledge handover.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleRecordMilestone(typeOverride?: MilestoneType) {
    if (!activeTrip || !activeStop) return;
    const typeToSend = typeOverride ?? milestoneType;
    setSubmitting(true);
    setActionError(null);
    setActionSuccess(null);
    try {
      const result = await recordMilestone(
        {
          tripId: activeTrip.id,
          stopId: activeStop.id,
          milestoneType: typeToSend,
          latitude: latitude.trim() || null,
          longitude: longitude.trim() || null,
          occurredAt: new Date().toISOString(),
          clientEventId: generateClientId("ms"),
        },
        session.accessToken
      );
      setActionSuccess(`Recorded milestone ${result.milestoneType} at ${new Date(result.occurredAt).toLocaleTimeString("en-IN")}.`);
      await loadTrips();
    } catch (err) {
      setActionError(err instanceof ApiClientError ? err.message : "Failed to record milestone.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleFailedDelivery(e: React.FormEvent) {
    e.preventDefault();
    if (!activeStop) return;
    const trimmed = failureReason.trim();
    if (!trimmed) {
      setActionError("Please enter a clear failure reason before submitting.");
      return;
    }
    setSubmitting(true);
    setActionError(null);
    setActionSuccess(null);
    try {
      const updatedStop = await recordFailedDelivery(
        activeStop.id,
        trimmed,
        generateClientId("fail"),
        session.accessToken
      );
      setFailureReason("");
      setActionSuccess(`Stop #${updatedStop.sequence} marked ${updatedStop.status}.`);
      await loadTrips();
    } catch (err) {
      setActionError(err instanceof ApiClientError ? err.message : "Failed to record failed delivery.");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading trip execution" aria-busy="true" className="pf-state-panel">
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
        <h2 className="pf-state-panel__title">Unable to Load Trip Execution</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadTrips()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  if (!activeTrip) {
    return (
      <section className="pf-state-panel pf-state-panel--centered">
        <h2 className="pf-state-panel__title">No Active Delivery Trip</h2>
        <p className="pf-state-panel__desc">
          You have no active assigned trip. Accept an offer on the Delivery Dashboard to start executing stops.
        </p>
        <Link href="/delivery" className="pf-btn pf-btn--primary">
          <LayoutDashboard size={15} aria-hidden="true" />
          <span>Back to Dashboard</span>
        </Link>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      {!isOnline && (
        <div role="status" className="pf-alert pf-alert--warning">
          <WifiOff size={16} aria-hidden="true" />
          <span>Offline mode detected. Reconnect before recording milestones or failed deliveries.</span>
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

      <div className="pf-toolbar-group">
        <div className="pf-toolbar-group__filters">
          {trips.length > 1 && (
            <div className="pf-field">
              <label htmlFor="trip-select" className="pf-label">
                Select Trip
              </label>
              <select
                id="trip-select"
                className="pf-select"
                value={activeTrip.id}
                onChange={(e) => {
                  const next = trips.find((t) => t.id === e.target.value);
                  setSelectedTripId(e.target.value);
                  setSelectedStopId(next?.stops[0]?.id ?? "");
                }}
              >
                {trips.map((trip) => (
                  <option key={trip.id} value={trip.id}>
                    {trip.tripNumber} ({trip.status})
                  </option>
                ))}
              </select>
            </div>
          )}
          <span className={`pf-badge ${getStopBadgeClass(activeTrip.status)}`}>{activeTrip.status}</span>
          <span className="pf-font-mono">{activeTrip.tripNumber}</span>
          <span>{activeTrip.warehouse?.name ?? activeTrip.warehouseId}</span>
        </div>
        <div className="pf-toolbar-group__actions">
          {activeTrip.status === "HANDED_OVER" && !activeTrip.riderAcknowledgedAt && (
            <button
              type="button"
              className="pf-btn pf-btn--primary pf-btn--sm"
              disabled={submitting}
              onClick={() => void handleAcknowledgeHandover()}
            >
              <CheckCircle2 size={14} aria-hidden="true" />
              <span>Acknowledge Handover</span>
            </button>
          )}
          {TRIP_MILESTONE_OPTIONS.map((opt) => (
            <button
              key={opt.value}
              type="button"
              className="pf-btn pf-btn--secondary pf-btn--sm"
              disabled={submitting || !activeStop}
              onClick={() => void handleRecordMilestone(opt.value)}
            >
              <Navigation size={14} aria-hidden="true" />
              <span>{opt.label}</span>
            </button>
          ))}
          <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadTrips()}>
            <RefreshCw size={14} aria-hidden="true" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Multi-Stop Route ({activeTrip.stops.length} Stops)</h2>
            <p className="pf-card__subtitle">Select a stop to record arrival milestones, POD, or failed delivery</p>
          </div>
        </div>
        <div className="pf-card__body">
          {activeTrip.stops.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <p className="pf-state-panel__desc">No stops attached to this trip yet.</p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead>
                  <tr>
                    <th>Seq</th>
                    <th>Order</th>
                    <th>Payment</th>
                    <th>Grand Total</th>
                    <th>Destination</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {activeTrip.stops.map((stop) => {
                    const isSelected = stop.id === activeStop?.id;
                    return (
                      <tr key={stop.id}>
                        <td className="pf-tabular-nums">#{stop.sequence}</td>
                        <td className="pf-font-mono">{stop.order?.orderNumber ?? stop.orderId}</td>
                        <td>{stop.order?.paymentMode ?? "—"}</td>
                        <td className="pf-tabular-nums">{formatInr(stop.order?.grandTotal)}</td>
                        <td>{formatStopAddress(stop.addressSnapshot)}</td>
                        <td>
                          <span className={`pf-badge ${getStopBadgeClass(stop.status)}`}>{stop.status}</span>
                        </td>
                        <td>
                          <div className="pf-btn-group pf-btn-group--attached">
                            <button
                              type="button"
                              className={`pf-btn pf-btn--sm ${isSelected ? "pf-btn--primary" : "pf-btn--secondary"}`}
                              onClick={() => setSelectedStopId(stop.id)}
                            >
                              <MapPin size={13} aria-hidden="true" />
                              <span>{isSelected ? "Selected" : "Select"}</span>
                            </button>
                            <Link
                              href={`/delivery/pod?stopId=${encodeURIComponent(stop.id)}`}
                              className="pf-btn pf-btn--ghost-primary pf-btn--sm"
                            >
                              <Camera size={13} aria-hidden="true" />
                              <span>POD</span>
                            </Link>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </section>

      {activeStop && (
        <div className="pf-grid-7-5">
          <section className="pf-card">
            <div className="pf-card__header">
              <div>
                <h2 className="pf-card__title">
                  Stop #{activeStop.sequence} — {activeStop.order?.orderNumber ?? activeStop.orderId}
                </h2>
                <p className="pf-card__subtitle">{formatStopAddress(activeStop.addressSnapshot)}</p>
              </div>
              <span className={`pf-badge ${getStopBadgeClass(activeStop.status)}`}>{activeStop.status}</span>
            </div>
            <div className="pf-card__body pf-section-stack">
              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="milestone-select" className="pf-label">
                    Stop Milestone
                  </label>
                  <select
                    id="milestone-select"
                    className="pf-select"
                    value={milestoneType}
                    onChange={(e) => setMilestoneType(e.target.value as MilestoneType)}
                  >
                    {STOP_MILESTONE_OPTIONS.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="pf-field">
                  <label className="pf-label">GPS Location</label>
                  <button type="button" className="pf-btn pf-btn--secondary" onClick={captureGps}>
                    <Compass size={15} aria-hidden="true" />
                    <span>Capture Current GPS</span>
                  </button>
                </div>
              </div>

              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="stop-lat" className="pf-label">
                    Latitude (Optional)
                  </label>
                  <input
                    id="stop-lat"
                    type="text"
                    className="pf-input pf-font-mono"
                    placeholder="22.572646"
                    value={latitude}
                    onChange={(e) => setLatitude(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="stop-lng" className="pf-label">
                    Longitude (Optional)
                  </label>
                  <input
                    id="stop-lng"
                    type="text"
                    className="pf-input pf-font-mono"
                    placeholder="88.363895"
                    value={longitude}
                    onChange={(e) => setLongitude(e.target.value)}
                  />
                </div>
              </div>

              <div className="pf-btn-group">
                <button
                  type="button"
                  className={`pf-btn pf-btn--primary ${submitting ? "is-loading" : ""}`}
                  disabled={submitting}
                  onClick={() => void handleRecordMilestone()}
                >
                  <CheckCircle2 size={15} aria-hidden="true" />
                  <span>Record Milestone</span>
                </button>
                <Link
                  href={`/delivery/pod?stopId=${encodeURIComponent(activeStop.id)}`}
                  className="pf-btn pf-btn--secondary"
                >
                  <Camera size={15} aria-hidden="true" />
                  <span>Proceed to Verification &amp; POD</span>
                </Link>
              </div>
            </div>
          </section>

          <section className="pf-card">
            <div className="pf-card__header">
              <div>
                <h2 className="pf-card__title">Report Failed Delivery</h2>
                <p className="pf-card__subtitle">Log shop closed, refused goods, or unreachable recipient</p>
              </div>
              <span className="pf-badge pf-badge--danger">Exception</span>
            </div>
            <div className="pf-card__body">
              <form onSubmit={(e) => void handleFailedDelivery(e)} className="pf-section-stack">
                <div className="pf-field">
                  <label htmlFor="failure-reason" className="pf-label">
                    Failure Reason
                  </label>
                  <textarea
                    id="failure-reason"
                    className="pf-textarea"
                    rows={3}
                    placeholder="e.g., Shop closed at arrival; pharmacist unavailable on phone."
                    value={failureReason}
                    onChange={(e) => setFailureReason(e.target.value)}
                    required
                  />
                </div>
                <button
                  type="submit"
                  className={`pf-btn pf-btn--danger ${submitting ? "is-loading" : ""}`}
                  disabled={submitting}
                >
                  <AlertOctagon size={15} aria-hidden="true" />
                  <span>Record Failed Delivery</span>
                </button>
              </form>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}

export default function DeliveryTripPage() {
  return (
    <AppShell
      roleLabel="Delivery Rider"
      allowedRoles={["DELIVERY", "ADMIN", "SUPER_ADMIN"]}
      navGroups={DELIVERY_NAV_GROUPS}
      pageTitle="Trip & Stop Execution"
      breadcrumbs={[{ label: "Delivery", href: "/delivery" }, { label: "Trip & Stops" }]}
    >
      {(session) => <TripExecutionContent session={session} />}
    </AppShell>
  );
}

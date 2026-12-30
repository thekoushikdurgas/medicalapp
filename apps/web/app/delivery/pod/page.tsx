"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  Banknote,
  Camera,
  CheckCircle2,
  Compass,
  LayoutDashboard,
  RefreshCw,
  ShieldCheck,
  Truck,
  WifiOff,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  fetchDeliveryTrips,
  fetchRiderDashboard,
  formatInr,
  formatStopAddress,
  generateClientId,
  recordDeliveryVerification,
  submitDeliveryPod,
  type CollectionMethod,
  type DeliveryStopNode,
  type DeliveryTripNode,
  type RecipientRole,
  type VerifiedItemPayload,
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

async function computeSha256Hex(file: File): Promise<string> {
  const buf = await file.arrayBuffer();
  const digest = await crypto.subtle.digest("SHA-256", buf);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function DeliveryPodContent({ session }: { session: AuthPayload }) {
  const [stops, setStops] = useState<DeliveryStopNode[]>([]);
  const [selectedStopId, setSelectedStopId] = useState<string>("");

  const [recipientName, setRecipientName] = useState("");
  const [recipientRole, setRecipientRole] = useState<RecipientRole>("OWNER");
  const [itemsVerified, setItemsVerified] = useState(true);
  const [discrepancyNote, setDiscrepancyNote] = useState("");
  const [otpChallengeId, setOtpChallengeId] = useState("");
  const [otpCode, setOtpCode] = useState("");
  const [itemQtys, setItemQtys] = useState<Record<string, { delivered: number; rejected: number; reason: string }>>({});

  const [photoFileId, setPhotoFileId] = useState("");
  const [signatureFileId, setSignatureFileId] = useState("");
  const [otpVerified, setOtpVerified] = useState(false);
  const [evidenceSha256, setEvidenceSha256] = useState("");
  const [latitude, setLatitude] = useState("");
  const [longitude, setLongitude] = useState("");
  const [collectPayment, setCollectPayment] = useState(false);
  const [collectionAmount, setCollectionAmount] = useState("");
  const [collectionMethod, setCollectionMethod] = useState<CollectionMethod>("CASH");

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

  const syncStopDefaults = useCallback((stop: DeliveryStopNode | null) => {
    if (!stop) return;
    const nextMap: Record<string, { delivered: number; rejected: number; reason: string }> = {};
    for (const item of stop.items) {
      nextMap[item.id] = {
        delivered: item.qtyDelivered > 0 ? item.qtyDelivered : item.qtyDispatched,
        rejected: item.qtyRejected,
        reason: item.rejectReason ?? "",
      };
    }
    setItemQtys(nextMap);
    const isPodOrder = stop.order?.paymentMode === "PAY_ON_DELIVERY";
    setCollectPayment(isPodOrder);
    setCollectionAmount(isPodOrder && stop.order?.grandTotal ? String(stop.order.grandTotal) : "");
  }, []);

  const loadStops = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const dash = await fetchRiderDashboard(session.accessToken);
      let allStops: DeliveryStopNode[] = dash.currentTrip?.stops ?? [];
      if (allStops.length === 0) {
        const tripsRes = await fetchDeliveryTrips(session.accessToken, 10);
        allStops = tripsRes.nodes.flatMap((t: DeliveryTripNode) => t.stops);
      }
      setStops(allStops);

      const urlStopId =
        typeof window !== "undefined" ? new URLSearchParams(window.location.search).get("stopId") : null;
      const target =
        allStops.find((s) => s.id === (selectedStopId || urlStopId)) ??
        allStops.find((s) => s.status === "ARRIVED" || s.status === "PENDING") ??
        allStops[0] ??
        null;
      setSelectedStopId(target?.id ?? "");
      syncStopDefaults(target);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load stops for POD.");
    } finally {
      setLoading(false);
    }
  }, [selectedStopId, session.accessToken, syncStopDefaults]);

  useEffect(() => {
    void loadStops();
  }, [loadStops]);

  const activeStop = stops.find((s) => s.id === selectedStopId) ?? stops[0] ?? null;

  function handleStopChange(stopId: string) {
    setSelectedStopId(stopId);
    const next = stops.find((s) => s.id === stopId) ?? null;
    syncStopDefaults(next);
  }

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
      () => setActionError("Unable to capture GPS coordinates."),
      { enableHighAccuracy: true, timeout: 8000 }
    );
  }

  async function handlePhotoHashSelect(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const hex = await computeSha256Hex(file);
      setEvidenceSha256(hex);
      setActionSuccess(`Computed SHA-256 evidence digest for ${file.name}.`);
    } catch {
      setActionError("Unable to compute SHA-256 digest in this browser.");
    }
  }

  async function handleVerificationSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!activeStop) return;
    if (!recipientName.trim()) {
      setActionError("Recipient name is required for verification.");
      return;
    }
    setSubmitting(true);
    setActionError(null);
    setActionSuccess(null);
    try {
      const items: VerifiedItemPayload[] = activeStop.items.map((item) => {
        const entry = itemQtys[item.id] ?? {
          delivered: item.qtyDispatched,
          rejected: 0,
          reason: "",
        };
        return {
          orderItemId: item.orderItemId,
          batchId: item.batchId,
          qtyDelivered: entry.delivered,
          qtyRejected: entry.rejected,
          rejectReason: entry.reason.trim() || null,
        };
      });

      const res = await recordDeliveryVerification(
        {
          stopId: activeStop.id,
          recipientName: recipientName.trim(),
          recipientRole,
          itemsVerified,
          discrepancyNote: discrepancyNote.trim() || null,
          otpChallengeId: otpChallengeId.trim() || null,
          otpCode: otpCode.trim() || null,
          items,
        },
        session.accessToken
      );
      if (res.otpVerifiedAt) {
        setOtpVerified(true);
      }
      setActionSuccess(`Verification recorded (${res.id}) for ${res.recipientName}.`);
    } catch (err) {
      setActionError(err instanceof ApiClientError ? err.message : "Failed to record delivery verification.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handlePodSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!activeStop) return;
    if (!photoFileId.trim()) {
      setActionError("Photo File ID is required to submit Proof of Delivery.");
      return;
    }
    if (!evidenceSha256.trim()) {
      setActionError("Evidence SHA-256 hash is required to submit Proof of Delivery.");
      return;
    }
    if (collectPayment && (!collectionAmount.trim() || Number(collectionAmount) <= 0)) {
      setActionError("Enter a valid positive collection amount.");
      return;
    }

    setSubmitting(true);
    setActionError(null);
    setActionSuccess(null);
    try {
      const pod = await submitDeliveryPod(
        {
          stopId: activeStop.id,
          photoFileId: photoFileId.trim(),
          signatureFileId: signatureFileId.trim() || null,
          otpVerified,
          deliveredAt: new Date().toISOString(),
          latitude: latitude.trim() || null,
          longitude: longitude.trim() || null,
          evidenceSha256: evidenceSha256.trim(),
          clientEventId: generateClientId("pod"),
          collection: collectPayment
            ? {
                amount: collectionAmount.trim(),
                method: collectionMethod,
                clientEventId: generateClientId("col"),
              }
            : null,
        },
        session.accessToken
      );
      setActionSuccess(`Proof of Delivery ${pod.id} submitted at ${new Date(pod.deliveredAt).toLocaleTimeString("en-IN")}.`);
      await loadStops();
    } catch (err) {
      setActionError(err instanceof ApiClientError ? err.message : "Failed to submit Proof of Delivery.");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading proof of delivery" aria-busy="true" className="pf-state-panel">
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
        <h2 className="pf-state-panel__title">Unable to Load POD Workspace</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadStops()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  if (!activeStop) {
    return (
      <section className="pf-state-panel pf-state-panel--centered">
        <h2 className="pf-state-panel__title">No Delivery Stops Available</h2>
        <p className="pf-state-panel__desc">
          There are no active stops to verify or capture Proof of Delivery for.
        </p>
        <Link href="/delivery/trip" className="pf-btn pf-btn--primary">
          <Truck size={15} aria-hidden="true" />
          <span>Go to Trip &amp; Stops</span>
        </Link>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      {!isOnline && (
        <div role="status" className="pf-alert pf-alert--warning">
          <WifiOff size={16} aria-hidden="true" />
          <span>Offline mode detected. POD submission requires network connectivity.</span>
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
          <div className="pf-field">
            <label htmlFor="pod-stop-select" className="pf-label">
              Target Delivery Stop
            </label>
            <select
              id="pod-stop-select"
              className="pf-select"
              value={activeStop.id}
              onChange={(e) => handleStopChange(e.target.value)}
            >
              {stops.map((stop) => (
                <option key={stop.id} value={stop.id}>
                  Stop #{stop.sequence} — {stop.order?.orderNumber ?? stop.orderId} ({stop.status})
                </option>
              ))}
            </select>
          </div>
          <span className="pf-badge pf-badge--info">{activeStop.order?.paymentMode ?? "ORDER"}</span>
          <span className="pf-tabular-nums">{formatInr(activeStop.order?.grandTotal)}</span>
        </div>
        <div className="pf-toolbar-group__actions">
          <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadStops()}>
            <RefreshCw size={14} aria-hidden="true" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Step 1: Recipient &amp; Item Verification</h2>
            <p className="pf-card__subtitle">{formatStopAddress(activeStop.addressSnapshot)}</p>
          </div>
          <span className="pf-badge pf-badge--warning">Pre-POD Check</span>
        </div>
        <div className="pf-card__body">
          <form onSubmit={(e) => void handleVerificationSubmit(e)} className="pf-section-stack">
            <div className="pf-grid-3">
              <div className="pf-field">
                <label htmlFor="recipient-name" className="pf-label">
                  Recipient Name
                </label>
                <input
                  id="recipient-name"
                  type="text"
                  className="pf-input"
                  placeholder="Chemist / Pharmacist name"
                  value={recipientName}
                  onChange={(e) => setRecipientName(e.target.value)}
                  required
                />
              </div>
              <div className="pf-field">
                <label htmlFor="recipient-role" className="pf-label">
                  Recipient Role
                </label>
                <select
                  id="recipient-role"
                  className="pf-select"
                  value={recipientRole}
                  onChange={(e) => setRecipientRole(e.target.value as RecipientRole)}
                >
                  <option value="OWNER">Owner</option>
                  <option value="STAFF">Staff / Pharmacist</option>
                  <option value="OTHER">Other Authorized</option>
                </select>
              </div>
              <div className="pf-field">
                <label className="pf-label">Item Count Check</label>
                <label className="pf-checkbox">
                  <input
                    type="checkbox"
                    className="pf-checkbox__control"
                    checked={itemsVerified}
                    onChange={(e) => setItemsVerified(e.target.checked)}
                  />
                  <span>All dispatched items verified</span>
                </label>
              </div>
            </div>

            <div className="pf-grid-3">
              <div className="pf-field">
                <label htmlFor="otp-challenge-id" className="pf-label">
                  OTP Challenge ID (Optional)
                </label>
                <input
                  id="otp-challenge-id"
                  type="text"
                  className="pf-input pf-font-mono"
                  placeholder="UUID"
                  value={otpChallengeId}
                  onChange={(e) => setOtpChallengeId(e.target.value)}
                />
              </div>
              <div className="pf-field">
                <label htmlFor="otp-code" className="pf-label">
                  Delivery OTP Code (Optional)
                </label>
                <input
                  id="otp-code"
                  type="text"
                  className="pf-input pf-font-mono"
                  placeholder="6-digit OTP"
                  value={otpCode}
                  onChange={(e) => setOtpCode(e.target.value)}
                />
              </div>
              <div className="pf-field">
                <label htmlFor="discrepancy-note" className="pf-label">
                  Discrepancy Note (Optional)
                </label>
                <input
                  id="discrepancy-note"
                  type="text"
                  className="pf-input"
                  placeholder="Shortage or damage note"
                  value={discrepancyNote}
                  onChange={(e) => setDiscrepancyNote(e.target.value)}
                />
              </div>
            </div>

            {activeStop.items.length > 0 && (
              <div className="pf-table-wrap">
                <table className="pf-table">
                  <thead>
                    <tr>
                      <th>Product</th>
                      <th>Batch</th>
                      <th>Dispatched</th>
                      <th>Delivered</th>
                      <th>Rejected</th>
                      <th>Reject Reason</th>
                    </tr>
                  </thead>
                  <tbody>
                    {activeStop.items.map((item) => {
                      const state = itemQtys[item.id] ?? {
                        delivered: item.qtyDispatched,
                        rejected: 0,
                        reason: "",
                      };
                      return (
                        <tr key={item.id}>
                          <td>{item.orderItem?.product?.name ?? item.orderItemId}</td>
                          <td className="pf-font-mono">{item.batch?.batchNo ?? item.batchId}</td>
                          <td className="pf-tabular-nums">{item.qtyDispatched}</td>
                          <td>
                            <input
                              type="number"
                              min={0}
                              max={item.qtyDispatched}
                              className="pf-input pf-input--sm pf-tabular-nums"
                              aria-label={`Delivered quantity for ${item.orderItem?.product?.name ?? item.id}`}
                              value={state.delivered}
                              onChange={(e) => {
                                const delivered = Math.max(0, Math.min(item.qtyDispatched, Number(e.target.value) || 0));
                                setItemQtys((prev) => ({
                                  ...prev,
                                  [item.id]: {
                                    ...state,
                                    delivered,
                                    rejected: Math.max(0, item.qtyDispatched - delivered),
                                  },
                                }));
                              }}
                            />
                          </td>
                          <td>
                            <input
                              type="number"
                              min={0}
                              max={item.qtyDispatched}
                              className="pf-input pf-input--sm pf-tabular-nums"
                              aria-label={`Rejected quantity for ${item.orderItem?.product?.name ?? item.id}`}
                              value={state.rejected}
                              onChange={(e) => {
                                const rejected = Math.max(0, Math.min(item.qtyDispatched, Number(e.target.value) || 0));
                                setItemQtys((prev) => ({
                                  ...prev,
                                  [item.id]: {
                                    ...state,
                                    rejected,
                                    delivered: Math.max(0, item.qtyDispatched - rejected),
                                  },
                                }));
                              }}
                            />
                          </td>
                          <td>
                            <input
                              type="text"
                              className="pf-input pf-input--sm"
                              placeholder="If rejected"
                              value={state.reason}
                              onChange={(e) =>
                                setItemQtys((prev) => ({
                                  ...prev,
                                  [item.id]: { ...state, reason: e.target.value },
                                }))
                              }
                            />
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}

            <div>
              <button
                type="submit"
                className={`pf-btn pf-btn--secondary ${submitting ? "is-loading" : ""}`}
                disabled={submitting}
              >
                <ShieldCheck size={15} aria-hidden="true" />
                <span>Record Verification</span>
              </button>
            </div>
          </form>
        </div>
      </section>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Step 2: Proof of Delivery &amp; Payment Collection</h2>
            <p className="pf-card__subtitle">Submit photo evidence, optional signature, and POD collection</p>
          </div>
          <span className="pf-badge pf-badge--success">POD Capture</span>
        </div>
        <div className="pf-card__body">
          <form onSubmit={(e) => void handlePodSubmit(e)} className="pf-section-stack">
            <div className="pf-grid-2">
              <div className="pf-field">
                <label htmlFor="photo-file-id" className="pf-label">
                  Photo File ID
                </label>
                <input
                  id="photo-file-id"
                  type="text"
                  className="pf-input pf-font-mono"
                  placeholder="Uploaded POD photo file UUID"
                  value={photoFileId}
                  onChange={(e) => setPhotoFileId(e.target.value)}
                  required
                />
              </div>
              <div className="pf-field">
                <label htmlFor="signature-file-id" className="pf-label">
                  Signature File ID (Optional)
                </label>
                <input
                  id="signature-file-id"
                  type="text"
                  className="pf-input pf-font-mono"
                  placeholder="Uploaded signature file UUID"
                  value={signatureFileId}
                  onChange={(e) => setSignatureFileId(e.target.value)}
                />
              </div>
            </div>

            <div className="pf-grid-2">
              <div className="pf-field">
                <label htmlFor="evidence-sha" className="pf-label">
                  Evidence SHA-256 Digest
                </label>
                <input
                  id="evidence-sha"
                  type="text"
                  className="pf-input pf-font-mono"
                  placeholder="64-char hex SHA-256"
                  value={evidenceSha256}
                  onChange={(e) => setEvidenceSha256(e.target.value)}
                  required
                />
              </div>
              <div className="pf-field">
                <label htmlFor="photo-hash-picker" className="pf-label">
                  Compute SHA-256 from Photo File
                </label>
                <input
                  id="photo-hash-picker"
                  type="file"
                  accept="image/*"
                  className="pf-input"
                  onChange={(e) => void handlePhotoHashSelect(e)}
                />
              </div>
            </div>

            <div className="pf-grid-3">
              <div className="pf-field">
                <label htmlFor="pod-lat" className="pf-label">
                  Latitude (Optional)
                </label>
                <input
                  id="pod-lat"
                  type="text"
                  className="pf-input pf-font-mono"
                  value={latitude}
                  onChange={(e) => setLatitude(e.target.value)}
                />
              </div>
              <div className="pf-field">
                <label htmlFor="pod-lng" className="pf-label">
                  Longitude (Optional)
                </label>
                <input
                  id="pod-lng"
                  type="text"
                  className="pf-input pf-font-mono"
                  value={longitude}
                  onChange={(e) => setLongitude(e.target.value)}
                />
              </div>
              <div className="pf-field">
                <label className="pf-label">Location &amp; OTP</label>
                <div className="pf-btn-group">
                  <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={captureGps}>
                    <Compass size={14} aria-hidden="true" />
                    <span>Capture GPS</span>
                  </button>
                  <label className="pf-checkbox">
                    <input
                      type="checkbox"
                      className="pf-checkbox__control"
                      checked={otpVerified}
                      onChange={(e) => setOtpVerified(e.target.checked)}
                    />
                    <span>OTP Verified</span>
                  </label>
                </div>
              </div>
            </div>

            <div className="pf-field">
              <label className="pf-checkbox">
                <input
                  type="checkbox"
                  className="pf-checkbox__control"
                  checked={collectPayment}
                  onChange={(e) => setCollectPayment(e.target.checked)}
                />
                <span>Record Payment Collection at Stop</span>
              </label>
            </div>

            {collectPayment && (
              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="collection-amount" className="pf-label">
                    Collected Amount (INR)
                  </label>
                  <input
                    id="collection-amount"
                    type="number"
                    step="0.01"
                    min="0.01"
                    className="pf-input pf-tabular-nums"
                    value={collectionAmount}
                    onChange={(e) => setCollectionAmount(e.target.value)}
                    required
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="collection-method" className="pf-label">
                    Collection Method
                  </label>
                  <select
                    id="collection-method"
                    className="pf-select"
                    value={collectionMethod}
                    onChange={(e) => setCollectionMethod(e.target.value as CollectionMethod)}
                  >
                    <option value="CASH">Cash</option>
                    <option value="UPI">UPI</option>
                    <option value="CHEQUE">Cheque</option>
                  </select>
                </div>
              </div>
            )}

            <div>
              <button
                type="submit"
                className={`pf-btn pf-btn--primary ${submitting ? "is-loading" : ""}`}
                disabled={submitting}
              >
                <CheckCircle2 size={15} aria-hidden="true" />
                <span>Submit Proof of Delivery</span>
              </button>
            </div>
          </form>
        </div>
      </section>
    </div>
  );
}

export default function DeliveryPodPage() {
  return (
    <AppShell
      roleLabel="Delivery Rider"
      allowedRoles={["DELIVERY", "ADMIN", "SUPER_ADMIN"]}
      navGroups={DELIVERY_NAV_GROUPS}
      pageTitle="Proof of Delivery & Collection"
      breadcrumbs={[{ label: "Delivery", href: "/delivery" }, { label: "Proof of Delivery" }]}
    >
      {(session) => <DeliveryPodContent session={session} />}
    </AppShell>
  );
}

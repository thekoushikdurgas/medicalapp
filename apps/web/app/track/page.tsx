"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import {
  Bell,
  Clock,
  ClipboardCheck,
  FileText,
  IndianRupee,
  MapPin,
  PackageCheck,
  QrCode,
  RotateCcw,
  ScanBarcode,
  Search,
  ShieldCheck,
  Snowflake,
  Stamp,
  Truck,
  Warehouse,
  Waypoints,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { trackDeliveryPublic, type TrackingStatusItem } from "../../lib/public";

function formatDateTime(value?: string | null): string {
  if (!value) return "—";
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? value : d.toLocaleString("en-IN");
}

const DELIVERY_CAPABILITIES = [
  {
    icon: Snowflake,
    title: "2°C–8°C Cold-Chain Boxes",
    desc: "Insulins and temperature-sensitive injectables travel in insulated gel-pack containers.",
  },
  {
    icon: MapPin,
    title: "Live Milestone Tracking",
    desc: "Verified chemists view real-time status from warehouse packing to out-for-delivery inside the Chemist PWA.",
  },
  {
    icon: Stamp,
    title: "Signature & Stamp POD",
    desc: "Digital shopkeeper signature, pharmacy stamp photo, and instant UPI/cash collection receipts.",
  },
  {
    icon: Truck,
    title: "Same-Day Metro Dispatch",
    desc: "Morning and afternoon dispatch waves across Kolkata, Howrah, and Salt Lake retail corridors.",
  },
  {
    icon: Waypoints,
    title: "District Hub Line-Haul",
    desc: "Scheduled overnight trunk routes serving Siliguri, Durgapur, Asansol, and Kharagpur chemists.",
  },
  {
    icon: ScanBarcode,
    title: "FEFO Batch Verification",
    desc: "Warehouse pickers scan every strip and box against First-Expiry-First-Out allocation before sealing.",
  },
  {
    icon: PackageCheck,
    title: "Tamper-Evident Crates",
    desc: "Numbered security seals on every tote and corrugated carton to prevent transit pilferage.",
  },
  {
    icon: Snowflake,
    title: "Gel-Pack Conditioning",
    desc: "Pre-conditioned phase-change packs calibrated for 24-hour and 48-hour regional cold-chain transit.",
  },
  {
    icon: QrCode,
    title: "Delivery OTP Handshake",
    desc: "Four-digit pharmacist verification code required before handover of Schedule H and H1 consignments.",
  },
  {
    icon: Bell,
    title: "Proactive SLA Alerts",
    desc: "Automated WhatsApp and in-app notifications at packed, dispatched, and arriving-soon milestones.",
  },
  {
    icon: FileText,
    title: "GST E-Way Bill Sync",
    desc: "Automated e-way bill generation and IRN QR code attachment for compliant inter-district movement.",
  },
  {
    icon: IndianRupee,
    title: "Instant Digital Receipts",
    desc: "Automated collection acknowledgement for UPI, NEFT, and approved cash-on-delivery settlements.",
  },
  {
    icon: Warehouse,
    title: "Multi-Hub Dispatch",
    desc: "Intelligent order routing from the nearest regional fulfillment centre for faster turnaround.",
  },
  {
    icon: Clock,
    title: "Cut-Off Window Clarity",
    desc: "Clear afternoon and evening order cut-off timers displayed inside the partner portal before checkout.",
  },
  {
    icon: RotateCcw,
    title: "Shortage & Breakage Claims",
    desc: "Photo-backed transit claim logging at the doorstep for rapid credit-note resolution.",
  },
];

const REGIONAL_SLAS = [
  ["Kolkata & Howrah Metro", "Same-Day / Next Morning (6–12 hrs)"],
  ["North & South 24 Parganas", "Next-Day Morning Wave (12–24 hrs)"],
  ["Durgapur & Asansol Belt", "Overnight Trunk Line-Haul (18–24 hrs)"],
  ["Siliguri & North Bengal", "24–48 hrs Cold-Chain Trunk"],
  ["Kharagpur & Midnapore", "24 hrs Scheduled Hub Route"],
];

export default function PublicTrackPage() {
  const [token, setToken] = useState("");
  const [result, setResult] = useState<TrackingStatusItem | null>(null);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"cold-chain" | "live-pod">("cold-chain");

  const runLookup = useCallback(async (lookupToken: string) => {
    const trimmed = lookupToken.trim();
    if (!trimmed) {
      setErrorMessage("Enter a valid delivery tracking token.");
      return;
    }
    setLoading(true);
    setErrorMessage(null);
    setResult(null);
    try {
      const status = await trackDeliveryPublic(trimmed);
      setResult(status);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to track delivery for this token.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const initialToken = params.get("token");
    if (initialToken) {
      setToken(initialToken);
      void runLookup(initialToken);
    }
  }, [runLookup]);

  function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    void runLookup(token);
  }

  return (
    <PublicShell>
      <div className="pf-section-stack-lg">
        <section className="pub-page-header" aria-labelledby="page-title">
          <div className="pub-page-header-inner">
            <div>
              <nav aria-label="Breadcrumb" className="pub-breadcrumb">
                <Link href="/">Home</Link>
                <span aria-hidden="true">/</span>
                <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Delivery &amp; Tracking</span>
              </nav>
              <h1 id="page-title" className="pub-page-title">
                Temperature-Controlled Fulfilment &amp; Digital POD
              </h1>
              <p className="pub-page-lead">
                End-to-end dispatch visibility from regional warehouse packing to verified chemist doorstep delivery.
              </p>
            </div>
            <span className="pf-badge pf-badge--info">2°C–8°C Cold-Chain Ready</span>
          </div>
        </section>

        <section className="pub-card" aria-label="Public delivery token lookup">
          <div className="pf-card__header" style={{ padding: 0, borderBottom: "1px solid var(--border-divider)", paddingBottom: "var(--space-3)" }}>
            <div>
              <h2 className="pf-card__title">Track Your Delivery</h2>
              <p style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                Enter your public tracking token to view live dispatch status and ETA without exposing private invoice details.
              </p>
            </div>
            <span className="pf-badge pf-badge--success">PUB-14 · Live Lookup</span>
          </div>

          <form onSubmit={handleSubmit} className="pf-auth-form" style={{ marginTop: "var(--space-4)" }}>
            <div className="pf-field">
              <label htmlFor="track-token" className="pf-label">
                Tracking Token <span className="pf-label__required">*</span>
              </label>
              <div className="pf-input-group">
                <span className="pf-input-group__addon">
                  <Search size={15} aria-hidden="true" />
                </span>
                <input
                  id="track-token"
                  type="text"
                  className="pf-input pf-input--lg pf-font-mono"
                  placeholder="Paste tracking token"
                  value={token}
                  onChange={(e) => setToken(e.target.value)}
                  disabled={loading}
                  required
                />
              </div>
            </div>

            <button type="submit" disabled={loading} className="pf-btn pf-btn--primary pf-btn--lg">
              <Truck size={16} aria-hidden="true" />
              <span>{loading ? "Checking Status..." : "Track Delivery"}</span>
            </button>
          </form>

          {loading && (
            <section aria-label="Loading tracking status" aria-busy="true" className="pf-state-panel" style={{ marginTop: "var(--space-4)" }}>
              <div className="pf-state-panel__skel-stack">
                <div className="pf-skel-bar pf-skel-bar--title" />
                <div className="pf-skel-bar pf-skel-bar--full" />
              </div>
            </section>
          )}

          {errorMessage && (
            <div role="alert" className="pf-alert pf-alert--danger" style={{ marginTop: "var(--space-4)" }}>
              <span>{errorMessage}</span>
            </div>
          )}

          {result && (
            <div className="pf-card" style={{ marginTop: "var(--space-4)" }}>
              <div className="pf-card__header">
                <h3 className="pf-card__title">Dispatch Status</h3>
                <span className="pf-badge pf-badge--info">{result.status}</span>
              </div>
              <div className="pf-card__body">
                <div className="pub-kv">
                  <div className="pub-kv-row">
                    <span className="pub-kv-key">Stop Status</span>
                    <span className="pub-kv-val">{result.stopStatus || "Pending Dispatch"}</span>
                  </div>
                  <div className="pub-kv-row">
                    <span className="pub-kv-key">Estimated Arrival</span>
                    <span className="pub-kv-val pf-tabular-nums">{formatDateTime(result.estimatedAt)}</span>
                  </div>
                  <div className="pub-kv-row">
                    <span className="pub-kv-key">Last Updated</span>
                    <span className="pub-kv-val pf-tabular-nums">{formatDateTime(result.updatedAt)}</span>
                  </div>
                </div>
              </div>
            </div>
          )}
        </section>

        <section className="pub-kit-section" aria-label="Operations and support tabs">
          <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Section views">
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "cold-chain" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              id="tab-pub-14-1"
              aria-selected={activeTab === "cold-chain"}
              aria-controls="panel-pub-14-1"
              onClick={() => setActiveTab("cold-chain")}
            >
              <span>Cold-Chain 2–8°C</span>
            </button>
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "live-pod" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              id="tab-pub-14-2"
              aria-selected={activeTab === "live-pod"}
              aria-controls="panel-pub-14-2"
              onClick={() => setActiveTab("live-pod")}
            >
              <span>Live Tracking &amp; POD</span>
            </button>
          </div>
          <div className="pf-tab-panels">
            {activeTab === "cold-chain" ? (
              <div id="panel-pub-14-1" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="tab-pub-14-1">
                <div className="pf-split-row">
                  <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                    Validated insulated shippers with continuous temperature logging.
                  </p>
                  <div className="pf-btn-group">
                    <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm">
                      Apply Now
                    </Link>
                    <Link href="/faq" className="pf-btn pf-btn--secondary pf-btn--sm">
                      FAQ
                    </Link>
                  </div>
                </div>
              </div>
            ) : (
              <div id="panel-pub-14-2" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="tab-pub-14-2">
                <div className="pf-item-group">
                  <div className="pf-item-group__item">
                    <div className="pf-item-group__lead">
                      <span className="pf-item-group__media">
                        <Clock size={16} aria-hidden="true" />
                      </span>
                      <div className="pf-item-group__body">
                        <h3 className="pf-item-group__title">Live Tracking &amp; POD</h3>
                        <p className="pf-item-group__meta">
                          Milestone alerts and OTP/stamp Proof of Delivery on every order.
                        </p>
                      </div>
                    </div>
                    <div className="pf-item-group__trailing">
                      <span className="pf-badge pf-badge--info">Active SLA</span>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>

        <section className="pub-grid-3" aria-label="Delivery capabilities">
          {DELIVERY_CAPABILITIES.map((cap) => {
            const Icon = cap.icon;
            return (
              <article key={cap.title} className="pub-card">
                <span className="pub-role-icon" aria-hidden="true">
                  <Icon size={20} strokeWidth={1.75} />
                </span>
                <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>{cap.title}</h2>
                <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)", lineHeight: 1.55 }}>
                  {cap.desc}
                </p>
              </article>
            );
          })}
        </section>

        <section aria-label="Delivery SLA metrics" className="pub-grid-4">
          <article className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Metro Cut-Off</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <Clock size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">14:00 IST</div>
            <p className="pf-stat-card__meta">Same-day Kolkata &amp; Howrah dispatch wave</p>
          </article>
          <article className="pf-stat-card pf-stat-card--accent-info">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Cold-Chain Hold</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--info" aria-hidden="true">
                <Snowflake size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">24–48 hrs</div>
            <p className="pf-stat-card__meta">Validated 2°C–8°C insulated shippers</p>
          </article>
          <article className="pf-stat-card pf-stat-card--accent-neutral">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Fulfillment Hubs</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--neutral" aria-hidden="true">
                <Warehouse size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">4 Hubs</div>
            <p className="pf-stat-card__meta">Kolkata, Howrah, Siliguri &amp; Durgapur</p>
          </article>
          <article className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Handover Proof</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <ShieldCheck size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">100% POD</div>
            <p className="pf-stat-card__meta">OTP handshake, stamp photo &amp; signature</p>
          </article>
        </section>

        <section className="pub-grid-2" aria-label="Dispatch milestones and regional transit schedule">
          <article className="pub-card pf-stack-md">
            <div>
              <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>4-Step Fulfilment &amp; POD Flow</h2>
              <p style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                Every consignment is audited at each custody transfer.
              </p>
            </div>
            <div className="pf-item-group">
              <div className="pf-item-group__item">
                <div className="pf-item-group__lead">
                  <span className="pf-item-group__media">
                    <ClipboardCheck size={16} aria-hidden="true" />
                  </span>
                  <div className="pf-item-group__body">
                    <h3 className="pf-item-group__title">1. Order &amp; KYC Verification</h3>
                    <p className="pf-item-group__meta">
                      Automated Drug Licence &amp; GSTIN validation before warehouse release.
                    </p>
                  </div>
                </div>
                <div className="pf-item-group__trailing">
                  <span className="pf-badge pf-badge--success">Instant</span>
                </div>
              </div>
              <div className="pf-item-group__item">
                <div className="pf-item-group__lead">
                  <span className="pf-item-group__media">
                    <ScanBarcode size={16} aria-hidden="true" />
                  </span>
                  <div className="pf-item-group__body">
                    <h3 className="pf-item-group__title">2. FEFO Pick &amp; Tamper-Evident Seal</h3>
                    <p className="pf-item-group__meta">
                      Batch expiry scan and numbered security seal applied to every crate.
                    </p>
                  </div>
                </div>
                <div className="pf-item-group__trailing">
                  <span className="pf-badge pf-badge--info">FEFO</span>
                </div>
              </div>
              <div className="pf-item-group__item">
                <div className="pf-item-group__lead">
                  <span className="pf-item-group__media">
                    <Truck size={16} aria-hidden="true" />
                  </span>
                  <div className="pf-item-group__body">
                    <h3 className="pf-item-group__title">3. Hub Line-Haul &amp; Route Dispatch</h3>
                    <p className="pf-item-group__meta">
                      Live milestone updates sent via WhatsApp and Chemist PWA.
                    </p>
                  </div>
                </div>
                <div className="pf-item-group__trailing">
                  <span className="pf-badge pf-badge--info">GPS Tracked</span>
                </div>
              </div>
              <div className="pf-item-group__item">
                <div className="pf-item-group__lead">
                  <span className="pf-item-group__media">
                    <ShieldCheck size={16} aria-hidden="true" />
                  </span>
                  <div className="pf-item-group__body">
                    <h3 className="pf-item-group__title">4. OTP Handshake &amp; Stamp POD</h3>
                    <p className="pf-item-group__meta">
                      Digital signature, shop stamp capture, and instant GST invoice sync.
                    </p>
                  </div>
                </div>
                <div className="pf-item-group__trailing">
                  <span className="pf-badge pf-badge--success">Verified</span>
                </div>
              </div>
            </div>
          </article>

          <article className="pub-card pf-stack-md">
            <div>
              <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>Regional Dispatch &amp; Transit SLAs</h2>
              <p style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                Standard delivery windows across West Bengal pharmacy corridors.
              </p>
            </div>
            <div className="pub-kv">
              {REGIONAL_SLAS.map(([corridor, sla]) => (
                <div key={corridor} className="pub-kv-row">
                  <span className="pub-kv-key">{corridor}</span>
                  <span className="pub-kv-val pf-tabular-nums">{sla}</span>
                </div>
              ))}
            </div>
            <div className="pf-btn-group">
              <Link href="/for-retailers" className="pf-btn pf-btn--secondary pf-btn--sm">
                For Pharmacies
              </Link>
              <Link href="/for-distributors" className="pf-btn pf-btn--secondary pf-btn--sm">
                For Distributors
              </Link>
              <Link href="/refund-policy" className="pf-btn pf-btn--ghost pf-btn--sm">
                Claims &amp; Returns
              </Link>
            </div>
          </article>
        </section>

        <section className="pub-cta-strip" aria-label="Partner dispatch tracking">
          <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
            Already a verified partner? Log in to track active dispatches or review our shipping terms.
          </p>
          <div className="pf-btn-group">
            <Link href="/login" className="pf-btn pf-btn--primary">
              Login to Track Orders
            </Link>
            <Link href="/shipping-policy" className="pf-btn pf-btn--secondary">
              Read Shipping Policy
            </Link>
            <Link href="/support" className="pf-btn pf-btn--ghost">
              Logistics Support
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

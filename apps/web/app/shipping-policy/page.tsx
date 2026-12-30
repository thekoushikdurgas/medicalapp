"use client";

import { useState } from "react";
import Link from "next/link";
import { ClipboardCheck, Clock, ShieldCheck, Snowflake, ThermometerSnowflake, Truck } from "lucide-react";
import { PublicShell } from "../../components/PublicShell";

const SHIPPING_CLAUSES = [
  {
    num: "01",
    title: "Dispatch Cut-Offs & Regional Routes",
    text: "Orders approved before regional hub cut-offs are picked via FEFO batch rules, sealed with tamper-evident tape, and dispatched same-day or next-morning.",
    variant: undefined,
  },
  {
    num: "02",
    title: "Kolkata & Howrah Metro Same-Day SLA",
    text: "Verified pharmacy orders across Kolkata and Howrah approved before 2:00 PM are routed for same-evening doorstep delivery via dedicated local fleet vans.",
    variant: undefined,
  },
  {
    num: "03",
    title: "District & Overnight Line-Haul Hubs",
    text: "Shipments to Siliguri, Durgapur, Asansol, Bardhaman, and Malda operate on scheduled overnight line-haul corridors for next-morning regional hub arrival.",
    variant: undefined,
  },
  {
    num: "04",
    title: "FEFO Batch Picking & Verification",
    text: "Warehouse pickers scan barcode-tagged stock under First-Expired-First-Out (FEFO) allocation, followed by dual-check packing verification before staging.",
    variant: undefined,
  },
  {
    num: "05",
    title: "Tamper-Evident Carton Sealing",
    text: "Every wholesale carton is strapped, weighed, and sealed with serialized tamper-evident tape accompanied by a printed Delivery Challan and GST tax invoice.",
    variant: undefined,
  },
  {
    num: "06",
    title: "2°C–8°C Cold-Chain Packaging",
    text: "Temperature-sensitive insulins, vaccines, and biologicals are packed separately in validated insulated shippers with conditioned phase-change gel packs.",
    variant: "info" as const,
  },
  {
    num: "07",
    title: "Ambient & Refrigerated Separation",
    text: "Ambient oral solids and syrups are never co-packed inside active cold-chain boxes, preventing moisture condensation on blister strips and paperboard cartons.",
    variant: undefined,
  },
  {
    num: "08",
    title: "Live Milestone & Rider Tracking",
    text: "Registered chemists can monitor real-time dispatch milestones from warehouse packing and line-haul departure to out-for-delivery inside the Chemist Portal.",
    variant: undefined,
  },
  {
    num: "09",
    title: "Doorstep Handover & Proof of Delivery",
    text: "2°C–8°C and ambient shipments require box-count inspection, seal check, digital signature, and pharmacy stamp verification at delivery.",
    variant: undefined,
  },
  {
    num: "10",
    title: "Immediate Refrigerated Transfer",
    text: "Upon accepting a 2°C–8°C parcel, the receiving pharmacy must transfer cold-chain vials and pens into a monitored 2°C–8°C pharmacy refrigerator immediately.",
    variant: undefined,
  },
  {
    num: "11",
    title: "Failed Delivery & Re-Attempt Protocol",
    text: "If a pharmacy is closed or an authorized receiver is unavailable, cold-chain parcels return to hub refrigeration immediately and ambient orders re-attempt on the next route cycle.",
    variant: undefined,
  },
] as const;

export default function ShippingPolicyPage() {
  const [activeTab, setActiveTab] = useState<"hubs" | "pod">("hubs");

  return (
    <PublicShell>
      <section className="pub-page-header" aria-labelledby="page-title">
        <div className="pub-page-header-inner">
          <div>
            <nav aria-label="Breadcrumb" className="pub-breadcrumb">
              <Link href="/">Home</Link>
              <span aria-hidden="true">/</span>
              <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Shipping &amp; Cold-Chain Policy</span>
            </nav>
            <h1 id="page-title" className="pub-page-title">
              Shipping &amp; Cold-Chain Policy
            </h1>
            <p className="pub-page-lead">
              Regional hub dispatch cut-offs, FEFO batch picking, and 2°C–8°C cold-chain Proof of Delivery standards.
            </p>
          </div>
          <span className="pf-badge pf-badge--neutral tabular-nums">Updated Dec 2026</span>
        </div>
      </section>

      <div className="pub-main pf-section-stack-lg" style={{ maxWidth: "920px" }}>
        <section className="pub-grid-4" aria-label="Dispatch and Cold-Chain SLAs">
          <div className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--success">Metro Cut-Off</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <Clock className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              2:00 PM
            </div>
            <p className="pf-stat-card__meta">Kolkata &amp; Howrah same-evening</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-info">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--info">Line-Haul</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--info" aria-hidden="true">
                <Truck className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              Next-Morning
            </div>
            <p className="pf-stat-card__meta">Siliguri, Durgapur &amp; Asansol hubs</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-warning">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--warning">Cold-Chain</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--warning" aria-hidden="true">
                <ThermometerSnowflake className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              2°C–8°C
            </div>
            <p className="pf-stat-card__meta">Validated gel-pack shippers</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge-emerald">Handover</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <ShieldCheck className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              Stamp &amp; OTP
            </div>
            <p className="pf-stat-card__meta">Verified digital Proof of Delivery</p>
          </div>
        </section>

        <article className="pub-card pf-clause-card" aria-label="Shipping and Cold-Chain Policy clauses">
          <div className="pf-clause-card__head">
            <div className="pf-clause-card__lead">
              <span className="pf-clause-card__icon" aria-hidden="true">
                <Truck className="pf-icon" size={18} strokeWidth={1.75} />
              </span>
              <div>
                <h2 className="pf-clause-card__title">Dispatch, Line-Haul &amp; Cold-Chain SLAs</h2>
                <p className="pf-clause-card__sub">
                  Cut-off windows, 2°C–8°C separation, and Proof of Delivery rules
                </p>
              </div>
            </div>
            <span className="pf-badge pf-badge--neutral tabular-nums">12 Clauses</span>
          </div>

          <div className="pf-clause-list">
            {SHIPPING_CLAUSES.map((clause) => (
              <section
                key={clause.num}
                className={clause.variant === "info" ? "pf-clause pf-clause--info" : "pf-clause"}
              >
                <span className="pf-clause__num" aria-hidden="true">
                  {clause.num}
                </span>
                <div className="pf-clause__body">
                  <h3 className="pf-clause__title">{clause.title}</h3>
                  <p className="pf-clause__text">{clause.text}</p>
                </div>
              </section>
            ))}

            <section className="pf-clause">
              <span className="pf-clause__num" aria-hidden="true">
                12
              </span>
              <div className="pf-clause__body">
                <h3 className="pf-clause__title">Related Policies &amp; Dispatch Support</h3>
                <p className="pf-clause__text">
                  For transit-delay alerts or route inquiries, contact your regional dispatch desk. Please also review our{" "}
                  <Link href="/terms">Terms &amp; Conditions</Link> and{" "}
                  <Link href="/refund-policy">Refund &amp; Return Policy</Link>.
                </p>
              </div>
            </section>
          </div>
        </article>

        <section className="pub-kit-section" aria-label="Dispatch & Cold-Chain Standards">
          <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Shipping standards">
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "hubs" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "hubs"}
              aria-controls="p22-tab-hubs"
              id="p22-btn-hubs"
              onClick={() => setActiveTab("hubs")}
            >
              <span>Hub Dispatch SLAs</span>
              <span className="pf-tabs__count">2</span>
            </button>
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "pod" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "pod"}
              aria-controls="p22-tab-pod"
              id="p22-btn-pod"
              onClick={() => setActiveTab("pod")}
            >
              <span>Cold-Chain &amp; POD</span>
              <span className="pf-tabs__count">2</span>
            </button>
          </div>

          <div className="pf-tab-panels">
            <div
              id="p22-tab-hubs"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="p22-btn-hubs"
              hidden={activeTab !== "hubs"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Clock className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">2:00 PM Same-Day Cut-Off</div>
                      <div className="pf-item-group__meta">
                        Kolkata &amp; Howrah metro orders approved by 2:00 PM dispatch same evening.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--success">Same-Day</span>
                  </div>
                </div>

                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Truck className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Regional West Bengal Routes</div>
                      <div className="pf-item-group__meta">
                        Siliguri, Durgapur, and Asansol hubs run scheduled overnight line-haul dispatches.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--info">Next-Morning</span>
                  </div>
                </div>
              </div>
            </div>

            <div
              id="p22-tab-pod"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="p22-btn-pod"
              hidden={activeTab !== "pod"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Snowflake className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">2°C–8°C Gel-Pack Packaging</div>
                      <div className="pf-item-group__meta">
                        Insulated shippers maintain thermal stability for insulins and biologics.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--info">Validated</span>
                  </div>
                </div>

                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <ClipboardCheck className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Digital Signature &amp; Stamp POD</div>
                      <div className="pf-item-group__meta">
                        Carton seal and batch count verified at pharmacy doorstep with OTP.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--success">Verified</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="pub-cta-strip" aria-label="Delivery tracking and returns">
          <div className="pf-stack-xs">
            <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 600, color: "var(--text-primary)" }}>
              Track regional dispatch schedules
            </h2>
            <p style={{ fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
              View hub cut-off windows and cold-chain handling details.
            </p>
          </div>
          <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Logistics links">
            <Link href="/track" className="pf-btn pf-btn--secondary">
              Delivery &amp; Tracking
            </Link>
            <Link href="/refund-policy" className="pf-btn pf-btn--primary">
              Refund Policy
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

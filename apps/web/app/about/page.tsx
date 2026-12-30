"use client";

import { useState } from "react";
import Link from "next/link";
import {
  Check,
  Factory,
  HelpCircle,
  Layers,
  Lock,
  Package,
  Pill,
  ScanBarcode,
  ShieldCheck,
  Snowflake,
  Workflow,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";

type AboutTab = "mission" | "governance";

export default function AboutPage() {
  const [activeTab, setActiveTab] = useState<AboutTab>("mission");

  return (
    <PublicShell>
      <div className="pf-section-stack-lg">
        {/* Page Header */}
        <section className="pub-page-header" aria-labelledby="page-title">
          <div className="pub-page-header-inner">
            <div>
              <nav aria-label="Breadcrumb" className="pub-breadcrumb">
                <Link href="/">Home</Link>
                <span aria-hidden="true">/</span>
                <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>About</span>
              </nav>
              <h1 id="page-title" className="pub-page-title">
                Building India&apos;s compliant digital backbone for pharmaceutical wholesale.
              </h1>
              <p className="pub-page-lead">
                Pharmacy Fantasy connects licensed manufacturers, authorized stockists, regional
                warehouses, and verified retail chemists through one auditable, 24/7 digital supply
                network.
              </p>
            </div>
            <span className="pf-badge pf-badge--success">KYC-Gated B2B Network</span>
          </div>
        </section>

        {/* Interactive Section Switcher */}
        <section className="pub-kit-section" aria-label="Section switcher">
          <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Page sections">
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "mission" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              id="tab-about-mission"
              aria-selected={activeTab === "mission"}
              aria-controls="panel-about-mission"
              onClick={() => setActiveTab("mission")}
            >
              <span>Mission &amp; Architecture</span>
              <span className="pf-tabs__count">2</span>
            </button>
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "governance" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              id="tab-about-governance"
              aria-selected={activeTab === "governance"}
              aria-controls="panel-about-governance"
              onClick={() => setActiveTab("governance")}
            >
              <span>Governance &amp; Quality</span>
              <span className="pf-tabs__count">4</span>
            </button>
          </div>
          <div className="pf-tab-panels">
            <div
              id="panel-about-mission"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-about-mission"
              hidden={activeTab !== "mission"}
            >
              <div className="pf-split-row">
                <div>
                  <strong style={{ color: "var(--text-primary)" }}>
                    Mission &amp; Architecture
                  </strong>
                  <p
                    style={{
                      margin: "4px 0 0",
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                    }}
                  >
                    Why Pharmacy Fantasy was built for licensed retail chemists and regional hubs.
                  </p>
                </div>
                <div className="pf-btn-group">
                  <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm">
                    Start KYC
                  </Link>
                  <Link href="/catalogue" className="pf-btn pf-btn--secondary pf-btn--sm">
                    Catalogue
                  </Link>
                </div>
              </div>
            </div>
            <div
              id="panel-about-governance"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-about-governance"
              hidden={activeTab !== "governance"}
            >
              <div className="pf-item-group">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <ShieldCheck size={16} className="pf-icon" aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title">Governance &amp; Quality</h3>
                      <p className="pf-item-group__meta">
                        Auditable batch traceability, 2–8°C cold-chain SOPs, and GST compliance.
                      </p>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--success">Verified Standard</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Mission & Governance Grid */}
        <section className="pub-grid-2" style={{ alignItems: "start" }} aria-label="Mission and governance">
          <div className="pf-stack-md">
            <h2 style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}>
              Why We Built Pharmacy Fantasy
            </h2>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body)",
                color: "var(--text-secondary)",
                lineHeight: 1.65,
              }}
            >
              Retail pharmacies across India manage thousands of SKUs across acute, chronic, and
              cold-chain therapies while navigating fragmented stockists, inconsistent batch expiry
              visibility, and manual paper billing.
            </p>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body)",
                color: "var(--text-secondary)",
                lineHeight: 1.65,
              }}
            >
              Pharmacy Fantasy standardizes procurement from inward stockist purchase to FEFO
              warehouse picking, GST-compliant invoicing, and barcode-verified doorstep delivery
              with digital proof of delivery.
            </p>

            <div className="pub-grid-2">
              <article className="pub-card">
                <span className="pub-role-icon" aria-hidden="true">
                  <ShieldCheck size={20} className="pf-icon" aria-hidden="true" />
                </span>
                <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>KYC-Gated Network</h3>
                <p
                  style={{
                    margin: 0,
                    fontSize: "var(--text-body-sm)",
                    color: "var(--text-secondary)",
                    lineHeight: 1.55,
                  }}
                >
                  Every retail chemist is verified against Form 20B/21B Drug Licenses and GSTIN
                  before trade pricing is unlocked.
                </p>
              </article>

              <article className="pub-card">
                <span className="pub-role-icon" aria-hidden="true">
                  <Layers size={20} className="pf-icon" aria-hidden="true" />
                </span>
                <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                  Multi-Branch Warehousing
                </h3>
                <p
                  style={{
                    margin: 0,
                    fontSize: "var(--text-body-sm)",
                    color: "var(--text-secondary)",
                    lineHeight: 1.55,
                  }}
                >
                  Regional hubs run rack-and-bin inventory, barcode inward verification, and strict
                  30/60/90-day expiry quarantine.
                </p>
              </article>
            </div>
          </div>

          <aside
            className="pub-card"
            style={{ padding: "var(--space-6)" }}
            aria-label="Governance and quality standards"
          >
            <div
              className="pf-split-row"
              style={{
                borderBottom: "1px solid var(--border-color)",
                paddingBottom: "var(--space-3)",
              }}
            >
              <h3 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                Governance &amp; Quality Standards
              </h3>
              <span className="pf-badge pf-badge--info">V1 Standards</span>
            </div>
            <div className="pf-item-group">
              {[
                "100% batch-level traceability from stockist GRN to chemist invoice.",
                "Dedicated 2°C–8°C cold-chain handling for insulins and biologics.",
                "HSN-mapped CGST/SGST tax invoices and credit-note audit trails.",
                "Protected wholesale rates hidden from unauthenticated public visitors.",
              ].map((item) => (
                <div key={item} className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Check size={15} className="pf-icon" aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <span
                        className="pf-item-group__meta"
                        style={{ color: "var(--text-secondary)" }}
                      >
                        {item}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
            <div className="pub-gated-box">
              <div className="pub-gated-title">
                <Lock
                  size={15}
                  className="pf-icon"
                  style={{ color: "var(--primary-color)" }}
                  aria-hidden="true"
                />
                <span>Confidential Trade Data Protected</span>
              </div>
              <span className="pub-gated-copy">
                PTR, scheme margins, and warehouse batch quantities unlock only after partner
                sign-in.
              </span>
            </div>
            <div className="pf-btn-group pub-card-bottom">
              <Link href="/for-retailers" className="pf-btn pf-btn--primary">
                For Pharmacies
              </Link>
              <Link href="/for-distributors" className="pf-btn pf-btn--secondary">
                For Distributors
              </Link>
            </div>
          </aside>
        </section>

        {/* Network Scale & Operational Metrics */}
        <section className="pf-stack-md" aria-labelledby="scale-heading">
          <div className="pf-split-row">
            <div>
              <h2 id="scale-heading" style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}>
                Network Scale &amp; Distribution Footprint
              </h2>
              <p
                style={{
                  margin: "4px 0 0",
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                }}
              >
                Verified infrastructure serving retail chemists, nursing homes, and hospital
                pharmacies across Eastern India.
              </p>
            </div>
            <Link href="/track" className="pf-btn pf-btn--ghost pf-btn--sm">
              Delivery &amp; Cold-Chain →
            </Link>
          </div>
          <div className="pub-grid-4">
            <article className="pf-stat-card pf-stat-card--accent-emerald">
              <div className="pf-stat-card__top">
                <span className="pf-badge pf-badge--success">Verified Buyers</span>
                <span className="pf-stat-card__icon" aria-hidden="true">
                  <ShieldCheck size={16} className="pf-icon" aria-hidden="true" />
                </span>
              </div>
              <div className="pf-stat-card__value tabular-nums">1,240+</div>
              <p className="pf-stat-card__meta" style={{ fontSize: "var(--text-body-sm)" }}>
                Form 20B/21B licensed retail chemists &amp; hospital pharmacies onboarded.
              </p>
            </article>
            <article className="pf-stat-card pf-stat-card--accent-info">
              <div className="pf-stat-card__top">
                <span className="pf-badge pf-badge--info">Catalogue Depth</span>
                <span className="pf-stat-card__icon pf-stat-card__icon--info" aria-hidden="true">
                  <Package size={16} className="pf-icon" aria-hidden="true" />
                </span>
              </div>
              <div className="pf-stat-card__value tabular-nums">18,500+</div>
              <p className="pf-stat-card__meta" style={{ fontSize: "var(--text-body-sm)" }}>
                Active SKUs across 45+ therapeutic categories and 120+ pharma brands.
              </p>
            </article>
            <article className="pf-stat-card pf-stat-card--accent-neutral">
              <div className="pf-stat-card__top">
                <span className="pf-badge pf-badge--neutral">FEFO Accuracy</span>
                <span className="pf-stat-card__icon pf-stat-card__icon--neutral" aria-hidden="true">
                  <ScanBarcode size={16} className="pf-icon" aria-hidden="true" />
                </span>
              </div>
              <div className="pf-stat-card__value tabular-nums">99.4%</div>
              <p className="pf-stat-card__meta" style={{ fontSize: "var(--text-body-sm)" }}>
                Barcode-verified batch picking with 90-day expiry quarantine controls.
              </p>
            </article>
            <article className="pf-stat-card pf-stat-card--accent-warning">
              <div className="pf-stat-card__top">
                <span className="pf-badge pf-badge--warning">Cold-Chain</span>
                <span className="pf-stat-card__icon pf-stat-card__icon--warning" aria-hidden="true">
                  <Snowflake size={16} className="pf-icon" aria-hidden="true" />
                </span>
              </div>
              <div className="pf-stat-card__value tabular-nums">2°C–8°C</div>
              <p className="pf-stat-card__meta" style={{ fontSize: "var(--text-body-sm)" }}>
                Validated insulated boxes with IoT temperature logging to doorstep POD.
              </p>
            </article>
          </div>
        </section>

        {/* Regional Warehouse Hubs */}
        <section className="pf-stack-md" aria-labelledby="hubs-heading">
          <div className="pf-split-row">
            <div>
              <h2 id="hubs-heading" style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}>
                Regional Distribution Hubs
              </h2>
              <p
                style={{
                  margin: "4px 0 0",
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                }}
              >
                Strategically located fulfilment centres enabling same-day and next-day pharmacy
                replenishment.
              </p>
            </div>
            <Link href="/shipping-policy" className="pf-btn pf-btn--secondary pf-btn--sm">
              View Shipping SLAs
            </Link>
          </div>
          <div className="pub-grid-3">
            <article className="pub-card pf-stack-sm">
              <div className="pf-split-row">
                <h3 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                  Kolkata Central Hub
                </h3>
                <span className="pf-badge pf-badge--success">Primary Hub</span>
              </div>
              <p
                style={{
                  margin: 0,
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                42,000 sq. ft. GDP-aligned facility serving Kolkata Metro, Salt Lake, and South 24
                Parganas with twice-daily dispatch vans.
              </p>
              <div className="pub-kv">
                <div className="pub-kv-row">
                  <span className="pub-kv-key">Dispatch Cutoff</span>
                  <span className="pub-kv-val tabular-nums">1:00 PM &amp; 7:00 PM</span>
                </div>
                <div className="pub-kv-row">
                  <span className="pub-kv-key">Cold-Room Bays</span>
                  <span className="pub-kv-val">4 Active Zones</span>
                </div>
              </div>
            </article>

            <article className="pub-card pf-stack-sm">
              <div className="pf-split-row">
                <h3 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                  Howrah &amp; Hooghly Hub
                </h3>
                <span className="pf-badge pf-badge--info">Regional Hub</span>
              </div>
              <p
                style={{
                  margin: 0,
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                High-throughput cross-docking hub covering Howrah, Hooghly, Burdwan, and Midnapore
                district pharmacy clusters.
              </p>
              <div className="pub-kv">
                <div className="pub-kv-row">
                  <span className="pub-kv-key">Dispatch Cutoff</span>
                  <span className="pub-kv-val tabular-nums">4:00 PM Daily</span>
                </div>
                <div className="pub-kv-row">
                  <span className="pub-kv-key">Delivery SLA</span>
                  <span className="pub-kv-val">Next-Day Morning</span>
                </div>
              </div>
            </article>

            <article className="pub-card pf-stack-sm">
              <div className="pf-split-row">
                <h3 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                  Siliguri North Bengal Hub
                </h3>
                <span className="pf-badge pf-badge--info">Regional Hub</span>
              </div>
              <p
                style={{
                  margin: 0,
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                Dedicated North Bengal &amp; Sikkim corridor hub supporting hill-route cold-chain
                transit and institutional hospital supply.
              </p>
              <div className="pub-kv">
                <div className="pub-kv-row">
                  <span className="pub-kv-key">Dispatch Cutoff</span>
                  <span className="pub-kv-val tabular-nums">3:30 PM Daily</span>
                </div>
                <div className="pub-kv-row">
                  <span className="pub-kv-key">Delivery SLA</span>
                  <span className="pub-kv-val">24–36 Hours</span>
                </div>
              </div>
            </article>
          </div>
        </section>

        {/* Connected Public Pages Directory */}
        <section className="pub-card pf-stack-md" style={{ padding: "var(--space-6)" }} aria-labelledby="explore-more-heading">
          <div className="pf-split-row">
            <div>
              <h2
                id="explore-more-heading"
                style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}
              >
                Explore Pharmacy Fantasy
              </h2>
              <p
                style={{
                  margin: "4px 0 0",
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                }}
              >
                Jump directly to our public catalogue, partner workflows, or compliance policies.
              </p>
            </div>
          </div>
          <div className="pub-grid-4">
            <Link href="/how-it-works" className="pf-resource-card">
              <div className="pf-resource-card__header">
                <span className="pf-resource-card__icon" aria-hidden="true">
                  <Workflow size={18} className="pf-icon" aria-hidden="true" />
                </span>
                <span className="pf-badge pf-badge--neutral">4-Stage Flow</span>
              </div>
              <div className="pf-resource-card__body">
                <h3 className="pf-resource-card__title">How It Works</h3>
                <p className="pf-resource-card__desc">4-stage KYC to doorstep POD workflow</p>
              </div>
              <div className="pf-resource-card__footer">
                <span className="pf-resource-card__meta">Onboarding</span>
                <span className="pf-resource-card__cta">View Workflow →</span>
              </div>
            </Link>

            <Link href="/catalogue" className="pf-resource-card">
              <div className="pf-resource-card__header">
                <span
                  className="pf-resource-card__icon pf-resource-card__icon--success"
                  aria-hidden="true"
                >
                  <Pill size={18} className="pf-icon" aria-hidden="true" />
                </span>
                <span className="pf-badge pf-badge--success">18,500+ SKUs</span>
              </div>
              <div className="pf-resource-card__body">
                <h3 className="pf-resource-card__title">Products Catalogue</h3>
                <p className="pf-resource-card__desc">Browse SKUs, HSN codes &amp; storage specs</p>
              </div>
              <div className="pf-resource-card__footer">
                <span className="pf-resource-card__meta">Public Index</span>
                <span className="pf-resource-card__cta">Browse SKUs →</span>
              </div>
            </Link>

            <Link href="/manufacturers" className="pf-resource-card">
              <div className="pf-resource-card__header">
                <span
                  className="pf-resource-card__icon pf-resource-card__icon--info"
                  aria-hidden="true"
                >
                  <Factory size={18} className="pf-icon" aria-hidden="true" />
                </span>
                <span className="pf-badge pf-badge--info">120+ OEMs</span>
              </div>
              <div className="pf-resource-card__body">
                <h3 className="pf-resource-card__title">Manufacturers</h3>
                <p className="pf-resource-card__desc">Authorized Indian &amp; global pharma OEMs</p>
              </div>
              <div className="pf-resource-card__footer">
                <span className="pf-resource-card__meta">Verified Brands</span>
                <span className="pf-resource-card__cta">View OEMs →</span>
              </div>
            </Link>

            <Link href="/faq" className="pf-resource-card">
              <div className="pf-resource-card__header">
                <span className="pf-resource-card__icon" aria-hidden="true">
                  <HelpCircle size={18} className="pf-icon" aria-hidden="true" />
                </span>
                <span className="pf-badge pf-badge--neutral">Self-Service</span>
              </div>
              <div className="pf-resource-card__body">
                <h3 className="pf-resource-card__title">Partner FAQ</h3>
                <p className="pf-resource-card__desc">Licensing, GST billing &amp; credit answers</p>
              </div>
              <div className="pf-resource-card__footer">
                <span className="pf-resource-card__meta">KYC &amp; GST</span>
                <span className="pf-resource-card__cta">Read FAQ →</span>
              </div>
            </Link>
          </div>
        </section>

        {/* CTA Strip */}
        <section className="pub-cta-strip" aria-label="Onboarding call to action">
          <div className="pf-stack-xs">
            <h2 style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}>
              Ready to streamline your pharmacy procurement?
            </h2>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              Submit your Drug License &amp; GSTIN once or explore our public product directory.
            </p>
          </div>
          <div className="pf-btn-group">
            <Link href="/register" className="pf-btn pf-btn--primary">
              Register Your Pharmacy
            </Link>
            <Link href="/partner-enquiry" className="pf-btn pf-btn--secondary">
              Become a Partner
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

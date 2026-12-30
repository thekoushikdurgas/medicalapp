"use client";

import { useState } from "react";
import Link from "next/link";
import { CalendarClock, Clock, PackageX, ReceiptIndianRupee, RotateCcw, ThermometerSnowflake } from "lucide-react";
import { PublicShell } from "../../components/PublicShell";

const REFUND_CLAUSES = [
  {
    num: "01",
    title: "Eligible Returns & GST Credit Notes",
    text: "Transit-damaged cartons, batch mismatches, or near-expiry returns within manufacturer return windows are settled via GST Credit Notes against your pharmacy ledger.",
    variant: undefined,
  },
  {
    num: "02",
    title: "Doorstep Inspection & Shortage Reporting",
    text: "Chemists must inspect outer shipper seals and carton counts at handover; visible carton tampering or short-supply discrepancies must be recorded on the Proof of Delivery.",
    variant: undefined,
  },
  {
    num: "03",
    title: "24-Hour Damage & Batch Mismatch Window",
    text: "Concealed transit damage, wrong strength, or batch-number mismatches against the GST invoice must be logged in the partner Help Centre within 24 hours of delivery.",
    variant: undefined,
  },
  {
    num: "04",
    title: "Cold-Chain Non-Returnable Items",
    text: "Temperature-controlled 2°C–8°C biologics, insulins, and vaccines cannot be returned once accepted with signed Proof of Delivery unless reported at doorstep inspection.",
    variant: "warning" as const,
  },
  {
    num: "05",
    title: "Original Packaging & Tamper-Evident Seals",
    text: "Returned ambient stock must remain in unopened, original manufacturer strips, cartons, or shipper packs with intact barcodes, batch prints, and MRP markings.",
    variant: undefined,
  },
  {
    num: "06",
    title: "Near-Expiry Return Eligibility",
    text: "Near-expiry or expired stock returns are accepted only for eligible SKUs falling within the respective pharmaceutical manufacturer’s active credit-note policy window.",
    variant: undefined,
  },
  {
    num: "07",
    title: "Manufacturer Recall & Quality Withdrawals",
    text: "Batches recalled by CDSCO, state drug controllers, or the manufacturer qualify for priority reverse pickup and full GST Credit Note settlement regardless of order age.",
    variant: undefined,
  },
  {
    num: "08",
    title: "Non-Returnable & Restricted Categories",
    text: "Opened strips, partially consumed packs, loose vials, surgical disposables with broken sterile seals, and custom-procured specialty orders are non-returnable.",
    variant: undefined,
  },
  {
    num: "09",
    title: "Reverse Pickup & Warehouse QC Verification",
    text: "Approved return requests are scheduled for reverse pickup by the delivery fleet; final credit-note issuance is subject to warehouse physical and batch-level QC verification.",
    variant: undefined,
  },
  {
    num: "10",
    title: "GST Credit Note & Ledger Adjustment",
    text: "Verified returns are settled via compliant GST Credit Notes (Section 34, CGST Act) credited directly to your Pharmacy Fantasy ledger rather than cash refunds.",
    variant: undefined,
  },
  {
    num: "11",
    title: "Claim Evidence & Invoice Documentation",
    text: "Every claim submission must include the GST tax invoice number, affected batch code, quantity, and clear photographs of the outer shipper and inner strip or vial label.",
    variant: undefined,
  },
] as const;

export default function RefundPolicyPage() {
  const [activeTab, setActiveTab] = useState<"elig" | "cold">("elig");

  return (
    <PublicShell>
      <section className="pub-page-header" aria-labelledby="page-title">
        <div className="pub-page-header-inner">
          <div>
            <nav aria-label="Breadcrumb" className="pub-breadcrumb">
              <Link href="/">Home</Link>
              <span aria-hidden="true">/</span>
              <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Refund &amp; Return Policy</span>
            </nav>
            <h1 id="page-title" className="pub-page-title">
              Refund &amp; Return Policy
            </h1>
            <p className="pub-page-lead">
              Eligibility rules for transit-damaged cartons, batch discrepancies, and GST Credit Note settlements.
            </p>
          </div>
          <span className="pf-badge pf-badge--neutral tabular-nums">Updated Dec 2026</span>
        </div>
      </section>

      <div className="pub-main pf-section-stack-lg" style={{ maxWidth: "920px" }}>
        <section className="pub-grid-4" aria-label="Return and Credit Note SLAs">
          <div className="pf-stat-card pf-stat-card--accent-info">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--info">Claim Window</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--info" aria-hidden="true">
                <Clock className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              24 Hours
            </div>
            <p className="pf-stat-card__meta">Transit damage &amp; batch mismatch</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--success">Settlement</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <ReceiptIndianRupee className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              48 Hours
            </div>
            <p className="pf-stat-card__meta">GST Credit Note post warehouse QC</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-warning">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--warning">Cold-Chain</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--warning" aria-hidden="true">
                <ThermometerSnowflake className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              Doorstep POD
            </div>
            <p className="pf-stat-card__meta">Inspect 2°C–8°C packs at handover</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge-emerald">CDSCO Recall</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <RotateCcw className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              100% Priority
            </div>
            <p className="pf-stat-card__meta">Reverse pickup &amp; full credit note</p>
          </div>
        </section>

        <article className="pub-card pf-clause-card" aria-label="Refund and Return Policy clauses">
          <div className="pf-clause-card__head">
            <div className="pf-clause-card__lead">
              <span className="pf-clause-card__icon" aria-hidden="true">
                <RotateCcw className="pf-icon" size={18} strokeWidth={1.75} />
              </span>
              <div>
                <h2 className="pf-clause-card__title">Returns, Recalls &amp; GST Credit Notes</h2>
                <p className="pf-clause-card__sub">
                  Doorstep inspection, 24-hour claim window, and Section 34 credit notes
                </p>
              </div>
            </div>
            <span className="pf-badge pf-badge--neutral tabular-nums">12 Clauses</span>
          </div>

          <div className="pf-clause-list">
            {REFUND_CLAUSES.map((clause) => (
              <section
                key={clause.num}
                className={clause.variant === "warning" ? "pf-clause pf-clause--warning" : "pf-clause"}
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
                <h3 className="pf-clause__title">Claim Escalation &amp; Related Policies</h3>
                <p className="pf-clause__text">
                  Disputed return assessments may be escalated to Operations Admin via the Partner Help Centre. Please
                  also review our <Link href="/terms">Terms &amp; Conditions</Link> and{" "}
                  <Link href="/shipping-policy">Shipping &amp; Cold-Chain Policy</Link>.
                </p>
              </div>
            </section>
          </div>
        </article>

        <section className="pub-kit-section" aria-label="Return & Credit Note Matrix">
          <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Return categories">
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "elig" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "elig"}
              aria-controls="p21-tab-elig"
              id="p21-btn-elig"
              onClick={() => setActiveTab("elig")}
            >
              <span>Eligible Claims</span>
              <span className="pf-tabs__count">2</span>
            </button>
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "cold" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "cold"}
              aria-controls="p21-tab-cold"
              id="p21-btn-cold"
              onClick={() => setActiveTab("cold")}
            >
              <span>Cold-Chain Exceptions</span>
              <span className="pf-tabs__count">1</span>
            </button>
          </div>

          <div className="pf-tab-panels">
            <div
              id="p21-tab-elig"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="p21-btn-elig"
              hidden={activeTab !== "elig"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <PackageX className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Transit Damage &amp; Batch Mismatch</div>
                      <div className="pf-item-group__meta">
                        Report within 24 hours of POD with invoice &amp; carton photo for GST Credit Note.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--success">Credit Note</span>
                  </div>
                </div>

                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <CalendarClock className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Near-Expiry Manufacturer Window</div>
                      <div className="pf-item-group__meta">
                        Eligible SKUs within manufacturer policy are reconciled in your pharmacy ledger.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--info">Ledger Sync</span>
                  </div>
                </div>
              </div>
            </div>

            <div
              id="p21-tab-cold"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="p21-btn-cold"
              hidden={activeTab !== "cold"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <ThermometerSnowflake className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">2°C–8°C Doorstep Inspection</div>
                      <div className="pf-item-group__meta">
                        Cold-chain insulins and biologics must be inspected at delivery before signing POD.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--warning">Doorstep Only</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="pub-cta-strip" aria-label="Delivery and support links">
          <div className="pf-stack-xs">
            <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 600, color: "var(--text-primary)" }}>
              Need help with a return claim?
            </h2>
            <p style={{ fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
              Contact our support desk with your invoice and Proof of Delivery reference.
            </p>
          </div>
          <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Support and shipping links">
            <Link href="/shipping-policy" className="pf-btn pf-btn--secondary">
              Shipping Policy
            </Link>
            <Link href="/support" className="pf-btn pf-btn--primary">
              Public Support
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

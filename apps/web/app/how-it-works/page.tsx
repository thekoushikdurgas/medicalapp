import Link from "next/link";
import {
  CheckCircle2,
  FileCheck2,
  Layers,
  ScanBarcode,
  Truck,
  Workflow,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";

const STEPS = [
  {
    num: "STEP 01",
    title: "KYC & Drug Licence Gate",
    body: "Retail chemists upload Form 20B / 21B, GSTIN, and store address. Our compliance desk verifies licences within 4 business hours before unlocking trade PTR and live batch stock.",
    Icon: FileCheck2,
  },
  {
    num: "STEP 02",
    title: "FEFO Batch Allocation",
    body: "First-Expired, First-Out rules automatically reserve the earliest compliant batch (>90 days remaining shelf life), locking HSN codes, MRP, and PTR onto the order.",
    Icon: Layers,
  },
  {
    num: "STEP 03",
    title: "Barcode Pick & Cold-Chain",
    body: "Warehouse pickers scan GTIN-14 and batch barcodes to prevent mix-ups. Schedule H1 and 2–8°C biologics move into insulated totes with calibrated temperature logs.",
    Icon: ScanBarcode,
  },
  {
    num: "STEP 04",
    title: "OTP POD & UTR Settlement",
    body: "Riders capture recipient OTP and photo Proof of Delivery at the pharmacy counter. Invoices settle via NEFT, RTGS, or UPI with automated UTR reconciliation.",
    Icon: Truck,
  },
];

const FEFO_BATCHES = [
  {
    batch: "B-2511",
    expiry: "Feb 2027",
    shelfLife: "58 days",
    status: "Quarantined (< 90d)",
    badgeClass: "pf-badge--danger",
  },
  {
    batch: "B-2604",
    expiry: "May 2027",
    shelfLife: "148 days",
    status: "Allocated First (FEFO)",
    badgeClass: "pf-badge--success",
  },
  {
    batch: "B-2609",
    expiry: "Oct 2027",
    shelfLife: "301 days",
    status: "Reserve Stock",
    badgeClass: "pf-badge--neutral",
  },
];

const SAFEGUARDS = [
  {
    title: "GSTIN & HSN Precision:",
    desc: "Auto-generated e-Invoices with batch-wise HSN, CGST/SGST split, and instant credit notes for approved returns.",
  },
  {
    title: "Near-Expiry Protection:",
    desc: "Batches under 90 days are automatically blocked from standard retail dispatch and routed to return workflows.",
  },
  {
    title: "Flexible Credit & UTR Tracking:",
    desc: "Approved chemists receive 14-day or 21-day credit limits with real-time NEFT/UPI UTR matching.",
  },
];

export default function HowItWorksPage() {
  return (
    <PublicShell>
      <div className="pf-section-stack-lg">
        {/* Hero */}
        <section className="pf-pub-hero" aria-labelledby="hiw-title">
          <div className="pf-pub-hero__content">
            <span className="pf-badge pf-badge--info">
              <Workflow size={14} className="pf-icon" aria-hidden="true" />
              <span>CDSCO &amp; WB Drug Control Compliant · End-to-End FEFO</span>
            </span>
            <h1 id="hiw-title" className="pf-pub-hero__title">
              How Pharmacy Fantasy Distribution Works
            </h1>
            <p className="pf-pub-hero__copy">
              From Form 20B/21B Drug Licence verification to automated FEFO batch allocation, 2–8°C
              cold-chain dispatch, and GST-compliant UTR settlement across West Bengal.
            </p>
            <div className="pf-pub-hero__actions">
              <Link href="/register" className="pf-btn pf-btn--primary">
                Register Your Pharmacy
              </Link>
              <Link href="/login" className="pf-btn pf-btn--secondary">
                Partner Login
              </Link>
            </div>
          </div>

          <aside className="pf-card" aria-label="Operational SLA metrics">
            <div className="pf-card__header">
              <h2 className="pf-card__title">Operational SLAs</h2>
              <span className="pf-badge pf-badge--success">Live Hubs</span>
            </div>
            <div className="pf-card__body">
              <div className="pub-grid-2">
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">4 hrs</div>
                  <div className="pf-dash-card__label">Avg. KYC &amp; Licence Approval</div>
                </div>
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">&gt; 90d</div>
                  <div className="pf-dash-card__label">Minimum Dispatch Shelf-Life</div>
                </div>
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">2–8°C</div>
                  <div className="pf-dash-card__label">Monitored Cold-Chain Totes</div>
                </div>
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value">Same-Day</div>
                  <div className="pf-dash-card__label">Kolkata &amp; Howrah Dispatch</div>
                </div>
              </div>
            </div>
          </aside>
        </section>

        {/* Four-Stage Fulfilment Pipeline */}
        <section className="pf-stack-md" aria-labelledby="steps-heading">
          <div className="pf-pub-section__head">
            <div>
              <h2 id="steps-heading" className="pf-pub-section__title">
                Four-Stage Fulfilment Pipeline
              </h2>
              <p className="pf-pub-section__lead">
                Every order passes through automated compliance, batch-level FEFO picking, and
                OTP-verified delivery.
              </p>
            </div>
          </div>

          <div className="pub-grid-4">
            {STEPS.map(({ num, title, body, Icon }) => (
              <article key={num} className="pf-card pf-dash-card">
                <div className="pf-split-row">
                  <span className="pf-badge pf-badge--neutral pf-font-mono">{num}</span>
                  <Icon size={20} className="pf-icon" aria-hidden="true" />
                </div>
                <h3 className="pf-card__title" style={{ marginTop: "var(--space-2)" }}>
                  {title}
                </h3>
                <p className="pf-item-group__meta">{body}</p>
              </article>
            ))}
          </div>
        </section>

        {/* FEFO Batch Table & Compliance Safeguards */}
        <section className="pub-grid-2" aria-labelledby="fefo-heading">
          <article className="pf-card">
            <div className="pf-card__header">
              <div>
                <h2 id="fefo-heading" className="pf-card__title">
                  Live FEFO Batch Selection Example
                </h2>
                <p className="pf-item-group__meta">
                  How our Kolkata Central Hub allocates batches for{" "}
                  <strong>Augmentin 625 Duo (10s Strip)</strong>.
                </p>
              </div>
            </div>
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead>
                  <tr>
                    <th className="pf-table__th" scope="col">
                      Batch No.
                    </th>
                    <th className="pf-table__th" scope="col">
                      Expiry
                    </th>
                    <th className="pf-table__th" scope="col">
                      Shelf Life
                    </th>
                    <th className="pf-table__th" scope="col">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {FEFO_BATCHES.map((row) => (
                    <tr key={row.batch} className="pf-table__row">
                      <td className="pf-table__td">
                        <span className="pf-font-mono">{row.batch}</span>
                      </td>
                      <td className="pf-table__td tabular-nums">{row.expiry}</td>
                      <td className="pf-table__td tabular-nums">{row.shelfLife}</td>
                      <td className="pf-table__td">
                        <span className={`pf-badge ${row.badgeClass}`}>{row.status}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </article>

          <article className="pf-card">
            <div className="pf-card__header">
              <div>
                <h2 className="pf-card__title">Compliance &amp; Credit Safeguards</h2>
                <p className="pf-item-group__meta">
                  Built for licensed pharmacies and wholesale hubs across West Bengal.
                </p>
              </div>
            </div>
            <div className="pf-card__body">
              <div className="pf-item-group">
                {SAFEGUARDS.map((item) => (
                  <div key={item.title} className="pf-item-group__item">
                    <div className="pf-item-group__lead">
                      <span className="pf-item-group__media">
                        <CheckCircle2 size={18} className="pf-icon" aria-hidden="true" />
                      </span>
                      <div className="pf-item-group__body">
                        <span className="pf-item-group__title">{item.title}</span>
                        <p className="pf-item-group__meta">{item.desc}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </article>
        </section>

        {/* Bottom CTA */}
        <section className="pub-cta-strip" aria-label="Get started">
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
              Complete your Form 20B/21B onboarding in under 5 minutes and access live hub
              inventory.
            </p>
          </div>
          <div className="pf-btn-group">
            <Link href="/register" className="pf-btn pf-btn--primary">
              Register Pharmacy
            </Link>
            <Link href="/catalogue" className="pf-btn pf-btn--secondary">
              Browse Catalogue
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

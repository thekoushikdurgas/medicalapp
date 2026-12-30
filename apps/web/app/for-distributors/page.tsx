import Link from "next/link";
import {
  BarChart3,
  Building2,
  FileBadge2,
  FileSpreadsheet,
  Landmark,
  ReceiptIndianRupee,
  RefreshCw,
  ShieldCheck,
  Table2,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";

const CAPABILITIES = [
  {
    title: "CSV / Excel Purchase Import",
    body: "Upload supplier invoices, HSN codes, and batch expiry sheets in seconds with automated GST and PTR validation.",
    Icon: FileSpreadsheet,
  },
  {
    title: "FEFO Stock Rotation",
    body: "Automated First-Expired, First-Out picking protects your stock from dead-inventory and near-expiry write-offs.",
    Icon: RefreshCw,
  },
  {
    title: "District Demand Signals",
    body: "Monitor reorder velocity, stockout alerts, and therapeutic category demand across 23 West Bengal districts.",
    Icon: BarChart3,
  },
  {
    title: "Zero Retailer Credit Risk",
    body: "Pharmacy Fantasy underwrites chemist credit limits and settles approved supplier invoices on predictable T+3 cycles.",
    Icon: ShieldCheck,
  },
];

const HUBS = [
  {
    name: "Kolkata Central Hub",
    coverage: "Kolkata, North & South 24 Parganas",
    storage: "Ambient + 2–8°C",
    status: "Accepting Stock",
    badgeClass: "pf-badge--success",
  },
  {
    name: "Howrah Logistics Park",
    coverage: "Howrah, Hooghly, Purba Medinipur",
    storage: "Ambient + 2–8°C",
    status: "Accepting Stock",
    badgeClass: "pf-badge--success",
  },
  {
    name: "Siliguri North Hub",
    coverage: "Darjeeling, Jalpaiguri, Cooch Behar",
    storage: "Ambient + 2–8°C",
    status: "Accepting Stock",
    badgeClass: "pf-badge--success",
  },
  {
    name: "Durgapur Industrial Hub",
    coverage: "Paschim Bardhaman, Bankura, Purulia",
    storage: "Ambient",
    status: "Expanding Q1",
    badgeClass: "pf-badge--info",
  },
];

const REQUIREMENTS = [
  {
    title: "Form 20B / 21B Wholesale Drug Licence",
    sub: "Active wholesale licence and Schedule C/C1/X endorsements if applicable.",
    Icon: FileBadge2,
  },
  {
    title: "GSTIN & Manufacturer Authorization",
    sub: "Valid GST registration and C&F / authorized stockist appointment letter.",
    Icon: ReceiptIndianRupee,
  },
  {
    title: "Batch-Level Invoice & ASN Feed",
    sub: "Invoices must include batch number, expiry date, HSN, MRP, and PTR.",
    Icon: Table2,
  },
  {
    title: "NEFT / RTGS Settlement Account",
    sub: "Verified corporate bank account for automated T+3 payout reconciliation.",
    Icon: Landmark,
  },
];

export default function ForDistributorsPage() {
  return (
    <PublicShell>
      <div className="pf-section-stack-lg">
        {/* Hero */}
        <section className="pf-pub-hero" aria-labelledby="fd-title">
          <div className="pf-pub-hero__content">
            <span className="pf-badge pf-badge--info">
              <Building2 size={14} className="pf-icon" aria-hidden="true" />
              <span>For C&amp;F Agents, Stockists &amp; Pharmaceutical Manufacturers</span>
            </span>
            <h1 id="fd-title" className="pf-pub-hero__title">
              Expand Distribution Reach Across West Bengal With Zero Credit Risk
            </h1>
            <p className="pf-pub-hero__copy">
              Plug your inventory into 4 regional hubs and 1,840+ KYC-verified retail pharmacies
              with automated batch GRN, FEFO liquidation, and predictable T+3 bank settlement.
            </p>
            <div className="pf-pub-hero__actions">
              <Link href="/partner-enquiry" className="pf-btn pf-btn--primary">
                Apply for Partnership
              </Link>
              <Link href="/how-it-works" className="pf-btn pf-btn--secondary">
                See Fulfilment Workflow
              </Link>
            </div>
          </div>

          <aside className="pf-card" aria-label="Distributor network metrics">
            <div className="pf-card__header">
              <h2 className="pf-card__title">Supplier Network</h2>
              <span className="pf-badge pf-badge--success">T+3 Settlement</span>
            </div>
            <div className="pf-card__body">
              <div className="pub-grid-2">
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">4 Hubs</div>
                  <div className="pf-dash-card__label">Kolkata, Howrah, Siliguri, Durgapur</div>
                </div>
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">1,840+</div>
                  <div className="pf-dash-card__label">Verified Retail Buyers</div>
                </div>
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">T+3</div>
                  <div className="pf-dash-card__label">Guaranteed Bank Settlement</div>
                </div>
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">100%</div>
                  <div className="pf-dash-card__label">Batch &amp; HSN Tracked GRN</div>
                </div>
              </div>
            </div>
          </aside>
        </section>

        {/* Capabilities */}
        <section className="pf-stack-md" aria-labelledby="cap-heading">
          <div className="pf-pub-section__head">
            <div>
              <h2 id="cap-heading" className="pf-pub-section__title">
                Built for Modern Pharmaceutical Supply Chains
              </h2>
              <p className="pf-pub-section__lead">
                Streamlined inwarding, batch-accurate inventory rotation, and district-level demand
                visibility.
              </p>
            </div>
          </div>

          <div className="pub-grid-4">
            {CAPABILITIES.map(({ title, body, Icon }) => (
              <article key={title} className="pf-card pf-dash-card">
                <span className="pub-role-icon" aria-hidden="true">
                  <Icon size={20} className="pf-icon" aria-hidden="true" />
                </span>
                <h3 className="pf-card__title" style={{ marginTop: "var(--space-2)" }}>
                  {title}
                </h3>
                <p className="pf-item-group__meta">{body}</p>
              </article>
            ))}
          </div>
        </section>

        {/* Active Regional Hub Network & Supplier Onboarding Requirements */}
        <section className="pub-grid-2" aria-labelledby="hubs-heading">
          <article className="pf-card">
            <div className="pf-card__header">
              <div>
                <h2 id="hubs-heading" className="pf-card__title">
                  Active Regional Hub Network
                </h2>
                <p className="pf-item-group__meta">
                  Direct inwarding docks with ambient and validated 2–8°C cold-chain storage.
                </p>
              </div>
            </div>
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead>
                  <tr>
                    <th className="pf-table__th" scope="col">
                      Hub Name
                    </th>
                    <th className="pf-table__th" scope="col">
                      Coverage
                    </th>
                    <th className="pf-table__th" scope="col">
                      Storage
                    </th>
                    <th className="pf-table__th" scope="col">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {HUBS.map((hub) => (
                    <tr key={hub.name} className="pf-table__row">
                      <td className="pf-table__td">
                        <strong>{hub.name}</strong>
                      </td>
                      <td className="pf-table__td">{hub.coverage}</td>
                      <td className="pf-table__td tabular-nums">{hub.storage}</td>
                      <td className="pf-table__td">
                        <span className={`pf-badge ${hub.badgeClass}`}>{hub.status}</span>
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
                <h2 className="pf-card__title">Supplier Onboarding Requirements</h2>
                <p className="pf-item-group__meta">
                  Standard compliance checks before your first inward purchase order.
                </p>
              </div>
            </div>
            <div className="pf-card__body">
              <div className="pf-item-group">
                {REQUIREMENTS.map(({ title, sub, Icon }) => (
                  <div key={title} className="pf-item-group__item">
                    <div className="pf-item-group__lead">
                      <span className="pf-item-group__media">
                        <Icon size={18} className="pf-icon" aria-hidden="true" />
                      </span>
                      <div className="pf-item-group__body">
                        <span className="pf-item-group__title">{title}</span>
                        <span className="pf-item-group__meta">{sub}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </article>
        </section>

        {/* Bottom CTA */}
        <section className="pub-cta-strip" aria-label="Distributor partnership call to action">
          <div className="pf-stack-xs">
            <h2 style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}>
              Ready to distribute across West Bengal?
            </h2>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              Submit your partnership enquiry and our procurement team will respond within 1
              business day.
            </p>
          </div>
          <div className="pf-btn-group">
            <Link href="/partner-enquiry" className="pf-btn pf-btn--primary">
              Become a Partner
            </Link>
            <Link href="/support" className="pf-btn pf-btn--secondary">
              Contact Supply Team
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

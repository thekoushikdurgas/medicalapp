import Link from "next/link";
import {
  CalendarCheck2,
  FileBadge2,
  Landmark,
  Percent,
  ReceiptIndianRupee,
  RefreshCw,
  Store,
  UserCheck,
  Wallet,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";

const BENEFITS = [
  {
    title: "Transparent Trade PTR",
    body: "See live PTR, bonus strip schemes, and slab discounts upfront before placing your order—no hidden billing surprises.",
    Icon: Percent,
  },
  {
    title: "14–21 Day Credit Line",
    body: "Unlock revolving credit limits up to ₹5,00,000 after KYC approval, with instant NEFT/RTGS/UPI UTR reconciliation.",
    Icon: Wallet,
  },
  {
    title: "FEFO >90-Day Guarantee",
    body: "Every batch shipped carries more than 90 days of shelf life, backed by automated expiry return credit notes.",
    Icon: CalendarCheck2,
  },
  {
    title: "1-Tap Reorder PWA",
    body: "Empower your counter team to reorder favourites, track rider OTP delivery, and download GST challans from any phone.",
    Icon: RefreshCw,
  },
];

const KYC_DOCS = [
  {
    title: "Form 20B & Form 21B Drug Licence",
    sub: "Valid retail or hospital pharmacy licence issued by WB Drug Control.",
    Icon: FileBadge2,
  },
  {
    title: "GSTIN Registration Certificate",
    sub: "Required for B2B tax invoices, HSN summaries, and input tax credit.",
    Icon: ReceiptIndianRupee,
  },
  {
    title: "Registered Pharmacist & Shop Photo",
    sub: "Storefront signage with licence display and pharmacist ID.",
    Icon: UserCheck,
  },
  {
    title: "Cancelled Cheque / Bank Mandate",
    sub: "Needed only if applying for 14-day or 21-day credit limits.",
    Icon: Landmark,
  },
];

const CREDIT_TIERS = [
  {
    tier: "Starter",
    limit: "₹0 (Prepaid / COD)",
    tenure: "Instant",
    eligibility: "Form 20B/21B Verified",
    badgeClass: "pf-badge--neutral",
  },
  {
    tier: "Standard Credit",
    limit: "Up to ₹1,50,000",
    tenure: "14 Days",
    eligibility: "4+ Settled Orders",
    badgeClass: "pf-badge--info",
  },
  {
    tier: "Priority Credit",
    limit: "Up to ₹5,00,000",
    tenure: "21 Days",
    eligibility: "90d+ Clean UTR Track",
    badgeClass: "pf-badge--success",
  },
];

export default function ForRetailersPage() {
  return (
    <PublicShell>
      <div className="pf-section-stack-lg">
        {/* Hero */}
        <section className="pf-pub-hero" aria-labelledby="fp-title">
          <div className="pf-pub-hero__content">
            <span className="pf-badge pf-badge--success">
              <Store size={14} className="pf-icon" aria-hidden="true" />
              <span>For Licensed Retail Chemists &amp; Hospital Pharmacies</span>
            </span>
            <h1 id="fp-title" className="pf-pub-hero__title">
              Source Faster, Protect Margins, Unlock 14–21 Day Credit
            </h1>
            <p className="pf-pub-hero__copy">
              Join 1,840+ West Bengal pharmacies ordering 18,000+ verified SKUs with guaranteed FEFO
              shelf-life, GST-ready e-invoicing, and same-day hub dispatch.
            </p>
            <div className="pf-pub-hero__actions">
              <Link href="/register" className="pf-btn pf-btn--primary">
                Register Your Pharmacy
              </Link>
              <Link href="/how-it-works" className="pf-btn pf-btn--secondary">
                See How It Works
              </Link>
            </div>
          </div>

          <aside className="pf-card" aria-label="Chemist network metrics">
            <div className="pf-card__header">
              <h2 className="pf-card__title">Chemist Network</h2>
              <span className="pf-badge pf-badge--info">West Bengal</span>
            </div>
            <div className="pf-card__body">
              <div className="pub-grid-2">
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">1,840+</div>
                  <div className="pf-dash-card__label">Active WB Chemists</div>
                </div>
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">18,000+</div>
                  <div className="pf-dash-card__label">Verified Pharma SKUs</div>
                </div>
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">14–21d</div>
                  <div className="pf-dash-card__label">Approved Credit Terms</div>
                </div>
                <div className="pf-dash-card">
                  <div className="pf-dash-card__value tabular-nums">99.2%</div>
                  <div className="pf-dash-card__label">Same-Day Fill Rate</div>
                </div>
              </div>
            </div>
          </aside>
        </section>

        {/* Benefits */}
        <section className="pf-stack-md" aria-labelledby="benefits-heading">
          <div className="pf-pub-section__head">
            <div>
              <h2 id="benefits-heading" className="pf-pub-section__title">
                Why Retail Pharmacies Switch to Pharmacy Fantasy
              </h2>
              <p className="pf-pub-section__lead">
                Designed for counter-speed ordering, transparent trade margins, and zero-friction
                GST compliance.
              </p>
            </div>
          </div>

          <div className="pub-grid-4">
            {BENEFITS.map(({ title, body, Icon }) => (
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

        {/* KYC Checklist & Credit Tiers */}
        <section className="pub-grid-2" aria-labelledby="kyc-heading">
          <article className="pf-card">
            <div className="pf-card__header">
              <div>
                <h2 id="kyc-heading" className="pf-card__title">
                  KYC Onboarding Checklist
                </h2>
                <p className="pf-item-group__meta">
                  Keep these 4 documents ready to complete verification in under 4 business hours.
                </p>
              </div>
            </div>
            <div className="pf-card__body">
              <div className="pf-item-group">
                {KYC_DOCS.map(({ title, sub, Icon }) => (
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

          <article className="pf-card">
            <div className="pf-card__header">
              <div>
                <h2 className="pf-card__title">Chemist Credit Tiers &amp; Settlement</h2>
                <p className="pf-item-group__meta">
                  Start on Cash/UPI on day one and upgrade to revolving credit as your order history
                  grows.
                </p>
              </div>
            </div>
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead>
                  <tr>
                    <th className="pf-table__th" scope="col">
                      Tier
                    </th>
                    <th className="pf-table__th" scope="col">
                      Credit Limit
                    </th>
                    <th className="pf-table__th" scope="col">
                      Tenure
                    </th>
                    <th className="pf-table__th" scope="col">
                      Eligibility
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {CREDIT_TIERS.map((row) => (
                    <tr key={row.tier} className="pf-table__row">
                      <td className="pf-table__td">
                        <strong>{row.tier}</strong>
                      </td>
                      <td className="pf-table__td">
                        <span className="pf-font-mono tabular-nums">{row.limit}</span>
                      </td>
                      <td className="pf-table__td tabular-nums">{row.tenure}</td>
                      <td className="pf-table__td">
                        <span className={`pf-badge ${row.badgeClass}`}>{row.eligibility}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </article>
        </section>

        {/* Bottom CTA */}
        <section className="pub-cta-strip" aria-label="Pharmacy onboarding call to action">
          <div className="pf-stack-xs">
            <h2 style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}>
              Start your Form 20B/21B verification today
            </h2>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              Unlock live PTR pricing, FEFO batch guarantees, and same-day dispatch from our nearest
              hub.
            </p>
          </div>
          <div className="pf-btn-group">
            <Link href="/register" className="pf-btn pf-btn--primary">
              Register Pharmacy
            </Link>
            <Link href="/partner-enquiry" className="pf-btn pf-btn--secondary">
              Contact Onboarding Desk
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

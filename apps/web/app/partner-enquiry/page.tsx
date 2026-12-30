"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import {
  Building2,
  CheckCircle2,
  ChevronRight,
  FileCheck2,
  Handshake,
  Headphones,
  Mail,
  MapPin,
  Phone,
  Send,
  ShieldCheck,
  Snowflake,
  Store,
  Truck,
  Warehouse,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { submitPartnerEnquiry, type EnquiryType } from "../../lib/public";

const HUBS = [
  {
    icon: Building2,
    title: "Kolkata Sector V HQ",
    desc: "Primary corporate operations, compliance verification, and metro cold-chain dispatch.",
    zone: "Kolkata & Salt Lake",
    metaLabel: "Hours",
    metaValue: "Mon–Sat, 8 AM–9 PM",
  },
  {
    icon: Warehouse,
    title: "Howrah & Hooghly Hub",
    desc: "High-volume ambient and Schedule H wholesale staging for Howrah & South Bengal.",
    zone: "Howrah, Hooghly, Serampore",
    metaLabel: "Cut-Off",
    metaValue: "14:00 IST Same-Day",
  },
  {
    icon: Truck,
    title: "Siliguri & Durgapur Hubs",
    desc: "Regional line-haul nodes serving North Bengal, Asansol, and Durgapur pharmacies.",
    zone: "North Bengal & Industrial Belt",
    metaLabel: "Transit",
    metaValue: "18–48 hrs Line-Haul",
  },
];

export default function PartnerEnquiryPage() {
  const [enquiryType, setEnquiryType] = useState<EnquiryType>("PARTNER");
  const [name, setName] = useState("");
  const [businessName, setBusinessName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [gstin, setGstin] = useState("");
  const [district, setDistrict] = useState("");
  const [dlNumber, setDlNumber] = useState("");
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [submitted, setSubmitted] = useState(false);
  const [activeTrackTab, setActiveTrackTab] = useState<"stockist" | "fleet">("stockist");

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setSubmitted(false);
    if (!name.trim() || !message.trim()) {
      setErrorMessage("Your name and enquiry message are required.");
      return;
    }

    const extraMeta: string[] = [];
    if (gstin.trim()) extraMeta.push(`GSTIN: ${gstin.trim().toUpperCase()}`);
    if (district.trim()) extraMeta.push(`District/Hub: ${district.trim()}`);
    if (dlNumber.trim()) extraMeta.push(`Drug Licence / Permit: ${dlNumber.trim()}`);
    const fullMessage =
      extraMeta.length > 0 ? `${message.trim()}\n\n[${extraMeta.join(" · ")}]` : message.trim();

    setSubmitting(true);
    try {
      const ok = await submitPartnerEnquiry({
        enquiryType,
        name: name.trim(),
        businessName: businessName.trim() || null,
        email: email.trim() || null,
        phone: phone.trim() || null,
        message: fullMessage,
      });
      if (ok) {
        setSubmitted(true);
        setName("");
        setBusinessName("");
        setEmail("");
        setPhone("");
        setGstin("");
        setDistrict("");
        setDlNumber("");
        setMessage("");
      }
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to submit enquiry.");
    } finally {
      setSubmitting(false);
    }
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
                <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Partner &amp; Contact Enquiry</span>
              </nav>
              <h1 id="page-title" className="pub-page-title">
                Partner with Pharmacy Fantasy
              </h1>
              <p className="pub-page-lead">
                We onboard licensed C&amp;F agents, regional pharmaceutical stockists, cold-chain fleet operators, and multi-hub distributors across West Bengal.
              </p>
            </div>
            <span className="pf-badge pf-badge--success">4-Hour Business SLA</span>
          </div>
        </section>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "var(--space-6)", alignItems: "start" }}>
          <section aria-label="Partnership Overview and Desk Contact" className="pf-section-stack">
            <div className="pub-card" style={{ display: "flex", flexDirection: "column", gap: "var(--space-3)" }}>
              <span className="pf-badge pf-badge--success" style={{ alignSelf: "flex-start" }}>
                West Bengal Distribution Network
              </span>
              <h2 style={{ margin: 0, fontSize: "var(--text-h3)", display: "flex", alignItems: "center", gap: "8px" }}>
                <ShieldCheck size={18} style={{ color: "var(--brand-emerald)" }} aria-hidden="true" />
                <span>Minimum Partner Requirements</span>
              </h2>
              <ul style={{ margin: 0, paddingLeft: "1.25rem", display: "flex", flexDirection: "column", gap: "8px", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                <li>Valid State Drug Licence (Form 20B / 21B) for medicine stockists &amp; C&amp;F partners.</li>
                <li>Active 15-character GSTIN registered in West Bengal or adjacent supply hubs.</li>
                <li>FEFO batch traceability &amp; temperature-controlled storage (for cold-chain partners).</li>
                <li>Dedicated dispatch bay or commercial delivery fleet with GPS-enabled POD support.</li>
              </ul>
            </div>

            <aside className="pub-card pub-spec" aria-label="Operations desk contact details">
              <div className="pub-spec__head">
                <div className="pub-spec__lead">
                  <span className="pub-spec__icon">
                    <Headphones size={16} aria-hidden="true" />
                  </span>
                  <h2 className="pub-spec__title">Operations &amp; Onboarding Desk</h2>
                </div>
                <span className="pf-badge pf-badge--success">Mon–Sat</span>
              </div>
              <div className="pf-item-group">
                <a href="tel:+913340008800" className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Phone size={16} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title pf-tabular-nums">+91 33 4000 8800</h3>
                      <p className="pf-item-group__meta">Mon–Sat, 8 AM – 9 PM IST</p>
                    </div>
                  </div>
                  <ChevronRight size={15} style={{ color: "var(--text-muted)", flexShrink: 0 }} aria-hidden="true" />
                </a>
                <a href="mailto:onboarding@pharmacyfantasy.in" className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Mail size={16} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title">onboarding@pharmacyfantasy.in</h3>
                      <p className="pf-item-group__meta">KYC, stockist &amp; wholesale enquiries</p>
                    </div>
                  </div>
                  <ChevronRight size={15} style={{ color: "var(--text-muted)", flexShrink: 0 }} aria-hidden="true" />
                </a>
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <MapPin size={16} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title">Sector V, Salt Lake, Kolkata 700091</h3>
                      <p className="pf-item-group__meta">Regional HQ &amp; Cold-Chain Hub</p>
                    </div>
                  </div>
                </div>
              </div>
              <div className="pf-btn-group pub-card-bottom">
                <Link href="/support" className="pf-btn pf-btn--secondary pf-btn--sm">
                  Public Support
                </Link>
                <Link href="/faq" className="pf-btn pf-btn--secondary pf-btn--sm">
                  Browse FAQ
                </Link>
              </div>
            </aside>

            <div className="pub-card" style={{ display: "flex", flexDirection: "column", gap: "var(--space-2)", background: "var(--bg-subtle)" }}>
              <div style={{ fontSize: "var(--text-body-sm)", fontWeight: 600, color: "var(--text-primary)" }}>
                Are you a Retail Chemist looking to order stock?
              </div>
              <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                Use self-service Chemist KYC onboarding instead for faster 24-hour verification.
              </p>
              <Link href="/register" className="pf-btn pf-btn--secondary" style={{ alignSelf: "flex-start", marginTop: "4px" }}>
                <Store size={16} aria-hidden="true" />
                <span>Go to Chemist Registration</span>
              </Link>
            </div>
          </section>

          <section aria-label="Partnership Enquiry Form" className="pub-card">
            <div className="pf-split-row" style={{ borderBottom: "1px solid var(--border-color)", paddingBottom: "var(--space-3)", marginBottom: "var(--space-4)" }}>
              <div>
                <h2 style={{ margin: 0, fontSize: "var(--text-h3)" }}>Business Partnership &amp; Contact Enquiry</h2>
                <p style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                  Our enterprise onboarding team responds within 1 business day.
                </p>
              </div>
              <Handshake size={20} style={{ color: "var(--brand-emerald)", flexShrink: 0 }} aria-hidden="true" />
            </div>

            {errorMessage && (
              <div role="alert" className="pf-alert pf-alert--danger" style={{ marginBottom: "var(--space-4)" }}>
                <span>{errorMessage}</span>
              </div>
            )}

            {submitted && (
              <div role="status" className="pf-alert pf-alert--success" style={{ marginBottom: "var(--space-4)" }}>
                <CheckCircle2 size={18} style={{ flexShrink: 0 }} aria-hidden="true" />
                <span>
                  Thank you! Your enquiry has been recorded and our West Bengal partnership desk will reach out shortly.
                </span>
              </div>
            )}

            <form onSubmit={handleSubmit} noValidate className="pf-auth-form">
              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="enq-type" className="pf-label">
                    Enquiry Type <span className="pf-label__required">*</span>
                  </label>
                  <select
                    id="enq-type"
                    className="pf-select"
                    value={enquiryType}
                    onChange={(e) => setEnquiryType(e.target.value as EnquiryType)}
                    disabled={submitting}
                  >
                    <option value="PARTNER">PARTNER (Stockist / C&amp;F / Fleet)</option>
                    <option value="CONTACT">CONTACT (General Contact)</option>
                    <option value="OTHER">OTHER (Other Enquiry)</option>
                  </select>
                </div>

                <div className="pf-field">
                  <label htmlFor="enq-name" className="pf-label">
                    Primary Contact Name <span className="pf-label__required">*</span>
                  </label>
                  <input
                    id="enq-name"
                    type="text"
                    className="pf-input"
                    placeholder="e.g. Subhashis Roy"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    disabled={submitting}
                    required
                  />
                </div>
              </div>

              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="enq-biz" className="pf-label">
                    Registered Business / Pharmacy Name
                  </label>
                  <input
                    id="enq-biz"
                    type="text"
                    className="pf-input"
                    placeholder="e.g. Bengal Medicos Distributors"
                    value={businessName}
                    onChange={(e) => setBusinessName(e.target.value)}
                    disabled={submitting}
                  />
                </div>

                <div className="pf-field">
                  <label htmlFor="enq-phone" className="pf-label">
                    Mobile Number (+91)
                  </label>
                  <div className="pf-input-group">
                    <span className="pf-input-group__addon pf-input-group__addon--mono">+91</span>
                    <input
                      id="enq-phone"
                      type="tel"
                      className="pf-input pf-tabular-nums"
                      placeholder="98300 55110"
                      value={phone}
                      onChange={(e) => setPhone(e.target.value)}
                      disabled={submitting}
                    />
                  </div>
                </div>
              </div>

              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="enq-email" className="pf-label">
                    Business Email
                  </label>
                  <input
                    id="enq-email"
                    type="email"
                    className="pf-input"
                    placeholder="partners@bengalmedicos.in"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    disabled={submitting}
                  />
                </div>

                <div className="pf-field">
                  <label htmlFor="enq-district" className="pf-label">
                    Operating District / Hub
                  </label>
                  <select
                    id="enq-district"
                    className="pf-select"
                    value={district}
                    onChange={(e) => setDistrict(e.target.value)}
                    disabled={submitting}
                  >
                    <option value="">Select West Bengal hub...</option>
                    <option value="Kolkata">Kolkata</option>
                    <option value="Howrah">Howrah</option>
                    <option value="North 24 Parganas">North 24 Parganas</option>
                    <option value="Siliguri / Darjeeling">Siliguri / Darjeeling</option>
                    <option value="Durgapur / Paschim Bardhaman">Durgapur / Paschim Bardhaman</option>
                    <option value="Asansol / Purba Bardhaman">Asansol / Purba Bardhaman</option>
                  </select>
                </div>
              </div>

              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="enq-gstin" className="pf-label">
                    GSTIN (15-Character)
                  </label>
                  <input
                    id="enq-gstin"
                    type="text"
                    maxLength={15}
                    className="pf-input pf-font-mono"
                    style={{ textTransform: "uppercase" }}
                    placeholder="19AABCB4219K1Z8"
                    value={gstin}
                    onChange={(e) => setGstin(e.target.value)}
                    disabled={submitting}
                  />
                </div>

                <div className="pf-field">
                  <label htmlFor="enq-dl" className="pf-label">
                    Drug Licence No. (Form 20B / 21B)
                  </label>
                  <input
                    id="enq-dl"
                    type="text"
                    className="pf-input pf-font-mono"
                    placeholder="e.g. WB-KOL-20B-88210"
                    value={dlNumber}
                    onChange={(e) => setDlNumber(e.target.value)}
                    disabled={submitting}
                  />
                </div>
              </div>

              <div className="pf-combined-field">
                <div className="pf-combined-field__head">
                  <label htmlFor="enq-msg" className="pf-label" style={{ margin: 0 }}>
                    Enquiry Details / Capacity / Volume <span className="pf-label__required">*</span>
                  </label>
                  <span className="pf-combined-field__counter pf-tabular-nums">{message.length} / 500</span>
                </div>
                <textarea
                  id="enq-msg"
                  className="pf-textarea"
                  rows={4}
                  maxLength={500}
                  placeholder="Share cold-chain capacity, SKU count, delivery vehicle count, or general enquiry..."
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  disabled={submitting}
                  required
                />
              </div>

              <button type="submit" disabled={submitting} className="pf-btn pf-btn--primary pf-btn--lg">
                <Send size={15} aria-hidden="true" />
                <span>{submitting ? "Submitting..." : "Submit Partnership Enquiry"}</span>
              </button>
            </form>
          </section>
        </div>

        <section className="pub-kit-section" aria-label="Partnership Models">
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "var(--space-2)", marginBottom: "var(--space-3)" }}>
            <div>
              <h2 style={{ margin: 0, fontSize: "var(--text-h3)", color: "var(--text-primary)" }}>
                Partnership Models &amp; Onboarding Tracks
              </h2>
              <p style={{ margin: "2px 0 0", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                Compare compliance, dispatch SLA, and integration benefits by partner category.
              </p>
            </div>
            <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Partner quick links">
              <Link href="/for-retailers" className="pf-btn pf-btn--secondary pf-btn--sm">
                For Pharmacies
              </Link>
              <Link href="/for-distributors" className="pf-btn pf-btn--secondary pf-btn--sm">
                For Distributors
              </Link>
            </div>
          </div>

          <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Partner tracks">
            <button
              type="button"
              className={`pf-tabs__tab ${activeTrackTab === "stockist" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTrackTab === "stockist"}
              aria-controls="p25-tab-stockist"
              id="p25-btn-stockist"
              onClick={() => setActiveTrackTab("stockist")}
            >
              <span>Wholesale Stockist</span>
              <span className="pf-tabs__count">2</span>
            </button>
            <button
              type="button"
              className={`pf-tabs__tab ${activeTrackTab === "fleet" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTrackTab === "fleet"}
              aria-controls="p25-tab-fleet"
              id="p25-btn-fleet"
              onClick={() => setActiveTrackTab("fleet")}
            >
              <span>Cold-Chain Fleet</span>
              <span className="pf-tabs__count">2</span>
            </button>
          </div>

          <div className="pf-tab-panels">
            {activeTrackTab === "stockist" ? (
              <div id="p25-tab-stockist" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="p25-btn-stockist">
                <div className="pf-item-group pf-item-group--cards">
                  <div className="pf-item-group__item">
                    <div className="pf-item-group__lead">
                      <span className="pf-item-group__media">
                        <Warehouse size={18} aria-hidden="true" />
                      </span>
                      <div className="pf-item-group__body">
                        <div className="pf-item-group__title">ERP &amp; FEFO Batch Sync</div>
                        <div className="pf-item-group__meta">
                          Automated stock allocation and GST-compliant invoicing across West Bengal hubs.
                        </div>
                      </div>
                    </div>
                    <div className="pf-item-group__trailing">
                      <span className="pf-badge pf-badge--success">24h Onboarding</span>
                    </div>
                  </div>
                  <div className="pf-item-group__item">
                    <div className="pf-item-group__lead">
                      <span className="pf-item-group__media">
                        <ShieldCheck size={18} aria-hidden="true" />
                      </span>
                      <div className="pf-item-group__body">
                        <div className="pf-item-group__title">Verified Chemist Network</div>
                        <div className="pf-item-group__meta">
                          Every buyer is Form 20B/21B and GSTIN verified before order placement.
                        </div>
                      </div>
                    </div>
                    <div className="pf-item-group__trailing">
                      <span className="pf-badge pf-badge--info">KYC Gated</span>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div id="p25-tab-fleet" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="p25-btn-fleet">
                <div className="pf-item-group pf-item-group--cards">
                  <div className="pf-item-group__item">
                    <div className="pf-item-group__lead">
                      <span className="pf-item-group__media">
                        <Truck size={18} aria-hidden="true" />
                      </span>
                      <div className="pf-item-group__body">
                        <div className="pf-item-group__title">Hub-to-Pharmacy Dispatch</div>
                        <div className="pf-item-group__meta">
                          Route-optimized runs with digital OTP &amp; POD capture at delivery.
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
                        <Snowflake size={18} aria-hidden="true" />
                      </span>
                      <div className="pf-item-group__body">
                        <div className="pf-item-group__title">2°C–8°C Temperature Telemetry</div>
                        <div className="pf-item-group__meta">
                          Insulated cold-chain boxes with continuous compliance logging.
                        </div>
                      </div>
                    </div>
                    <div className="pf-item-group__trailing">
                      <span className="pf-badge pf-badge--info">Cold-Chain</span>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>

        <section aria-label="Partner network metrics" className="pub-grid-4">
          <article className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Onboarding SLA</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <FileCheck2 size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">1–2 Days</div>
            <p className="pf-stat-card__meta">Compliance &amp; DL verification</p>
          </article>
          <article className="pf-stat-card pf-stat-card--accent-info">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Regional Hubs</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--info" aria-hidden="true">
                <Warehouse size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">4 Hubs</div>
            <p className="pf-stat-card__meta">Kolkata, Howrah, Siliguri, Durgapur</p>
          </article>
          <article className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Retail Chemists</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <Store size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">1,200+</div>
            <p className="pf-stat-card__meta">Active KYC-verified buyers</p>
          </article>
          <article className="pf-stat-card pf-stat-card--accent-neutral">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Compliance</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--neutral" aria-hidden="true">
                <ShieldCheck size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">100%</div>
            <p className="pf-stat-card__meta">Form 20B/21B &amp; GSTIN gated</p>
          </article>
        </section>

        <section className="pub-grid-3" aria-label="Regional fulfillment hubs">
          {HUBS.map((hub) => {
            const Icon = hub.icon;
            return (
              <article key={hub.title} className="pub-card pf-stack-sm">
                <span className="pub-role-icon" aria-hidden="true">
                  <Icon size={20} strokeWidth={1.75} />
                </span>
                <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>{hub.title}</h2>
                <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>{hub.desc}</p>
                <div className="pub-kv">
                  <div className="pub-kv-row">
                    <span className="pub-kv-key">Zone</span>
                    <span className="pub-kv-val">{hub.zone}</span>
                  </div>
                  <div className="pub-kv-row">
                    <span className="pub-kv-key">{hub.metaLabel}</span>
                    <span className="pub-kv-val pf-tabular-nums">{hub.metaValue}</span>
                  </div>
                </div>
              </article>
            );
          })}
        </section>

        <section className="pub-cta-strip" aria-label="Related partner resources">
          <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
            Explore cold-chain delivery SLAs or register your retail pharmacy directly.
          </p>
          <div className="pf-btn-group">
            <Link href="/track" className="pf-btn pf-btn--secondary">
              Delivery &amp; Tracking
            </Link>
            <Link href="/register" className="pf-btn pf-btn--primary">
              Register Pharmacy
            </Link>
            <Link href="/faq" className="pf-btn pf-btn--ghost">
              FAQ
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

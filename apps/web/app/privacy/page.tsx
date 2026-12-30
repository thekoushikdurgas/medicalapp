"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Archive, ClipboardCheck, EyeOff, FileCheck, Lock, ShieldCheck } from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { fetchLegalDocuments, type LegalDocumentItem } from "../../lib/public";

const PRIVACY_CLAUSES = [
  {
    num: "01",
    title: "Information We Collect",
    text: "Pharmacy Fantasy collects business registration details, Form 20B/21B Drug License records, GSTIN certificates, authorized contact numbers, and delivery proof-of-delivery metadata strictly for B2B pharmaceutical compliance.",
  },
  {
    num: "02",
    title: "Data Protection & Access Controls",
    text: "Protected commercial terms, credit limits, and shopkeeper ledgers are accessible only to authenticated, KYC-verified accounts and authorized internal operations personnel under role-based access control.",
  },
  {
    num: "03",
    title: "Data Retention & Statutory Audit Compliance",
    text: "GST tax invoices, batch-level dispatch logs, Schedule H/H1 custody records, and verified Drug License renewals are retained for a minimum of eight (8) financial years in accordance with Indian GST and pharmaceutical regulatory mandates.",
  },
  {
    num: "04",
    title: "DPDP Act Compliance & Grievance Officer",
    text: "Authorized signatory and pharmacist contact data is processed in alignment with the Digital Personal Data Protection (DPDP) Act. Partners may request correction, licence renewal updates, or grievance resolution through our Kolkata Compliance Desk.",
  },
  {
    num: "05",
    title: "Third-Party Logistics & Payment Confidentiality",
    text: "Regional fleet partners receive only delivery address, carton count, and OTP/POD verification details required for handover. Pharmacy Fantasy never sells, rents, or shares partner commercial data with third-party marketers.",
  },
] as const;

export default function PrivacyPolicyPage() {
  const [docs, setDocs] = useState<LegalDocumentItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"gov" | "sec">("gov");

  const loadDocs = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const list = await fetchLegalDocuments("PRIVACY");
      setDocs(list);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load privacy policy.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadDocs();
  }, [loadDocs]);

  return (
    <PublicShell>
      <section className="pub-page-header" aria-labelledby="page-title">
        <div className="pub-page-header-inner">
          <div>
            <nav aria-label="Breadcrumb" className="pub-breadcrumb">
              <Link href="/">Home</Link>
              <span aria-hidden="true">/</span>
              <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Privacy Policy</span>
            </nav>
            <h1 id="page-title" className="pub-page-title">
              Privacy Policy
            </h1>
            <p className="pub-page-lead">
              How Pharmacy Fantasy collects, safeguards, and governs B2B pharmacy KYC, GSTIN, and compliance records.
            </p>
          </div>
          <span className="pf-badge pf-badge--neutral tabular-nums">Updated Dec 2026</span>
        </div>
      </section>

      <div className="pub-main pf-section-stack-lg" style={{ maxWidth: "920px" }}>
        <section className="pub-grid-4" aria-label="Privacy and compliance overview">
          <div className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--success">KYC Security</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <Lock className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h2)" }}>
              AES-256
            </div>
            <p className="pf-stat-card__meta">Encrypted Form 20B/21B &amp; GSTIN vault</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-info">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--info">Access Model</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--info" aria-hidden="true">
                <ShieldCheck className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h2)" }}>
              Strict RBAC
            </div>
            <p className="pf-stat-card__meta">Role-gated compliance &amp; ledger access</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-neutral">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--neutral">Retention</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--neutral" aria-hidden="true">
                <Archive className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h2)" }}>
              8 Years
            </div>
            <p className="pf-stat-card__meta">Statutory GST &amp; Drugs Act audit retention</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge-emerald">Public Routes</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <EyeOff className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h2)" }}>
              Zero Leak
            </div>
            <p className="pf-stat-card__meta">Trade rates &amp; credit never exposed publicly</p>
          </div>
        </section>

        {loading ? (
          <section aria-label="Loading privacy policy" aria-busy="true" className="pf-state-panel">
            <div className="pf-state-panel__skel-stack">
              <div className="pf-skel-bar pf-skel-bar--title" />
              <div className="pf-skel-bar pf-skel-bar--full" />
              <div className="pf-skel-bar pf-skel-bar--full" />
            </div>
          </section>
        ) : errorMessage ? (
          <section role="alert" aria-live="polite" className="pf-state-panel pf-state-error-panel">
            <h2 className="pf-state-panel__title">Unable to Load Privacy Policy</h2>
            <p className="pf-state-panel__desc">{errorMessage}</p>
            <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadDocs()}>
              Retry
            </button>
          </section>
        ) : docs.length === 0 ? (
          <article className="pub-card pf-clause-card" aria-label="Privacy Policy clauses">
            <div className="pf-clause-card__head">
              <div className="pf-clause-card__lead">
                <span className="pf-clause-card__icon" aria-hidden="true">
                  <ShieldCheck className="pf-icon" size={18} strokeWidth={1.75} />
                </span>
                <div>
                  <h2 className="pf-clause-card__title">Data Protection &amp; Regulatory Privacy</h2>
                  <p className="pf-clause-card__sub">
                    DPDP Act alignment, KYC custody, and statutory retention controls
                  </p>
                </div>
              </div>
              <span className="pf-badge pf-badge--neutral tabular-nums">6 Clauses</span>
            </div>

            <div className="pf-clause-list">
              {PRIVACY_CLAUSES.map((clause) => (
                <section key={clause.num} className="pf-clause">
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
                  06
                </span>
                <div className="pf-clause__body">
                  <h3 className="pf-clause__title">Contact for Privacy Requests</h3>
                  <p className="pf-clause__text">
                    For data access, KYC document updates, or compliance correction requests, reach our compliance desk via{" "}
                    <Link href="/partner-enquiry">Contact &amp; Enquiry</Link> or review our{" "}
                    <Link href="/faq">Frequently Asked Questions</Link>.
                  </p>
                </div>
              </section>
            </div>
          </article>
        ) : (
          docs.map((doc) => (
            <article key={doc.id} className="pub-card pf-clause-card" aria-label={doc.title}>
              <div className="pf-clause-card__head">
                <div className="pf-clause-card__lead">
                  <span className="pf-clause-card__icon" aria-hidden="true">
                    <ShieldCheck className="pf-icon" size={18} strokeWidth={1.75} />
                  </span>
                  <div>
                    <h2 className="pf-clause-card__title">{doc.title}</h2>
                    {doc.effectiveFrom ? (
                      <p className="pf-clause-card__sub">Effective from {doc.effectiveFrom}</p>
                    ) : null}
                  </div>
                </div>
                <span className="pf-badge pf-badge--neutral pf-font-mono tabular-nums">{doc.docVersion}</span>
              </div>
              <div className="pf-card__body">
                <p className="pf-clause__text" style={{ whiteSpace: "pre-wrap" }}>
                  {doc.content}
                </p>
              </div>
            </article>
          ))
        )}

        <section className="pub-kit-section" aria-label="Privacy Controls Summary">
          <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Privacy governance areas">
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "gov" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "gov"}
              aria-controls="p19-tab-gov"
              id="p19-btn-gov"
              onClick={() => setActiveTab("gov")}
            >
              <span>KYC &amp; Data Governance</span>
              <span className="pf-tabs__count">2</span>
            </button>
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "sec" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "sec"}
              aria-controls="p19-tab-sec"
              id="p19-btn-sec"
              onClick={() => setActiveTab("sec")}
            >
              <span>Access &amp; Security</span>
              <span className="pf-tabs__count">2</span>
            </button>
          </div>

          <div className="pf-tab-panels">
            <div
              id="p19-tab-gov"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="p19-btn-gov"
              hidden={activeTab !== "gov"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <FileCheck className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Statutory Drug Licence Records</div>
                      <div className="pf-item-group__meta">
                        Form 20B / 21B and GSTIN documents are retained strictly for regulatory verification.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--success">Encrypted</span>
                  </div>
                </div>

                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <ShieldCheck className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Zero Public Commercial Exposure</div>
                      <div className="pf-item-group__meta">
                        Trade rates, credit limits, and shopkeeper ledgers are never exposed on public routes.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--info">Public Safe</span>
                  </div>
                </div>
              </div>
            </div>

            <div
              id="p19-tab-sec"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="p19-btn-sec"
              hidden={activeTab !== "sec"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Lock className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Role-Based Access Control (RBAC)</div>
                      <div className="pf-item-group__meta">
                        Only authorized compliance officers and verified account holders view KYC records.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--success">Audited</span>
                  </div>
                </div>

                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <ClipboardCheck className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">POD &amp; Dispatch Audit Trail</div>
                      <div className="pf-item-group__meta">
                        Delivery timestamps and OTP confirmations are logged for chain-of-custody compliance.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--neutral">Compliant</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="pub-cta-strip" aria-label="Related legal policies">
          <div className="pf-stack-xs">
            <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 600, color: "var(--text-primary)" }}>
              Review related policies
            </h2>
            <p style={{ fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
              Explore our terms of service, return eligibility, and cold-chain dispatch standards.
            </p>
          </div>
          <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Related legal links">
            <Link href="/terms" className="pf-btn pf-btn--secondary">
              Terms &amp; Conditions
            </Link>
            <Link href="/refund-policy" className="pf-btn pf-btn--secondary">
              Refund Policy
            </Link>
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

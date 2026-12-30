"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  BadgeCheck,
  FileCheck,
  FileText,
  Landmark,
  ReceiptIndianRupee,
  Scale,
  ScanBarcode,
  ShieldAlert,
  ThermometerSnowflake,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { fetchLegalDocuments, type LegalDocumentItem } from "../../lib/public";

const TERMS_CLAUSES = [
  {
    num: "01",
    title: "B2B Eligibility & Drug License Compliance",
    text: "Ordering on Pharmacy Fantasy is restricted exclusively to licensed Indian retail pharmacies holding active Form 20B/21B Drug Licenses and valid GSTIN.",
  },
  {
    num: "02",
    title: "Account Verification & Credential Security",
    text: "Registered chemists must maintain accurate pharmacist-in-charge records, timely Drug License renewals, and confidential login credentials restricted to authorized store personnel.",
  },
  {
    num: "03",
    title: "Public Catalogue & Restricted Trade Pricing",
    text: "Public catalogue pages display formulation and manufacturer metadata only; wholesale trade rates, commercial schemes, and live warehouse availability require authenticated partner login.",
  },
  {
    num: "04",
    title: "Purchase Orders & Dispatch Cut-Offs",
    text: "Orders placed through the Chemist Portal are subject to distributor acceptance, standard shipper or strip pack-size multiples, and regional warehouse dispatch cut-off schedules.",
  },
  {
    num: "05",
    title: "FEFO Batch Allocation & Shelf-Life Standards",
    text: "Warehouse staff allocate inventory under First-Expired-First-Out (FEFO) protocols, ensuring every dispatched batch satisfies minimum remaining shelf-life compliance norms.",
  },
  {
    num: "06",
    title: "Schedule H, H1 & Regulated Formulations",
    text: "Supply, invoicing, and custody of Schedule H, H1, and other regulated formulations adhere strictly to the Drugs and Cosmetics Act, 1940 and applicable statutory rules.",
  },
  {
    num: "07",
    title: "Cold-Chain Handling & Transit Integrity",
    text: "Temperature-sensitive insulins, biologicals, and vaccines travel in validated 2°C–8°C insulated gel-pack containers and must be transferred to refrigerated storage immediately upon receipt.",
  },
  {
    num: "08",
    title: "Wholesale Settlement & GST Invoicing",
    text: "Approved account terms, payment cycles, and wholesale commercial rates are governed by Operations Admin agreements and settled against compliant GST tax invoices with HSN and batch details.",
  },
  {
    num: "09",
    title: "Credit Terms & Overdue Account Holds",
    text: "Assigned credit terms and settlement windows are monitored continuously; overdue invoices beyond agreed settlement cycles may result in temporary order holds until reconciliation.",
  },
  {
    num: "10",
    title: "Delivery Verification & Proof of Delivery",
    text: "Receiving pharmacy staff must verify seal integrity, box count, and invoice batch prints at handover and confirm receipt via digital signature and pharmacy stamp.",
  },
  {
    num: "11",
    title: "Claims, Shortages & Return Eligibility",
    text: "Transit damage, quantity discrepancies, or eligible expiry return claims must be logged in the partner Help Centre within the stipulated reporting window with invoice and batch documentation.",
  },
] as const;

export default function TermsOfServicePage() {
  const [docs, setDocs] = useState<LegalDocumentItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"elig" | "settle">("elig");

  const loadDocs = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const list = await fetchLegalDocuments("TERMS");
      setDocs(list);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load terms of service.");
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
              <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Terms &amp; Conditions</span>
            </nav>
            <h1 id="page-title" className="pub-page-title">
              Terms &amp; Conditions
            </h1>
            <p className="pub-page-lead">
              Platform eligibility, Drug License compliance, and B2B wholesale settlement terms for verified partners.
            </p>
          </div>
          <span className="pf-badge pf-badge--neutral tabular-nums">Updated Dec 2026</span>
        </div>
      </section>

      <div className="pub-main pf-section-stack-lg" style={{ maxWidth: "920px" }}>
        <section className="pub-grid-4" aria-label="B2B Trade and Compliance Summary">
          <div className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--success">Eligibility</span>
              <span className="pf-stat-card__icon" aria-hidden="true">
                <FileCheck className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              20B / 21B
            </div>
            <p className="pf-stat-card__meta">Active Drug Licence &amp; GSTIN</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-info">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--info">Allocation</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--info" aria-hidden="true">
                <ScanBarcode className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              100% FEFO
            </div>
            <p className="pf-stat-card__meta">First-Expired-First-Out dispatch</p>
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
            <p className="pf-stat-card__meta">Validated insulated gel-pack transit</p>
          </div>

          <div className="pf-stat-card pf-stat-card--accent-neutral">
            <div className="pf-stat-card__top">
              <span className="pf-badge pf-badge--neutral">Jurisdiction</span>
              <span className="pf-stat-card__icon pf-stat-card__icon--neutral" aria-hidden="true">
                <Scale className="pf-icon" size={16} strokeWidth={1.75} />
              </span>
            </div>
            <div className="pf-stat-card__value" style={{ fontSize: "var(--text-h3)" }}>
              Kolkata, WB
            </div>
            <p className="pf-stat-card__meta">Governed by Indian B2B laws</p>
          </div>
        </section>

        {loading ? (
          <section aria-label="Loading terms and conditions" aria-busy="true" className="pf-state-panel">
            <div className="pf-state-panel__skel-stack">
              <div className="pf-skel-bar pf-skel-bar--title" />
              <div className="pf-skel-bar pf-skel-bar--full" />
              <div className="pf-skel-bar pf-skel-bar--full" />
            </div>
          </section>
        ) : errorMessage ? (
          <section role="alert" aria-live="polite" className="pf-state-panel pf-state-error-panel">
            <h2 className="pf-state-panel__title">Unable to Load Terms of Service</h2>
            <p className="pf-state-panel__desc">{errorMessage}</p>
            <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadDocs()}>
              Retry
            </button>
          </section>
        ) : docs.length === 0 ? (
          <article className="pub-card pf-clause-card" aria-label="Terms and Conditions clauses">
            <div className="pf-clause-card__head">
              <div className="pf-clause-card__lead">
                <span className="pf-clause-card__icon" aria-hidden="true">
                  <FileText className="pf-icon" size={18} strokeWidth={1.75} />
                </span>
                <div>
                  <h2 className="pf-clause-card__title">Wholesale Terms &amp; Compliance Clauses</h2>
                  <p className="pf-clause-card__sub">
                    B2B eligibility, FEFO batch allocation, and GST settlement rules
                  </p>
                </div>
              </div>
              <span className="pf-badge pf-badge--neutral tabular-nums">12 Clauses</span>
            </div>

            <div className="pf-clause-list">
              {TERMS_CLAUSES.map((clause) => (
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
                  12
                </span>
                <div className="pf-clause__body">
                  <h3 className="pf-clause__title">Related Policies &amp; Governing Law</h3>
                  <p className="pf-clause__text">
                    These terms are governed by the laws of India with jurisdiction in Kolkata, West Bengal. Please also
                    review our <Link href="/refund-policy">Refund &amp; Return Policy</Link> and{" "}
                    <Link href="/shipping-policy">Shipping &amp; Cold-Chain Policy</Link>.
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
                    <FileText className="pf-icon" size={18} strokeWidth={1.75} />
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

        <section className="pub-kit-section" aria-label="Compliance & Settlement Summary">
          <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Terms highlights">
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "elig" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "elig"}
              aria-controls="p20-tab-elig"
              id="p20-btn-elig"
              onClick={() => setActiveTab("elig")}
            >
              <span>Eligibility &amp; Licensing</span>
              <span className="pf-tabs__count">2</span>
            </button>
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "settle" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "settle"}
              aria-controls="p20-tab-settle"
              id="p20-btn-settle"
              onClick={() => setActiveTab("settle")}
            >
              <span>Settlement &amp; GST</span>
              <span className="pf-tabs__count">2</span>
            </button>
          </div>

          <div className="pf-tab-panels">
            <div
              id="p20-tab-elig"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="p20-btn-elig"
              hidden={activeTab !== "elig"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <BadgeCheck className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Verified Retail &amp; Wholesale Chemists</div>
                      <div className="pf-item-group__meta">
                        Active Form 20B / 21B Drug Licence required prior to trade rate access.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--success">Mandatory</span>
                  </div>
                </div>

                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <ShieldAlert className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Schedule H &amp; Narcotic Controls</div>
                      <div className="pf-item-group__meta">
                        All regulated formulations follow statutory Indian pharmaceutical distribution laws.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--info">Compliant</span>
                  </div>
                </div>
              </div>
            </div>

            <div
              id="p20-tab-settle"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="p20-btn-settle"
              hidden={activeTab !== "settle"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <ReceiptIndianRupee className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">GST Tax Invoice &amp; Batch Print</div>
                      <div className="pf-item-group__meta">
                        Every dispatch includes HSN codes, batch numbers, and expiry dates.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--success">e-Invoice</span>
                  </div>
                </div>

                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Landmark className="pf-icon" size={18} strokeWidth={1.75} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Approved Credit Cycles</div>
                      <div className="pf-item-group__meta">
                        Settlement windows and credit limits are governed by Operations Admin agreements.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--neutral">B2B Terms</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="pub-cta-strip" aria-label="Pharmacy onboarding CTA">
          <div className="pf-stack-xs">
            <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 600, color: "var(--text-primary)" }}>
              Ready to register your pharmacy?
            </h2>
            <p style={{ fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
              Submit Form 20B/21B and GSTIN for compliance verification.
            </p>
          </div>
          <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Onboarding actions">
            <Link href="/register" className="pf-btn pf-btn--primary">
              Register Pharmacy
            </Link>
            <Link href="/privacy" className="pf-btn pf-btn--secondary">
              Privacy Policy
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

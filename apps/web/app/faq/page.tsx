"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import {
  ClipboardCheck,
  FileCheck2,
  HelpCircle,
  IndianRupee,
  Layers,
  Lock,
  Search,
  Snowflake,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";

type FaqCategory = "all" | "onboarding" | "ordering" | "delivery";

interface FaqItem {
  q: string;
  a: string;
  cat: Exclude<FaqCategory, "all">;
}

const FAQS: FaqItem[] = [
  {
    cat: "onboarding",
    q: "Who can register on Pharmacy Fantasy?",
    a: "Only licensed Indian retail pharmacies holding valid Drug Licenses (Form 20B / 21B) and GSTIN can register and place wholesale orders.",
  },
  {
    cat: "ordering",
    q: "Why are wholesale trade prices hidden before login?",
    a: "PTR/PTS rates, schemes, and warehouse stock levels are restricted to verified B2B chemists to comply with pharmaceutical distribution norms.",
  },
  {
    cat: "ordering",
    q: "How does FEFO batch allocation work?",
    a: "Warehouse staff allocate the earliest-expiring valid batch meeting minimum shelf-life rules, and every batch number and expiry prints on your GST invoice.",
  },
  {
    cat: "delivery",
    q: "How are cold-chain medicines delivered?",
    a: "2°C–8°C items such as insulins are packed in insulated cold-chain boxes with gel packs and delivered with digital POD signature.",
  },
  {
    cat: "onboarding",
    q: "What documents are required for Drug License KYC?",
    a: "Upload clear scans of your Form 20B / 21B Drug Licenses, 15-digit GSTIN certificate, and shopfront photo. Our compliance team verifies applications within 24 business hours.",
  },
  {
    cat: "onboarding",
    q: "Can hospitals, clinics, or multi-branch chains open an account?",
    a: "Yes. Institutional dispensaries and multi-outlet retail chains can register with their respective Form 20/21 or institutional license and link multiple delivery addresses under one primary GSTIN.",
  },
  {
    cat: "onboarding",
    q: "How do I update an expired Drug License or GSTIN?",
    a: "Log in to your partner portal, open Account Settings, and upload the renewed Form 20B / 21B certificate. Orders remain uninterrupted once the updated validity date is approved.",
  },
  {
    cat: "ordering",
    q: "Are GST e-Invoices and HSN summaries included with every order?",
    a: "Yes. Every fulfilled order generates a B2B GST tax invoice with IRN QR code, HSN-wise tax breakup, batch numbers, and expiry dates for seamless input tax credit (ITC) reconciliation.",
  },
  {
    cat: "ordering",
    q: "How do partner credit limits and payment terms work?",
    a: "Approved retail chemists can view their sanctioned credit limit, due dates, and ledger statements after login. Payments are accepted via UPI, NEFT/RTGS, and approved cash-on-delivery settlements.",
  },
  {
    cat: "delivery",
    q: "What are the delivery timelines across Kolkata and West Bengal districts?",
    a: "Metro orders across Kolkata, Howrah, and Salt Lake qualify for same-day dispatch waves when placed before cut-off. District hubs including Siliguri, Durgapur, Asansol, and Kharagpur are served via overnight line-haul routes.",
  },
  {
    cat: "delivery",
    q: "How is Proof of Delivery (POD) verified at my pharmacy?",
    a: "Our delivery executive captures a 4-digit pharmacist OTP (for Schedule H/H1 consignments), digital shopkeeper signature, and pharmacy stamp photo before completing the handover.",
  },
  {
    cat: "delivery",
    q: "What is the process for damaged-in-transit or near-expiry returns?",
    a: "Report transit shortages or breakage with photos at delivery or within 24 hours via the Partner Help Centre. Eligible claims and approved near-expiry returns are settled via GST credit notes.",
  },
];

const CATEGORY_TABS: Array<{ id: FaqCategory; label: string }> = [
  { id: "all", label: "All" },
  { id: "onboarding", label: "Onboarding & KYC" },
  { id: "ordering", label: "Ordering & Pricing" },
  { id: "delivery", label: "Delivery & Returns" },
];

export default function FaqPage() {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState<FaqCategory>("all");
  const [guideTab, setGuideTab] = useState<"kyc" | "fefo" | "cold">("kyc");

  const filteredFaqs = useMemo(() => {
    const q = search.trim().toLowerCase();
    return FAQS.filter((item) => {
      const matchesCat = category === "all" || item.cat === category;
      const matchesSearch =
        !q || item.q.toLowerCase().includes(q) || item.a.toLowerCase().includes(q);
      return matchesCat && matchesSearch;
    });
  }, [search, category]);

  function resetFilters() {
    setSearch("");
    setCategory("all");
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
                <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>FAQ</span>
              </nav>
              <h1 id="page-title" className="pub-page-title">
                Frequently Asked Questions
              </h1>
              <p className="pub-page-lead">
                Answers on Pharmacy KYC, trade pricing privacy, FEFO batch allocation, and cold-chain delivery.
              </p>
            </div>
            <Link href="/partner-enquiry" className="pf-btn pf-btn--secondary">
              Ask a Question
            </Link>
          </div>
        </section>

        <div className="pf-section-stack-lg" style={{ maxWidth: "960px", width: "100%", marginInline: "auto" }}>
          <section className="pub-card pf-stack-md" aria-label="Search and filter FAQs">
            <div>
              <label htmlFor="faq-search" className="pf-label" style={{ display: "block", marginBottom: "var(--space-1)" }}>
                Search FAQs
              </label>
              <div className="pf-input-group">
                <span className="pf-input-group__addon">
                  <Search size={15} aria-hidden="true" />
                </span>
                <input
                  id="faq-search"
                  type="search"
                  placeholder="Search questions (e.g. Drug License, FEFO, GST, credit)..."
                  className="pf-input"
                  style={{ width: "100%" }}
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>
            </div>
            <div className="pf-btn-group" role="group" aria-label="FAQ categories">
              {CATEGORY_TABS.map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setCategory(tab.id)}
                  className={`pf-btn pf-btn--sm ${category === tab.id ? "pf-btn--primary" : "pf-btn--secondary"}`}
                >
                  {tab.label}
                </button>
              ))}
            </div>
          </section>

          {filteredFaqs.length === 0 ? (
            <section className="pf-empty" aria-live="polite">
              <span className="pf-empty__icon" aria-hidden="true">
                <HelpCircle size={24} strokeWidth={1.75} />
              </span>
              <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>No Matching FAQs</h2>
              <p style={{ margin: 0, maxWidth: "44ch", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                No questions matched your search or category filter.
              </p>
              <button type="button" className="pf-btn pf-btn--primary pf-btn--sm" onClick={resetFilters}>
                Reset Filters
              </button>
            </section>
          ) : (
            <section id="faq-list" className="pf-stack-sm" aria-label="FAQ list">
              {filteredFaqs.map((item, idx) => (
                <details key={item.q} className="pub-card faq-item" open={idx === 0}>
                  <summary style={{ fontSize: "var(--text-h4)", fontWeight: 600, cursor: "pointer", color: "var(--text-primary)" }}>
                    {item.q}
                  </summary>
                  <p style={{ margin: "var(--space-2) 0 0", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)", lineHeight: 1.6 }}>
                    {item.a}
                  </p>
                </details>
              ))}
            </section>
          )}

          <section className="pub-kit-section" aria-label="Knowledge Base Guides">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "var(--space-2)", marginBottom: "var(--space-3)" }}>
              <div>
                <h2 style={{ margin: 0, fontSize: "var(--text-h3)", color: "var(--text-primary)" }}>
                  Compliance &amp; Operations Guides
                </h2>
                <p style={{ margin: "2px 0 0", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                  Quick-reference rules for onboarding, batch allocation, and cold-chain dispatch.
                </p>
              </div>
              <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Support actions">
                <Link href="/support" className="pf-btn pf-btn--secondary pf-btn--sm">
                  Help Centre
                </Link>
                <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm">
                  Start KYC
                </Link>
              </div>
            </div>

            <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="FAQ guide topics">
              <button
                type="button"
                className={`pf-tabs__tab ${guideTab === "kyc" ? "pf-tabs__tab--active" : ""}`}
                role="tab"
                aria-selected={guideTab === "kyc"}
                aria-controls="faq-tab-kyc"
                id="faq-btn-kyc"
                onClick={() => setGuideTab("kyc")}
              >
                <span>KYC &amp; Licensing</span>
                <span className="pf-tabs__count">2</span>
              </button>
              <button
                type="button"
                className={`pf-tabs__tab ${guideTab === "fefo" ? "pf-tabs__tab--active" : ""}`}
                role="tab"
                aria-selected={guideTab === "fefo"}
                aria-controls="faq-tab-fefo"
                id="faq-btn-fefo"
                onClick={() => setGuideTab("fefo")}
              >
                <span>FEFO &amp; GST Billing</span>
                <span className="pf-tabs__count">2</span>
              </button>
              <button
                type="button"
                className={`pf-tabs__tab ${guideTab === "cold" ? "pf-tabs__tab--active" : ""}`}
                role="tab"
                aria-selected={guideTab === "cold"}
                aria-controls="faq-tab-cold"
                id="faq-btn-cold"
                onClick={() => setGuideTab("cold")}
              >
                <span>Cold-Chain &amp; POD</span>
                <span className="pf-tabs__count">2</span>
              </button>
            </div>

            <div className="pf-tab-panels">
              {guideTab === "kyc" && (
                <div id="faq-tab-kyc" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="faq-btn-kyc">
                  <div className="pf-item-group pf-item-group--cards">
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <FileCheck2 size={18} aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <div className="pf-item-group__title">Form 20B / 21B Drug Licence</div>
                          <div className="pf-item-group__meta">
                            Mandatory for all retail and wholesale pharmacy accounts prior to PTR unlock.
                          </div>
                        </div>
                      </div>
                      <div className="pf-item-group__trailing">
                        <span className="pf-badge pf-badge--success">Required</span>
                      </div>
                    </div>
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <IndianRupee size={18} aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <div className="pf-item-group__title">Active 15-Digit GSTIN</div>
                          <div className="pf-item-group__meta">
                            Used for automated B2B e-Invoice generation and ITC reconciliation.
                          </div>
                        </div>
                      </div>
                      <div className="pf-item-group__trailing">
                        <span className="pf-badge pf-badge--info">24h Review</span>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {guideTab === "fefo" && (
                <div id="faq-tab-fefo" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="faq-btn-fefo">
                  <div className="pf-item-group pf-item-group--cards">
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <Layers size={18} aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <div className="pf-item-group__title">First-Expired, First-Out (FEFO)</div>
                          <div className="pf-item-group__meta">
                            Every order line item is auto-assigned to compliant batches with printed expiry on invoice.
                          </div>
                        </div>
                      </div>
                      <div className="pf-item-group__trailing">
                        <span className="pf-badge pf-badge--success">Automated</span>
                      </div>
                    </div>
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <Lock size={18} aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <div className="pf-item-group__title">Confidential Trade Pricing</div>
                          <div className="pf-item-group__meta">
                            PTR, PTS, and scheme slabs remain hidden on public pages and unlock post-KYC.
                          </div>
                        </div>
                      </div>
                      <div className="pf-item-group__trailing">
                        <span className="pf-badge pf-badge--neutral">Public Safe</span>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {guideTab === "cold" && (
                <div id="faq-tab-cold" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="faq-btn-cold">
                  <div className="pf-item-group pf-item-group--cards">
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <Snowflake size={18} aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <div className="pf-item-group__title">2°C–8°C Insulated Dispatch</div>
                          <div className="pf-item-group__meta">
                            Validated gel-pack shippers for insulins, vaccines, and biologics across West Bengal.
                          </div>
                        </div>
                      </div>
                      <div className="pf-item-group__trailing">
                        <span className="pf-badge pf-badge--info">Cold-Chain</span>
                      </div>
                    </div>
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <ClipboardCheck size={18} aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <div className="pf-item-group__title">OTP &amp; Digital POD Verification</div>
                          <div className="pf-item-group__meta">
                            Every delivery is signed digitally at the pharmacy counter with batch-level confirmation.
                          </div>
                        </div>
                      </div>
                      <div className="pf-item-group__trailing">
                        <span className="pf-badge pf-badge--success">Verified</span>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </section>

          <section className="pub-cta-strip" aria-label="Additional support and policies">
            <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
              Still have questions about Drug License KYC, wholesale pricing, or regional delivery?
            </p>
            <div className="pf-btn-group">
              <Link href="/partner-enquiry" className="pf-btn pf-btn--primary">
                Contact Desk
              </Link>
              <Link href="/shipping-policy" className="pf-btn pf-btn--secondary">
                Shipping Policy
              </Link>
              <Link href="/refund-policy" className="pf-btn pf-btn--secondary">
                Refund Policy
              </Link>
              <Link href="/register" className="pf-btn pf-btn--ghost">
                Register Pharmacy
              </Link>
            </div>
          </section>
        </div>
      </div>
    </PublicShell>
  );
}

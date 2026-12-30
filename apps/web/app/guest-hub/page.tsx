"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import {
  ArrowUpRight,
  Clock,
  FileCheck2,
  Lock,
  SearchX,
  ShieldCheck,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { useLang } from "../../components/ThemeLangBar";

type GuestSystemState = "restricted" | "pending" | "empty";

const TOUCHPOINTS = [
  { cat: "1. Public Entry", catBn: "১. পাবলিক এন্ট্রি", title: "Guest Landing Page", titleBn: "গেস্ট ল্যান্ডিং পেজ", href: "/" },
  { cat: "2. Catalog", catBn: "২. ক্যাটালগ", title: "Limited Catalog Preview", titleBn: "সীমিত ক্যাটালগ প্রিভিউ", href: "/catalogue" },
  { cat: "3. Information", catBn: "৩. তথ্য", title: "Public Medicine Info", titleBn: "পাবলিক ওষুধের তথ্য", href: "/how-it-works" },
  { cat: "4. Research", catBn: "৪. গবেষণা", title: "Research Center Access", titleBn: "রিসার্চ সেন্টার অ্যাক্সেস", href: "/knowledge-center" },
  { cat: "5. Guidance", catBn: "৫. নির্দেশিকা", title: "Registration Guidance", titleBn: "নিবন্ধন নির্দেশিকা", href: "/guest-hub" },
  { cat: "6. Sign In", catBn: "৬. সাইন ইন", title: "Partner Login", titleBn: "পার্টনার লগইন", href: "/login" },
  { cat: "7. Recovery", catBn: "৭. পুনরুদ্ধার", title: "Password Recovery", titleBn: "পাসওয়ার্ড পুনরুদ্ধার", href: "/forgot-password" },
  { cat: "8. Apply", catBn: "৮. আবেদন", title: "Chemist Registration Form", titleBn: "কেমিস্ট নিবন্ধন ফর্ম", href: "/register" },
  { cat: "9. KYC & Invite", catBn: "৯. KYC ও আমন্ত্রণ", title: "Status & Invitation Accept", titleBn: "অবস্থা ও আমন্ত্রণ গ্রহণ", href: "/verification-status" },
  { cat: "10. Security", catBn: "১০. নিরাপত্তা", title: "Session Expiry", titleBn: "সেশন মেয়াদোত্তীর্ণ", href: "/login" },
  { cat: "11. Permissions", catBn: "১১. অনুমতি", title: "Access Restriction", titleBn: "অ্যাক্সেস সীমাবদ্ধতা", href: "/access-denied" },
  { cat: "12. Help", catBn: "১২. সহায়তা", title: "Support Contact", titleBn: "সহায়তা যোগাযোগ", href: "/support" },
];

export default function GuestHubPage() {
  const [systemState, setSystemState] = useState<GuestSystemState>("restricted");
  const [query, setQuery] = useState("");
  const lang = useLang();
  const isBn = lang === "bn";

  const filteredTouchpoints = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return TOUCHPOINTS;
    return TOUCHPOINTS.filter(
      (item) =>
        item.title.toLowerCase().includes(q) ||
        item.titleBn.toLowerCase().includes(q) ||
        item.cat.toLowerCase().includes(q) ||
        item.catBn.toLowerCase().includes(q) ||
        item.href.toLowerCase().includes(q)
    );
  }, [query]);

  return (
    <PublicShell>
      <div className="pf-section-stack-lg" data-no-translate="true">
        {/* 1. Guest vs Verified Shopkeeper Hero */}
        <section className="pf-pub-hero" aria-labelledby="guest-title">
          <div className="pf-pub-hero__content">
            <span className="pf-badge pf-badge--info">
              {isBn ? "গেস্ট ব্রাউজিং মোড" : "Guest Browsing Mode"}
            </span>
            <h1 id="guest-title" className="pf-pub-hero__title">
              {isBn
                ? "গেস্ট হিসেবে ফার্মেসি ফ্যান্টাসি দেখুন, অথবা যাচাইকৃত দোকানদার হিসেবে যুক্ত হন।"
                : "Explore Pharmacy Fantasy as a Guest, or onboard as a Verified Shopkeeper."}
            </h1>
            <p className="pf-pub-hero__copy">
              {isBn
                ? "গেস্ট দর্শকরা পাবলিক ওষুধের তথ্য দেখতে, সীমিত ক্যাটালগ প্রিভিউ ব্রাউজ করতে এবং ফার্মাসিউটিক্যাল রিসার্চ সেন্টার পড়তে পারেন। পাইকারি ট্রেড মূল্য (PTR), ক্রেডিট সীমা, অর্ডার রেকর্ড, GST চালান এবং অন্যান্য কেমিস্টদের তথ্য সম্পূর্ণ সুরক্ষিত থাকে।"
                : "Guest visitors can review public medicine information, browse the limited catalog preview, and read the Pharmaceutical Research Center. Wholesale trade prices (PTR), credit limits, order records, GST invoices, and other chemists' information remain strictly protected."}
            </p>
            <div className="pf-pub-hero__actions">
              <Link href="/register" className="pf-btn pf-btn--primary">
                {isBn ? "কেমিস্ট নিবন্ধন শুরু করুন" : "Start Chemist Registration"}
              </Link>
              <Link href="/login" className="pf-btn pf-btn--secondary">
                {isBn ? "যাচাইকৃত অ্যাকাউন্টে সাইন ইন করুন" : "Sign In to Verified Account"}
              </Link>
              <Link href="/knowledge-center" className="pf-btn pf-btn--ghost">
                {isBn ? "রিসার্চ সেন্টার খুলুন" : "Open Research Center"}
              </Link>
            </div>
          </div>

          <aside className="pf-card" aria-label="Account verification summary">
            <div className="pf-card__header">
              <h2 className="pf-card__title">
                {isBn ? "অ্যাকাউন্ট যাচাইকরণ" : "Account Verification"}
              </h2>
              <span className="pf-badge pf-badge--warning">
                {isBn ? "ট্রেডের জন্য KYC প্রয়োজন" : "KYC Required for Trade"}
              </span>
            </div>
            <div className="pf-card__body pf-stack-sm">
              <p className="pf-text-sm">
                {isBn
                  ? "গেস্ট ব্রাউজিং থেকে যাচাইকৃত দোকানদার অ্যাকাউন্টে উন্নীত হতে, কমপ্লায়েন্স পর্যালোচনার জন্য আপনার ফর্ম 20/21 ড্রাগ লাইসেন্স এবং সক্রিয় GSTIN জমা দিন।"
                  : "To upgrade from Guest browsing to a Verified Shopkeeper account, submit your Form 20/21 Drug License and active GSTIN for compliance review."}
              </p>
              <div className="pf-pub-gated-box">
                <div className="pf-pub-gated-box__title">
                  <ShieldCheck size={15} className="pf-icon" aria-hidden="true" />
                  <span>{isBn ? "সুরক্ষিত পার্টনার ডেটা" : "Protected Partner Data"}</span>
                </div>
                <span className="pf-pub-gated-box__copy">
                  {isBn
                    ? "ট্রেড PTR, ক্রেডিট লাইন, ব্যক্তিগত অর্ডার এবং চালান কখনোই গেস্ট সেশনে দৃশ্যমান হয় না।"
                    : "Trade PTR, credit lines, private orders, and invoices are never visible to Guest sessions."}
                </span>
              </div>
              <Link href="/verification-status" className="pf-btn pf-btn--secondary">
                {isBn ? "নিবন্ধনের অবস্থা দেখুন" : "Check Registration Status"}
              </Link>
            </div>
          </aside>
        </section>

        {/* 2. Guest Browsing vs Verified Shopkeeper Comparison */}
        <section className="pf-pub-section" aria-labelledby="compare-heading">
          <div className="pf-pub-section__head">
            <div>
              <h2 id="compare-heading" className="pf-pub-section__title">
                {isBn
                  ? "গেস্ট ব্রাউজিং বনাম যাচাইকৃত দোকানদার অ্যাকাউন্ট"
                  : "Guest Browsing vs. Verified Shopkeeper Account"}
              </h2>
              <p className="pf-pub-section__lead">
                {isBn
                  ? "পাবলিক তথ্য এবং KYC-যাচাইকৃত B2B ট্রেড অ্যাক্সেসের মধ্যে স্পষ্ট সীমানা।"
                  : "Clear boundary between public information and KYC-verified B2B trade access."}
              </p>
            </div>
          </div>

          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead>
                <tr>
                  <th className="pf-table__th" scope="col">
                    {isBn ? "সুবিধা / ডেটা ক্ষেত্র" : "Capability / Data Area"}
                  </th>
                  <th className="pf-table__th" scope="col">
                    {isBn ? "গেস্ট ব্রাউজিং" : "Guest Browsing"}
                  </th>
                  <th className="pf-table__th" scope="col">
                    {isBn ? "যাচাইকৃত দোকানদার" : "Verified Shopkeeper"}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>
                      {isBn
                        ? "পাবলিক ওষুধের তথ্য ও রিসার্চ সেন্টার"
                        : "Public Medicine Info & Research Center"}
                    </strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">
                      {isBn ? "অ্যাক্সেসযোগ্য" : "Accessible"}
                    </span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">
                      {isBn ? "অ্যাক্সেসযোগ্য" : "Accessible"}
                    </span>
                  </td>
                </tr>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>
                      {isBn
                        ? "সীমিত ক্যাটালগ (সল্ট, HSN, মুদ্রিত MRP)"
                        : "Limited Catalog (Salt, HSN, Printed MRP)"}
                    </strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--info">
                      {isBn ? "শুধুমাত্র প্রিভিউ" : "Preview Only"}
                    </span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">
                      {isBn ? "সম্পূর্ণ ক্যাটালগ" : "Full Catalog"}
                    </span>
                  </td>
                </tr>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>
                      {isBn
                        ? "পাইকারি ট্রেড মূল্য (PTR) ও স্কিম"
                        : "Wholesale Trade Prices (PTR) & Schemes"}
                    </strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--danger">
                      {isBn ? "লুকানো / সীমাবদ্ধ" : "Hidden / Restricted"}
                    </span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">
                      {isBn ? "আনলক করা" : "Unlocked"}
                    </span>
                  </td>
                </tr>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>
                      {isBn
                        ? "ব্যক্তিগত ক্রেডিট সীমা, অর্ডার ও GST চালান"
                        : "Private Credit Limits, Orders & GST Invoices"}
                    </strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--danger">
                      {isBn ? "লুকানো / সীমাবদ্ধ" : "Hidden / Restricted"}
                    </span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">
                      {isBn ? "শুধুমাত্র নিজস্ব অ্যাকাউন্ট" : "Own Account Only"}
                    </span>
                  </td>
                </tr>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>
                      {isBn
                        ? "অন্যান্য কেমিস্টদের রেকর্ড বা মূল্য"
                        : "Other Chemists' Records or Pricing"}
                    </strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--danger">
                      {isBn ? "কখনোই প্রদর্শিত নয়" : "Never Exposed"}
                    </span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--danger">
                      {isBn ? "কঠোরভাবে বিচ্ছিন্ন" : "Strictly Isolated"}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        {/* 3. Helpful Empty, Restricted & Registration-Pending States */}
        <section className="pf-pub-section" aria-labelledby="states-heading">
          <div className="pf-pub-section__head">
            <div>
              <h2 id="states-heading" className="pf-pub-section__title">
                {isBn ? "গেস্ট ও অনবোর্ডিং সিস্টেম স্টেট" : "Guest & Onboarding System States"}
              </h2>
              <p className="pf-pub-section__lead">
                {isBn
                  ? "সুরক্ষিত ডেটা প্রকাশ না করে ফার্মেসি ফ্যান্টাসি কীভাবে ব্যবহারকারীদের নির্দেশনা দেয় তা দেখতে তিনটি নন-অথেনটিকেটেড স্টেটের মধ্যে পরিবর্তন করুন।"
                  : "Switch between the three core non-authenticated states to see how Pharmacy Fantasy guides users without exposing protected data."}
              </p>
            </div>
            <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Guest system states">
              <button
                type="button"
                role="tab"
                aria-selected={systemState === "restricted"}
                aria-controls="state-restricted"
                id="st-btn-restricted"
                className={`pf-tabs__tab ${
                  systemState === "restricted" ? "pf-tabs__tab--active" : ""
                }`}
                onClick={() => setSystemState("restricted")}
              >
                {isBn ? "সীমাবদ্ধ অ্যাক্সেস" : "Restricted Access"}
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={systemState === "pending"}
                aria-controls="state-pending"
                id="st-btn-pending"
                className={`pf-tabs__tab ${
                  systemState === "pending" ? "pf-tabs__tab--active" : ""
                }`}
                onClick={() => setSystemState("pending")}
              >
                {isBn ? "নিবন্ধন মুলতুবি" : "Registration Pending"}
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={systemState === "empty"}
                aria-controls="state-empty"
                id="st-btn-empty"
                className={`pf-tabs__tab ${
                  systemState === "empty" ? "pf-tabs__tab--active" : ""
                }`}
                onClick={() => setSystemState("empty")}
              >
                {isBn ? "খালি অনুসন্ধান স্টেট" : "Empty Search State"}
              </button>
            </div>
          </div>

          <div className="pf-tab-panels">
            <div
              id="state-restricted"
              className="pf-card pf-tabpanel pf-tabpanel--flush"
              role="tabpanel"
              aria-labelledby="st-btn-restricted"
              hidden={systemState !== "restricted"}
            >
              <div className="pf-card__body pf-stack-sm">
                <div className="pf-alert pf-alert--warning">
                  <Lock size={18} className="pf-icon" aria-hidden="true" />
                  <div>
                    <div className="pf-alert__title">
                      {isBn ? "পাইকারি ট্রেড ডেটা সীমাবদ্ধ" : "Wholesale Trade Data Restricted"}
                    </div>
                    <span>
                      {isBn
                        ? "আপনি বর্তমানে গেস্ট হিসেবে ব্রাউজ করছেন। পাইকারি PTR, ক্রেডিট সীমা, ব্যক্তিগত অর্ডার এবং GST চালানের জন্য একটি যাচাইকৃত দোকানদার অ্যাকাউন্ট প্রয়োজন।"
                        : "You are currently browsing as a Guest. Wholesale PTR, credit limits, private orders, and GST invoices require a verified Shopkeeper account."}
                    </span>
                  </div>
                </div>
                <div className="pf-pub-hero__actions">
                  <Link href="/login" className="pf-btn pf-btn--primary">
                    {isBn ? "সাইন ইন করুন" : "Sign In"}
                  </Link>
                  <Link href="/access-denied" className="pf-btn pf-btn--secondary">
                    {isBn ? "অ্যাক্সেস সীমাবদ্ধতার বিবরণ দেখুন" : "View Access Restriction Details"}
                  </Link>
                </div>
              </div>
            </div>

            <div
              id="state-pending"
              className="pf-card pf-tabpanel pf-tabpanel--flush"
              role="tabpanel"
              aria-labelledby="st-btn-pending"
              hidden={systemState !== "pending"}
            >
              <div className="pf-card__body pf-stack-sm">
                <div className="pf-alert pf-alert--info">
                  <Clock size={18} className="pf-icon" aria-hidden="true" />
                  <div>
                    <div className="pf-alert__title">
                      {isBn ? "নিবন্ধন যাচাইকরণ মুলতুবি আছে" : "Registration Pending Verification"}
                    </div>
                    <span>
                      {isBn
                        ? "আপনার ফর্ম 20/21 ড্রাগ লাইসেন্স এবং GSTIN কমপ্লায়েন্স পর্যালোচনার অধীনে রয়েছে। অনুমোদিত না হওয়া পর্যন্ত, আপনার অ্যাকাউন্ট গেস্ট প্রিভিউ মোডে থাকবে।"
                        : "Your Form 20/21 Drug License and GSTIN are under compliance review. Until approved, your account remains in Guest preview mode."}
                    </span>
                  </div>
                </div>
                <div className="pf-pub-hero__actions">
                  <Link href="/verification-status" className="pf-btn pf-btn--primary">
                    {isBn ? "নিবন্ধনের অবস্থা দেখুন" : "Check Registration Status"}
                  </Link>
                  <Link href="/support" className="pf-btn pf-btn--secondary">
                    {isBn ? "অনবোর্ডিং সহায়তায় যোগাযোগ করুন" : "Contact Onboarding Support"}
                  </Link>
                </div>
              </div>
            </div>

            <div
              id="state-empty"
              className="pf-empty pf-tabpanel pf-tabpanel--flush"
              role="tabpanel"
              aria-labelledby="st-btn-empty"
              hidden={systemState !== "empty"}
            >
              <span className="pf-empty__icon" aria-hidden="true">
                <SearchX size={22} className="pf-icon" aria-hidden="true" />
              </span>
              <h3 className="pf-empty__title">
                {isBn ? "কোনো পাবলিক ক্যাটালগ মিল পাওয়া যায়নি" : "No Public Catalog Matches Found"}
              </h3>
              <p className="pf-empty__desc">
                {isBn
                  ? "এই ফিল্টারের সাথে কোনো পাবলিক ফর্মুলেশন মেলেনি। অন্য জেনেরিক সল্টের নাম চেষ্টা করুন অথবা মেডিসিন নলেজ সেন্টার দেখুন।"
                  : "No public formulations match that filter. Try another generic salt name or explore the Medicine Knowledge Center."}
              </p>
              <Link href="/catalogue" className="pf-btn pf-btn--secondary">
                {isBn ? "ক্যাটালগ প্রিভিউ রিসেট করুন" : "Reset Catalog Preview"}
              </Link>
            </div>
          </div>
        </section>

        {/* 4. Complete Guest & Auth Directory */}
        <section className="pf-pub-section" aria-labelledby="dir-heading">
          <div className="pf-pub-section__head">
            <div>
              <h2 id="dir-heading" className="pf-pub-section__title">
                {isBn ? "সকল গেস্ট ও অনবোর্ডিং টাচপয়েন্ট" : "All Guest & Onboarding Touchpoints"}
              </h2>
              <p className="pf-pub-section__lead">
                {isBn
                  ? "গেস্ট যাত্রার প্রতিটি পাবলিক, অনবোর্ডিং, পুনরুদ্ধার এবং স্ট্যাটাস স্ক্রিনের সরাসরি লিঙ্ক।"
                  : "Direct links to every public, onboarding, recovery, and status screen in the Guest journey."}
              </p>
            </div>
            <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Onboarding quick actions">
              <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm">
                {isBn ? "কেমিস্ট নিবন্ধন" : "Register Chemist"}
              </Link>
              <Link href="/login" className="pf-btn pf-btn--secondary pf-btn--sm">
                {isBn ? "পার্টনার লগইন" : "Partner Login"}
              </Link>
            </div>
          </div>

          <div className="pub-kit-section" style={{ marginBottom: "var(--space-4)" }}>
            <div className="pf-input-group" style={{ maxWidth: "420px", marginBottom: "var(--space-3)" }}>
              <span className="pf-input-group__addon pf-input-group__addon--mono">KYC</span>
              <input
                type="search"
                className="pf-input"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder={
                  isBn
                    ? "অনবোর্ডিং টাচপয়েন্ট বা লাইসেন্স নিয়ম খুঁজুন..."
                    : "Search onboarding touchpoints or licence rules..."
                }
                aria-label="Filter onboarding touchpoints"
              />
            </div>
            <div className="pf-item-group pf-item-group--cards">
              <div className="pf-item-group__item">
                <div className="pf-item-group__lead">
                  <span className="pf-item-group__media">
                    <FileCheck2 size={18} className="pf-icon" aria-hidden="true" />
                  </span>
                  <div className="pf-item-group__body">
                    <div className="pf-item-group__title">
                      {isBn
                        ? "ফর্ম 20B / 21B ও GSTIN যাচাইকরণ"
                        : "Form 20B / 21B & GSTIN Verification"}
                    </div>
                    <div className="pf-item-group__meta">
                      {isBn
                        ? "ট্রেড PTR, ক্রেডিট লাইন এবং FEFO ব্যাচ অর্ডারিং আনলক করতে প্রয়োজন।"
                        : "Required to unlock trade PTR, credit lines, and FEFO batch ordering."}
                    </div>
                  </div>
                </div>
                <div className="pf-item-group__trailing">
                  <span className="pf-badge pf-badge--success">
                    {isBn ? "২৪ ঘণ্টা SLA" : "24h SLA"}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="pf-pub-grid-4">
            {filteredTouchpoints.map((item) => (
              <Link key={item.cat} href={item.href} className="pf-pub-related__item">
                <span className="pf-pub-related__item-head">
                  <span className="pf-pub-related__item-cat">
                    {isBn ? item.catBn : item.cat}
                  </span>
                  <ArrowUpRight
                    size={14}
                    className="pf-icon pf-pub-related__item-arrow"
                    aria-hidden="true"
                  />
                </span>
                <span className="pf-pub-related__item-title">
                  {isBn ? item.titleBn : item.title}
                </span>
              </Link>
            ))}
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ArrowRight, Lock, Menu, Pill, ShieldCheck, X } from "lucide-react";
import { ThemeLangBar, useLang } from "./ThemeLangBar";

const PUBLIC_NAV = [
  { label: "Home", labelBn: "হোম", href: "/" },
  { label: "Catalogue", labelBn: "ক্যাটালগ", href: "/catalogue" },
  { label: "Categories", labelBn: "বিভাগ", href: "/categories" },
  { label: "Track", labelBn: "ট্র্যাক", href: "/track" },
  { label: "Partner", labelBn: "পার্টনার", href: "/partner-enquiry" },
  { label: "All Pages", labelBn: "সব পেজ", href: "/guest-hub" },
];

const LANDING_NAV = [
  { label: "Overview", labelBn: "সংক্ষিপ্ত বিবরণ", href: "#platform-tabs", active: true },
  { label: "Catalogue", labelBn: "ক্যাটালগ", href: "/catalogue", active: false },
  { label: "Categories", labelBn: "বিভাগ", href: "/categories", active: false },
  { label: "Pharmacies", labelBn: "ফার্মেসি", href: "/for-retailers", active: false },
  { label: "How It Works", labelBn: "কীভাবে কাজ করে", href: "/how-it-works", active: false },
  { label: "All Pages", labelBn: "সব পেজ", href: "#directory", active: false },
  { label: "Support", labelBn: "সহায়তা", href: "/support", active: false },
];

function BrandCrossMark() {
  return (
    <svg
      viewBox="0 0 48 48"
      width="34"
      height="34"
      fill="none"
      role="img"
      aria-label="Pharmacy Fantasy Brand Mark"
      style={{ width: "34px", height: "34px", borderRadius: "var(--radius-avatar-org)", flexShrink: 0 }}
    >
      <rect x="2" y="2" width="44" height="44" rx="12" fill="#047857" />
      <rect
        x="2.75"
        y="2.75"
        width="42.5"
        height="42.5"
        rx="11.25"
        stroke="#10B981"
        strokeOpacity="0.4"
        strokeWidth="1.5"
      />
      <path
        d="M21 11.5C21 10.67 21.67 10 22.5 10H25.5C26.33 10 27 10.67 27 11.5V21H36.5C37.33 21 38 21.67 38 22.5V25.5C38 26.33 37.33 27 36.5 27H27V36.5C27 37.33 26.33 38 25.5 38H22.5C21.67 38 21 37.33 21 36.5V27H11.5C10.67 27 10 26.33 10 25.5V22.5C10 21.67 10.67 21 11.5 21H21V11.5Z"
        fill="#FFFFFF"
      />
      <circle cx="24" cy="24" r="4" fill="#047857" />
      <circle cx="24" cy="24" r="2" fill="#34D399" />
    </svg>
  );
}

export function PublicShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const lang = useLang();
  const isBn = lang === "bn";
  const isLanding = pathname === "/";

  if (isLanding) {
    return (
      <div className="pub-shell">
        <header className="pf-role-topbar pub-role-topbar" data-role-topbar data-no-translate="true">
          <div className="pf-role-topbar__strip pf-role-topbar__strip--success" data-no-translate="true">
            <div className="pf-role-topbar__left">
              <span className="pf-inline-sm">
                <ShieldCheck size={14} className="pf-icon" strokeWidth={1.75} aria-hidden="true" />
                <span>
                  {isBn
                    ? "লাইসেন্স-ভিত্তিক B2B পাইকারি · ফর্ম 20B / 21B ও GSTIN যাচাইকৃত"
                    : "License-Gated B2B Wholesale · Form 20B / 21B & GSTIN Verified"}
                </span>
              </span>
            </div>
            <div className="pf-role-topbar__right">
              <span className="pf-inline-sm pub-hide-mobile">
                <Lock size={13} className="pf-icon" strokeWidth={1.75} aria-hidden="true" />
                <span>
                  {isBn
                    ? "KYC লগইনের আগে ট্রেড PTR ও ব্যাচ স্টক সুরক্ষিত"
                    : "Trade PTR & batch stock protected until KYC login"}
                </span>
              </span>
              <Link href="/catalogue" className="pf-btn pf-btn--ghost pf-btn--sm pub-topbar-cta">
                <span>{isBn ? "ক্যাটালগ দেখুন" : "Browse Catalogue"}</span>
                <ArrowRight size={13} className="pf-icon" strokeWidth={1.75} aria-hidden="true" />
              </Link>
            </div>
          </div>

          <div className="pf-role-topbar__main">
            <div className="pf-role-topbar__left">
              <a href="#main-content" className="pub-brand">
                <BrandCrossMark />
                <span>
                  <span className="pub-brand-title">Pharmacy Fantasy</span>
                  <span className="pub-brand-sub pf-role-topbar__hide-collapsed">
                    B2B Pharmaceutical Distribution
                  </span>
                </span>
              </a>

              <nav className="pub-nav" aria-label="Public main navigation">
                {LANDING_NAV.map((item) =>
                  item.href.startsWith("#") ? (
                    <a
                      key={item.label}
                      href={item.href}
                      aria-current={item.active ? "page" : undefined}
                    >
                      {isBn ? item.labelBn : item.label}
                    </a>
                  ) : (
                    <Link key={item.label} href={item.href}>
                      {isBn ? item.labelBn : item.label}
                    </Link>
                  )
                )}
              </nav>
            </div>

            <div className="pf-role-topbar__right">
              <span className="pf-role-topbar__pill pf-role-topbar__pill--emerald pf-role-topbar__hide-collapsed pub-hide-mobile">
                <ShieldCheck size={13} className="pf-icon" strokeWidth={1.75} aria-hidden="true" />
                <span>KYC Portal</span>
              </span>
              <ThemeLangBar iconOnlyTheme />
              <div
                className="pf-btn-group pf-btn-group--attached pub-hide-mobile"
                role="group"
                aria-label="Partner account actions"
              >
                <Link href="/login" className="pf-btn pf-btn--secondary pf-btn--sm">
                  {isBn ? "পার্টনার লগইন" : "Partner Login"}
                </Link>
                <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm">
                  {isBn ? "ফার্মেসি নিবন্ধন" : "Register Pharmacy"}
                </Link>
              </div>
              <button
                type="button"
                id="pub-menu-btn"
                className="pf-btn pf-btn--secondary pf-btn--sm pub-menu-btn"
                aria-expanded={mobileOpen}
                aria-controls="pub-mobile-menu"
                onClick={() => setMobileOpen((prev) => !prev)}
              >
                {mobileOpen ? (
                  <X size={16} className="pf-icon" aria-hidden="true" />
                ) : (
                  <Menu size={16} className="pf-icon" aria-hidden="true" />
                )}
                <span>Menu</span>
              </button>
            </div>
          </div>

          <nav
            id="pub-mobile-menu"
            className={`pub-mobile-drawer ${mobileOpen ? "is-open" : ""}`}
            aria-label="Mobile navigation"
          >
            <a
              href="#platform-tabs"
              className="pf-btn pf-btn--ghost pf-justify-start"
              aria-current="page"
              onClick={() => setMobileOpen(false)}
            >
              Platform Overview
            </a>
            <Link
              href="/catalogue"
              className="pf-btn pf-btn--ghost pf-justify-start"
              onClick={() => setMobileOpen(false)}
            >
              Public Catalogue
            </Link>
            <Link
              href="/categories"
              className="pf-btn pf-btn--ghost pf-justify-start"
              onClick={() => setMobileOpen(false)}
            >
              Therapeutic Categories
            </Link>
            <Link
              href="/brands"
              className="pf-btn pf-btn--ghost pf-justify-start"
              onClick={() => setMobileOpen(false)}
            >
              Brands &amp; Manufacturers
            </Link>
            <Link
              href="/for-retailers"
              className="pf-btn pf-btn--ghost pf-justify-start"
              onClick={() => setMobileOpen(false)}
            >
              For Pharmacies &amp; Distributors
            </Link>
            <Link
              href="/how-it-works"
              className="pf-btn pf-btn--ghost pf-justify-start"
              onClick={() => setMobileOpen(false)}
            >
              How It Works
            </Link>
            <a
              href="#directory"
              className="pf-btn pf-btn--ghost pf-justify-start"
              onClick={() => setMobileOpen(false)}
            >
              All Portals &amp; Pages
            </a>
            <Link
              href="/support"
              className="pf-btn pf-btn--ghost pf-justify-start"
              onClick={() => setMobileOpen(false)}
            >
              Public Support
            </Link>
            <Link
              href="/partner-enquiry"
              className="pf-btn pf-btn--ghost pf-justify-start"
              onClick={() => setMobileOpen(false)}
            >
              Contact &amp; Enquiry
            </Link>
            <div className="pf-btn-group pf-btn-group--equal" style={{ paddingTop: "var(--space-2)" }}>
              <Link
                href="/login"
                className="pf-btn pf-btn--secondary"
                onClick={() => setMobileOpen(false)}
              >
                Partner Login
              </Link>
              <Link
                href="/register"
                className="pf-btn pf-btn--primary"
                onClick={() => setMobileOpen(false)}
              >
                Register Pharmacy
              </Link>
            </div>
          </nav>
        </header>

        <main id="main-content" className="pub-main pf-section-stack-lg">
          {children}
        </main>

        <footer className="pf-role-footer pub-role-footer" data-role-footer data-no-translate="true">
          <div className="pf-role-footer__main">
            <div className="pf-role-footer__left">
              <span style={{ fontSize: "var(--text-caption)", color: "var(--text-secondary)" }}>
                {isBn
                  ? "© ২০২৬ ফার্মেসি ফ্যান্টাসি • পাবলিক তথ্য পোর্টাল"
                  : "© 2026 Pharmacy Fantasy • Public Information Portal"}
              </span>
            </div>
            <div className="pf-role-footer__right">
              <nav className="pf-role-footer__links" aria-label="Compact public legal links">
                <Link href="/privacy" className="pf-role-footer__link">
                  {isBn ? "গোপনীয়তা" : "Privacy"}
                </Link>
                <Link href="/terms" className="pf-role-footer__link">
                  {isBn ? "শর্তাবলী" : "Terms"}
                </Link>
                <Link href="/support" className="pf-role-footer__link">
                  {isBn ? "সহায়তা" : "Support"}
                </Link>
              </nav>
            </div>
          </div>
        </footer>
      </div>
    );
  }

  return (
    <div className="pf-pub-shell">
      <div className="pf-role-topbar__strip pf-role-topbar__strip--success" data-no-translate="true">
        <div className="pf-role-topbar__left">
          <span className="pf-inline-sm">
            <ShieldCheck size={14} strokeWidth={1.75} aria-hidden="true" />
            <span>
              {isBn
                ? "লাইসেন্স-ভিত্তিক B2B পাইকারি · ফর্ম 20B / 21B ও GSTIN যাচাইকৃত"
                : "License-Gated B2B Wholesale · Form 20B / 21B & GSTIN Verified"}
            </span>
          </span>
        </div>
        <div className="pf-role-topbar__right">
          <span className="pf-inline-sm pf-pub-hide-mobile">
            <Lock size={13} strokeWidth={1.75} aria-hidden="true" />
            <span>
              {isBn
                ? "KYC লগইনের আগে ট্রেড PTR ও ব্যাচ স্টক সুরক্ষিত"
                : "Trade PTR & batch stock protected until KYC login"}
            </span>
          </span>
          <Link href="/catalogue" className="pf-btn pf-btn--ghost pf-btn--sm">
            <span>{isBn ? "ক্যাটালগ দেখুন" : "Browse Catalogue"}</span>
            <ArrowRight size={13} strokeWidth={1.75} aria-hidden="true" />
          </Link>
        </div>
      </div>

      <header className="pf-pub-header" data-no-translate="true">
        <div className="pf-pub-container pf-pub-header__inner">
          <Link href="/" className="pf-pub-brand">
            <span className="pf-pub-brand__mark" aria-hidden="true">
              <Pill size={18} strokeWidth={1.75} />
            </span>
            <span>
              <span className="pf-pub-brand__title">
                {isBn ? "ফার্মেসি ফ্যান্টাসি" : "Pharmacy Fantasy"}
              </span>
              <span className="pf-pub-brand__sub">
                {isBn ? "B2B ফার্মাসিউটিক্যাল ডিস্ট্রিবিউশন" : "B2B Pharmaceutical Distribution"}
              </span>
            </span>
          </Link>

          <nav className="pf-pub-nav" aria-label="Public portal navigation">
            {PUBLIC_NAV.map((item) => {
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  aria-current={active ? "page" : undefined}
                  className={`pf-pub-nav__link ${active ? "pf-pub-nav__link--active" : ""}`}
                >
                  {isBn ? item.labelBn : item.label}
                </Link>
              );
            })}
          </nav>

          <div className="pf-pub-header__actions">
            <ThemeLangBar />
            <Link href="/login" className="pf-btn pf-btn--outline pf-btn--sm pf-pub-hide-mobile">
              {isBn ? "সাইন ইন" : "Sign In"}
            </Link>
            <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm pf-pub-hide-mobile">
              {isBn ? "নিবন্ধন" : "Register"}
            </Link>
            <button
              type="button"
              className="pf-icon-btn pf-icon-btn--ghost pf-pub-menu-btn"
              aria-label={mobileOpen ? "Close menu" : "Open menu"}
              aria-expanded={mobileOpen}
              onClick={() => setMobileOpen((prev) => !prev)}
            >
              {mobileOpen ? <X size={18} /> : <Menu size={18} />}
            </button>
          </div>
        </div>

        <nav
          className={`pf-pub-mobile-drawer ${mobileOpen ? "is-open" : ""}`}
          aria-label="Mobile public navigation"
        >
          {PUBLIC_NAV.map((item) => {
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`pf-pub-mobile-drawer__link ${active ? "pf-pub-mobile-drawer__link--active" : ""}`}
                onClick={() => setMobileOpen(false)}
              >
                {isBn ? item.labelBn : item.label}
              </Link>
            );
          })}
          <div className="pf-btn-group pf-btn-group--attached">
            <Link href="/login" className="pf-btn pf-btn--outline pf-btn--sm" onClick={() => setMobileOpen(false)}>
              {isBn ? "সাইন ইন" : "Sign In"}
            </Link>
            <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm" onClick={() => setMobileOpen(false)}>
              {isBn ? "নিবন্ধন" : "Register"}
            </Link>
          </div>
        </nav>
      </header>

      <main id="main-content" className="pf-pub-main">
        <div className="pf-pub-container">{children}</div>
      </main>

      <footer className="pf-role-footer pub-role-footer" data-role-footer>
        <div className="pf-role-footer__main">
          <div className="pf-role-footer__left">
            <span className="pf-auth-copyright">
              {isBn
                ? "© ২০২৬ ফার্মেসি ফ্যান্টাসি · পশ্চিমবঙ্গ B2B ডিস্ট্রিবিউশন"
                : "© 2026 Pharmacy Fantasy · West Bengal B2B Distribution"}
            </span>
          </div>
          <div className="pf-role-footer__right">
            <nav className="pf-role-footer__links" aria-label="Footer quick links">
              <Link href="/about" className="pf-role-footer__link">{isBn ? "আমাদের সম্পর্কে" : "About"}</Link>
              <Link href="/how-it-works" className="pf-role-footer__link">{isBn ? "কীভাবে অর্ডার করবেন" : "How Ordering Works"}</Link>
              <Link href="/for-retailers" className="pf-role-footer__link">{isBn ? "খুচরা বিক্রেতা" : "Retailers"}</Link>
              <Link href="/for-distributors" className="pf-role-footer__link">{isBn ? "পরিবেশক" : "Distributors"}</Link>
              <Link href="/knowledge-center" className="pf-role-footer__link">{isBn ? "জ্ঞান কেন্দ্র" : "Knowledge Center"}</Link>
              <Link href="/faq" className="pf-role-footer__link">{isBn ? "প্রশ্নোত্তর" : "FAQ"}</Link>
              <Link href="/refund-policy" className="pf-role-footer__link">{isBn ? "রিফান্ড নীতি" : "Refund Policy"}</Link>
              <Link href="/shipping-policy" className="pf-role-footer__link">{isBn ? "কোল্ড-চেইন" : "Cold-Chain"}</Link>
              <Link href="/privacy" className="pf-role-footer__link">{isBn ? "গোপনীয়তা" : "Privacy"}</Link>
              <Link href="/terms" className="pf-role-footer__link">{isBn ? "শর্তাবলী" : "Terms"}</Link>
              <Link href="/support" className="pf-role-footer__link">{isBn ? "সহায়তা" : "Support"}</Link>
            </nav>
          </div>
        </div>
      </footer>
    </div>
  );
}

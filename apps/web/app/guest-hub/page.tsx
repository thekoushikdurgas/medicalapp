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

type GuestSystemState = "restricted" | "pending" | "empty";

const TOUCHPOINTS = [
  { cat: "1. Public Entry", title: "Guest Landing Page", href: "/" },
  { cat: "2. Catalog", title: "Limited Catalog Preview", href: "/catalogue" },
  { cat: "3. Information", title: "Public Medicine Info", href: "/how-it-works" },
  { cat: "4. Research", title: "Research Center Access", href: "/knowledge-center" },
  { cat: "5. Guidance", title: "Registration Guidance", href: "/guest-hub" },
  { cat: "6. Sign In", title: "Partner Login", href: "/login" },
  { cat: "7. Recovery", title: "Password Recovery", href: "/forgot-password" },
  { cat: "8. Apply", title: "Chemist Registration Form", href: "/register" },
  { cat: "9. KYC & Invite", title: "Status & Invitation Accept", href: "/verification-status" },
  { cat: "10. Security", title: "Session Expiry", href: "/login" },
  { cat: "11. Permissions", title: "Access Restriction", href: "/access-denied" },
  { cat: "12. Help", title: "Support Contact", href: "/support" },
];

export default function GuestHubPage() {
  const [systemState, setSystemState] = useState<GuestSystemState>("restricted");
  const [query, setQuery] = useState("");

  const filteredTouchpoints = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return TOUCHPOINTS;
    return TOUCHPOINTS.filter(
      (item) =>
        item.title.toLowerCase().includes(q) ||
        item.cat.toLowerCase().includes(q) ||
        item.href.toLowerCase().includes(q)
    );
  }, [query]);

  return (
    <PublicShell>
      <div className="pf-section-stack-lg">
        {/* 1. Guest vs Verified Shopkeeper Hero */}
        <section className="pf-pub-hero" aria-labelledby="guest-title">
          <div className="pf-pub-hero__content">
            <span className="pf-badge pf-badge--info">Guest Browsing Mode</span>
            <h1 id="guest-title" className="pf-pub-hero__title">
              Explore Pharmacy Fantasy as a Guest, or onboard as a Verified Shopkeeper.
            </h1>
            <p className="pf-pub-hero__copy">
              Guest visitors can review public medicine information, browse the limited catalog
              preview, and read the Pharmaceutical Research Center. Wholesale trade prices (PTR),
              credit limits, order records, GST invoices, and other chemists&apos; information
              remain strictly protected.
            </p>
            <div className="pf-pub-hero__actions">
              <Link href="/register" className="pf-btn pf-btn--primary">
                Start Chemist Registration
              </Link>
              <Link href="/login" className="pf-btn pf-btn--secondary">
                Sign In to Verified Account
              </Link>
              <Link href="/knowledge-center" className="pf-btn pf-btn--ghost">
                Open Research Center
              </Link>
            </div>
          </div>

          <aside className="pf-card" aria-label="Account verification summary">
            <div className="pf-card__header">
              <h2 className="pf-card__title">Account Verification</h2>
              <span className="pf-badge pf-badge--warning">KYC Required for Trade</span>
            </div>
            <div className="pf-card__body pf-stack-sm">
              <p className="pf-text-sm">
                To upgrade from Guest browsing to a Verified Shopkeeper account, submit your Form
                20/21 Drug License and active GSTIN for compliance review.
              </p>
              <div className="pf-pub-gated-box">
                <div className="pf-pub-gated-box__title">
                  <ShieldCheck size={15} className="pf-icon" aria-hidden="true" />
                  <span>Protected Partner Data</span>
                </div>
                <span className="pf-pub-gated-box__copy">
                  Trade PTR, credit lines, private orders, and invoices are never visible to Guest
                  sessions.
                </span>
              </div>
              <Link href="/verification-status" className="pf-btn pf-btn--secondary">
                Check Registration Status
              </Link>
            </div>
          </aside>
        </section>

        {/* 2. Guest Browsing vs Verified Shopkeeper Comparison */}
        <section className="pf-pub-section" aria-labelledby="compare-heading">
          <div className="pf-pub-section__head">
            <div>
              <h2 id="compare-heading" className="pf-pub-section__title">
                Guest Browsing vs. Verified Shopkeeper Account
              </h2>
              <p className="pf-pub-section__lead">
                Clear boundary between public information and KYC-verified B2B trade access.
              </p>
            </div>
          </div>

          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead>
                <tr>
                  <th className="pf-table__th" scope="col">
                    Capability / Data Area
                  </th>
                  <th className="pf-table__th" scope="col">
                    Guest Browsing
                  </th>
                  <th className="pf-table__th" scope="col">
                    Verified Shopkeeper
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>Public Medicine Info &amp; Research Center</strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">Accessible</span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">Accessible</span>
                  </td>
                </tr>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>Limited Catalog (Salt, HSN, Printed MRP)</strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--info">Preview Only</span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">Full Catalog</span>
                  </td>
                </tr>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>Wholesale Trade Prices (PTR) &amp; Schemes</strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--danger">Hidden / Restricted</span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">Unlocked</span>
                  </td>
                </tr>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>Private Credit Limits, Orders &amp; GST Invoices</strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--danger">Hidden / Restricted</span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--success">Own Account Only</span>
                  </td>
                </tr>
                <tr className="pf-table__row">
                  <td className="pf-table__td">
                    <strong>Other Chemists&apos; Records or Pricing</strong>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--danger">Never Exposed</span>
                  </td>
                  <td className="pf-table__td">
                    <span className="pf-badge pf-badge--danger">Strictly Isolated</span>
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
                Guest &amp; Onboarding System States
              </h2>
              <p className="pf-pub-section__lead">
                Switch between the three core non-authenticated states to see how Pharmacy Fantasy
                guides users without exposing protected data.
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
                Restricted Access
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
                Registration Pending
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
                Empty Search State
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
                    <div className="pf-alert__title">Wholesale Trade Data Restricted</div>
                    <span>
                      You are currently browsing as a Guest. Wholesale PTR, credit limits, private
                      orders, and GST invoices require a verified Shopkeeper account.
                    </span>
                  </div>
                </div>
                <div className="pf-pub-hero__actions">
                  <Link href="/login" className="pf-btn pf-btn--primary">
                    Sign In
                  </Link>
                  <Link href="/access-denied" className="pf-btn pf-btn--secondary">
                    View Access Restriction Details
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
                    <div className="pf-alert__title">Registration Pending Verification</div>
                    <span>
                      Your Form 20/21 Drug License and GSTIN are under compliance review. Until
                      approved, your account remains in Guest preview mode.
                    </span>
                  </div>
                </div>
                <div className="pf-pub-hero__actions">
                  <Link href="/verification-status" className="pf-btn pf-btn--primary">
                    Check Registration Status
                  </Link>
                  <Link href="/support" className="pf-btn pf-btn--secondary">
                    Contact Onboarding Support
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
              <h3 className="pf-empty__title">No Public Catalog Matches Found</h3>
              <p className="pf-empty__desc">
                No public formulations match that filter. Try another generic salt name or explore
                the Medicine Knowledge Center.
              </p>
              <Link href="/catalogue" className="pf-btn pf-btn--secondary">
                Reset Catalog Preview
              </Link>
            </div>
          </div>
        </section>

        {/* 4. Complete Guest & Auth Directory */}
        <section className="pf-pub-section" aria-labelledby="dir-heading">
          <div className="pf-pub-section__head">
            <div>
              <h2 id="dir-heading" className="pf-pub-section__title">
                All Guest &amp; Onboarding Touchpoints
              </h2>
              <p className="pf-pub-section__lead">
                Direct links to every public, onboarding, recovery, and status screen in the Guest
                journey.
              </p>
            </div>
            <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Onboarding quick actions">
              <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm">
                Register Chemist
              </Link>
              <Link href="/login" className="pf-btn pf-btn--secondary pf-btn--sm">
                Partner Login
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
                placeholder="Search onboarding touchpoints or licence rules..."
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
                      Form 20B / 21B &amp; GSTIN Verification
                    </div>
                    <div className="pf-item-group__meta">
                      Required to unlock trade PTR, credit lines, and FEFO batch ordering.
                    </div>
                  </div>
                </div>
                <div className="pf-item-group__trailing">
                  <span className="pf-badge pf-badge--success">24h SLA</span>
                </div>
              </div>
            </div>
          </div>

          <div className="pf-pub-grid-4">
            {filteredTouchpoints.map((item) => (
              <Link key={item.cat} href={item.href} className="pf-pub-related__item">
                <span className="pf-pub-related__item-head">
                  <span className="pf-pub-related__item-cat">{item.cat}</span>
                  <ArrowUpRight
                    size={14}
                    className="pf-icon pf-pub-related__item-arrow"
                    aria-hidden="true"
                  />
                </span>
                <span className="pf-pub-related__item-title">{item.title}</span>
              </Link>
            ))}
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { ApiClientError } from "../lib/api";
import { fetchPublicCatalogue, type PublicProductItem } from "../lib/public";
import {
  AlertTriangle,
  ArrowRight,
  Building2,
  ChevronRight,
  Compass,
  Factory,
  FileText,
  Hospital,
  Layers,
  LayoutGrid,
  LifeBuoy,
  Lock,
  Package,
  Pill,
  Search,
  ShieldCheck,
  Store,
  Thermometer,
} from "lucide-react";
import { PublicShell } from "../components/PublicShell";

type PlatformTabId = "roles" | "workflow" | "compliance";
type DirectoryTabId = "portals" | "auth" | "shared" | "qa";
type StorageFilter = "all" | "ambient" | "cold";

function formatMrp(mrp?: string | null): string {
  if (!mrp) return "—";
  const parsed = Number(mrp);
  if (!Number.isFinite(parsed)) return `₹ ${mrp}`;
  return `₹ ${parsed.toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

function getScheduleBadge(sku: PublicProductItem): { label: string; variant: "info" | "neutral" } {
  if (sku.requiresColdChain) {
    return { label: "2–8°C Cold-Chain", variant: "info" };
  }
  const sched = (sku.drugSchedule || "").trim().toUpperCase();
  if (sched === "H") return { label: "Schedule H", variant: "neutral" };
  if (sched === "H1") return { label: "Schedule H1", variant: "neutral" };
  if (sched === "G") return { label: "Schedule G", variant: "neutral" };
  if (sched === "X") return { label: "Schedule X", variant: "neutral" };
  if (sched && sched !== "NONE" && sched !== "OTC") {
    return { label: `Schedule ${sched}`, variant: "neutral" };
  }
  return { label: "OTC", variant: "neutral" };
}

function ItemLinkRow({
  href,
  title,
  meta,
}: {
  href: string;
  title: string;
  meta: string;
}) {
  return (
    <Link href={href} className="pf-item-group__item" style={{ textDecoration: "none" }}>
      <span className="pf-item-group__body">
        <span className="pf-item-group__title">{title}</span>
        <span className="pf-item-group__meta">{meta}</span>
      </span>
      <ArrowRight size={14} className="pf-icon" aria-hidden="true" />
    </Link>
  );
}

function SitemapLinkRow({ href, label }: { href: string; label: string }) {
  return (
    <Link href={href} className="pub-sitemap__link">
      <span>{label}</span>
      <ChevronRight size={14} className="pf-icon pub-sitemap__chevron" aria-hidden="true" />
    </Link>
  );
}

export default function HomePage() {
  const [platformTab, setPlatformTab] = useState<PlatformTabId>("roles");
  const [directoryTab, setDirectoryTab] = useState<DirectoryTabId>("portals");
  const [skuSearch, setSkuSearch] = useState("");
  const [storageFilter, setStorageFilter] = useState<StorageFilter>("all");
  const [skus, setSkus] = useState<PublicProductItem[]>([]);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [catalogError, setCatalogError] = useState<string | null>(null);

  const loadPreviewCatalogue = useCallback(async () => {
    setCatalogLoading(true);
    setCatalogError(null);
    try {
      const res = await fetchPublicCatalogue("", 15);
      setSkus(res.nodes);
    } catch (err) {
      setCatalogError(
        err instanceof ApiClientError
          ? err.message
          : "Unable to load public catalogue preview from server."
      );
      setSkus([]);
    } finally {
      setCatalogLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadPreviewCatalogue();
  }, [loadPreviewCatalogue]);

  const filteredSkus = useMemo(() => {
    const q = skuSearch.trim().toLowerCase();
    return skus.filter((sku) => {
      const isCold = Boolean(sku.requiresColdChain);
      if (storageFilter === "cold" && !isCold) return false;
      if (storageFilter === "ambient" && isCold) return false;
      if (!q) return true;
      const haystack = [
        sku.name,
        sku.genericName,
        sku.packLabel,
        sku.manufacturerName,
        sku.brandName,
        sku.categoryName,
      ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();
      return haystack.includes(q);
    });
  }, [skus, skuSearch, storageFilter]);

  return (
    <PublicShell>
      <div id="pf-state-live" className="pf-section-stack-lg">
        {/* 1. Hero Section */}
        <section className="pub-hero" aria-labelledby="hero-title">
          <div className="pf-stack-md">
            <div>
              <span className="pf-badge pf-badge--success">
                B2B Pharmaceutical Distribution Platform
              </span>
            </div>
            <h1 id="hero-title" style={{ margin: 0 }}>
              Compliant medicine wholesale built for licensed retail chemists.
            </h1>
            <p style={{ margin: 0 }}>
              Pharmacy Fantasy connects verified retail pharmacies, institutional buyers, and
              regional distribution hubs on a single structured B2B platform—designed around FEFO
              batch traceability, GST e-invoicing, and temperature-monitored fulfilment.
            </p>
            <div className="pf-btn-group" role="group" aria-label="Primary platform actions">
              <Link href="/register" className="pf-btn pf-btn--primary">
                Start Retail Chemist Onboarding
              </Link>
              <a href="#catalog" className="pf-btn pf-btn--secondary">
                Explore Public Catalog
              </a>
              <a href="#platform-tabs" className="pf-btn pf-btn--ghost">
                Platform Overview
              </a>
            </div>
            <div
              className="pf-stack-xs"
              style={{
                paddingTop: "var(--space-2)",
                fontSize: "var(--text-caption)",
                color: "var(--text-secondary)",
              }}
            >
              <span className="pf-inline-sm">
                <ShieldCheck
                  size={14}
                  className="pf-icon"
                  style={{ color: "var(--primary-color)" }}
                  aria-hidden="true"
                />
                <span>License-gated B2B trade access</span>
              </span>
              <span className="pf-inline-sm">
                <Thermometer
                  size={14}
                  className="pf-icon"
                  style={{ color: "var(--primary-color)" }}
                  aria-hidden="true"
                />
                <span>Ambient &amp; 2–8°C cold-chain handling</span>
              </span>
              <span className="pf-inline-sm">
                <FileText
                  size={14}
                  className="pf-icon"
                  style={{ color: "var(--primary-color)" }}
                  aria-hidden="true"
                />
                <span>HSN &amp; GST e-invoice ready</span>
              </span>
            </div>
          </div>

          {/* Confidentiality & Trade Data Guard */}
          <aside className="pf-card pf-card-lg" aria-label="Partner portal confidentiality notice">
            <div className="pf-split-row">
              <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                Partner Portal Access
              </h2>
              <span className="pf-badge pf-badge--info">KYC Required</span>
            </div>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
                lineHeight: 1.55,
              }}
            >
              To protect regulated pharmaceutical trade terms, wholesale PTR, scheme margins,
              credit limits, and live batch inventory counts are never exposed on public pages.
            </p>
            <div className="pub-gated-box">
              <div className="pub-gated-title">
                <Lock
                  size={15}
                  className="pf-icon"
                  style={{ color: "var(--primary-color)" }}
                  aria-hidden="true"
                />
                <span>Confidential Trade Data Protected</span>
              </div>
              <span className="pub-gated-copy">
                Sign in with your verified Form 20B/21B Drug License and GSTIN to view partner
                pricing and place replenishment orders.
              </span>
            </div>
            <Link href="/login" className="pf-btn pf-btn--primary pf-btn--full">
              Sign In to Partner Portal
            </Link>
          </aside>
        </section>

        {/* 1b. Platform Capabilities & Quick Entry Metrics */}
        <section aria-label="Platform capabilities overview" className="pf-grid-4 pf-grid-equal">
          <Link href="/catalogue" className="pf-resource-card">
            <div className="pf-resource-card__header">
              <span
                className="pf-resource-card__icon pf-resource-card__icon--success"
                aria-hidden="true"
              >
                <Pill size={18} className="pf-icon" />
              </span>
              <span className="pf-badge pf-badge--success">Catalog</span>
            </div>
            <div className="pf-resource-card__body">
              <h3 className="pf-resource-card__title">25+ Public Pages</h3>
              <p className="pf-resource-card__desc">
                Browse formulations, categories, brands, manufacturers &amp; policies.
              </p>
            </div>
            <div className="pf-resource-card__footer">
              <span className="pf-resource-card__meta">Public Directory</span>
              <span className="pf-resource-card__cta">Browse Catalog →</span>
            </div>
          </Link>

          <Link href="/login" className="pf-resource-card">
            <div className="pf-resource-card__header">
              <span
                className="pf-resource-card__icon pf-resource-card__icon--info"
                aria-hidden="true"
              >
                <LayoutGrid size={18} className="pf-icon" />
              </span>
              <span className="pf-badge pf-badge--info">Portals</span>
            </div>
            <div className="pf-resource-card__body">
              <h3 className="pf-resource-card__title">6 Role Workspaces</h3>
              <p className="pf-resource-card__desc">
                Retail Chemist, Warehouse, Operations, Super Admin, Rider &amp; Public.
              </p>
            </div>
            <div className="pf-resource-card__footer">
              <span className="pf-resource-card__meta">Role Access</span>
              <span className="pf-resource-card__cta">Select Portal →</span>
            </div>
          </Link>

          <Link href="/track" className="pf-resource-card pf-resource-card--info">
            <div className="pf-resource-card__header">
              <span
                className="pf-resource-card__icon pf-resource-card__icon--info"
                aria-hidden="true"
              >
                <Thermometer size={18} className="pf-icon" />
              </span>
              <span className="pf-badge pf-badge--info">Cold-Chain</span>
            </div>
            <div className="pf-resource-card__body">
              <h3 className="pf-resource-card__title">2–8°C &amp; FEFO</h3>
              <p className="pf-resource-card__desc">
                Batch-level expiry rotation, OTP handoff &amp; digital POD tracking.
              </p>
            </div>
            <div className="pf-resource-card__footer">
              <span className="pf-resource-card__meta">Validated Hubs</span>
              <span className="pf-resource-card__cta">Delivery SLA →</span>
            </div>
          </Link>

          <Link href="/register" className="pf-resource-card">
            <div className="pf-resource-card__header">
              <span className="pf-resource-card__icon" aria-hidden="true">
                <ShieldCheck size={18} className="pf-icon" />
              </span>
              <span className="pf-badge pf-badge--neutral">KYC</span>
            </div>
            <div className="pf-resource-card__body">
              <h3 className="pf-resource-card__title">20B / 21B &amp; GSTIN</h3>
              <p className="pf-resource-card__desc">
                100% license-verified wholesale access &amp; automated GST e-invoicing.
              </p>
            </div>
            <div className="pf-resource-card__footer">
              <span className="pf-resource-card__meta">24 hr Review</span>
              <span className="pf-resource-card__cta">Register Now →</span>
            </div>
          </Link>
        </section>

        {/* 1c. Public Pages & Catalog Directories */}
        <section id="explore-public" className="pf-stack-lg" aria-labelledby="explore-public-heading">
          <div className="pf-header-bar">
            <div className="pf-stack-xs">
              <h2
                id="explore-public-heading"
                style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}
              >
                Explore Public Pages &amp; Catalog Directories
              </h2>
              <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
                Jump directly to any public discovery page, therapeutic category, brand index, or
                partner solution.
              </p>
            </div>
            <a href="#directory" className="pf-btn pf-btn--secondary">
              Jump to All Portals →
            </a>
          </div>

          <div className="pf-grid-3 pf-grid-equal">
            <article className="pub-card">
              <div className="pf-split-row">
                <span className="pub-role-icon" aria-hidden="true">
                  <Layers size={20} className="pf-icon" />
                </span>
                <span className="pf-badge pf-badge--success">Catalog &amp; Taxonomy</span>
              </div>
              <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                Products &amp; Categories
              </h3>
              <p
                style={{
                  margin: 0,
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                Explore public SKU sheets, HSN/GST slabs, therapeutic classes, and cold-chain
                storage specs.
              </p>
              <div className="pf-item-group">
                <ItemLinkRow
                  href="/catalogue"
                  title="Full Products Catalogue"
                  meta="PUB-04 • Filterable public SKU directory"
                />
                <ItemLinkRow
                  href="/catalogue/product"
                  title="Product Detail View"
                  meta="PUB-05 • Composition, HSN & MRP"
                />
                <ItemLinkRow
                  href="/categories"
                  title="Therapeutic Categories"
                  meta="PUB-06 & PUB-07 • Category directory"
                />
              </div>
            </article>

            <article className="pub-card">
              <div className="pf-split-row">
                <span className="pub-role-icon" aria-hidden="true">
                  <Factory size={20} className="pf-icon" />
                </span>
                <span className="pf-badge pf-badge--info">Supply Network</span>
              </div>
              <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                Brands &amp; Manufacturers
              </h3>
              <p
                style={{
                  margin: 0,
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                Verify GMP-certified pharmaceutical manufacturers, ethical brands, and authorized
                stockist lines.
              </p>
              <div className="pf-item-group">
                <ItemLinkRow
                  href="/brands"
                  title="Pharma Brands Directory"
                  meta="PUB-08 & PUB-09 • Brand profiles"
                />
                <ItemLinkRow
                  href="/manufacturers"
                  title="Manufacturers Index"
                  meta="PUB-10 & PUB-11 • GMP & division lines"
                />
                <ItemLinkRow
                  href="/track"
                  title="Delivery & Cold-Chain Tracking"
                  meta="PUB-14 • Hub dispatch & OTP POD"
                />
              </div>
            </article>

            <article className="pub-card">
              <div className="pf-split-row">
                <span className="pub-role-icon" aria-hidden="true">
                  <Compass size={20} className="pf-icon" />
                </span>
                <span className="pf-badge pf-badge--neutral">Solutions &amp; Company</span>
              </div>
              <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                Platform &amp; Partner Guides
              </h3>
              <p
                style={{
                  margin: 0,
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                Learn how Pharmacy Fantasy serves retail chemists, wholesale distributors, and
                institutional buyers.
              </p>
              <div className="pf-item-group">
                <ItemLinkRow
                  href="/about"
                  title="About & How It Works"
                  meta="PUB-02 & PUB-03 • Platform mission & flow"
                />
                <ItemLinkRow
                  href="/for-retailers"
                  title="For Pharmacies & Distributors"
                  meta="PUB-12 & PUB-13 • Role benefits"
                />
                <ItemLinkRow
                  href="/partner-enquiry"
                  title="Become a Partner"
                  meta="PUB-25 • KYC onboarding & enquiry"
                />
              </div>
            </article>
          </div>
        </section>

        {/* 2. Tabbed Platform Overview (Roles, Workflow & Compliance) */}
        <section
          id="platform-tabs"
          className="pub-kit-section"
          aria-labelledby="platform-tabs-heading"
        >
          <div className="pf-header-bar">
            <div className="pf-stack-xs">
              <h2
                id="platform-tabs-heading"
                style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}
              >
                Platform Architecture &amp; Role Entry
              </h2>
              <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
                Switch between licensed partner roles, the 4-stage distribution workflow, and
                compliance standards.
              </p>
            </div>
            <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Platform overview sections">
              <button
                type="button"
                id="tab-roles"
                role="tab"
                aria-selected={platformTab === "roles"}
                aria-controls="panel-roles"
                tabIndex={platformTab === "roles" ? 0 : -1}
                className={`pf-tabs__tab ${platformTab === "roles" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setPlatformTab("roles")}
              >
                <span>Role Entry</span>
                <span className="pf-tabs__count">3</span>
              </button>
              <button
                type="button"
                id="tab-workflow"
                role="tab"
                aria-selected={platformTab === "workflow"}
                aria-controls="panel-workflow"
                tabIndex={platformTab === "workflow" ? 0 : -1}
                className={`pf-tabs__tab ${platformTab === "workflow" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setPlatformTab("workflow")}
              >
                <span>How It Works</span>
                <span className="pf-tabs__count">4</span>
              </button>
              <button
                type="button"
                id="tab-compliance"
                role="tab"
                aria-selected={platformTab === "compliance"}
                aria-controls="panel-compliance"
                tabIndex={platformTab === "compliance" ? 0 : -1}
                className={`pf-tabs__tab ${platformTab === "compliance" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setPlatformTab("compliance")}
              >
                <span>Compliance</span>
                <span className="pf-tabs__count">2</span>
              </button>
            </div>
          </div>

          <div className="pf-tab-panels">
            {/* Panel 1: Role-Specific Entry Points */}
            <div
              id="panel-roles"
              className="pf-tabpanel"
              role="tabpanel"
              aria-labelledby="tab-roles"
              hidden={platformTab !== "roles"}
            >
              <div id="roles" className="pf-grid-3 pf-grid-equal">
                <article className="pub-card">
                  <span className="pub-role-icon" aria-hidden="true">
                    <Store size={20} className="pf-icon" />
                  </span>
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>Retail Chemists</h3>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                      lineHeight: 1.55,
                    }}
                  >
                    Source ethical, generic, OTC, and cold-chain formulations with batch expiry
                    visibility and GST-compliant invoices.
                  </p>
                  <div className="pf-item-group">
                    <div className="pf-item-group__item">
                      <span className="pf-item-group__body">
                        <span className="pf-item-group__meta">Form 20 / 21 retail license KYC</span>
                      </span>
                    </div>
                    <div className="pf-item-group__item">
                      <span className="pf-item-group__body">
                        <span className="pf-item-group__meta">
                          FEFO batch allocation on every order
                        </span>
                      </span>
                    </div>
                    <div className="pf-item-group__item">
                      <span className="pf-item-group__body">
                        <span className="pf-item-group__meta">OTP-verified doorstep delivery</span>
                      </span>
                    </div>
                  </div>
                  <div className="pub-card-bottom">
                    <Link href="/register" className="pf-btn pf-btn--secondary pf-btn--full">
                      Retail Onboarding Guide
                    </Link>
                  </div>
                </article>

                <article className="pub-card">
                  <span className="pub-role-icon" aria-hidden="true">
                    <Building2 size={20} className="pf-icon" />
                  </span>
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Wholesale Stockists
                  </h3>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                      lineHeight: 1.55,
                    }}
                  >
                    Standardize inward GRN, batch quarantine, zone-based picking, and dispatch
                    routing across regional hubs.
                  </p>
                  <div className="pf-item-group">
                    <div className="pf-item-group__item">
                      <span className="pf-item-group__body">
                        <span className="pf-item-group__meta">
                          Form 20B / 21B wholesale verification
                        </span>
                      </span>
                    </div>
                    <div className="pf-item-group__item">
                      <span className="pf-item-group__body">
                        <span className="pf-item-group__meta">
                          Structured warehouse &amp; cold-room SOPs
                        </span>
                      </span>
                    </div>
                    <div className="pf-item-group__item">
                      <span className="pf-item-group__body">
                        <span className="pf-item-group__meta">
                          Automated GST e-way bill &amp; IRN flow
                        </span>
                      </span>
                    </div>
                  </div>
                  <div className="pub-card-bottom">
                    <Link href="/login" className="pf-btn pf-btn--secondary pf-btn--full">
                      Warehouse Operations
                    </Link>
                  </div>
                </article>

                <article className="pub-card">
                  <span className="pub-role-icon" aria-hidden="true">
                    <Hospital size={20} className="pf-icon" />
                  </span>
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Hospital &amp; Clinic Pharmacies
                  </h3>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                      lineHeight: 1.55,
                    }}
                  >
                    Manage recurring formulary replenishment with clear batch traceability, HSN
                    summaries, and scheduled deliveries.
                  </p>
                  <div className="pf-item-group">
                    <div className="pf-item-group__item">
                      <span className="pf-item-group__body">
                        <span className="pf-item-group__meta">
                          Dedicated institutional KYC review
                        </span>
                      </span>
                    </div>
                    <div className="pf-item-group__item">
                      <span className="pf-item-group__body">
                        <span className="pf-item-group__meta">
                          Cold-chain &amp; critical-care handling
                        </span>
                      </span>
                    </div>
                    <div className="pf-item-group__item">
                      <span className="pf-item-group__body">
                        <span className="pf-item-group__meta">
                          Consolidated GST tax documentation
                        </span>
                      </span>
                    </div>
                  </div>
                  <div className="pub-card-bottom">
                    <Link href="/support" className="pf-btn pf-btn--secondary pf-btn--full">
                      Contact Institutional Desk
                    </Link>
                  </div>
                </article>
              </div>
            </div>

            {/* Panel 2: How It Works */}
            <div
              id="panel-workflow"
              className="pf-tabpanel"
              role="tabpanel"
              aria-labelledby="tab-workflow"
              hidden={platformTab !== "workflow"}
            >
              <div
                id="how-it-works"
                className="pf-grid-4 pf-grid-equal"
                role="list"
                aria-label="4-step distribution process"
              >
                <div className="pub-card" role="listitem">
                  <span className="pub-step-num">1</span>
                  <h3 style={{ fontSize: "var(--text-h4)", fontWeight: 600 }}>
                    License &amp; GST KYC
                  </h3>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                      lineHeight: 1.5,
                    }}
                  >
                    Submit Drug License (Form 20/21 or 20B/21B) and GSTIN for compliance review
                    before account activation.
                  </p>
                </div>
                <div className="pub-card" role="listitem">
                  <span className="pub-step-num">2</span>
                  <h3 style={{ fontSize: "var(--text-h4)", fontWeight: 600 }}>Verified Ordering</h3>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                      lineHeight: 1.5,
                    }}
                  >
                    Authenticated partners browse eligible formulations, check pack formats, and
                    submit replenishment orders.
                  </p>
                </div>
                <div className="pub-card" role="listitem">
                  <span className="pub-step-num">3</span>
                  <h3 style={{ fontSize: "var(--text-h4)", fontWeight: 600 }}>
                    FEFO &amp; GST e-Invoice
                  </h3>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                      lineHeight: 1.5,
                    }}
                  >
                    Warehouse teams pick by First-Expired-First-Out rules and generate batch-level
                    GST tax invoices.
                  </p>
                </div>
                <div className="pub-card" role="listitem">
                  <span className="pub-step-num">4</span>
                  <h3 style={{ fontSize: "var(--text-h4)", fontWeight: 600 }}>
                    Fulfilment &amp; POD
                  </h3>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                      lineHeight: 1.5,
                    }}
                  >
                    Temperature-controlled dispatch with recipient OTP handoff and digital Proof of
                    Delivery.
                  </p>
                </div>
              </div>
            </div>

            {/* Panel 3: Compliance & Public Knowledge */}
            <div
              id="panel-compliance"
              className="pf-tabpanel"
              role="tabpanel"
              aria-labelledby="tab-compliance"
              hidden={platformTab !== "compliance"}
            >
              <div id="compliance" className="pf-stack-md">
                <div className="pf-alert pf-alert--warning" role="note">
                  <AlertTriangle
                    size={18}
                    className="pf-icon"
                    style={{ flexShrink: 0 }}
                    aria-hidden="true"
                  />
                  <div className="pf-stack-xs">
                    <strong>Pending Business-Owner Approval</strong>
                    <span>
                      Entity-specific Drug License numbers, registered legal address, SLA turnaround
                      commitments, and grievance officer contact details are marked for final
                      business-owner sign-off before production launch.
                    </span>
                  </div>
                </div>
                <div className="pf-grid-2 pf-grid-equal">
                  <article className="pub-card">
                    <div className="pf-split-row">
                      <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                        Quality &amp; GST Compliance
                      </h3>
                      <span className="pf-badge pf-badge--warning">Pending Approval</span>
                    </div>
                    <p
                      style={{
                        margin: 0,
                        fontSize: "var(--text-body-sm)",
                        color: "var(--text-secondary)",
                        lineHeight: 1.55,
                      }}
                    >
                      Review how Pharmacy Fantasy structures batch traceability, cold-chain SOPs,
                      and B2B GST e-invoicing without exposing private partner data.
                    </p>
                    <div className="pf-btn-group pub-card-bottom">
                      <Link href="/privacy" className="pf-btn pf-btn--secondary">
                        Privacy Policy
                      </Link>
                      <Link href="/terms" className="pf-btn pf-btn--secondary">
                        Terms &amp; Conditions
                      </Link>
                    </div>
                  </article>
                  <article className="pub-card">
                    <div className="pf-split-row">
                      <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                        Knowledge Center &amp; Support
                      </h3>
                      <span className="pf-badge pf-badge--success">Public Resources</span>
                    </div>
                    <p
                      style={{
                        margin: 0,
                        fontSize: "var(--text-body-sm)",
                        color: "var(--text-secondary)",
                        lineHeight: 1.55,
                      }}
                    >
                      Read public guides on FEFO inventory rotation, Schedule H/H1/X documentation,
                      cold-chain storage, and contact our onboarding desk.
                    </p>
                    <div className="pf-btn-group pub-card-bottom">
                      <Link href="/knowledge-center" className="pf-btn pf-btn--secondary">
                        Open Help Centre
                      </Link>
                      <Link href="/support" className="pf-btn pf-btn--secondary">
                        Contact Support
                      </Link>
                    </div>
                  </article>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 3. Wholesale Catalog Introduction (Public Fields Only) */}
        <section id="catalog" className="pf-stack-lg" aria-labelledby="catalog-heading">
          <div className="pf-header-bar">
            <div className="pf-stack-xs">
              <h2
                id="catalog-heading"
                style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}
              >
                Wholesale Medicine Catalog Introduction
              </h2>
              <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
                Public preview of formulation categories, HSN codes, and printed MRP. Wholesale PTR
                and live stock are restricted to verified partners.
              </p>
            </div>
            <Link href="/catalogue" className="pf-btn pf-btn--secondary">
              Full Public Catalogue →
            </Link>
          </div>

          <div
            className="pf-toolbar-group"
            role="region"
            aria-label="Quick catalog preview filter"
          >
            <div className="pf-toolbar-group__filters">
              <div className="pf-input-group pf-input-group--sm" style={{ maxWidth: "300px" }}>
                <span className="pf-input-group__addon">
                  <Search size={14} className="pf-icon" aria-hidden="true" />
                </span>
                <input
                  id="landing-sku-search"
                  className="pf-input"
                  type="search"
                  placeholder="Filter preview SKUs..."
                  aria-label="Filter preview SKUs"
                  value={skuSearch}
                  onChange={(e) => setSkuSearch(e.target.value)}
                />
              </div>
              <div
                className="pf-btn-group pf-btn-group--segmented"
                role="group"
                aria-label="Filter by storage type"
              >
                <button
                  type="button"
                  className={`pf-btn-group__item ${storageFilter === "all" ? "is-active" : ""}`}
                  aria-pressed={storageFilter === "all"}
                  onClick={() => setStorageFilter("all")}
                >
                  All ({skus.length})
                </button>
                <button
                  type="button"
                  className={`pf-btn-group__item ${storageFilter === "ambient" ? "is-active" : ""}`}
                  aria-pressed={storageFilter === "ambient"}
                  onClick={() => setStorageFilter("ambient")}
                >
                  Ambient
                </button>
                <button
                  type="button"
                  className={`pf-btn-group__item ${storageFilter === "cold" ? "is-active" : ""}`}
                  aria-pressed={storageFilter === "cold"}
                  onClick={() => setStorageFilter("cold")}
                >
                  Cold-Chain 2–8°C
                </button>
              </div>
            </div>
            <div className="pf-toolbar-group__actions">
              <Link href="/login" className="pf-btn pf-btn--primary pf-btn--sm">
                Sign In for PTR &amp; Stock
              </Link>
            </div>
          </div>

          {catalogLoading ? (
            <div
              className="pf-grid-3 pf-grid-equal"
              aria-label="Loading public medicine catalogue"
              aria-busy="true"
            >
              {Array.from({ length: 6 }).map((_, idx) => (
                <article key={idx} className="pub-card">
                  <div className="pf-skeleton pf-skeleton--title" />
                  <div className="pf-skeleton pf-skeleton--text" />
                  <div className="pf-skeleton pf-skeleton--text" style={{ width: "75%" }} />
                  <div className="pf-skeleton pf-skeleton--text" style={{ width: "60%" }} />
                </article>
              ))}
            </div>
          ) : catalogError ? (
            <div
              role="alert"
              aria-live="polite"
              className="pf-state-panel pf-state-error-panel"
            >
              <h3 className="pf-state-panel__title">Unable to Load Catalogue Preview</h3>
              <p className="pf-state-panel__desc">{catalogError}</p>
              <button
                type="button"
                className="pf-state-btn pf-state-btn-danger"
                onClick={() => void loadPreviewCatalogue()}
              >
                Retry
              </button>
            </div>
          ) : skus.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <h3 className="pf-state-panel__title">No Public SKUs Available</h3>
              <p className="pf-state-panel__desc">
                No active formulations are currently published in the public catalogue.
              </p>
              <button
                type="button"
                className="pf-btn pf-btn--secondary pf-btn--sm"
                onClick={() => void loadPreviewCatalogue()}
              >
                Reload Catalogue
              </button>
            </div>
          ) : filteredSkus.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <h3 className="pf-state-panel__title">No Matching Preview SKUs</h3>
              <p className="pf-state-panel__desc">
                No formulations matched &ldquo;{skuSearch}&rdquo;. Clear filters to restore all{" "}
                {skus.length} preview SKUs.
              </p>
              <button
                type="button"
                className="pf-btn pf-btn--secondary pf-btn--sm"
                onClick={() => {
                  setSkuSearch("");
                  setStorageFilter("all");
                }}
              >
                Reset Filter
              </button>
            </div>
          ) : (
            <div className="pf-grid-3 pf-grid-equal" id="landing-catalog-grid">
              {filteredSkus.map((sku) => {
                const badge = getScheduleBadge(sku);
                const composition = [sku.genericName, sku.packLabel].filter(Boolean).join(" • ");
                return (
                  <article key={sku.id} className="pub-card landing-sku">
                    <div className="pf-split-row">
                      <h3 style={{ fontSize: "var(--text-h4)", fontWeight: 600 }}>{sku.name}</h3>
                      <span
                        className={`pf-badge ${
                          badge.variant === "info" ? "pf-badge--info" : "pf-badge--neutral"
                        }`}
                      >
                        {badge.label}
                      </span>
                    </div>
                    <p
                      style={{
                        margin: 0,
                        fontSize: "var(--text-body-sm)",
                        color: "var(--text-secondary)",
                      }}
                    >
                      {composition || sku.manufacturerName || "Licensed Pharmaceutical Formulation"}
                    </p>
                    <div className="pub-kv">
                      <div className="pub-kv-row">
                        <span className="pub-kv-key">HSN / GST</span>
                        <span className="pub-kv-val mono">
                          {sku.hsnCode || "3004"} • {sku.gstRate || "12%"}
                        </span>
                      </div>
                      <div className="pub-kv-row">
                        <span className="pub-kv-key">Public MRP</span>
                        <span className="pub-kv-val tabular-nums">{formatMrp(sku.mrp)}</span>
                      </div>
                    </div>
                    <div className="pub-gated-box pub-card-bottom">
                      <span className="pub-gated-copy">
                        <strong>PTR &amp; Stock:</strong> Sign in as verified chemist
                      </span>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </section>

        {/* 4. Complete Platform & Role Portal Directory */}
        <section
          id="directory"
          className="pub-kit-section pf-stack-lg"
          aria-labelledby="directory-heading"
        >
          <div className="pf-header-bar">
            <div className="pf-stack-xs">
              <h2
                id="directory-heading"
                style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}
              >
                Complete Platform &amp; Portal Directory
              </h2>
              <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
                Direct navigation to every role portal, authentication flow, support resource, and
                project workflow across Pharmacy Fantasy.
              </p>
            </div>
            <div
              className="pf-tabs pf-tabs--pills"
              role="tablist"
              aria-label="Platform directory categories"
            >
              <button
                type="button"
                id="dir-tab-portals"
                role="tab"
                aria-selected={directoryTab === "portals"}
                aria-controls="dir-panel-portals"
                tabIndex={directoryTab === "portals" ? 0 : -1}
                className={`pf-tabs__tab ${directoryTab === "portals" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setDirectoryTab("portals")}
              >
                <span>Role Portals</span>
                <span className="pf-tabs__count">6</span>
              </button>
              <button
                type="button"
                id="dir-tab-auth"
                role="tab"
                aria-selected={directoryTab === "auth"}
                aria-controls="dir-panel-auth"
                tabIndex={directoryTab === "auth" ? 0 : -1}
                className={`pf-tabs__tab ${directoryTab === "auth" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setDirectoryTab("auth")}
              >
                <span>Auth &amp; KYC</span>
                <span className="pf-tabs__count">13</span>
              </button>
              <button
                type="button"
                id="dir-tab-shared"
                role="tab"
                aria-selected={directoryTab === "shared"}
                aria-controls="dir-panel-shared"
                tabIndex={directoryTab === "shared" ? 0 : -1}
                className={`pf-tabs__tab ${directoryTab === "shared" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setDirectoryTab("shared")}
              >
                <span>Support &amp; Legal</span>
                <span className="pf-tabs__count">18</span>
              </button>
              <button
                type="button"
                id="dir-tab-qa"
                role="tab"
                aria-selected={directoryTab === "qa"}
                aria-controls="dir-panel-qa"
                tabIndex={directoryTab === "qa" ? 0 : -1}
                className={`pf-tabs__tab ${directoryTab === "qa" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setDirectoryTab("qa")}
              >
                <span>Flows &amp; QA</span>
                <span className="pf-tabs__count">9</span>
              </button>
            </div>
          </div>

          <div className="pf-tab-panels">
            {/* Directory Panel 1: Role Portals */}
            <div
              id="dir-panel-portals"
              className="pf-tabpanel"
              role="tabpanel"
              aria-labelledby="dir-tab-portals"
              hidden={directoryTab !== "portals"}
            >
              <div className="pf-grid-3 pf-grid-equal">
                <article className="pub-card">
                  <div className="pf-split-row">
                    <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                      Retail Chemist Portal
                    </h3>
                    <span className="pf-badge pf-badge--success">Shopkeeper</span>
                  </div>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                    }}
                  >
                    Medicine catalog, PTR &amp; schemes, cart checkout, live order tracking, GST
                    invoices &amp; ledger.
                  </p>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/for-retailers"
                      title="Retail Home"
                      meta="RETAIL-01 • Main chemist dashboard"
                    />
                    <ItemLinkRow
                      href="/catalogue"
                      title="Catalog & Schemes"
                      meta="RET-CAT-01 • Partner pricing & offers"
                    />
                    <ItemLinkRow
                      href="/track"
                      title="Orders & Tracking Hub"
                      meta="RET-ORD-08 • Active & past orders"
                    />
                    <ItemLinkRow
                      href="/login"
                      title="Invoices & Chemist Ledger"
                      meta="RET-FIN-01 • GST bills & payments"
                    />
                  </div>
                </article>

                <article className="pub-card">
                  <div className="pf-split-row">
                    <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                      Warehouse Operator
                    </h3>
                    <span className="pf-badge pf-badge--info">Fulfilment</span>
                  </div>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                    }}
                  >
                    Inward GRN, batch &amp; expiry control, FEFO allocation, picking, packing,
                    challans &amp; GST invoices.
                  </p>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/wh"
                      title="Warehouse Dashboard"
                      meta="WH-01 • Daily hub operations"
                    />
                    <ItemLinkRow
                      href="/wh/batches"
                      title="Batch & Expiry Inventory"
                      meta="WH-08 • Stock & shelf-life monitor"
                    />
                    <ItemLinkRow
                      href="/wh/orders"
                      title="New Orders & FEFO Queue"
                      meta="WH-22 & WH-24 • Pick & allocate"
                    />
                    <ItemLinkRow
                      href="/wh/invoices"
                      title="GST Invoice & Dispatch"
                      meta="WH-33 • IRN & delivery challans"
                    />
                  </div>
                </article>

                <article className="pub-card">
                  <div className="pf-split-row">
                    <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                      Operations Admin
                    </h3>
                    <span className="pf-badge pf-badge--info">Governance</span>
                  </div>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                    }}
                  >
                    Chemist KYC verification, credit limits, order exceptions, supplier POs &amp;
                    district reports.
                  </p>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/oa"
                      title="Operations Dashboard"
                      meta="OA-01 • Regional command center"
                    />
                    <ItemLinkRow
                      href="/oa/credit"
                      title="Retailers & KYC Verification"
                      meta="OA-05 & OA-07 • License approvals"
                    />
                    <ItemLinkRow
                      href="/oa/orders"
                      title="Order & Delivery Tracking"
                      meta="OA-02 & OA-15 • Dispatch control"
                    />
                    <ItemLinkRow
                      href="/oa/reports"
                      title="Reports & Reconciliation"
                      meta="OA-58 • Sales, GST & collections"
                    />
                  </div>
                </article>

                <article className="pub-card">
                  <div className="pf-split-row">
                    <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>Super Admin</h3>
                    <span className="pf-badge pf-badge--neutral">Platform</span>
                  </div>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                    }}
                  >
                    Multi-branch org setup, RBAC permissions, tax &amp; SLA policies, audit logs
                    &amp; system health.
                  </p>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/sa"
                      title="Super Admin Dashboard"
                      meta="SA-01 • Executive KPIs"
                    />
                    <ItemLinkRow
                      href="/sa/roles"
                      title="Roles & Permissions"
                      meta="SA-14 & SA-15 • Access matrix"
                    />
                    <ItemLinkRow
                      href="/sa/audit"
                      title="Audit Logs & Security"
                      meta="SA-19 & SA-27 • Immutable trail"
                    />
                    <ItemLinkRow
                      href="/sa/settings"
                      title="System & Tax Settings"
                      meta="SA-20 & SA-22 • Global config"
                    />
                  </div>
                </article>

                <article className="pub-card">
                  <div className="pf-split-row">
                    <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                      Delivery Rider App
                    </h3>
                    <span className="pf-badge pf-badge--info">Last-Mile</span>
                  </div>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                    }}
                  >
                    Warehouse pickup, multi-stop routes, OTP verification, digital POD capture &amp;
                    cash settlement.
                  </p>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/oa/riders"
                      title="Rider Dashboard"
                      meta="DEL-04 • Active shifts & trips"
                    />
                    <ItemLinkRow
                      href="/track"
                      title="Assigned Trips & Routes"
                      meta="DEL-06 & DEL-15 • Multi-stop nav"
                    />
                    <ItemLinkRow
                      href="/shipping-policy"
                      title="Proof of Delivery (POD)"
                      meta="DEL-22 & DEL-23 • OTP & photo"
                    />
                    <ItemLinkRow
                      href="/wh/payments"
                      title="Cash & UPI Settlement"
                      meta="DEL-27 • End-of-day handover"
                    />
                  </div>
                </article>

                <article className="pub-card">
                  <div className="pf-split-row">
                    <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                      Portal Selector &amp; Shells
                    </h3>
                    <span className="pf-badge pf-badge--neutral">Workspace</span>
                  </div>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                    }}
                  >
                    Switch between unified role applications, desktop shell templates, and
                    responsive viewports.
                  </p>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/login"
                      title="Unified Portal Selector"
                      meta="AUTH-02 • Choose active role"
                    />
                    <ItemLinkRow
                      href="/guest-hub"
                      title="Guest Experience Hub"
                      meta="HUB • All 24 public pages & guides"
                    />
                    <ItemLinkRow
                      href="/for-retailers"
                      title="Chemist PWA Application"
                      meta="APP • Interactive retail workspace"
                    />
                    <ItemLinkRow
                      href="/wh"
                      title="Warehouse Application"
                      meta="APP • Interactive hub workspace"
                    />
                  </div>
                </article>
              </div>
            </div>

            {/* Directory Panel 2: Auth & KYC */}
            <div
              id="dir-panel-auth"
              className="pf-tabpanel"
              role="tabpanel"
              aria-labelledby="dir-tab-auth"
              hidden={directoryTab !== "auth"}
            >
              <div className="pf-grid-3 pf-grid-equal">
                <article className="pub-card">
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Entry &amp; Sign-In
                  </h3>
                  <div className="pf-item-group">
                    <ItemLinkRow href="/" title="Splash & Landing" meta="PUB-01" />
                    <ItemLinkRow href="/login" title="Portal Selector" meta="AUTH-02" />
                    <ItemLinkRow href="/login" title="Partner Login" meta="AUTH-03" />
                    <ItemLinkRow href="/verify-otp" title="OTP Verification" meta="AUTH-05" />
                  </div>
                </article>
                <article className="pub-card">
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Registration &amp; KYC
                  </h3>
                  <div className="pf-item-group">
                    <ItemLinkRow href="/register" title="Pharmacy Registration" meta="AUTH-04" />
                    <ItemLinkRow href="/verify-otp" title="Verify Email & OTP" meta="AUTH-11" />
                    <ItemLinkRow
                      href="/partner-enquiry"
                      title="Distributor Enquiry"
                      meta="PUB-25"
                    />
                    <ItemLinkRow
                      href="/oa/credit"
                      title="KYC Pending Review"
                      meta="AUTH-13"
                    />
                    <ItemLinkRow
                      href="/for-retailers"
                      title="Retail Onboarding Guide"
                      meta="RET-OB-01"
                    />
                  </div>
                </article>
                <article className="pub-card">
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Recovery &amp; Security States
                  </h3>
                  <div className="pf-item-group">
                    <ItemLinkRow href="/forgot-password" title="Forgot Password" meta="AUTH-06" />
                    <ItemLinkRow href="/reset-password" title="Reset Password" meta="AUTH-07" />
                    <ItemLinkRow href="/settings" title="Account Settings" meta="ACC-04" />
                    <ItemLinkRow href="/login" title="Session Expired" meta="AUTH-09" />
                    <ItemLinkRow href="/access-denied" title="Access Denied" meta="AUTH-10" />
                  </div>
                </article>
              </div>
            </div>

            {/* Directory Panel 3: Support, Account, Comms & Legal */}
            <div
              id="dir-panel-shared"
              className="pf-tabpanel"
              role="tabpanel"
              aria-labelledby="dir-tab-shared"
              hidden={directoryTab !== "shared"}
            >
              <div className="pf-grid-3 pf-grid-equal">
                <article className="pub-card">
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Account &amp; Communications
                  </h3>
                  <div className="pf-item-group">
                    <ItemLinkRow href="/settings" title="My Profile & Edit" meta="ACC-01 & ACC-02" />
                    <ItemLinkRow
                      href="/reset-password"
                      title="Password & Settings"
                      meta="ACC-03 & ACC-04"
                    />
                    <ItemLinkRow
                      href="/settings"
                      title="Language & Permissions"
                      meta="ACC-05 & ACC-06"
                    />
                    <ItemLinkRow
                      href="/notifications"
                      title="Notifications & Activity"
                      meta="COM-01, COM-02 & COM-03"
                    />
                  </div>
                </article>
                <article className="pub-card">
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Support, FAQ &amp; Contact
                  </h3>
                  <div className="pf-item-group">
                    <ItemLinkRow href="/support" title="Public Support Desk" meta="PUB-17" />
                    <ItemLinkRow
                      href="/partner-enquiry"
                      title="Contact & Enquiry"
                      meta="PUB-16"
                    />
                    <ItemLinkRow href="/faq" title="Frequently Asked Questions" meta="PUB-18" />
                    <ItemLinkRow
                      href="/knowledge-center"
                      title="Help Centre & Guides"
                      meta="SUP-01, SUP-02 & SUP-03"
                    />
                  </div>
                </article>
                <article className="pub-card">
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Legal Policies &amp; System States
                  </h3>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/privacy"
                      title="Privacy & Terms"
                      meta="PUB-19, PUB-20, LEG-01, LEG-02"
                    />
                    <ItemLinkRow
                      href="/refund-policy"
                      title="Refund & Shipping Policies"
                      meta="PUB-21 & PUB-22"
                    />
                    <ItemLinkRow
                      href="/shipping-policy"
                      title="Cold-Chain & Dispatch SLA"
                      meta="PUB-22"
                    />
                    <ItemLinkRow
                      href="/health"
                      title="System Health & Status"
                      meta="SYS-01, SYS-02 & SYS-03"
                    />
                  </div>
                </article>
              </div>
            </div>

            {/* Directory Panel 4: End-to-End Flows, QA & Bengali */}
            <div
              id="dir-panel-qa"
              className="pf-tabpanel"
              role="tabpanel"
              aria-labelledby="dir-tab-qa"
              hidden={directoryTab !== "qa"}
            >
              <div className="pf-grid-3 pf-grid-equal">
                <article className="pub-card">
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Project Index &amp; QA Audits
                  </h3>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/guest-hub"
                      title="Public Pages Directory"
                      meta="HUB • All public routes"
                    />
                    <ItemLinkRow
                      href="/sa/health"
                      title="System Health Monitor"
                      meta="SA-HEALTH • Service readiness"
                    />
                    <ItemLinkRow
                      href="/sa/audit"
                      title="Audit & Compliance Logs"
                      meta="SA-19 • Immutable trail"
                    />
                  </div>
                </article>
                <article className="pub-card">
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    End-to-End Architecture Flows
                  </h3>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/how-it-works"
                      title="Order-to-Delivery Workflow"
                      meta="FLOW-00 • Cross-role sequence"
                    />
                    <ItemLinkRow
                      href="/sa/gst"
                      title="GST & HSN Compliance"
                      meta="SA-GST • Tax ledger & IRN"
                    />
                    <ItemLinkRow
                      href="/wh/reconcile"
                      title="Warehouse Reconciliation"
                      meta="WH • Stock & ledger checks"
                    />
                  </div>
                </article>
                <article className="pub-card">
                  <h3 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>
                    Localized &amp; Field Portals
                  </h3>
                  <div className="pf-item-group">
                    <ItemLinkRow
                      href="/for-retailers"
                      title="Chemist Home"
                      meta="RS-01 • Retail portal"
                    />
                    <ItemLinkRow
                      href="/wh/orders"
                      title="Warehouse Queue"
                      meta="WH-22 • Fulfilment"
                    />
                    <ItemLinkRow
                      href="/oa"
                      title="Operations & Rider"
                      meta="OA-01 & DB-01"
                    />
                  </div>
                </article>
              </div>
            </div>
          </div>
        </section>

        {/* 5. Frequently Asked Questions */}
        <section id="faq" className="pf-stack-lg" aria-labelledby="faq-heading">
          <div className="pf-header-bar">
            <div className="pf-stack-xs">
              <h2
                id="faq-heading"
                style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}
              >
                Frequently Asked Questions
              </h2>
              <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
                Key answers on Drug License KYC, protected PTR pricing, cold-chain handling, and
                GST billing.
              </p>
            </div>
            <Link href="/faq" className="pf-btn pf-btn--secondary">
              View All FAQs →
            </Link>
          </div>
          <div className="pf-grid-2 pf-grid-equal">
            <details className="pub-card" open>
              <summary
                style={{ cursor: "pointer", fontWeight: 600, fontSize: "var(--text-h4)" }}
              >
                Who can register on Pharmacy Fantasy?
              </summary>
              <p
                style={{
                  margin: "var(--space-2) 0 0",
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                Licensed retail chemists (Form 20 / 21), wholesale stockists (Form 20B / 21B), and
                hospital/clinic pharmacies with an active GSTIN.
              </p>
            </details>
            <details className="pub-card" open>
              <summary
                style={{ cursor: "pointer", fontWeight: 600, fontSize: "var(--text-h4)" }}
              >
                Why are wholesale PTR &amp; stock hidden publicly?
              </summary>
              <p
                style={{
                  margin: "var(--space-2) 0 0",
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                Trade terms, PTR, scheme margins, and live batch stock are confidential B2B data
                and are unlocked only after KYC verification and login.
              </p>
            </details>
            <details className="pub-card">
              <summary
                style={{ cursor: "pointer", fontWeight: 600, fontSize: "var(--text-h4)" }}
              >
                How does FEFO &amp; 2–8°C cold-chain dispatch work?
              </summary>
              <p
                style={{
                  margin: "var(--space-2) 0 0",
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                Warehouse operators allocate batches using First-Expired-First-Out rules and
                dispatch temperature-sensitive biologics in validated 2–8°C insulated shippers.
              </p>
            </details>
            <details className="pub-card">
              <summary
                style={{ cursor: "pointer", fontWeight: 600, fontSize: "var(--text-h4)" }}
              >
                Are GST e-invoices and e-way bills generated automatically?
              </summary>
              <p
                style={{
                  margin: "var(--space-2) 0 0",
                  fontSize: "var(--text-body-sm)",
                  color: "var(--text-secondary)",
                  lineHeight: 1.55,
                }}
              >
                Yes. Every dispatched order includes HSN-wise GST tax invoices, batch/expiry
                details, and downloadable PDF statements in your Chemist Ledger.
              </p>
            </details>
          </div>
        </section>

        {/* 6. Partner Onboarding CTA Banner */}
        <section className="pub-card pf-card-lg" aria-labelledby="cta-heading">
          <div className="pf-header-bar">
            <div className="pf-stack-xs">
              <span className="pf-badge pf-badge--success">Ready to Onboard</span>
              <h2
                id="cta-heading"
                style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}
              >
                Start compliant B2B medicine procurement today.
              </h2>
              <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
                Submit your Drug License and GSTIN in under 5 minutes, or reach out to our regional
                onboarding desk.
              </p>
            </div>
            <div className="pf-btn-group">
              <Link href="/register" className="pf-btn pf-btn--primary">
                Register Pharmacy
              </Link>
              <Link href="/partner-enquiry" className="pf-btn pf-btn--secondary">
                Become a Distributor
              </Link>
              <Link href="/support" className="pf-btn pf-btn--ghost">
                Contact Sales
              </Link>
            </div>
          </div>
        </section>

        {/* 7. Full Public Sitemap */}
        <nav className="pub-card pub-sitemap" aria-label="Full website directory">
          <div className="pub-sitemap__header">
            <div>
              <h2 className="pub-sitemap__title">Public Portal Directory</h2>
              <p className="pub-sitemap__subtitle">
                Quick access to discovery, catalog masters, partner portals, and compliance pages.
              </p>
            </div>
            <span className="pf-badge pf-badge--neutral">23 Routes</span>
          </div>
          <div className="pub-sitemap__grid">
            <div className="pub-sitemap__group">
              <div className="pub-sitemap__group-head">
                <h3 className="pub-sitemap__group-title">
                  <Compass
                    size={15}
                    className="pf-icon pub-sitemap__group-icon"
                    aria-hidden="true"
                  />
                  <span>Public Discovery</span>
                </h3>
                <span className="pf-badge pf-badge--neutral pf-badge--sm">6</span>
              </div>
              <div className="pub-sitemap__list">
                <SitemapLinkRow href="/about" label="About Pharmacy Fantasy" />
                <SitemapLinkRow href="/how-it-works" label="How It Works" />
                <SitemapLinkRow href="/for-retailers" label="For Pharmacies" />
                <SitemapLinkRow href="/for-distributors" label="For Distributors" />
                <SitemapLinkRow href="/track" label="Delivery & Tracking" />
                <SitemapLinkRow href="/partner-enquiry" label="Become a Partner" />
              </div>
            </div>

            <div className="pub-sitemap__group">
              <div className="pub-sitemap__group-head">
                <h3 className="pub-sitemap__group-title">
                  <Package
                    size={15}
                    className="pf-icon pub-sitemap__group-icon"
                    aria-hidden="true"
                  />
                  <span>Catalog &amp; Masters</span>
                </h3>
                <span className="pf-badge pf-badge--neutral pf-badge--sm">5</span>
              </div>
              <div className="pub-sitemap__list">
                <SitemapLinkRow href="/catalogue" label="Products Catalogue" />
                <SitemapLinkRow href="/catalogue/product" label="Product Detail" />
                <SitemapLinkRow href="/categories" label="Therapeutic Categories" />
                <SitemapLinkRow href="/brands" label="Pharma Brands" />
                <SitemapLinkRow href="/manufacturers" label="Manufacturers" />
              </div>
            </div>

            <div className="pub-sitemap__group">
              <div className="pub-sitemap__group-head">
                <h3 className="pub-sitemap__group-title">
                  <ShieldCheck
                    size={15}
                    className="pf-icon pub-sitemap__group-icon"
                    aria-hidden="true"
                  />
                  <span>Portals &amp; Auth</span>
                </h3>
                <span className="pf-badge pf-badge--neutral pf-badge--sm">6</span>
              </div>
              <div className="pub-sitemap__list">
                <SitemapLinkRow href="/login" label="Portal Selector" />
                <SitemapLinkRow href="/login" label="Partner Login" />
                <SitemapLinkRow href="/register" label="Register Pharmacy" />
                <SitemapLinkRow href="/for-retailers" label="Retail Chemist Portal" />
                <SitemapLinkRow href="/wh" label="Warehouse Portal" />
                <SitemapLinkRow href="/oa" label="Operations Portal" />
              </div>
            </div>

            <div className="pub-sitemap__group">
              <div className="pub-sitemap__group-head">
                <h3 className="pub-sitemap__group-title">
                  <LifeBuoy
                    size={15}
                    className="pf-icon pub-sitemap__group-icon"
                    aria-hidden="true"
                  />
                  <span>Support, Legal &amp; QA</span>
                </h3>
                <span className="pf-badge pf-badge--neutral pf-badge--sm">6</span>
              </div>
              <div className="pub-sitemap__list">
                <SitemapLinkRow href="/support" label="Public Support" />
                <SitemapLinkRow href="/faq" label="FAQs" />
                <SitemapLinkRow href="/privacy" label="Privacy Policy" />
                <SitemapLinkRow href="/terms" label="Terms & Conditions" />
                <SitemapLinkRow href="/refund-policy" label="Refund Policy" />
                <SitemapLinkRow href="/guest-hub" label="Guest Experience Hub" />
              </div>
            </div>
          </div>
        </nav>
      </div>
    </PublicShell>
  );
}

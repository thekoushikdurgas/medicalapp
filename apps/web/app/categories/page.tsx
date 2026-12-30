"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { AlertCircle, FolderSearch, Layers, Snowflake, Thermometer } from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { fetchPublicTaxonomy, type PublicTaxonomyData } from "../../lib/public";

function isColdChainCategory(name: string, slug: string): boolean {
  const text = `${name} ${slug}`.toLowerCase();
  return (
    text.includes("cold") ||
    text.includes("inject") ||
    text.includes("vaccin") ||
    text.includes("insulin") ||
    text.includes("biologic")
  );
}

export default function CategoriesPage() {
  const [data, setData] = useState<PublicTaxonomyData | null>(null);
  const [activeTab, setActiveTab] = useState<"all" | "tiers">("all");
  const [search, setSearch] = useState("");
  const [handlingType, setHandlingType] = useState<"all" | "ambient" | "cold">("all");
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadTaxonomy = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      setData(await fetchPublicTaxonomy());
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load product categories.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadTaxonomy();
  }, [loadTaxonomy]);

  const categories = data?.categories ?? [];

  const filteredCategories = useMemo(() => {
    const q = search.trim().toLowerCase();
    return categories.filter((cat) => {
      const cold = isColdChainCategory(cat.name, cat.slug);
      if (handlingType === "cold" && !cold) return false;
      if (handlingType === "ambient" && cold) return false;
      if (q && !cat.name.toLowerCase().includes(q) && !cat.slug.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });
  }, [categories, handlingType, search]);

  const coldCount = useMemo(
    () => categories.filter((c) => isColdChainCategory(c.name, c.slug)).length,
    [categories]
  );
  const ambientCount = categories.length - coldCount;

  function resetFilters() {
    setSearch("");
    setHandlingType("all");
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
                <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Categories</span>
              </nav>
              <h1 id="page-title" className="pub-page-title">
                Pharmaceutical Product Categories
              </h1>
              <p className="pub-page-lead">
                Browse therapeutic and formulation categories available across our regional distribution
                network.
              </p>
            </div>
            <Link href="/catalogue" className="pf-btn pf-btn--secondary">
              View All Public SKUs
            </Link>
          </div>
        </section>

        {/* Directory View Tabs */}
        <section className="pub-kit-section" aria-label="Directory view tabs">
          <div className="pf-tabs pf-tabs--enclosed" role="tablist" aria-label="View options">
            <button
              type="button"
              role="tab"
              id="tab-pub-06-1"
              aria-selected={activeTab === "all"}
              aria-controls="panel-pub-06-1"
              tabIndex={activeTab === "all" ? 0 : -1}
              className={`pf-tabs__tab ${activeTab === "all" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setActiveTab("all")}
            >
              <span>All Categories</span>
            </button>
            <button
              type="button"
              role="tab"
              id="tab-pub-06-2"
              aria-selected={activeTab === "tiers"}
              aria-controls="panel-pub-06-2"
              tabIndex={activeTab === "tiers" ? 0 : -1}
              className={`pf-tabs__tab ${activeTab === "tiers" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setActiveTab("tiers")}
            >
              <span>Storage Tiers</span>
            </button>
          </div>
          <div className="pf-tab-panels">
            <div
              id="panel-pub-06-1"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-pub-06-1"
              hidden={activeTab !== "all"}
            >
              <div className="pf-split-row">
                <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                  Browse therapeutic &amp; dosage categories across our wholesale SKU directory.
                </p>
                <div className="pf-btn-group pf-btn-group--attached">
                  <Link href="/login" className="pf-btn pf-btn--secondary pf-btn--sm">
                    Partner Login
                  </Link>
                  <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm">
                    Unlock PTR
                  </Link>
                </div>
              </div>
            </div>
            <div
              id="panel-pub-06-2"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-pub-06-2"
              hidden={activeTab !== "tiers"}
            >
              <div className="pf-item-group">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Thermometer size={16} className="pf-icon" aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title">Storage Tiers</h3>
                      <p className="pf-item-group__meta">
                        Ambient (15–25°C) and validated 2–8°C cold-chain categories.
                      </p>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--info">Public Safe</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Filter Toolbar */}
        <section className="pf-toolbar-group" aria-label="Filter categories">
          <div className="pf-toolbar-group__filters" style={{ alignItems: "flex-end", gap: "var(--space-3)" }}>
            <div style={{ flex: "2 1 260px", maxWidth: "420px", minWidth: 0 }}>
              <label
                className="pf-label"
                htmlFor="cat-search"
                style={{ display: "block", marginBottom: "var(--space-1)" }}
              >
                Search Categories
              </label>
              <input
                id="cat-search"
                className="pf-input"
                type="search"
                placeholder="Search tablets, cold chain, surgical..."
                style={{ width: "100%" }}
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <div style={{ flex: "1 1 200px", maxWidth: "260px", minWidth: 0 }}>
              <label
                className="pf-label"
                htmlFor="cat-type"
                style={{ display: "block", marginBottom: "var(--space-1)" }}
              >
                Storage &amp; Handling
              </label>
              <select
                id="cat-type"
                className="pf-select"
                style={{ width: "100%" }}
                value={handlingType}
                onChange={(e) => setHandlingType(e.target.value as "all" | "ambient" | "cold")}
              >
                <option value="all">All Handling Types</option>
                <option value="ambient">Ambient (15°C–25°C)</option>
                <option value="cold">Cold-Chain (2°C–8°C)</option>
              </select>
            </div>
          </div>
          <div className="pf-toolbar-group__actions" style={{ alignSelf: "flex-end", minHeight: "40px" }}>
            <span id="cat-count" className="pf-badge pf-badge--neutral pf-tabular-nums">
              {filteredCategories.length} categories
            </span>
          </div>
        </section>

        {loading ? (
          <section className="pub-grid-3" aria-live="polite" aria-label="Loading categories">
            {[1, 2, 3].map((idx) => (
              <div key={idx} className="pub-card">
                <div className="pf-skeleton pf-skeleton--title" />
                <div className="pf-skeleton pf-skeleton--text" />
              </div>
            ))}
          </section>
        ) : errorMessage ? (
          <section className="pf-error-state" role="alert">
            <span className="pf-error-state__icon" aria-hidden="true">
              <AlertCircle size={24} className="pf-icon" />
            </span>
            <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
              Unable to Load Categories
            </h2>
            <p
              style={{
                margin: 0,
                maxWidth: "46ch",
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              {errorMessage} Reference: <span className="pf-font-mono pf-tabular-nums">ERR-PUB-06</span>.
            </p>
            <button
              type="button"
              className="pf-btn pf-btn--secondary pf-btn--sm"
              onClick={() => void loadTaxonomy()}
            >
              Retry
            </button>
          </section>
        ) : filteredCategories.length === 0 ? (
          <section className="pf-empty" aria-live="polite">
            <span className="pf-empty__icon" aria-hidden="true">
              <FolderSearch size={24} className="pf-icon" />
            </span>
            <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
              No Matching Categories
            </h2>
            <p
              style={{
                margin: 0,
                maxWidth: "44ch",
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              {categories.length === 0
                ? "No product categories published yet."
                : "No therapeutic categories matched your filter."}
            </p>
            {categories.length > 0 && (
              <button type="button" className="pf-btn pf-btn--primary pf-btn--sm" onClick={resetFilters}>
                Reset Filters
              </button>
            )}
          </section>
        ) : (
          <section id="cat-grid" className="pub-grid-3" aria-label="Category directory">
            {filteredCategories.map((cat) => {
              const cold = isColdChainCategory(cat.name, cat.slug);
              return (
                <Link
                  key={cat.id}
                  href={`/catalogue?category=${encodeURIComponent(cat.name)}`}
                  className={`pf-cat-card cat-card ${cold ? "pf-cat-card--cold" : ""}`}
                >
                  <div className="pf-cat-card__header">
                    <span
                      className={`pf-cat-card__icon ${cold ? "pf-cat-card__icon--cold" : ""}`}
                      aria-hidden="true"
                    >
                      {cold ? <Snowflake size={20} className="pf-icon" /> : <Layers size={20} className="pf-icon" />}
                    </span>
                    <span className={`pf-badge ${cold ? "pf-badge--info" : "pf-badge--neutral"}`}>
                      {cold ? "2°C–8°C Cold Chain" : "Ambient"}
                    </span>
                  </div>
                  <div className="pf-cat-card__body">
                    <h2 className="pf-cat-card__title">{cat.name}</h2>
                    <p className="pf-cat-card__desc pf-font-mono">{cat.slug}</p>
                  </div>
                  <div className="pf-cat-card__footer">
                    <span className="pf-cat-card__meta">
                      {cold ? "2°C–8°C • Validated Box" : "15–25°C • Ambient Zone"}
                    </span>
                    <span className="pf-cat-card__cta">Explore Category →</span>
                  </div>
                </Link>
              );
            })}
          </section>
        )}

        {/* Storage & Handling Tiers */}
        <section className="pub-grid-2" aria-label="Storage and handling tiers">
          <article className="pub-card pf-stack-sm" style={{ padding: "var(--space-6)" }}>
            <div className="pf-split-row">
              <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                Ambient Zone (15°C–25°C)
              </h2>
              <span className="pf-badge pf-badge--neutral pf-tabular-nums">
                {ambientCount} Categories
              </span>
            </div>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
                lineHeight: 1.55,
              }}
            >
              Humidity-controlled rack-and-bin storage for oral solids, syrups, topicals, and surgical
              consumables with FEFO barcode allocation.
            </p>
            <div className="pf-btn-group pub-card-bottom">
              <Link href="/catalogue" className="pf-btn pf-btn--secondary pf-btn--sm">
                Browse Ambient SKUs
              </Link>
              <Link href="/brands" className="pf-btn pf-btn--ghost pf-btn--sm">
                Authorized Brands
              </Link>
            </div>
          </article>
          <article className="pub-card pf-stack-sm" style={{ padding: "var(--space-6)" }}>
            <div className="pf-split-row">
              <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                Cold-Chain Zone (2°C–8°C)
              </h2>
              <span className="pf-badge pf-badge--info pf-tabular-nums">
                {coldCount} Categories
              </span>
            </div>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
                lineHeight: 1.55,
              }}
            >
              Dedicated walk-in chillers and gel-pack insulated dispatch boxes for insulins, vaccines,
              and critical-care biologics.
            </p>
            <div className="pf-btn-group pub-card-bottom">
              <Link href="/track" className="pf-btn pf-btn--secondary pf-btn--sm">
                Cold-Chain SLAs
              </Link>
              <Link href="/shipping-policy" className="pf-btn pf-btn--ghost pf-btn--sm">
                Shipping Policy
              </Link>
            </div>
          </article>
        </section>

        {/* CTA Strip */}
        <section className="pub-cta-strip" aria-label="Partner onboarding CTA">
          <div className="pf-stack-xs">
            <h2 style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}>
              Need wholesale PTR &amp; live batch availability?
            </h2>
            <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
              Sign in with your verified Form 20B/21B Drug License or explore manufacturers.
            </p>
          </div>
          <div className="pf-btn-group">
            <Link href="/register" className="pf-btn pf-btn--primary">
              Register Pharmacy
            </Link>
            <Link href="/manufacturers" className="pf-btn pf-btn--secondary">
              View Manufacturers
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

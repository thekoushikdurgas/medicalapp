"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { AlertCircle, Building2, ChevronRight, Factory, Layers, Package, Thermometer } from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { fetchPublicTaxonomy, type PublicTaxonomyData } from "../../lib/public";

function getMonogram(name: string): string {
  const parts = name
    .trim()
    .split(/\s+/)
    .filter(Boolean);
  if (parts.length >= 2) {
    return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
  }
  return name.slice(0, 2).toUpperCase() || "BR";
}

export default function BrandsPage() {
  const [data, setData] = useState<PublicTaxonomyData | null>(null);
  const [activeTab, setActiveTab] = useState<"brands" | "coverage">("brands");
  const [search, setSearch] = useState("");
  const [selectedManufacturer, setSelectedManufacturer] = useState("all");
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadTaxonomy = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      setData(await fetchPublicTaxonomy());
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load pharmaceutical brands.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadTaxonomy();
  }, [loadTaxonomy]);

  const manufacturerById = useMemo(
    () => new Map((data?.manufacturers ?? []).map((m) => [m.id, m.name])),
    [data?.manufacturers]
  );

  const brands = useMemo(
    () =>
      (data?.brands ?? []).map((b) => ({
        ...b,
        manufacturerName: manufacturerById.get(b.manufacturerId) || "Manufacturer",
      })),
    [data?.brands, manufacturerById]
  );

  const filteredBrands = useMemo(() => {
    const q = search.trim().toLowerCase();
    return brands.filter((b) => {
      if (selectedManufacturer !== "all" && b.manufacturerId !== selectedManufacturer) return false;
      if (
        q &&
        !b.name.toLowerCase().includes(q) &&
        !b.manufacturerName.toLowerCase().includes(q)
      ) {
        return false;
      }
      return true;
    });
  }, [brands, search, selectedManufacturer]);

  function resetFilters() {
    setSearch("");
    setSelectedManufacturer("all");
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
                <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Brands</span>
              </nav>
              <h1 id="page-title" className="pub-page-title">
                Pharmaceutical Brands
              </h1>
              <p className="pub-page-lead">
                Authorized Indian pharmaceutical brands distributed across our licensed B2B supply
                network.
              </p>
            </div>
            <Link href="/manufacturers" className="pf-btn pf-btn--secondary">
              View Manufacturers
            </Link>
          </div>
        </section>

        {/* Directory View Tabs */}
        <section className="pub-kit-section" aria-label="Directory view tabs">
          <div className="pf-tabs pf-tabs--enclosed" role="tablist" aria-label="View options">
            <button
              type="button"
              role="tab"
              id="tab-pub-08-1"
              aria-selected={activeTab === "brands"}
              aria-controls="panel-pub-08-1"
              tabIndex={activeTab === "brands" ? 0 : -1}
              className={`pf-tabs__tab ${activeTab === "brands" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setActiveTab("brands")}
            >
              <span>Authorized Brands</span>
            </button>
            <button
              type="button"
              role="tab"
              id="tab-pub-08-2"
              aria-selected={activeTab === "coverage"}
              aria-controls="panel-pub-08-2"
              tabIndex={activeTab === "coverage" ? 0 : -1}
              className={`pf-tabs__tab ${activeTab === "coverage" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setActiveTab("coverage")}
            >
              <span>Therapeutic Coverage</span>
            </button>
          </div>
          <div className="pf-tab-panels">
            <div
              id="panel-pub-08-1"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-pub-08-1"
              hidden={activeTab !== "brands"}
            >
              <div className="pf-split-row">
                <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                  Verified pharmaceutical brands distributed across regional hubs.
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
              id="panel-pub-08-2"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-pub-08-2"
              hidden={activeTab !== "coverage"}
            >
              <div className="pf-item-group">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Thermometer size={16} className="pf-icon" aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title">Therapeutic Coverage</h3>
                      <p className="pf-item-group__meta">
                        Acute, chronic, and specialty formulations from top Indian labs.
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
        <section className="pf-toolbar-group" aria-label="Filter brands">
          <div className="pf-toolbar-group__filters" style={{ alignItems: "flex-end", gap: "var(--space-3)" }}>
            <div style={{ flex: "2 1 260px", maxWidth: "420px", minWidth: 0 }}>
              <label
                className="pf-label"
                htmlFor="brand-search"
                style={{ display: "block", marginBottom: "var(--space-1)" }}
              >
                Search Brand
              </label>
              <input
                id="brand-search"
                className="pf-input"
                type="search"
                placeholder="Search brand or manufacturer..."
                style={{ width: "100%" }}
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <div style={{ flex: "1 1 200px", maxWidth: "260px", minWidth: 0 }}>
              <label
                className="pf-label"
                htmlFor="brand-mfg"
                style={{ display: "block", marginBottom: "var(--space-1)" }}
              >
                Manufacturer
              </label>
              <select
                id="brand-mfg"
                className="pf-select"
                style={{ width: "100%" }}
                value={selectedManufacturer}
                onChange={(e) => setSelectedManufacturer(e.target.value)}
              >
                <option value="all">All Manufacturers</option>
                {(data?.manufacturers ?? []).map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name}
                  </option>
                ))}
              </select>
            </div>
          </div>
          <div className="pf-toolbar-group__actions" style={{ alignSelf: "flex-end", minHeight: "40px" }}>
            <span id="brand-count" className="pf-badge pf-badge--neutral pf-tabular-nums">
              {filteredBrands.length} brands
            </span>
          </div>
        </section>

        {loading ? (
          <section className="pub-grid-3" aria-live="polite" aria-label="Loading brands">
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
              Unable to Load Brands
            </h2>
            <p
              style={{
                margin: 0,
                maxWidth: "46ch",
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              {errorMessage} Reference: <span className="pf-font-mono pf-tabular-nums">ERR-PUB-08</span>.
            </p>
            <button
              type="button"
              className="pf-btn pf-btn--secondary pf-btn--sm"
              onClick={() => void loadTaxonomy()}
            >
              Retry
            </button>
          </section>
        ) : filteredBrands.length === 0 ? (
          <section className="pf-empty" aria-live="polite">
            <span className="pf-empty__icon" aria-hidden="true">
              <Building2 size={24} className="pf-icon" />
            </span>
            <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
              No Matching Brands
            </h2>
            <p
              style={{
                margin: 0,
                maxWidth: "44ch",
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              {brands.length === 0
                ? "No pharmaceutical brands published yet."
                : "No pharmaceutical brands matched your search or manufacturer filter."}
            </p>
            {brands.length > 0 && (
              <button type="button" className="pf-btn pf-btn--primary pf-btn--sm" onClick={resetFilters}>
                Reset Filters
              </button>
            )}
          </section>
        ) : (
          <section id="brand-grid" className="pub-grid-3" aria-label="Brand directory">
            {filteredBrands.map((brand) => (
              <Link
                key={brand.id}
                href={`/catalogue?brand=${encodeURIComponent(brand.name)}`}
                className="pf-brand-card brand-card"
              >
                <div className="pf-brand-card__header">
                  <span className="pf-brand-card__monogram" aria-hidden="true">
                    {getMonogram(brand.name)}
                  </span>
                  <span className="pf-badge pf-badge--success">{brand.manufacturerName}</span>
                </div>
                <div className="pf-brand-card__body">
                  <h2 className="pf-brand-card__title">{brand.name}</h2>
                  <p className="pf-brand-card__desc">
                    Authorized pharmaceutical brand supplied by {brand.manufacturerName}.
                  </p>
                </div>
                <div className="pf-brand-card__footer">
                  <span className="pf-brand-card__meta">Direct Stockist • CFA Verified</span>
                  <span className="pf-brand-card__cta">View Brand SKUs →</span>
                </div>
              </Link>
            ))}
          </section>
        )}

        {/* Authorized Sourcing & Cross-Links */}
        <section className="pub-grid-2" aria-label="Brand sourcing standards and directory links">
          <article className="pub-card pf-stack-sm" style={{ padding: "var(--space-6)" }}>
            <div className="pf-split-row">
              <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                100% Authorized Stockist Sourcing
              </h2>
              <span className="pf-badge pf-badge--success">Zero Grey-Market</span>
            </div>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
                lineHeight: 1.55,
              }}
            >
              All brand inventory is procured directly from authorized CFA depots and company stockists
              with verifiable batch invoices.
            </p>
          </article>
          <article
            className="pub-card pub-related pub-related--compact"
            style={{ padding: "var(--space-6)" }}
          >
            <div className="pub-related__head">
              <div>
                <h2 className="pub-related__title">Explore Related Directories</h2>
                <p className="pub-related__desc">
                  Browse by manufacturer profile, therapeutic category, or full product catalogue.
                </p>
              </div>
            </div>
            <div className="pub-related__grid">
              <Link href="/manufacturers" className="pub-related__tile">
                <span className="pub-related__tile-lead">
                  <Factory size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                  <span className="pub-related__tile-label">Manufacturers</span>
                </span>
                <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
              </Link>
              <Link href="/categories" className="pub-related__tile">
                <span className="pub-related__tile-lead">
                  <Layers size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                  <span className="pub-related__tile-label">Categories</span>
                </span>
                <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
              </Link>
              <Link href="/catalogue" className="pub-related__tile">
                <span className="pub-related__tile-lead">
                  <Package size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                  <span className="pub-related__tile-label">All Products</span>
                </span>
                <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
              </Link>
            </div>
          </article>
        </section>

        <section className="pub-cta-strip" aria-label="Partner onboarding CTA">
          <div className="pf-stack-xs">
            <h2 style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}>
              Want to access brand-wise trade schemes?
            </h2>
            <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
              Register your pharmacy KYC or partner with us as an authorized stockist.
            </p>
          </div>
          <div className="pf-btn-group">
            <Link href="/register" className="pf-btn pf-btn--primary">
              Register Pharmacy
            </Link>
            <Link href="/partner-enquiry" className="pf-btn pf-btn--secondary">
              Become a Partner
            </Link>
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

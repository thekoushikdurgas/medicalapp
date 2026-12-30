"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  Award,
  ChevronRight,
  Factory,
  Layers,
  Store,
  Thermometer,
  Truck,
  Warehouse,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { fetchPublicTaxonomy, type PublicTaxonomyData } from "../../lib/public";

export default function ManufacturersPage() {
  const [data, setData] = useState<PublicTaxonomyData | null>(null);
  const [activeTab, setActiveTab] = useState<"manufacturers" | "standards">("manufacturers");
  const [search, setSearch] = useState("");
  const [brandFilter, setBrandFilter] = useState<"all" | "multi" | "single">("all");
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadTaxonomy = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      setData(await fetchPublicTaxonomy());
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load manufacturers.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadTaxonomy();
  }, [loadTaxonomy]);

  const manufacturers = data?.manufacturers ?? [];

  const brandCountByMfg = useMemo(() => {
    const map = new Map<string, number>();
    for (const b of data?.brands ?? []) {
      map.set(b.manufacturerId, (map.get(b.manufacturerId) ?? 0) + 1);
    }
    return map;
  }, [data?.brands]);

  const filteredManufacturers = useMemo(() => {
    const q = search.trim().toLowerCase();
    return manufacturers.filter((m) => {
      const count = brandCountByMfg.get(m.id) ?? 0;
      if (brandFilter === "multi" && count < 2) return false;
      if (brandFilter === "single" && count !== 1) return false;
      if (q && !m.name.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [manufacturers, brandCountByMfg, brandFilter, search]);

  function resetFilters() {
    setSearch("");
    setBrandFilter("all");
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
                <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Manufacturers</span>
              </nav>
              <h1 id="page-title" className="pub-page-title">
                Pharmaceutical Manufacturers
              </h1>
              <p className="pub-page-lead">
                WHO-GMP and CDSCO-compliant pharmaceutical manufacturers represented in our wholesale
                catalogue.
              </p>
            </div>
            <Link href="/brands" className="pf-btn pf-btn--secondary">
              Browse by Brand
            </Link>
          </div>
        </section>

        {/* Directory View Tabs */}
        <section className="pub-kit-section" aria-label="Directory view tabs">
          <div className="pf-tabs pf-tabs--enclosed" role="tablist" aria-label="View options">
            <button
              type="button"
              role="tab"
              id="tab-pub-10-1"
              aria-selected={activeTab === "manufacturers"}
              aria-controls="panel-pub-10-1"
              tabIndex={activeTab === "manufacturers" ? 0 : -1}
              className={`pf-tabs__tab ${activeTab === "manufacturers" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setActiveTab("manufacturers")}
            >
              <span>Manufacturers</span>
            </button>
            <button
              type="button"
              role="tab"
              id="tab-pub-10-2"
              aria-selected={activeTab === "standards"}
              aria-controls="panel-pub-10-2"
              tabIndex={activeTab === "standards" ? 0 : -1}
              className={`pf-tabs__tab ${activeTab === "standards" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setActiveTab("standards")}
            >
              <span>Quality Standards</span>
            </button>
          </div>
          <div className="pf-tab-panels">
            <div
              id="panel-pub-10-1"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-pub-10-1"
              hidden={activeTab !== "manufacturers"}
            >
              <div className="pf-split-row">
                <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                  Licensed pharmaceutical manufacturers supplying Pharmacy Fantasy.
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
              id="panel-pub-10-2"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-pub-10-2"
              hidden={activeTab !== "standards"}
            >
              <div className="pf-item-group">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Thermometer size={16} className="pf-icon" aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title">Quality Standards</h3>
                      <p className="pf-item-group__meta">
                        Direct authorized stockist sourcing with GRN batch verification.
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
        <section className="pf-toolbar-group" aria-label="Filter manufacturers">
          <div className="pf-toolbar-group__filters" style={{ alignItems: "flex-end", gap: "var(--space-3)" }}>
            <div style={{ flex: "2 1 260px", maxWidth: "420px", minWidth: 0 }}>
              <label
                className="pf-label"
                htmlFor="mfg-search"
                style={{ display: "block", marginBottom: "var(--space-1)" }}
              >
                Search Manufacturer
              </label>
              <input
                id="mfg-search"
                className="pf-input"
                type="search"
                placeholder="Search manufacturer name..."
                style={{ width: "100%" }}
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <div style={{ flex: "1 1 200px", maxWidth: "260px", minWidth: 0 }}>
              <label
                className="pf-label"
                htmlFor="mfg-brand-filter"
                style={{ display: "block", marginBottom: "var(--space-1)" }}
              >
                Brand Portfolio
              </label>
              <select
                id="mfg-brand-filter"
                className="pf-select"
                style={{ width: "100%" }}
                value={brandFilter}
                onChange={(e) => setBrandFilter(e.target.value as "all" | "multi" | "single")}
              >
                <option value="all">All Portfolios</option>
                <option value="multi">Multi-Brand (2+)</option>
                <option value="single">Single-Brand (1)</option>
              </select>
            </div>
          </div>
          <div className="pf-toolbar-group__actions" style={{ alignSelf: "flex-end", minHeight: "40px" }}>
            <span id="mfg-count" className="pf-badge pf-badge--neutral pf-tabular-nums">
              {filteredManufacturers.length} manufacturers
            </span>
          </div>
        </section>

        {loading ? (
          <section className="pub-grid-3" aria-live="polite" aria-label="Loading manufacturers">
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
              Unable to Load Manufacturers
            </h2>
            <p
              style={{
                margin: 0,
                maxWidth: "46ch",
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              {errorMessage} Reference: <span className="pf-font-mono pf-tabular-nums">ERR-PUB-10</span>.
            </p>
            <button
              type="button"
              className="pf-btn pf-btn--secondary pf-btn--sm"
              onClick={() => void loadTaxonomy()}
            >
              Retry
            </button>
          </section>
        ) : filteredManufacturers.length === 0 ? (
          <section className="pf-empty" aria-live="polite">
            <span className="pf-empty__icon" aria-hidden="true">
              <Factory size={24} className="pf-icon" />
            </span>
            <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
              No Matching Manufacturers
            </h2>
            <p
              style={{
                margin: 0,
                maxWidth: "44ch",
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              {manufacturers.length === 0
                ? "No manufacturers published yet."
                : "No pharmaceutical manufacturers matched your search or filter."}
            </p>
            {manufacturers.length > 0 && (
              <button type="button" className="pf-btn pf-btn--primary pf-btn--sm" onClick={resetFilters}>
                Reset Filters
              </button>
            )}
          </section>
        ) : (
          <section id="mfg-grid" className="pub-grid-3" aria-label="Manufacturers directory">
            {filteredManufacturers.map((m) => {
              const brandCount = brandCountByMfg.get(m.id) ?? 0;
              return (
                <Link
                  key={m.id}
                  href={`/catalogue?q=${encodeURIComponent(m.name)}`}
                  className="pf-mfg-card mfg-card"
                >
                  <div className="pf-mfg-card__header">
                    <span className="pf-mfg-card__icon" aria-hidden="true">
                      <Factory size={18} className="pf-icon" />
                    </span>
                    <span className="pf-badge pf-badge--neutral pf-tabular-nums">
                      {brandCount} {brandCount === 1 ? "Brand" : "Brands"}
                    </span>
                  </div>
                  <div className="pf-mfg-card__body">
                    <h2 className="pf-mfg-card__title">{m.name}</h2>
                    <p className="pf-mfg-card__desc">
                      WHO-GMP &amp; CDSCO-compliant pharmaceutical formulations in our regional stockist
                      network.
                    </p>
                  </div>
                  <div className="pf-mfg-card__footer">
                    <span className="pf-mfg-card__meta">WHO-GMP • CDSCO</span>
                    <span className="pf-mfg-card__cta">View Manufacturer →</span>
                  </div>
                </Link>
              );
            })}
          </section>
        )}

        {/* Quality & Compliance Standards */}
        <section className="pub-grid-3" aria-label="Manufacturer quality and compliance standards">
          <article className="pub-card">
            <span className="pf-badge pf-badge--success" style={{ alignSelf: "flex-start" }}>
              WHO-GMP &amp; CDSCO
            </span>
            <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>Batch Traceability &amp; COA</h2>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
                lineHeight: 1.55,
              }}
            >
              Every inbound lot is verified at our Kolkata, Howrah &amp; Siliguri hubs against
              manufacturer Certificate of Analysis and batch expiry.
            </p>
          </article>
          <article className="pub-card">
            <span className="pf-badge pf-badge--info" style={{ alignSelf: "flex-start" }}>
              Authorized Chain
            </span>
            <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>Direct Stockist Procurement</h2>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
                lineHeight: 1.55,
              }}
            >
              Zero unverified intermediaries. Form 20B/21B wholesale compliance guarantees authentic
              formulations for retail chemists.
            </p>
          </article>
          <article className="pub-card">
            <span className="pf-badge pf-badge-emerald" style={{ alignSelf: "flex-start" }}>
              Cold Chain &amp; FEFO
            </span>
            <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 600 }}>Temperature-Controlled Hubs</h2>
            <p
              style={{
                margin: 0,
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
                lineHeight: 1.55,
              }}
            >
              Insulins, biologics, and vaccines are stored at 2°C–8°C with automated
              First-Expiry-First-Out dispatch rotation.
            </p>
          </article>
        </section>

        {/* Related Directories */}
        <section className="pub-card pub-related" aria-label="Explore related directories">
          <div className="pub-related__head">
            <div>
              <h2 className="pub-related__title">Browse by Brand, Category, or Wholesale Catalogue</h2>
              <p className="pub-related__desc">
                Switch between manufacturer profiles, pharmaceutical brands, and therapeutic
                categories.
              </p>
            </div>
            <Link href="/catalogue" className="pf-btn pf-btn--secondary pf-btn--sm">
              Full Products Catalogue →
            </Link>
          </div>
          <div className="pub-related__grid">
            <Link href="/brands" className="pub-related__tile">
              <span className="pub-related__tile-lead">
                <Award size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                <span className="pub-related__tile-label">Brands Directory</span>
              </span>
              <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
            </Link>
            <Link href="/categories" className="pub-related__tile">
              <span className="pub-related__tile-lead">
                <Layers size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                <span className="pub-related__tile-label">Therapeutic Categories</span>
              </span>
              <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
            </Link>
            <Link href="/for-retailers" className="pub-related__tile">
              <span className="pub-related__tile-lead">
                <Store size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                <span className="pub-related__tile-label">For Retail Pharmacies</span>
              </span>
              <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
            </Link>
            <Link href="/for-distributors" className="pub-related__tile">
              <span className="pub-related__tile-lead">
                <Warehouse size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                <span className="pub-related__tile-label">For Distributors</span>
              </span>
              <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
            </Link>
            <Link href="/track" className="pub-related__tile">
              <span className="pub-related__tile-lead">
                <Truck size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                <span className="pub-related__tile-label">Delivery &amp; Cold-Chain</span>
              </span>
              <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
            </Link>
          </div>
        </section>

        <section className="pub-cta-strip" aria-label="Partner onboarding call to action">
          <div className="pf-split-row">
            <div className="pf-stack-xs">
              <h2 style={{ fontSize: "var(--text-h3)", fontWeight: 700 }}>
                Partner with Authorized Pharmaceutical Manufacturers
              </h2>
              <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                Complete digital KYC with your Drug License &amp; GSTIN to unlock wholesale PTR and
                institutional supply.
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
          </div>
        </section>
      </div>
    </PublicShell>
  );
}

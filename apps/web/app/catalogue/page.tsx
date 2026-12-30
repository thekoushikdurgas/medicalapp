"use client";

import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent } from "react";
import Link from "next/link";
import {
  AlertCircle,
  ChevronLeft,
  ChevronRight,
  FlaskConical,
  HeartPulse,
  LayoutGrid,
  List,
  Lock,
  Package,
  Pill,
  Search,
  Snowflake,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { fetchPublicCatalogue, type PublicProductItem } from "../../lib/public";

const DOSAGE_TABS = [
  { key: "all", label: "All SKUs" },
  { key: "Tablets & Capsules", label: "Tablets & Capsules" },
  { key: "Chronic & Specialty", label: "Chronic & Specialty" },
  { key: "Injections & Cold Chain", label: "Cold-Chain" },
  { key: "Syrups & Suspensions", label: "Syrups" },
];

function getItemIcon(item: PublicProductItem) {
  if (item.requiresColdChain) {
    return <Snowflake size={18} className="pf-icon" aria-hidden="true" />;
  }
  const cat = (item.categoryName || "").toLowerCase();
  if (cat.includes("chronic") || cat.includes("cardiac")) {
    return <HeartPulse size={18} className="pf-icon" aria-hidden="true" />;
  }
  if (cat.includes("syrup") || cat.includes("suspension")) {
    return <FlaskConical size={18} className="pf-icon" aria-hidden="true" />;
  }
  return <Pill size={18} className="pf-icon" aria-hidden="true" />;
}

export default function PublicCataloguePage() {
  const [search, setSearch] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("all");
  const [selectedBrand, setSelectedBrand] = useState("all");
  const [viewMode, setViewMode] = useState<"grid" | "list">("grid");
  const catScrollRef = useRef<HTMLDivElement>(null);

  const scrollCategories = (dir: -1 | 1) => {
    catScrollRef.current?.scrollBy({ left: dir * 200, behavior: "smooth" });
  };
  const [items, setItems] = useState<PublicProductItem[]>([]);
  const [hasNextPage, setHasNextPage] = useState(false);
  const [endCursor, setEndCursor] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadCatalogue = useCallback(async (queryText: string, after?: string | null) => {
    if (after) setLoadingMore(true);
    else setLoading(true);
    setErrorMessage(null);
    try {
      const res = await fetchPublicCatalogue(queryText, 24, after);
      setItems((prev) => (after ? [...prev, ...res.nodes] : res.nodes));
      setHasNextPage(res.pageInfo.hasNextPage);
      setEndCursor(res.pageInfo.endCursor ?? null);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load public catalogue.");
    } finally {
      setLoading(false);
      setLoadingMore(false);
    }
  }, []);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const initialQuery = params.get("q") || "";
    const initialCategory = params.get("category") || "all";
    const initialBrand = params.get("brand") || "all";
    if (initialQuery) setSearch(initialQuery);
    if (initialCategory !== "all") setSelectedCategory(initialCategory);
    if (initialBrand !== "all") setSelectedBrand(initialBrand);
    void loadCatalogue(initialQuery);
  }, [loadCatalogue]);

  function handleSearch(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    void loadCatalogue(search);
  }

  function handleClear() {
    setSearch("");
    setSelectedCategory("all");
    setSelectedBrand("all");
    void loadCatalogue("");
  }

  const categories = useMemo(() => {
    const set = new Set<string>();
    for (const item of items) {
      if (item.categoryName?.trim()) set.add(item.categoryName.trim());
    }
    return Array.from(set).sort((a, b) => a.localeCompare(b));
  }, [items]);

  const brands = useMemo(() => {
    const set = new Set<string>();
    for (const item of items) {
      if (item.brandName?.trim()) set.add(item.brandName.trim());
      else if (item.manufacturerName?.trim()) set.add(item.manufacturerName.trim());
    }
    return Array.from(set).sort((a, b) => a.localeCompare(b));
  }, [items]);

  const filteredItems = useMemo(() => {
    return items.filter((item) => {
      if (selectedCategory !== "all") {
        const cat = (item.categoryName || "").toLowerCase();
        const target = selectedCategory.toLowerCase();
        if (target === "injections & cold chain") {
          if (!item.requiresColdChain && !cat.includes("cold") && !cat.includes("inject")) return false;
        } else if (!cat.includes(target) && cat !== target) {
          return false;
        }
      }
      if (selectedBrand !== "all") {
        const brandVal = item.brandName?.trim() || item.manufacturerName?.trim() || "";
        if (brandVal.toLowerCase() !== selectedBrand.toLowerCase()) return false;
      }
      return true;
    });
  }, [items, selectedCategory, selectedBrand]);

  const tabCounts = useMemo(() => {
    const counts: Record<string, number> = { all: items.length };
    for (const tab of DOSAGE_TABS) {
      if (tab.key === "all") continue;
      counts[tab.key] = items.filter((item) => {
        const cat = (item.categoryName || "").toLowerCase();
        if (tab.key === "Injections & Cold Chain") {
          return Boolean(item.requiresColdChain) || cat.includes("cold") || cat.includes("inject");
        }
        return cat.includes(tab.key.toLowerCase());
      }).length;
    }
    return counts;
  }, [items]);

  return (
    <PublicShell>
      <div className="pf-section-stack-lg">
        <section className="pub-page-header" aria-labelledby="page-title">
          <div className="pub-page-header-inner">
            <div>
              <nav aria-label="Breadcrumb" className="pub-breadcrumb">
                <Link href="/">Home</Link>
                <span aria-hidden="true">/</span>
                <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Products</span>
              </nav>
              <h1 id="page-title" className="pub-page-title">
                Public Pharmaceutical Catalogue
              </h1>
              <p className="pub-page-lead">
                Permitted public SKU directory showing molecule, dosage form, pack size, and
                manufacturer. Trade rates and batch stock unlock after pharmacy KYC login.
              </p>
            </div>
            <Link href="/register" className="pf-btn pf-btn--primary">
              <Lock size={16} className="pf-icon" aria-hidden="true" />
              <span>Unlock Trade Rates</span>
            </Link>
          </div>
        </section>

        {/* Category Tabs & Filter Toolbar */}
        <section className="pub-kit-section" aria-label="Catalogue category tabs">
          <div className="pf-tabs pf-tabs--enclosed" role="tablist" aria-label="Dosage form categories">
            {DOSAGE_TABS.map((tab) => {
              const active = selectedCategory === tab.key;
              return (
                <button
                  key={tab.key}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  tabIndex={active ? 0 : -1}
                  className={`pf-tabs__tab ${active ? "pf-tabs__tab--active" : ""}`}
                  onClick={() => setSelectedCategory(tab.key)}
                >
                  <span>{tab.label}</span>
                  <span className="pf-tabs__count pf-tabular-nums">{tabCounts[tab.key] ?? 0}</span>
                </button>
              );
            })}
          </div>

          <form onSubmit={handleSearch} className="pf-toolbar-group" aria-label="Filter products">
            <div className="pf-toolbar-group__filters">
              <div className="pf-input-group" style={{ flex: "1.4 1 280px", minWidth: 0 }}>
                <span className="pf-input-group__addon">
                  <Search size={15} className="pf-icon" aria-hidden="true" />
                </span>
                <input
                  id="prod-search"
                  className="pf-input"
                  type="search"
                  placeholder="Search molecule, SKU, or manufacturer..."
                  aria-label="Search Product or Molecule"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
                <button type="submit" className="pf-btn pf-btn--primary">
                  Search
                </button>
                <button
                  type="button"
                  id="prod-clear"
                  className="pf-btn pf-btn--secondary"
                  title="Clear filters"
                  onClick={handleClear}
                >
                  Clear
                </button>
              </div>
              <div
                className="pf-scroll-bar"
                style={{ flex: "1 1 280px", minWidth: 0, padding: "4px 6px" }}
              >
                <div className="pf-scroll-bar__wrap">
                  <button
                    type="button"
                    className="pf-scroll-bar__nav"
                    aria-label="Scroll categories left"
                    onClick={() => scrollCategories(-1)}
                  >
                    <ChevronLeft size={15} aria-hidden="true" />
                  </button>
                  <div
                    ref={catScrollRef}
                    className="pf-scroll-bar__track"
                    style={{ padding: 0, gap: "var(--space-2)" }}
                  >
                    <select
                      id="prod-cat"
                      className="pf-select"
                      aria-label="Filter by category"
                      value={selectedCategory}
                      onChange={(e) => setSelectedCategory(e.target.value)}
                    >
                      <option value="all">All Categories</option>
                      {categories.map((cat) => (
                        <option key={cat} value={cat}>
                          {cat}
                        </option>
                      ))}
                    </select>
                    <select
                      id="prod-brand"
                      className="pf-select"
                      aria-label="Filter by brand"
                      value={selectedBrand}
                      onChange={(e) => setSelectedBrand(e.target.value)}
                    >
                      <option value="all">All Brands</option>
                      {brands.map((brand) => (
                        <option key={brand} value={brand}>
                          {brand}
                        </option>
                      ))}
                    </select>
                  </div>
                  <button
                    type="button"
                    className="pf-scroll-bar__nav"
                    aria-label="Scroll categories right"
                    onClick={() => scrollCategories(1)}
                  >
                    <ChevronRight size={15} aria-hidden="true" />
                  </button>
                </div>
              </div>
            </div>
            <div className="pf-toolbar-group__actions">
              <div
                style={{
                  display: "inline-flex",
                  flexWrap: "wrap",
                  alignItems: "center",
                  justifyContent: "space-between",
                  gap: "var(--space-2)",
                  flex: "1 1 auto",
                }}
              >
                <span id="prod-count" className="pf-badge pf-badge--neutral pf-tabular-nums">
                  Showing {filteredItems.length} of {items.length} SKUs
                </span>
              </div>
              <div className="pf-btn-group pf-btn-group--segmented" role="group" aria-label="View mode">
                <button
                  type="button"
                  className={`pf-btn-group__item ${viewMode === "grid" ? "is-active" : ""}`}
                  aria-pressed={viewMode === "grid"}
                  title="Grid view"
                  onClick={() => setViewMode("grid")}
                >
                  <LayoutGrid size={14} className="pf-icon" aria-hidden="true" />
                  <span>Grid</span>
                </button>
                <button
                  type="button"
                  className={`pf-btn-group__item ${viewMode === "list" ? "is-active" : ""}`}
                  aria-pressed={viewMode === "list"}
                  title="List view"
                  onClick={() => setViewMode("list")}
                >
                  <List size={14} className="pf-icon" aria-hidden="true" />
                  <span>List</span>
                </button>
              </div>
            </div>
          </form>
        </section>

        {errorMessage && (
          <section role="alert" className="pf-error-state">
            <span className="pf-error-state__icon" aria-hidden="true">
              <AlertCircle size={24} className="pf-icon" />
            </span>
            <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
              Unable to Load Catalogue
            </h2>
            <p style={{ margin: 0, maxWidth: "46ch", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
              {errorMessage}
            </p>
            <button
              type="button"
              className="pf-btn pf-btn--secondary pf-btn--sm"
              onClick={() => void loadCatalogue(search)}
            >
              Retry
            </button>
          </section>
        )}

        {loading ? (
          <section aria-label="Loading public catalogue" aria-busy="true" className="pub-grid-3">
            {[1, 2, 3, 4, 5, 6].map((idx) => (
              <div key={idx} className="pub-card">
                <div className="pf-skeleton pf-skeleton--title" />
                <div className="pf-skeleton pf-skeleton--text" />
                <div className="pf-skeleton pf-skeleton--text" />
              </div>
            ))}
          </section>
        ) : !errorMessage && filteredItems.length === 0 ? (
          <section className="pf-empty" aria-live="polite">
            <span className="pf-empty__icon" aria-hidden="true">
              <Package size={24} className="pf-icon" />
            </span>
            <h2 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
              No Matching Products
            </h2>
            <p style={{ margin: 0, maxWidth: "44ch", fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
              No public catalogue items matched your search or category filter.
            </p>
            <button type="button" className="pf-btn pf-btn--primary pf-btn--sm" onClick={handleClear}>
              Reset Filters
            </button>
          </section>
        ) : viewMode === "grid" ? (
          <section
            id="prod-grid"
            className="pub-grid-3 pf-tabpanel pf-tabpanel--flush"
            role="tabpanel"
            aria-label="Public SKU directory"
          >
            {filteredItems.map((item) => {
              const isCold = Boolean(item.requiresColdChain);
              return (
                <article key={item.id} className="pf-med-card prod-card">
                  <div className="pf-med-card__header">
                    <span className={`pf-badge ${isCold ? "pf-badge--info" : "pf-badge--success"}`}>
                      {item.categoryName || "Pharmaceutical"}
                    </span>
                    <span className="pf-med-card__code pf-font-mono">
                      {isCold ? "2°C–8°C" : item.hsnCode ? `HSN ${item.hsnCode}` : "HSN 3004"}
                    </span>
                  </div>
                  <div className="pf-med-card__body">
                    <h2 className="pf-med-card__title">{item.name}</h2>
                    <p className="pf-med-card__composition">
                      {item.genericName || "Standard formulation"}
                      {item.packLabel ? ` • ${item.packLabel}` : ""}
                    </p>
                    <p className="pf-med-card__meta">
                      Manufacturer: {item.manufacturerName || "Verified Lab"}
                      {item.brandName ? ` (${item.brandName})` : ""}
                      {isCold ? " • Cold-Chain Required" : " • Ambient Storage"}
                    </p>
                  </div>
                  <div className="pf-med-card__footer">
                    <span className="pf-med-card__rate">Trade rate: Login required</span>
                    <Link
                      href={`/catalogue/product?q=${encodeURIComponent(item.name)}`}
                      className="pf-med-card__cta"
                    >
                      View Details →
                    </Link>
                  </div>
                </article>
              );
            })}
          </section>
        ) : (
          <section id="prod-list" className="pf-item-group" aria-label="Public SKU list view">
            {filteredItems.map((item) => {
              const isCold = Boolean(item.requiresColdChain);
              return (
                <Link
                  key={item.id}
                  href={`/catalogue/product?q=${encodeURIComponent(item.name)}`}
                  className="pf-item-group__item prod-list-item"
                  style={{ textDecoration: "none" }}
                >
                  <div className="pf-item-group__lead">
                    <span
                      className="pf-item-group__media"
                      style={
                        isCold
                          ? { background: "var(--info-soft)", color: "var(--info-text)" }
                          : undefined
                      }
                    >
                      {getItemIcon(item)}
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title">{item.name}</h3>
                      <p className="pf-item-group__meta">
                        {item.genericName || "Standard formulation"}
                        {item.manufacturerName ? ` • ${item.manufacturerName}` : ""}
                        {item.packLabel ? ` • ${item.packLabel}` : ""}
                      </p>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className={`pf-badge ${isCold ? "pf-badge--info" : "pf-badge--success"}`}>
                      {isCold ? "2°C–8°C Cold-Chain" : item.categoryName || "Pharmaceutical"}
                    </span>
                    <span
                      className="pf-font-mono"
                      style={{ fontSize: "var(--text-caption)", color: "var(--text-muted)" }}
                    >
                      {item.hsnCode ? `HSN ${item.hsnCode}` : "HSN 3004"}
                    </span>
                  </div>
                </Link>
              );
            })}
          </section>
        )}

        <div className="pf-split-row">
          <div style={{ display: "flex", alignItems: "center", gap: "var(--space-3)", flexWrap: "wrap" }}>
            <p
              className="pf-tabular-nums"
              style={{ margin: 0, fontSize: "var(--text-caption)", color: "var(--text-muted)" }}
            >
              Showing {filteredItems.length} public catalogue SKUs
            </p>
            {hasNextPage && endCursor && (
              <button
                type="button"
                disabled={loadingMore}
                className="pf-btn pf-btn--secondary pf-btn--sm"
                onClick={() => void loadCatalogue(search, endCursor)}
              >
                {loadingMore ? "Loading more..." : "Load More Products"}
              </button>
            )}
          </div>
          <div
            className="pf-btn-group pf-btn-group--attached"
            role="group"
            aria-label="Directory pagination and login"
          >
            <Link href="/login" className="pf-btn pf-btn--secondary pf-btn--sm">
              Partner Login for Full Catalogue
            </Link>
            <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm">
              Register Pharmacy
            </Link>
          </div>
        </div>
      </div>
    </PublicShell>
  );
}

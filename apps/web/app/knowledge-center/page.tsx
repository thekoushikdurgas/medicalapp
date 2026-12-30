"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  AlertTriangle,
  BookOpen,
  Calendar,
  Landmark,
  ListTree,
  Search,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { fetchPublicCatalogue, type PublicProductItem } from "../../lib/public";

export default function KnowledgeCenterPage() {
  const [items, setItems] = useState<PublicProductItem[]>([]);
  const [search, setSearch] = useState("");
  const [activeTab, setActiveTab] = useState<"scope" | "sources">("scope");
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadKnowledge = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const res = await fetchPublicCatalogue("", 24);
      setItems(res.nodes);
    } catch (err) {
      setErrorMessage(
        err instanceof ApiClientError ? err.message : "Unable to load medicine reference."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadKnowledge();
  }, [loadKnowledge]);

  const filteredItems = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return items;
    return items.filter((item) => {
      const haystack = [
        item.name,
        item.genericName,
        item.manufacturerName,
        item.categoryName,
        item.hsnCode,
      ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();
      return haystack.includes(q);
    });
  }, [items, search]);

  return (
    <PublicShell>
      <div className="pf-section-stack-lg">
        {/* Non-Medical-Advice & Evidence Guardrail Banner */}
        <div className="pf-alert pf-alert--info" role="note">
          <ShieldAlert size={18} className="pf-icon" aria-hidden="true" />
          <div>
            <div className="pf-alert__title">
              Public Reference Only — Not Personalized Medical Advice
            </div>
            <span>
              This center publishes verified regulatory, supply-chain, and reference documentation. It
              does not provide personalized medical advice, recommend self-medication, or replace a
              licensed pharmacist or clinician.
            </span>
          </div>
        </div>

        {/* Search & Filter Toolbar */}
        <div className="pf-pub-toolbar">
          <div className="pf-input-group" style={{ flex: 1, maxWidth: "460px" }}>
            <span className="pf-input-group__addon">
              <Search size={15} className="pf-icon" aria-hidden="true" />
            </span>
            <input
              type="search"
              id="research-search"
              className="pf-input"
              aria-label="Filter formulations and reference records"
              placeholder="Filter formulations by name, generic salt, or category..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Research actions">
            <span className="pf-badge pf-badge--neutral pf-tabular-nums" id="report-count-badge">
              {filteredItems.length} Formulations Loaded
            </span>
            <Link href="/catalogue" className="pf-btn pf-btn--secondary pf-btn--sm">
              Public Catalog
            </Link>
          </div>
        </div>

        {/* Editorial & Regulatory Standards Tabs */}
        <section className="pub-kit-section" aria-label="Editorial and Regulatory Standards">
          <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Knowledge center standards">
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "scope" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "scope"}
              aria-controls="mkc-tab-scope"
              id="mkc-btn-scope"
              onClick={() => setActiveTab("scope")}
            >
              <span>Public Reference Scope</span>
              <span className="pf-tabs__count">2</span>
            </button>
            <button
              type="button"
              className={`pf-tabs__tab ${activeTab === "sources" ? "pf-tabs__tab--active" : ""}`}
              role="tab"
              aria-selected={activeTab === "sources"}
              aria-controls="mkc-tab-sources"
              id="mkc-btn-sources"
              onClick={() => setActiveTab("sources")}
            >
              <span>Statutory Sources</span>
              <span className="pf-tabs__count">1</span>
            </button>
          </div>
          <div className="pf-tab-panels">
            <div
              id="mkc-tab-scope"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="mkc-btn-scope"
              hidden={activeTab !== "scope"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <BookOpen size={16} className="pf-icon" aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">Non-Clinical Packaging &amp; Salt Metadata</div>
                      <div className="pf-item-group__meta">
                        Verified generic composition, dosage form, pack size, and printed MRP only.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--success">Public Safe</span>
                  </div>
                </div>
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <ShieldAlert size={16} className="pf-icon" aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">No Personalized Medical Advice</div>
                      <div className="pf-item-group__meta">
                        All Schedule H, H1, and X drugs require valid prescriptions and licensed
                        dispensing.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--info">CDSCO</span>
                  </div>
                </div>
              </div>
            </div>
            <div
              id="mkc-tab-sources"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="mkc-btn-sources"
              hidden={activeTab !== "sources"}
            >
              <div className="pf-item-group pf-item-group--cards">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Landmark size={16} className="pf-icon" aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <div className="pf-item-group__title">CDSCO &amp; NPPA Standards</div>
                      <div className="pf-item-group__meta">
                        Drugs and Cosmetics Act &amp; Rules classification and pricing display norms.
                      </div>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--neutral">Regulatory</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {loading ? (
          <section aria-label="Loading data" aria-busy="true" className="pf-state-panel">
            <div style={{ display: "grid", gap: "12px" }}>
              <div className="pf-skel-bar" style={{ width: "42%", height: "18px" }} />
              <div className="pf-skel-bar" style={{ width: "100%" }} />
              <div className="pf-skel-bar" style={{ width: "88%" }} />
              <div className="pf-skel-bar" style={{ width: "72%" }} />
            </div>
          </section>
        ) : errorMessage ? (
          <div className="pf-alert pf-alert--danger" role="alert">
            <AlertCircle size={18} className="pf-icon" aria-hidden="true" />
            <div>
              <div className="pf-alert__title">Medicine Reference Feed Temporarily Unavailable</div>
              <p className="pf-text-sm">{errorMessage}</p>
              <button
                type="button"
                className="pf-btn pf-btn--primary pf-btn--sm"
                onClick={() => void loadKnowledge()}
              >
                Retry
              </button>
            </div>
          </div>
        ) : (
          <div className="pf-pub-research-layout">
            {/* Left: Contents Panel */}
            <aside className="pf-pub-toc" aria-label="Report contents">
              <div className="pf-pub-toc__head">
                <div className="pf-pub-toc__title-wrap">
                  <ListTree size={14} className="pf-icon" aria-hidden="true" />
                  <h2 className="pf-pub-toc__title">Contents</h2>
                </div>
                <span className="pf-pub-toc__count pf-tabular-nums">04</span>
              </div>
              <ul className="pf-pub-toc__list">
                <li>
                  <a href="#sec-summary" className="pf-pub-toc__link pf-pub-toc__link--active">
                    <span className="pf-pub-toc__num">01</span>
                    <span>Summary &amp; Metadata</span>
                  </a>
                </li>
                <li>
                  <a href="#sec-formulations" className="pf-pub-toc__link">
                    <span className="pf-pub-toc__num">02</span>
                    <span>Formulation Reference</span>
                  </a>
                </li>
                <li>
                  <a href="#sec-regulatory" className="pf-pub-toc__link">
                    <span className="pf-pub-toc__num">03</span>
                    <span>Regulatory Notices</span>
                  </a>
                </li>
                <li>
                  <a href="#sec-limitations" className="pf-pub-toc__link">
                    <span className="pf-pub-toc__num">04</span>
                    <span>Limitations &amp; Disclaimers</span>
                  </a>
                </li>
              </ul>
            </aside>

            {/* Center: Long-Form Article Body + Live Catalogue Reference */}
            <article className="pf-pub-article" aria-labelledby="article-title">
              <header id="sec-summary" className="pf-stack-sm">
                <div className="pf-pub-chip-row">
                  <span className="pf-badge pf-badge--primary">PUB-KC · KNOWLEDGE CENTER</span>
                  <span className="pf-badge pf-badge--info">CDSCO &amp; NPPA Compliant</span>
                </div>
                <h1 id="article-title" className="pf-pub-hero__title">
                  Pharmaceutical Reference &amp; Formulations
                </h1>
                <p className="pf-pub-section__lead">
                  Verified public metadata for active pharmaceutical formulations, generic
                  compositions, HSN classifications, and storage handling requirements.
                </p>
                <div className="pf-pub-article__meta-bar">
                  <span className="pf-pub-article__meta-item">
                    <ShieldCheck size={14} className="pf-icon" aria-hidden="true" />
                    <span className="pf-pub-article__meta-text">
                      <strong>Source:</strong> Pharmacy Fantasy Regulatory Desk
                    </span>
                  </span>
                  <span className="pf-pub-article__meta-item">
                    <Calendar size={14} className="pf-icon" aria-hidden="true" />
                    <span>
                      <strong>Scope:</strong> Public B2B Reference
                    </span>
                  </span>
                </div>
              </header>

              <section id="sec-formulations" className="pf-pub-article__section">
                <h2>Formulation Reference Directory</h2>
                {filteredItems.length === 0 ? (
                  <div className="pf-empty">
                    <h3 className="pf-empty__title">No Matching Formulations</h3>
                    <p className="pf-empty__desc">
                      No verified formulations matched your current search filter.
                    </p>
                    {search && (
                      <button
                        type="button"
                        className="pf-btn pf-btn--primary pf-btn--sm"
                        onClick={() => setSearch("")}
                      >
                        Reset Filter
                      </button>
                    )}
                  </div>
                ) : (
                  <div className="pub-grid-2">
                    {filteredItems.map((item) => (
                      <article key={item.id} className="pf-med-card">
                        <div className="pf-med-card__header">
                          <span
                            className={`pf-badge ${
                              item.requiresColdChain ? "pf-badge--info" : "pf-badge--success"
                            }`}
                          >
                            {item.categoryName || "Formulation"}
                          </span>
                          <span className="pf-med-card__code pf-font-mono">
                            {item.hsnCode ? `HSN ${item.hsnCode}` : "HSN 3004"}
                          </span>
                        </div>
                        <div className="pf-med-card__body">
                          <h3 className="pf-med-card__title">{item.name}</h3>
                          <p className="pf-med-card__composition">
                            Generic: {item.genericName || "—"}
                          </p>
                          <p className="pf-med-card__meta">
                            Manufacturer: {item.manufacturerName || "—"}
                            {item.packLabel ? ` • ${item.packLabel}` : ""}
                          </p>
                        </div>
                        <div className="pf-med-card__footer">
                          <span className="pf-med-card__rate">
                            {item.requiresColdChain ? "2°C–8°C Cold-Chain" : "Ambient Storage"}
                          </span>
                          <Link
                            href={`/catalogue/product?q=${encodeURIComponent(item.name)}`}
                            className="pf-med-card__cta"
                          >
                            View Spec →
                          </Link>
                        </div>
                      </article>
                    ))}
                  </div>
                )}
              </section>

              <section id="sec-regulatory" className="pf-pub-article__section">
                <h2>Relevant Regulatory Notices</h2>
                <div className="pf-alert pf-alert--warning">
                  <AlertTriangle size={18} className="pf-icon" aria-hidden="true" />
                  <div>
                    <div className="pf-alert__title">Schedule H / H1 / X Dispensing Compliance</div>
                    <span>
                      Wholesale trade rates (PTR/PTS) and batch stock are restricted to pharmacies
                      with verified Form 20B / 21B Drug Licenses and active GSTIN.
                    </span>
                  </div>
                </div>
              </section>

              <section id="sec-limitations" className="pf-pub-article__section">
                <h2>Limitations &amp; Disclaimers</h2>
                <p>
                  Public formulation metadata is provided solely for licensed B2B pharmacy reference
                  and supply-chain verification. It does not constitute clinical guidance or replace a
                  registered medical practitioner&apos;s prescription.
                </p>
              </section>
            </article>
          </div>
        )}
      </div>
    </PublicShell>
  );
}

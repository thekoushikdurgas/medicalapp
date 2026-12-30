"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  ArrowRight,
  Award,
  Barcode,
  Check,
  ChevronRight,
  Factory,
  FileText,
  Layers,
  Lock,
  Pill,
  ShieldAlert,
  Thermometer,
  Truck,
} from "lucide-react";
import { PublicShell } from "../../../components/PublicShell";
import { ApiClientError } from "../../../lib/api";
import { fetchPublicCatalogue, type PublicProductItem } from "../../../lib/public";

export default function PublicProductDetailPage() {
  const [queryName, setQueryName] = useState("");
  const [product, setProduct] = useState<PublicProductItem | null>(null);
  const [relatedProducts, setRelatedProducts] = useState<PublicProductItem[]>([]);
  const [activeTab, setActiveTab] = useState<"specs" | "storage">("specs");
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadProduct = useCallback(async (q: string) => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const res = await fetchPublicCatalogue(q, 5);
      const primary = res.nodes[0] ?? null;
      setProduct(primary);
      setRelatedProducts(res.nodes.slice(1, 4));
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load product details.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const q = new URLSearchParams(window.location.search).get("q") || "";
    setQueryName(q);
    void loadProduct(q);
  }, [loadProduct]);

  const isColdChain = Boolean(product?.requiresColdChain);

  return (
    <PublicShell>
      <div className="pf-section-stack-lg">
        {/* Directory View Tabs */}
        <section className="pub-kit-section" aria-label="Product specification tabs">
          <div className="pf-tabs pf-tabs--enclosed" role="tablist" aria-label="View options">
            <button
              type="button"
              role="tab"
              id="tab-pub-05-1"
              aria-selected={activeTab === "specs"}
              aria-controls="panel-pub-05-1"
              tabIndex={activeTab === "specs" ? 0 : -1}
              className={`pf-tabs__tab ${activeTab === "specs" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setActiveTab("specs")}
            >
              <span>Specifications &amp; HSN</span>
            </button>
            <button
              type="button"
              role="tab"
              id="tab-pub-05-2"
              aria-selected={activeTab === "storage"}
              aria-controls="panel-pub-05-2"
              tabIndex={activeTab === "storage" ? 0 : -1}
              className={`pf-tabs__tab ${activeTab === "storage" ? "pf-tabs__tab--active" : ""}`}
              onClick={() => setActiveTab("storage")}
            >
              <span>Storage &amp; Dispatch</span>
            </button>
          </div>
          <div className="pf-tab-panels">
            <div
              id="panel-pub-05-1"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-pub-05-1"
              hidden={activeTab !== "specs"}
            >
              <div className="pf-split-row">
                <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                  {product
                    ? `${product.genericName || product.name} · HSN ${product.hsnCode || "3004"} · ${
                        product.gstRate
                          ? `${product.gstRate.includes("%") ? product.gstRate : `${product.gstRate}%`} GST`
                          : "GST Compliant"
                      }`
                    : "Public product specifications, HSN mapping, and GST slab details."}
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
              id="panel-pub-05-2"
              className="pf-tabpanel pf-tabpanel--card"
              role="tabpanel"
              aria-labelledby="tab-pub-05-2"
              hidden={activeTab !== "storage"}
            >
              <div className="pf-item-group">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Thermometer size={16} className="pf-icon" aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title">Storage &amp; Dispatch</h3>
                      <p className="pf-item-group__meta">
                        {isColdChain
                          ? "Validated 2°C–8°C Cold-Chain Storage · FEFO Verified Batch Allocation"
                          : "Ambient storage below 25°C · FEFO Verified Batch Allocation"}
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

        {/* Breadcrumb */}
        <nav aria-label="Breadcrumb" className="pub-breadcrumb" style={{ marginBottom: 0 }}>
          <Link href="/">Home</Link>
          <span aria-hidden="true">/</span>
          <Link href="/catalogue">Products</Link>
          {product?.categoryName && (
            <>
              <span aria-hidden="true">/</span>
              <Link href={`/categories`}>{product.categoryName}</Link>
            </>
          )}
          <span aria-hidden="true">/</span>
          <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>
            {product?.name || queryName || "Product Detail"}
          </span>
        </nav>

        {loading ? (
          <section className="pub-card" aria-busy="true" aria-label="Loading product details">
            <div className="pf-skeleton pf-skeleton--title" />
            <div className="pf-skeleton pf-skeleton--text" />
            <div className="pf-skeleton pf-skeleton--text" />
          </section>
        ) : errorMessage ? (
          <section className="pf-error-state" role="alert">
            <span className="pf-error-state__icon" aria-hidden="true">
              <AlertCircle size={24} className="pf-icon" />
            </span>
            <h1 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
              Unable to Load Product
            </h1>
            <p
              style={{
                margin: 0,
                maxWidth: "46ch",
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              {errorMessage} Reference: <span className="pf-font-mono pf-tabular-nums">ERR-PUB-05</span>.
            </p>
            <button
              type="button"
              className="pf-btn pf-btn--secondary pf-btn--sm"
              onClick={() => void loadProduct(queryName)}
            >
              Retry
            </button>
          </section>
        ) : !product ? (
          <section className="pf-empty" aria-live="polite">
            <span className="pf-empty__icon" aria-hidden="true">
              <Pill size={24} className="pf-icon" />
            </span>
            <h1 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
              Product Not Found
            </h1>
            <p
              style={{
                margin: 0,
                maxWidth: "44ch",
                fontSize: "var(--text-body-sm)",
                color: "var(--text-secondary)",
              }}
            >
              No public product matched &ldquo;{queryName || "this query"}&rdquo;.
            </p>
            <Link href="/catalogue" className="pf-btn pf-btn--primary pf-btn--sm">
              Browse All Products
            </Link>
          </section>
        ) : (
          <>
            <div
              id="prod-detail-grid"
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
                gap: "var(--space-6)",
                alignItems: "start",
              }}
            >
              {/* Public Product Specification */}
              <section
                className="pub-card"
                style={{ padding: "var(--space-6)" }}
                aria-labelledby="prod-title"
              >
                <div className="pf-btn-group">
                  <span className="pf-badge pf-badge--success">
                    {product.drugSchedule ? `Schedule ${product.drugSchedule}` : "Schedule H Prescription"}
                  </span>
                  <span className="pf-badge pf-badge--neutral pf-font-mono">
                    HSN {product.hsnCode || "3004"}
                  </span>
                  {isColdChain && <span className="pf-badge pf-badge--info">2°C–8°C Cold-Chain</span>}
                </div>
                <div className="pf-stack-xs">
                  <h1 id="prod-title" style={{ margin: 0, fontSize: "var(--text-h1)", fontWeight: 700 }}>
                    {product.name}
                  </h1>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "var(--text-body)",
                      color: "var(--text-secondary)",
                      lineHeight: 1.55,
                    }}
                  >
                    {product.genericName || "Verified pharmaceutical formulation"}
                  </p>
                </div>

                <dl
                  className="pub-grid-2"
                  style={{
                    margin: 0,
                    paddingTop: "var(--space-4)",
                    borderTop: "1px solid var(--border-color)",
                    gap: "var(--space-4)",
                  }}
                >
                  <div>
                    <dt style={{ fontSize: "var(--text-caption)", color: "var(--text-muted)" }}>
                      Category
                    </dt>
                    <dd style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", fontWeight: 600 }}>
                      <Link
                        href="/categories"
                        style={{ color: "var(--primary-color)", textDecoration: "none" }}
                      >
                        {product.categoryName || "Pharmaceuticals"}
                      </Link>
                    </dd>
                  </div>
                  <div>
                    <dt style={{ fontSize: "var(--text-caption)", color: "var(--text-muted)" }}>
                      Brand &amp; Manufacturer
                    </dt>
                    <dd style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", fontWeight: 600 }}>
                      <Link
                        href="/brands"
                        style={{ color: "var(--primary-color)", textDecoration: "none" }}
                      >
                        {product.brandName || "Authorized Brand"}
                      </Link>{" "}
                      •{" "}
                      <Link
                        href="/manufacturers"
                        style={{ color: "var(--primary-color)", textDecoration: "none" }}
                      >
                        {product.manufacturerName || "Verified Manufacturer"}
                      </Link>
                    </dd>
                  </div>
                  <div>
                    <dt style={{ fontSize: "var(--text-caption)", color: "var(--text-muted)" }}>
                      Standard Pack Size
                    </dt>
                    <dd style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", fontWeight: 600 }}>
                      {product.packLabel || "Standard Trade Pack"}
                    </dd>
                  </div>
                  <div>
                    <dt style={{ fontSize: "var(--text-caption)", color: "var(--text-muted)" }}>
                      Storage Requirement
                    </dt>
                    <dd style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", fontWeight: 600 }}>
                      {isColdChain ? "Cold-chain 2°C–8°C" : "Store below 25°C in dry place"}
                    </dd>
                  </div>
                  <div>
                    <dt style={{ fontSize: "var(--text-caption)", color: "var(--text-muted)" }}>
                      GST Slab
                    </dt>
                    <dd
                      className="pf-tabular-nums"
                      style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", fontWeight: 600 }}
                    >
                      {product.gstRate
                        ? `${product.gstRate.includes("%") ? product.gstRate : `${product.gstRate}%`} GST`
                        : "12% (6% CGST + 6% SGST)"}
                    </dd>
                  </div>
                  <div>
                    <dt style={{ fontSize: "var(--text-caption)", color: "var(--text-muted)" }}>
                      Dispatch Policy
                    </dt>
                    <dd style={{ margin: "4px 0 0", fontSize: "var(--text-body-sm)", fontWeight: 600 }}>
                      FEFO Verified Batch Allocation
                    </dd>
                  </div>
                </dl>
              </section>

              {/* Protected Purchasing Gate */}
              <aside
                className="pub-card"
                style={{ padding: "var(--space-6)" }}
                aria-label="Protected B2B wholesale purchasing"
              >
                <div className="pf-inline-sm" style={{ color: "var(--primary-color)" }}>
                  <ShieldAlert size={20} className="pf-icon" aria-hidden="true" />
                  <h2
                    style={{
                      margin: 0,
                      fontSize: "var(--text-h3)",
                      fontWeight: 600,
                      color: "var(--text-primary)",
                    }}
                  >
                    Protected B2B Wholesale Purchasing
                  </h2>
                </div>
                <p
                  style={{
                    margin: 0,
                    fontSize: "var(--text-body-sm)",
                    color: "var(--text-secondary)",
                    lineHeight: 1.55,
                  }}
                >
                  PTR/PTS wholesale rates, free-quantity schemes, and live warehouse batch availability
                  are visible only to KYC-verified retail pharmacies.
                </p>
                <div className="pub-gated-box">
                  <div className="pub-gated-title">
                    <Lock
                      size={15}
                      className="pf-icon"
                      aria-hidden="true"
                      style={{ color: "var(--primary-color)" }}
                    />
                    <span>Required for Account Activation</span>
                  </div>
                  <div className="pf-item-group">
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <Check size={15} className="pf-icon" aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <span className="pf-item-group__meta" style={{ color: "var(--text-secondary)" }}>
                            Valid Retail Drug License (Form 20B / 21B)
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <Check size={15} className="pf-icon" aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <span className="pf-item-group__meta" style={{ color: "var(--text-secondary)" }}>
                            Active GSTIN Registration
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <Check size={15} className="pf-icon" aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <span className="pf-item-group__meta" style={{ color: "var(--text-secondary)" }}>
                            Registered Pharmacy Address &amp; Contact
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
                <div className="pf-stack-sm">
                  <Link
                    href="/register"
                    className="pf-btn pf-btn--primary"
                    style={{ width: "100%", justifyContent: "center" }}
                  >
                    <span>Register Your Pharmacy to Order</span>
                    <ArrowRight size={16} className="pf-icon" aria-hidden="true" />
                  </Link>
                  <Link
                    href="/login"
                    className="pf-btn pf-btn--secondary"
                    style={{ width: "100%", justifyContent: "center" }}
                  >
                    Existing Partner? Login to View Trade Rate
                  </Link>
                </div>
              </aside>
            </div>

            {/* Therapeutic & Cold-Chain Assurance */}
            <section className="pub-grid-3" aria-label="Regulatory and quality assurance">
              <article className="pub-card pf-stack-xs">
                <span className="pub-role-icon" aria-hidden="true">
                  <Barcode size={18} className="pf-icon" />
                </span>
                <h3 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                  FEFO Batch Traceability
                </h3>
                <p
                  style={{
                    margin: 0,
                    fontSize: "var(--text-body-sm)",
                    color: "var(--text-secondary)",
                    lineHeight: 1.55,
                  }}
                >
                  Every strip and box is barcode-scanned at inward GRN and dispatch, guaranteeing minimum
                  90-day shelf life on delivery.
                </p>
              </article>
              <article className="pub-card pf-stack-xs">
                <span className="pub-role-icon" aria-hidden="true">
                  <FileText size={18} className="pf-icon" />
                </span>
                <h3 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                  GST &amp; HSN Compliance
                </h3>
                <p
                  style={{
                    margin: 0,
                    fontSize: "var(--text-body-sm)",
                    color: "var(--text-secondary)",
                    lineHeight: 1.55,
                  }}
                >
                  HSN {product.hsnCode || "3004"} mapped to GST with automated CGST/SGST tax invoices,
                  batch numbers, and expiry dates printed per line.
                </p>
              </article>
              <article className="pub-card pf-stack-xs">
                <span className="pub-role-icon" aria-hidden="true">
                  <Truck size={18} className="pf-icon" />
                </span>
                <h3 style={{ margin: 0, fontSize: "var(--text-h3)", fontWeight: 600 }}>
                  Same-Day Metro Dispatch
                </h3>
                <p
                  style={{
                    margin: 0,
                    fontSize: "var(--text-body-sm)",
                    color: "var(--text-secondary)",
                    lineHeight: 1.55,
                  }}
                >
                  Orders placed before 1:00 PM IST qualify for same-day Kolkata &amp; Howrah van
                  dispatch with OTP-verified POD.
                </p>
              </article>
            </section>

            {/* Related Formulations & Directory Links */}
            <section
              className="pub-card pf-stack-md"
              style={{ padding: "var(--space-6)" }}
              aria-labelledby="related-skus-heading"
            >
              <div className="pf-split-row">
                <div>
                  <h2 id="related-skus-heading" style={{ margin: 0, fontSize: "var(--text-h2)", fontWeight: 700 }}>
                    Related Formulations &amp; Taxonomy
                  </h2>
                  <p
                    style={{
                      margin: "4px 0 0",
                      fontSize: "var(--text-body-sm)",
                      color: "var(--text-secondary)",
                    }}
                  >
                    Explore comparable SKUs and taxonomy directories in the public catalogue.
                  </p>
                </div>
                <Link href="/catalogue" className="pf-btn pf-btn--secondary pf-btn--sm">
                  All Products →
                </Link>
              </div>

              {relatedProducts.length > 0 && (
                <div className="pub-grid-3">
                  {relatedProducts.map((rel) => (
                    <Link
                      key={rel.id}
                      href={`/catalogue/product?q=${encodeURIComponent(rel.name)}`}
                      className={`pf-resource-card ${rel.requiresColdChain ? "pf-resource-card--info" : ""}`}
                    >
                      <div className="pf-resource-card__header">
                        <span
                          className={`pf-badge ${
                            rel.requiresColdChain ? "pf-badge--info" : "pf-badge--success"
                          }`}
                        >
                          {rel.requiresColdChain ? "2–8°C Cold-Chain" : rel.categoryName || "Pharmaceutical"}
                        </span>
                        <span
                          className="pf-font-mono"
                          style={{ fontSize: "var(--text-caption)", color: "var(--text-muted)" }}
                        >
                          {rel.hsnCode ? `HSN ${rel.hsnCode}` : "HSN 3004"}
                        </span>
                      </div>
                      <div className="pf-resource-card__body">
                        <h3 className="pf-resource-card__title">{rel.name}</h3>
                        <p className="pf-resource-card__desc">
                          {rel.genericName || "Standard formulation"}
                          {rel.manufacturerName ? ` • ${rel.manufacturerName}` : ""}
                        </p>
                      </div>
                      <div className="pf-resource-card__footer">
                        <span className="pf-resource-card__meta">Public Spec</span>
                        <span className="pf-resource-card__cta">View SKU →</span>
                      </div>
                    </Link>
                  ))}
                </div>
              )}

              <div className="pub-related__grid">
                <Link href="/categories" className="pub-related__tile">
                  <span className="pub-related__tile-lead">
                    <Layers size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                    <span className="pub-related__tile-label">
                      Browse {product.categoryName || "Categories"}
                    </span>
                  </span>
                  <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
                </Link>
                <Link href="/brands" className="pub-related__tile">
                  <span className="pub-related__tile-lead">
                    <Award size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                    <span className="pub-related__tile-label">
                      More from {product.brandName || "Brands"}
                    </span>
                  </span>
                  <ChevronRight size={14} className="pf-icon pub-related__tile-arrow" aria-hidden="true" />
                </Link>
                <Link href="/manufacturers" className="pub-related__tile">
                  <span className="pub-related__tile-lead">
                    <Factory size={15} className="pf-icon pub-related__tile-icon" aria-hidden="true" />
                    <span className="pub-related__tile-label">
                      {product.manufacturerName || "Manufacturers"} Profile
                    </span>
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
          </>
        )}
      </div>
    </PublicShell>
  );
}

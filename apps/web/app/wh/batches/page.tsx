"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  Boxes,
  ClipboardCheck,
  ClipboardList,
  FileText,
  Inbox,
  IndianRupee,
  LayoutDashboard,
  PackagePlus,
  RefreshCw,
  RotateCcw,
  Scale,
  Search,
  X,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  fetchBatchesFefo,
  fetchWarehouseInventorySummary,
  fetchWarehouses,
  type BatchBalanceItem,
  type InventorySummaryItem,
  type WarehouseItem,
} from "../../../lib/warehouse";

const WH_NAV_GROUPS: NavGroup[] = [
  {
    title: "Warehouse Hub",
    items: [
      { label: "Warehouse Dashboard", href: "/wh", icon: <LayoutDashboard size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Batch Inventory (FEFO)", href: "/wh/batches", icon: <Boxes size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Procurement & GRN", href: "/wh/procurement", icon: <PackagePlus size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Stock Audit", href: "/wh/audit", icon: <ClipboardCheck size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Orders Queue", href: "/wh/orders", icon: <ClipboardList size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
  {
    title: "Dispatch & Finance",
    items: [
      { label: "Invoices & Challans", href: "/wh/invoices", icon: <FileText size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Payment Collection", href: "/wh/payments", icon: <IndianRupee size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "UTR & Allocation", href: "/wh/reconcile", icon: <Scale size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Returns & Credit Notes", href: "/wh/returns", icon: <RotateCcw size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
];

type BatchTab = "batches" | "summary";
type ExpiryBucket = "all" | "exp30" | "exp90" | "safe";

function getDaysToExpiry(expiryDate: string): number {
  return Math.ceil((new Date(expiryDate).getTime() - Date.now()) / (1000 * 60 * 60 * 24));
}

function getExpiryBadge(expiryDate: string): { label: string; cls: string; bucket: ExpiryBucket } {
  const days = getDaysToExpiry(expiryDate);
  if (days <= 0) return { label: "Expired", cls: "pf-badge--danger", bucket: "exp30" };
  if (days <= 7) return { label: `Critical (${days}d)`, cls: "pf-badge--danger", bucket: "exp30" };
  if (days <= 30) return { label: `Expiring (${days}d)`, cls: "pf-badge--danger", bucket: "exp30" };
  if (days <= 90) return { label: `Watch (${days}d)`, cls: "pf-badge--warning", bucket: "exp90" };
  return { label: `Safe (${days}d)`, cls: "pf-badge--success", bucket: "safe" };
}

function getSkuStatusBadge(item: InventorySummaryItem): { label: string; cls: string } {
  if (item.available <= 0) return { label: "Out of Stock", cls: "pf-badge--danger" };
  if (item.available <= 50 || item.nearExpiryQty > 0) return { label: "Watch / Low", cls: "pf-badge--warning" };
  return { label: "Healthy", cls: "pf-badge--success" };
}

function BatchInventoryContent({ session }: { session: AuthPayload }) {
  const [warehouses, setWarehouses] = useState<WarehouseItem[]>([]);
  const [selectedWhId, setSelectedWhId] = useState("");
  const [products, setProducts] = useState<InventorySummaryItem[]>([]);
  const [selectedProductId, setSelectedProductId] = useState("");
  const [batches, setBatches] = useState<BatchBalanceItem[]>([]);
  const [activeTab, setActiveTab] = useState<BatchTab>("batches");
  const [expiryFilter, setExpiryFilter] = useState<ExpiryBucket>("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [inspectedBatch, setInspectedBatch] = useState<BatchBalanceItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadBatches = useCallback(
    async (whId?: string, prodId?: string) => {
      setLoading(true);
      setErrorMessage(null);
      try {
        const whList = warehouses.length > 0 ? warehouses : await fetchWarehouses(session.accessToken);
        if (warehouses.length === 0) setWarehouses(whList);

        const activeWhId = whId || selectedWhId || whList[0]?.id || "";
        if (!activeWhId) {
          setProducts([]);
          setBatches([]);
          return;
        }
        setSelectedWhId(activeWhId);

        const inv = await fetchWarehouseInventorySummary(activeWhId, session.accessToken);
        setProducts(inv);

        const activeProdId =
          prodId || (inv.some((p) => p.product.id === selectedProductId) ? selectedProductId : inv[0]?.product.id || "");
        setSelectedProductId(activeProdId);

        if (activeProdId) {
          const fefo = await fetchBatchesFefo(activeWhId, activeProdId, session.accessToken);
          setBatches(fefo);
        } else {
          setBatches([]);
        }
      } catch (err) {
        setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load FEFO batch inventory.");
      } finally {
        setLoading(false);
      }
    },
    [selectedProductId, selectedWhId, session.accessToken, warehouses]
  );

  useEffect(() => {
    void loadBatches();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const kpis = useMemo(() => {
    const onHand = products.reduce((sum, p) => sum + p.onHand, 0);
    const available = products.reduce((sum, p) => sum + p.available, 0);
    const reserved = products.reduce((sum, p) => sum + p.reserved, 0);
    const nearExpiry = products.reduce((sum, p) => sum + p.nearExpiryQty, 0);
    return { onHand, available, reserved, nearExpiry };
  }, [products]);

  const filteredBatches = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return batches.filter((b) => {
      const expiry = b.batch?.expiryDate ?? "";
      if (expiryFilter !== "all") {
        if (!expiry) return false;
        const bucket = getExpiryBadge(expiry).bucket;
        if (bucket !== expiryFilter) return false;
      }
      if (!q) return true;
      const batchNo = (b.batch?.batchNo ?? b.batchId).toLowerCase();
      return batchNo.includes(q) || b.id.toLowerCase().includes(q);
    });
  }, [batches, expiryFilter, searchQuery]);

  const filteredProducts = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return products;
    return products.filter(
      (item) =>
        item.product.sku.toLowerCase().includes(q) ||
        item.product.name.toLowerCase().includes(q)
    );
  }, [products, searchQuery]);

  const selectedProduct = products.find((p) => p.product.id === selectedProductId) ?? null;

  if (loading) {
    return (
      <section aria-label="Loading batch inventory" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Batch Inventory</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadBatches()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  if (warehouses.length === 0) {
    return (
      <section className="pf-state-panel pf-state-panel--centered">
        <Inbox size={28} strokeWidth={1.5} aria-hidden="true" />
        <h2 className="pf-state-panel__title">No Assigned Warehouses</h2>
        <p className="pf-state-panel__desc">Your account has no active warehouse scope assigned.</p>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Warehouse Inventory KPIs">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Total Units On Hand</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.onHand.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__meta"><span>{products.length} active SKUs</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Available for Allocation</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.available.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__meta"><span>Sellable units</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Reserved (FEFO)</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.reserved.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__meta"><span>Locked in pick lists</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-danger">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Near-Expiry Qty</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{kpis.nearExpiry.toLocaleString("en-IN")}</div>
          <div className="pf-stat-card__meta"><span>Prioritize FEFO dispatch</span></div>
        </article>
      </section>

      <div className="pf-card">
        <div className="pf-card__body">
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <div className="pf-field">
                <label htmlFor="batch-wh-select" className="pf-label">Warehouse</label>
                <select
                  id="batch-wh-select"
                  className="pf-select"
                  value={selectedWhId}
                  onChange={(e) => void loadBatches(e.target.value, "")}
                >
                  {warehouses.map((wh) => (
                    <option key={wh.id} value={wh.id}>
                      {wh.code} — {wh.name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="pf-field">
                <label htmlFor="batch-product-select" className="pf-label">Product SKU</label>
                <select
                  id="batch-product-select"
                  className="pf-select"
                  value={selectedProductId}
                  onChange={(e) => void loadBatches(selectedWhId, e.target.value)}
                >
                  {products.map((item) => (
                    <option key={item.product.id} value={item.product.id}>
                      {item.product.sku} — {item.product.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="pf-table-toolbar__actions">
              <Link href="/wh/procurement" className="pf-btn pf-btn--outline pf-btn--sm">
                <PackagePlus size={15} aria-hidden="true" />
                <span>New Purchase Entry</span>
              </Link>
              <button
                type="button"
                className="pf-btn pf-btn--secondary pf-btn--sm"
                onClick={() => void loadBatches(selectedWhId, selectedProductId)}
              >
                <RefreshCw size={15} aria-hidden="true" />
                <span>Refresh</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Inventory views">
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "batches"}
          className={`pf-tabs__tab ${activeTab === "batches" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("batches")}
        >
          FEFO Batch Inventory ({batches.length})
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "summary"}
          className={`pf-tabs__tab ${activeTab === "summary" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("summary")}
        >
          SKU Stock Breakdown ({products.length})
        </button>
      </div>

      {activeTab === "batches" ? (
        <section className="pf-table-card" aria-label="FEFO Batch Queue">
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <div>
                <h2 className="pf-card__title">FEFO Batch Queue</h2>
                {selectedProduct && (
                  <p className="pf-card__subtitle">
                    <span className="pf-font-mono">{selectedProduct.product.sku}</span> — {selectedProduct.product.name}
                  </p>
                )}
              </div>
              <div className="pf-search">
                <Search size={15} className="pf-search__icon" aria-hidden="true" />
                <input
                  type="search"
                  className="pf-input"
                  aria-label="Search batches"
                  placeholder="Filter batch #..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>
              <select
                aria-label="Filter by expiry tier"
                className="pf-select"
                value={expiryFilter}
                onChange={(e) => setExpiryFilter(e.target.value as ExpiryBucket)}
              >
                <option value="all">All Expiry Tiers</option>
                <option value="exp30">Expiry ≤ 30d / Critical</option>
                <option value="exp90">Watch (31–90d)</option>
                <option value="safe">Safe (&gt; 90d)</option>
              </select>
            </div>
            <div className="pf-table-toolbar__actions">
              <span className="pf-badge pf-badge--neutral pf-tabular-nums">{filteredBatches.length} batches</span>
            </div>
          </div>

          {filteredBatches.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <Inbox size={26} strokeWidth={1.5} aria-hidden="true" />
              <h3 className="pf-state-panel__title">No Matching Batches</h3>
              <p className="pf-state-panel__desc">No active batches found for the selected warehouse, product, or filter.</p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">Batch #</th>
                    <th className="pf-table__th">Expiry Date</th>
                    <th className="pf-table__th">FEFO Tier</th>
                    <th className="pf-table__th pf-table__th--numeric">On Hand</th>
                    <th className="pf-table__th pf-table__th--numeric">Reserved</th>
                    <th className="pf-table__th pf-table__th--numeric">Quarantined</th>
                    <th className="pf-table__th pf-table__th--numeric">Available</th>
                    <th className="pf-table__th pf-table__th--actions">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredBatches.map((b) => {
                    const expiry = b.batch?.expiryDate ?? "";
                    const tier = expiry ? getExpiryBadge(expiry) : { label: "Unknown", cls: "pf-badge--neutral" };
                    const avail = b.qtyOnHand - b.qtyReserved - b.qtyQuarantined;
                    return (
                      <tr key={b.id} className="pf-table__row">
                        <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">
                          {b.batch?.batchNo ?? b.batchId}
                        </td>
                        <td className="pf-table__td pf-tabular-nums">{expiry || "—"}</td>
                        <td className="pf-table__td">
                          <span className={`pf-badge ${tier.cls}`}>{tier.label}</span>
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          {b.qtyOnHand.toLocaleString("en-IN")}
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          {b.qtyReserved.toLocaleString("en-IN")}
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          {b.qtyQuarantined.toLocaleString("en-IN")}
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          <strong>{avail.toLocaleString("en-IN")}</strong>
                        </td>
                        <td className="pf-table__td pf-table__td--actions">
                          <button
                            type="button"
                            className="pf-btn pf-btn--ghost pf-btn--sm"
                            onClick={() => setInspectedBatch(b)}
                          >
                            Inspect
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </section>
      ) : (
        <section className="pf-table-card" aria-label="SKU Stock Breakdown">
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <h2 className="pf-card__title">SKU Stock Breakdown</h2>
              <div className="pf-search">
                <Search size={15} className="pf-search__icon" aria-hidden="true" />
                <input
                  type="search"
                  className="pf-input"
                  aria-label="Search SKUs"
                  placeholder="Search SKU or product..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>
            </div>
            <div className="pf-table-toolbar__actions">
              <span className="pf-badge pf-badge--neutral pf-tabular-nums">{filteredProducts.length} SKUs</span>
            </div>
          </div>

          {filteredProducts.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <Inbox size={26} strokeWidth={1.5} aria-hidden="true" />
              <h3 className="pf-state-panel__title">No Matching SKUs</h3>
              <p className="pf-state-panel__desc">No products matched your search in this warehouse.</p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">SKU</th>
                    <th className="pf-table__th">Product Name</th>
                    <th className="pf-table__th pf-table__th--numeric">Available</th>
                    <th className="pf-table__th pf-table__th--numeric">Reserved</th>
                    <th className="pf-table__th pf-table__th--numeric">Near Expiry</th>
                    <th className="pf-table__th pf-table__th--numeric">On Hand</th>
                    <th className="pf-table__th">Status</th>
                    <th className="pf-table__th pf-table__th--actions">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredProducts.map((item) => {
                    const st = getSkuStatusBadge(item);
                    return (
                      <tr key={item.product.id} className="pf-table__row">
                        <td className="pf-table__td pf-table__cell-mono">{item.product.sku}</td>
                        <td className="pf-table__td">{item.product.name}</td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          <strong>{item.available.toLocaleString("en-IN")}</strong>
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          {item.reserved.toLocaleString("en-IN")}
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          {item.nearExpiryQty.toLocaleString("en-IN")}
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          {item.onHand.toLocaleString("en-IN")}
                        </td>
                        <td className="pf-table__td">
                          <span className={`pf-badge ${st.cls}`}>{st.label}</span>
                        </td>
                        <td className="pf-table__td pf-table__td--actions">
                          <button
                            type="button"
                            className="pf-btn pf-btn--ghost pf-btn--sm"
                            onClick={() => {
                              setActiveTab("batches");
                              void loadBatches(selectedWhId, item.product.id);
                            }}
                          >
                            View Batches
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      {inspectedBatch && (
        <div
          className="pf-drawer-backdrop"
          role="presentation"
          onClick={(e) => {
            if (e.target === e.currentTarget) setInspectedBatch(null);
          }}
        >
          <aside className="pf-drawer" role="dialog" aria-modal="true" aria-labelledby="wh-batch-drawer-title">
            <div className="pf-drawer__header">
              <div>
                <h2 id="wh-batch-drawer-title" className="pf-drawer__title pf-font-mono">
                  {inspectedBatch.batch?.batchNo ?? inspectedBatch.batchId}
                </h2>
                <p className="pf-card__subtitle">
                  {selectedProduct ? `${selectedProduct.product.sku} — ${selectedProduct.product.name}` : "Batch Details"}
                </p>
              </div>
              <button
                type="button"
                className="pf-icon-btn pf-icon-btn--ghost"
                aria-label="Close batch details"
                onClick={() => setInspectedBatch(null)}
              >
                <X size={16} aria-hidden="true" />
              </button>
            </div>
            <div className="pf-drawer__body">
              <div className="pf-detail-card__kv-grid">
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">FEFO Tier</span>
                  <span
                    className={`pf-badge ${
                      inspectedBatch.batch?.expiryDate
                        ? getExpiryBadge(inspectedBatch.batch.expiryDate).cls
                        : "pf-badge--neutral"
                    }`}
                  >
                    {inspectedBatch.batch?.expiryDate
                      ? getExpiryBadge(inspectedBatch.batch.expiryDate).label
                      : "Unknown"}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Expiry Date</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {inspectedBatch.batch?.expiryDate || "—"}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Available Qty</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {(
                      inspectedBatch.qtyOnHand -
                      inspectedBatch.qtyReserved -
                      inspectedBatch.qtyQuarantined
                    ).toLocaleString("en-IN")}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">On Hand / Reserved</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {inspectedBatch.qtyOnHand.toLocaleString("en-IN")} /{" "}
                    {inspectedBatch.qtyReserved.toLocaleString("en-IN")}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Quarantined</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {inspectedBatch.qtyQuarantined.toLocaleString("en-IN")}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">MRP</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {inspectedBatch.batch?.mrp ? `₹${inspectedBatch.batch.mrp}` : "—"}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">First Received</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {inspectedBatch.batch?.firstReceivedOn || "—"}
                  </span>
                </div>
              </div>
            </div>
            <div className="pf-drawer__footer">
              <button type="button" className="pf-btn pf-btn--secondary" onClick={() => setInspectedBatch(null)}>
                Close
              </button>
            </div>
          </aside>
        </div>
      )}
    </div>
  );
}

export default function BatchInventoryPage() {
  return (
    <AppShell
      roleLabel="Warehouse Operator"
      allowedRoles={["WAREHOUSE", "ADMIN", "SUPER_ADMIN"]}
      navGroups={WH_NAV_GROUPS}
      pageTitle="Batch Inventory (FEFO)"
      breadcrumbs={[{ label: "Warehouse Hub", href: "/wh" }, { label: "WH-09 Batch Inventory" }]}
    >
      {(session) => <BatchInventoryContent session={session} />}
    </AppShell>
  );
}

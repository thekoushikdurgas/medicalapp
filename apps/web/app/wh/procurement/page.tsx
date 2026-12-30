"use client";

import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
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
  Upload,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  addStockBatch,
  fetchSuppliers,
  importSupplierPurchases,
  type GoodsReceiptResult,
  type ImportJobResult,
  type SupplierItem,
} from "../../../lib/procurement";
import { fetchWarehouses, type WarehouseItem } from "../../../lib/warehouse";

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

function WhProcurementContent({ session }: { session: AuthPayload }) {
  const [suppliers, setSuppliers] = useState<SupplierItem[]>([]);
  const [warehouses, setWarehouses] = useState<WarehouseItem[]>([]);
  const [supplierSearch, setSupplierSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  // Add stock batch form
  const [goodsReceiptId, setGoodsReceiptId] = useState("");
  const [productId, setProductId] = useState("");
  const [batchNo, setBatchNo] = useState("");
  const [manufacturedOn, setManufacturedOn] = useState("");
  const [expiryDate, setExpiryDate] = useState("");
  const [mrp, setMrp] = useState("");
  const [receivedQty, setReceivedQty] = useState("0");
  const [acceptedQty, setAcceptedQty] = useState("0");
  const [rejectedQty, setRejectedQty] = useState("0");
  const [unitCost, setUnitCost] = useState("");
  const [note, setNote] = useState("");
  const [addingBatch, setAddingBatch] = useState(false);
  const [lastGrn, setLastGrn] = useState<GoodsReceiptResult | null>(null);

  // Bulk import form
  const [importWhId, setImportWhId] = useState("");
  const [importFileId, setImportFileId] = useState("");
  const [importing, setImporting] = useState(false);
  const [importJob, setImportJob] = useState<ImportJobResult | null>(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [supList, whList] = await Promise.all([
        fetchSuppliers(session.accessToken),
        fetchWarehouses(session.accessToken),
      ]);
      setSuppliers(supList);
      setWarehouses(whList);
      if (!importWhId && whList[0]?.id) setImportWhId(whList[0].id);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load suppliers and warehouses.");
    } finally {
      setLoading(false);
    }
  }, [importWhId, session.accessToken]);

  useEffect(() => {
    void loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const filteredSuppliers = useMemo(() => {
    const q = supplierSearch.trim().toLowerCase();
    if (!q) return suppliers;
    return suppliers.filter(
      (s) =>
        s.code.toLowerCase().includes(q) ||
        s.name.toLowerCase().includes(q) ||
        (s.gstin || "").toLowerCase().includes(q) ||
        (s.city || "").toLowerCase().includes(q)
    );
  }, [supplierSearch, suppliers]);

  const activeSuppliersCount = useMemo(
    () => suppliers.filter((s) => s.status === "ACTIVE").length,
    [suppliers]
  );

  const estimatedLineValue = useMemo(() => {
    const qty = Number(acceptedQty) || 0;
    const cost = Number(unitCost) || 0;
    if (qty <= 0 || cost <= 0) return null;
    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(qty * cost);
  }, [acceptedQty, unitCost]);

  async function handleAddBatch(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);

    if (!goodsReceiptId.trim() || !productId.trim() || !batchNo.trim() || !expiryDate) {
      setErrorMessage("Goods Receipt ID, Product ID, Batch No., and Expiry Date are required.");
      return;
    }

    setAddingBatch(true);
    try {
      const grn = await addStockBatch(
        goodsReceiptId.trim(),
        {
          productId: productId.trim(),
          batchNo: batchNo.trim(),
          manufacturedOn: manufacturedOn || null,
          expiryDate,
          mrp: mrp.trim() || null,
          receivedQty: Number(receivedQty) || 0,
          acceptedQty: Number(acceptedQty) || 0,
          rejectedQty: Number(rejectedQty) || 0,
          unitCost: unitCost.trim() || null,
          note: note.trim() || null,
        },
        session.accessToken
      );
      setLastGrn(grn);
      setStatusMessage(`Added batch ${batchNo.trim()} to GRN ${grn.grnNumber} (${grn.items.length} line(s)).`);
      setBatchNo("");
      setNote("");
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to add stock batch to GRN.");
    } finally {
      setAddingBatch(false);
    }
  }

  async function handleImport(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);

    if (!importFileId.trim() || !importWhId) {
      setErrorMessage("Warehouse and uploaded File ID are required for supplier purchase import.");
      return;
    }

    setImporting(true);
    try {
      const job = await importSupplierPurchases(importFileId.trim(), importWhId, session.accessToken);
      setImportJob(job);
      setStatusMessage(`Import job ${job.id} queued/completed with status ${job.status}.`);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to import supplier purchases.");
    } finally {
      setImporting(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading procurement" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && suppliers.length === 0 && warehouses.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Procurement</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadData()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      {errorMessage && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{errorMessage}</span>
        </div>
      )}
      {statusMessage && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{statusMessage}</span>
        </div>
      )}

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Procurement Overview KPIs">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Active Suppliers</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{activeSuppliersCount}</div>
          <div className="pf-stat-card__meta"><span>Verified wholesale vendors</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Total Suppliers</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{suppliers.length}</div>
          <div className="pf-stat-card__meta"><span>Master directory</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Warehouses</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{warehouses.length}</div>
          <div className="pf-stat-card__meta"><span>Inward receiving hubs</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Last GRN Lines</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{lastGrn ? lastGrn.items.length : 0}</div>
          <div className="pf-stat-card__meta"><span>{lastGrn ? lastGrn.grnNumber : "Ready for entry"}</span></div>
        </article>
      </section>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">1. Add Stock Batch to Draft GRN</h2>
            <p className="pf-card__subtitle">
              Appends a received batch line to an existing draft goods receipt (stock updates on GRN post).
            </p>
          </div>
          {estimatedLineValue && (
            <span className="pf-badge pf-badge--primary pf-tabular-nums">Est. Value: {estimatedLineValue}</span>
          )}
        </div>
        <div className="pf-card__body">
          <form className="pf-section-stack" onSubmit={handleAddBatch}>
            <div className="pf-form-grid">
              <div className="pf-field">
                <label htmlFor="grn-id" className="pf-label">Goods Receipt ID *</label>
                <input id="grn-id" className="pf-input pf-font-mono" value={goodsReceiptId} onChange={(e) => setGoodsReceiptId(e.target.value)} required />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-prod-id" className="pf-label">Product ID *</label>
                <input id="grn-prod-id" className="pf-input pf-font-mono" value={productId} onChange={(e) => setProductId(e.target.value)} required />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-batch-no" className="pf-label">Batch No. *</label>
                <input id="grn-batch-no" className="pf-input pf-font-mono" value={batchNo} onChange={(e) => setBatchNo(e.target.value)} required />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-mfg" className="pf-label">Manufactured On</label>
                <input id="grn-mfg" type="date" className="pf-input pf-tabular-nums" value={manufacturedOn} onChange={(e) => setManufacturedOn(e.target.value)} />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-exp" className="pf-label">Expiry Date *</label>
                <input id="grn-exp" type="date" className="pf-input pf-tabular-nums" value={expiryDate} onChange={(e) => setExpiryDate(e.target.value)} required />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-mrp" className="pf-label">MRP (INR)</label>
                <input id="grn-mrp" className="pf-input pf-tabular-nums" placeholder="125.00" value={mrp} onChange={(e) => setMrp(e.target.value)} />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-rec" className="pf-label">Received Qty *</label>
                <input id="grn-rec" type="number" min="0" className="pf-input pf-tabular-nums" value={receivedQty} onChange={(e) => setReceivedQty(e.target.value)} required />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-acc" className="pf-label">Accepted Qty *</label>
                <input id="grn-acc" type="number" min="0" className="pf-input pf-tabular-nums" value={acceptedQty} onChange={(e) => setAcceptedQty(e.target.value)} required />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-rej" className="pf-label">Rejected Qty *</label>
                <input id="grn-rej" type="number" min="0" className="pf-input pf-tabular-nums" value={rejectedQty} onChange={(e) => setRejectedQty(e.target.value)} required />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-cost" className="pf-label">Unit Cost (INR)</label>
                <input id="grn-cost" className="pf-input pf-tabular-nums" placeholder="82.50" value={unitCost} onChange={(e) => setUnitCost(e.target.value)} />
              </div>
              <div className="pf-field">
                <label htmlFor="grn-note" className="pf-label">Note</label>
                <input id="grn-note" className="pf-input" value={note} onChange={(e) => setNote(e.target.value)} />
              </div>
            </div>
            <div>
              <button type="submit" className="pf-btn pf-btn--primary" disabled={addingBatch}>
                <PackagePlus size={15} aria-hidden="true" />
                <span>{addingBatch ? "Adding Batch..." : "Add Stock Batch"}</span>
              </button>
            </div>
          </form>

          {lastGrn && (
            <div className="pf-alert pf-alert--info">
              <span>
                GRN {lastGrn.grnNumber} ({lastGrn.status}) — {lastGrn.items.length} line(s) recorded.
              </span>
            </div>
          )}
        </div>
      </section>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">2. Bulk Import Supplier Purchases</h2>
            <p className="pf-card__subtitle">Queue a validated supplier purchase CSV/XLSX import job by File ID.</p>
          </div>
        </div>
        <div className="pf-card__body">
          <form className="pf-toolbar-group" onSubmit={handleImport}>
            <div className="pf-field">
              <label htmlFor="imp-wh" className="pf-label">Target Warehouse *</label>
              <select id="imp-wh" className="pf-select" value={importWhId} onChange={(e) => setImportWhId(e.target.value)} required>
                {warehouses.map((wh) => (
                  <option key={wh.id} value={wh.id}>
                    {wh.code} — {wh.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="pf-field">
              <label htmlFor="imp-file" className="pf-label">Uploaded File ID *</label>
              <input
                id="imp-file"
                className="pf-input pf-font-mono"
                placeholder="UUID of uploaded purchase file"
                value={importFileId}
                onChange={(e) => setImportFileId(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="pf-btn pf-btn--primary" disabled={importing}>
              <Upload size={15} aria-hidden="true" />
              <span>{importing ? "Importing..." : "Start Purchase Import"}</span>
            </button>
          </form>

          {importJob && (
            <div className="pf-detail-card__kv-grid">
              <div className="pf-detail-card__kv-item">
                <span className="pf-detail-card__kv-label">Import Job</span>
                <span className="pf-detail-card__kv-value pf-font-mono">{importJob.id}</span>
              </div>
              <div className="pf-detail-card__kv-item">
                <span className="pf-detail-card__kv-label">Status</span>
                <span className="pf-badge pf-badge--info">{importJob.status}</span>
              </div>
              <div className="pf-detail-card__kv-item">
                <span className="pf-detail-card__kv-label">Rows (Total / Success / Error)</span>
                <span className="pf-detail-card__kv-value pf-tabular-nums">
                  {importJob.totalRows} / {importJob.successRows} / {importJob.errorRows}
                </span>
              </div>
            </div>
          )}
        </div>
      </section>

      <section className="pf-table-card">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <div>
              <h2 className="pf-card__title">3. Suppliers Directory</h2>
              <p className="pf-card__subtitle">Registered wholesale suppliers and payment terms.</p>
            </div>
            <div className="pf-search">
              <Search size={15} className="pf-search__icon" aria-hidden="true" />
              <input
                type="search"
                className="pf-input"
                aria-label="Search suppliers"
                placeholder="Search code, name, GSTIN, city..."
                value={supplierSearch}
                onChange={(e) => setSupplierSearch(e.target.value)}
              />
            </div>
          </div>
          <div className="pf-table-toolbar__actions">
            <button type="button" className="pf-btn pf-btn--outline pf-btn--sm" onClick={() => void loadData()}>
              <RefreshCw size={14} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {filteredSuppliers.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={26} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Suppliers Found</h3>
            <p className="pf-state-panel__desc">No supplier master records matched your search.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Code</th>
                  <th className="pf-table__th">Supplier Name</th>
                  <th className="pf-table__th">GSTIN</th>
                  <th className="pf-table__th">City / State</th>
                  <th className="pf-table__th pf-table__th--numeric">Terms (Days)</th>
                  <th className="pf-table__th">Status</th>
                </tr>
              </thead>
              <tbody>
                {filteredSuppliers.map((sup) => (
                  <tr key={sup.id} className="pf-table__row">
                    <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">{sup.code}</td>
                    <td className="pf-table__td">
                      <div className="pf-table__entity">
                        <span className="pf-table__entity-name">{sup.name}</span>
                        <span className="pf-table__entity-meta">{sup.contactName || sup.phone || ""}</span>
                      </div>
                    </td>
                    <td className="pf-table__td pf-table__cell-mono">{sup.gstin || "—"}</td>
                    <td className="pf-table__td">{[sup.city, sup.stateCode].filter(Boolean).join(", ") || "—"}</td>
                    <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{sup.paymentTermsDays}</td>
                    <td className="pf-table__td">
                      <span className={`pf-badge ${sup.status === "ACTIVE" ? "pf-badge--success" : "pf-badge--warning"}`}>
                        {sup.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default function WhProcurementPage() {
  return (
    <AppShell
      roleLabel="Warehouse Operator"
      allowedRoles={["WAREHOUSE", "ADMIN", "SUPER_ADMIN"]}
      navGroups={WH_NAV_GROUPS}
      pageTitle="Procurement & Goods Receipt"
      breadcrumbs={[{ label: "Warehouse Hub", href: "/wh" }, { label: "WH-14 Procurement" }]}
    >
      {(session) => <WhProcurementContent session={session} />}
    </AppShell>
  );
}

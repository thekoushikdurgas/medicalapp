"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Boxes,
  ClipboardCheck,
  ClipboardList,
  Eye,
  FileText,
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
  fetchChallans,
  fetchInvoices,
  generateChallanForOrder,
  generateInvoiceForOrder,
  type ChallanSummaryItem,
  type InvoiceSummaryItem,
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

function formatInr(value: string | number): string {
  const num = typeof value === "number" ? value : Number(value);
  if (Number.isNaN(num)) return `₹${value}`;
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
}

type DocTab = "invoices" | "challans";

function InvoicesAndChallansContent({ session }: { session: AuthPayload }) {
  const [activeTab, setActiveTab] = useState<DocTab>("invoices");
  const [invoices, setInvoices] = useState<InvoiceSummaryItem[]>([]);
  const [challans, setChallans] = useState<ChallanSummaryItem[]>([]);
  const [orderIdInput, setOrderIdInput] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [inspectedInvoice, setInspectedInvoice] = useState<InvoiceSummaryItem | null>(null);
  const [inspectedChallan, setInspectedChallan] = useState<ChallanSummaryItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [invList, chList] = await Promise.all([
        fetchInvoices(session.accessToken),
        fetchChallans(session.accessToken),
      ]);
      setInvoices(invList);
      setChallans(chList);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load invoices and challans.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleGenerateChallan() {
    if (!orderIdInput.trim()) {
      setErrorMessage("Enter an Order ID to generate a delivery challan.");
      return;
    }
    setBusy(true);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const res = await generateChallanForOrder(orderIdInput.trim(), session.accessToken);
      setActionMessage(`Generated Delivery Challan ${res.challanNumber}.`);
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to generate challan.");
    } finally {
      setBusy(false);
    }
  }

  async function handleGenerateInvoice() {
    if (!orderIdInput.trim()) {
      setErrorMessage("Enter an Order ID to generate a GST invoice.");
      return;
    }
    setBusy(true);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const res = await generateInvoiceForOrder(orderIdInput.trim(), session.accessToken);
      setActionMessage(`Generated GST Invoice ${res.invoiceNumber} (${formatInr(res.grandTotal)}).`);
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to generate GST invoice.");
    } finally {
      setBusy(false);
    }
  }

  const filteredInvoices = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return invoices;
    return invoices.filter(
      (inv) =>
        inv.invoiceNumber.toLowerCase().includes(q) ||
        inv.placeOfSupplyState.toLowerCase().includes(q) ||
        inv.invoiceDate.toLowerCase().includes(q)
    );
  }, [invoices, searchQuery]);

  const filteredChallans = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return challans;
    return challans.filter(
      (ch) =>
        ch.challanNumber.toLowerCase().includes(q) ||
        ch.orderId.toLowerCase().includes(q)
    );
  }, [challans, searchQuery]);

  const taxableSubtotal = useMemo(
    () => invoices.reduce((acc, inv) => acc + (Number(inv.taxableTotal) || 0), 0),
    [invoices]
  );

  const grandTotalSum = useMemo(
    () => invoices.reduce((acc, inv) => acc + (Number(inv.grandTotal) || 0), 0),
    [invoices]
  );

  if (loading) {
    return (
      <section aria-label="Loading invoices and challans" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && invoices.length === 0 && challans.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Billing Documents</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void load()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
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
      {actionMessage && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{actionMessage}</span>
        </div>
      )}

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Billing KPI summary">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">GST Tax Invoices</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{invoices.length}</div>
          <div className="pf-stat-card__meta"><span>WH-33 billed documents</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Delivery Challans</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{challans.length}</div>
          <div className="pf-stat-card__meta"><span>WH-30 pre-invoice dispatch</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Taxable Value</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{formatInr(taxableSubtotal)}</div>
          <div className="pf-stat-card__meta"><span>Before CGST / SGST / IGST</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Billed Grand Total</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{formatInr(grandTotalSum)}</div>
          <div className="pf-stat-card__meta"><span>Gross invoice ledger</span></div>
        </article>
      </section>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Generate Delivery Challan or GST Tax Invoice</h2>
            <p className="pf-card__subtitle">
              Issue a pre-invoice Delivery Challan (WH-30) or convert a packed order into a GST Tax Invoice (WH-33).
            </p>
          </div>
        </div>
        <div className="pf-card__body">
          <div className="pf-toolbar-group">
            <div className="pf-field">
              <label htmlFor="doc-order-id" className="pf-label">Order UUID</label>
              <input
                id="doc-order-id"
                type="text"
                className="pf-input pf-font-mono"
                placeholder="Paste packed/dispatched order UUID"
                value={orderIdInput}
                onChange={(e) => setOrderIdInput(e.target.value)}
                disabled={busy}
              />
            </div>
            <button type="button" disabled={busy} className="pf-btn pf-btn--secondary" onClick={() => void handleGenerateChallan()}>
              Generate Challan
            </button>
            <button type="button" disabled={busy} className="pf-btn pf-btn--primary" onClick={() => void handleGenerateInvoice()}>
              Generate GST Invoice
            </button>
            <button type="button" className="pf-btn pf-btn--ghost" onClick={() => void load()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>
      </section>

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Billing documents">
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "invoices"}
          className={`pf-tabs__tab ${activeTab === "invoices" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("invoices")}
        >
          <span>GST Invoices ({invoices.length})</span>
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "challans"}
          className={`pf-tabs__tab ${activeTab === "challans" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("challans")}
        >
          <span>Delivery Challans ({challans.length})</span>
        </button>
      </div>

      {activeTab === "invoices" ? (
        <section className="pf-table-card">
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <div>
                <h2 className="pf-card__title">GST Tax Invoices</h2>
                <p className="pf-card__subtitle">Intra-state CGST/SGST and inter-state IGST supply ledger.</p>
              </div>
            </div>
            <div className="pf-table-toolbar__actions">
              <div className="pf-search">
                <Search size={15} className="pf-search__icon" aria-hidden="true" />
                <input
                  type="search"
                  className="pf-input"
                  aria-label="Search GST invoices"
                  placeholder="Search invoice # or state..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>
              <span className="pf-badge pf-badge--neutral pf-tabular-nums">{filteredInvoices.length} invoices</span>
            </div>
          </div>
          {filteredInvoices.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <h3 className="pf-state-panel__title">No Matching GST Invoices</h3>
              <p className="pf-state-panel__desc">
                {invoices.length === 0 ? "No GST invoices issued yet." : "Try clearing your search filter."}
              </p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">Invoice #</th>
                    <th className="pf-table__th">Date</th>
                    <th className="pf-table__th">Place of Supply</th>
                    <th className="pf-table__th pf-table__th--numeric">Taxable</th>
                    <th className="pf-table__th pf-table__th--numeric">CGST</th>
                    <th className="pf-table__th pf-table__th--numeric">SGST</th>
                    <th className="pf-table__th pf-table__th--numeric">IGST</th>
                    <th className="pf-table__th pf-table__th--numeric">Grand Total</th>
                    <th className="pf-table__th">Inspect</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredInvoices.map((inv) => (
                    <tr key={inv.id} className="pf-table__row">
                      <td className="pf-table__td pf-table__cell-mono">{inv.invoiceNumber}</td>
                      <td className="pf-table__td pf-tabular-nums">{inv.invoiceDate}</td>
                      <td className="pf-table__td pf-table__cell-mono">{inv.placeOfSupplyState}</td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{formatInr(inv.taxableTotal)}</td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{formatInr(inv.cgstTotal)}</td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{formatInr(inv.sgstTotal)}</td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{formatInr(inv.igstTotal)}</td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        <strong>{formatInr(inv.grandTotal)}</strong>
                      </td>
                      <td className="pf-table__td">
                        <button
                          type="button"
                          className="pf-btn pf-btn--ghost pf-btn--sm"
                          onClick={() => {
                            setInspectedChallan(null);
                            setInspectedInvoice(inv);
                          }}
                        >
                          <Eye size={14} aria-hidden="true" />
                          <span>Details</span>
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      ) : (
        <section className="pf-table-card">
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <div>
                <h2 className="pf-card__title">Delivery Challans</h2>
                <p className="pf-card__subtitle">Pre-invoice dispatch documents awaiting billing conversion.</p>
              </div>
            </div>
            <div className="pf-table-toolbar__actions">
              <div className="pf-search">
                <Search size={15} className="pf-search__icon" aria-hidden="true" />
                <input
                  type="search"
                  className="pf-input"
                  aria-label="Search delivery challans"
                  placeholder="Search challan # or order ID..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>
              <span className="pf-badge pf-badge--neutral pf-tabular-nums">{filteredChallans.length} challans</span>
            </div>
          </div>
          {filteredChallans.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <h3 className="pf-state-panel__title">No Matching Delivery Challans</h3>
              <p className="pf-state-panel__desc">
                {challans.length === 0 ? "No delivery challans issued yet." : "Try clearing your search filter."}
              </p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">Challan #</th>
                    <th className="pf-table__th">Order ID</th>
                    <th className="pf-table__th">Issued At</th>
                    <th className="pf-table__th">Inspect</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredChallans.map((ch) => (
                    <tr key={ch.id} className="pf-table__row">
                      <td className="pf-table__td pf-table__cell-mono">{ch.challanNumber}</td>
                      <td className="pf-table__td pf-table__cell-mono">{ch.orderId}</td>
                      <td className="pf-table__td pf-tabular-nums">
                        {new Date(ch.createdAt).toLocaleString("en-IN")}
                      </td>
                      <td className="pf-table__td">
                        <button
                          type="button"
                          className="pf-btn pf-btn--ghost pf-btn--sm"
                          onClick={() => {
                            setInspectedInvoice(null);
                            setInspectedChallan(ch);
                          }}
                        >
                          <Eye size={14} aria-hidden="true" />
                          <span>Details</span>
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      {(inspectedInvoice || inspectedChallan) && (
        <aside className="pf-drawer" role="dialog" aria-modal="true" aria-label="Document details">
          <div className="pf-drawer__header">
            <h2 className="pf-drawer__title">
              {inspectedInvoice ? `Invoice ${inspectedInvoice.invoiceNumber}` : `Challan ${inspectedChallan?.challanNumber}`}
            </h2>
            <button
              type="button"
              className="pf-btn pf-btn--ghost pf-btn--sm"
              aria-label="Close document details"
              onClick={() => {
                setInspectedInvoice(null);
                setInspectedChallan(null);
              }}
            >
              <X size={16} aria-hidden="true" />
            </button>
          </div>
          <div className="pf-drawer__body pf-section-stack">
            {inspectedInvoice ? (
              <div className="pf-auth-card__meta-box">
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Invoice Number</span>
                  <span className="pf-table__cell-mono">{inspectedInvoice.invoiceNumber}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Invoice Date</span>
                  <span className="pf-tabular-nums">{inspectedInvoice.invoiceDate}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Place of Supply</span>
                  <span className="pf-table__cell-mono">{inspectedInvoice.placeOfSupplyState}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Taxable Value</span>
                  <span className="pf-tabular-nums">{formatInr(inspectedInvoice.taxableTotal)}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">CGST</span>
                  <span className="pf-tabular-nums">{formatInr(inspectedInvoice.cgstTotal)}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">SGST</span>
                  <span className="pf-tabular-nums">{formatInr(inspectedInvoice.sgstTotal)}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">IGST</span>
                  <span className="pf-tabular-nums">{formatInr(inspectedInvoice.igstTotal)}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Grand Total</span>
                  <strong className="pf-tabular-nums">{formatInr(inspectedInvoice.grandTotal)}</strong>
                </div>
              </div>
            ) : inspectedChallan ? (
              <div className="pf-auth-card__meta-box">
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Challan Number</span>
                  <span className="pf-table__cell-mono">{inspectedChallan.challanNumber}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Order ID</span>
                  <span className="pf-table__cell-mono">{inspectedChallan.orderId}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Issued At</span>
                  <span className="pf-tabular-nums">{new Date(inspectedChallan.createdAt).toLocaleString("en-IN")}</span>
                </div>
              </div>
            ) : null}
          </div>
        </aside>
      )}
    </div>
  );
}

export default function WarehouseInvoicesPage() {
  return (
    <AppShell
      roleLabel="Warehouse Operator"
      allowedRoles={["WAREHOUSE", "ADMIN", "SUPER_ADMIN"]}
      navGroups={WH_NAV_GROUPS}
      pageTitle="GST Invoices & Challans"
      breadcrumbs={[{ label: "Warehouse Hub", href: "/wh" }, { label: "WH-30 / WH-33 Billing" }]}
    >
      {(session) => <InvoicesAndChallansContent session={session} />}
    </AppShell>
  );
}

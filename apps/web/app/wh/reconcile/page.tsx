"use client";

import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import {
  Boxes,
  CheckCircle2,
  ClipboardCheck,
  ClipboardList,
  FileText,
  IndianRupee,
  LayoutDashboard,
  PackagePlus,
  RefreshCw,
  RotateCcw,
  Scale,
  Search,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  allocatePayment,
  fetchCreditNotes,
  reconcilePaymentUtr,
  type CreditNoteItem,
  type PaymentAllocationResult,
  type UtrReconciliationBatchResult,
} from "../../../lib/procurement";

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

function WhReconcileContent({ session }: { session: AuthPayload }) {
  const [creditNotes, setCreditNotes] = useState<CreditNoteItem[]>([]);
  const [loadingNotes, setLoadingNotes] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  // UTR reconciliation
  const [utrFileId, setUtrFileId] = useState("");
  const [reconciling, setReconciling] = useState(false);
  const [utrBatch, setUtrBatch] = useState<UtrReconciliationBatchResult | null>(null);

  // Payment allocation
  const [paymentId, setPaymentId] = useState("");
  const [invoiceId, setInvoiceId] = useState("");
  const [allocAmount, setAllocAmount] = useState("");
  const [allocating, setAllocating] = useState(false);
  const [allocations, setAllocations] = useState<PaymentAllocationResult[]>([]);

  const loadCreditNotes = useCallback(async () => {
    setLoadingNotes(true);
    setErrorMessage(null);
    try {
      const list = await fetchCreditNotes(session.accessToken);
      setCreditNotes(list);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load credit notes.");
    } finally {
      setLoadingNotes(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadCreditNotes();
  }, [loadCreditNotes]);

  async function handleReconcileUtr(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);
    if (!utrFileId.trim()) {
      setErrorMessage("Bank statement File ID is required for UTR reconciliation.");
      return;
    }
    setReconciling(true);
    try {
      const batch = await reconcilePaymentUtr(utrFileId.trim(), session.accessToken);
      setUtrBatch(batch);
      setStatusMessage(`UTR batch ${batch.batchNo} processed (${batch.matchedRows}/${batch.totalRows} matched).`);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to run UTR reconciliation.");
    } finally {
      setReconciling(false);
    }
  }

  async function handleAllocatePayment(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);
    if (!paymentId.trim() || !invoiceId.trim() || !allocAmount.trim()) {
      setErrorMessage("Payment ID, Invoice ID, and Allocation Amount are required.");
      return;
    }
    setAllocating(true);
    try {
      const res = await allocatePayment(
        paymentId.trim(),
        [{ invoiceId: invoiceId.trim(), amount: allocAmount.trim() }],
        session.accessToken
      );
      setAllocations(res);
      setStatusMessage(`Allocated ${formatInr(allocAmount.trim())} across ${res.length} allocation record(s).`);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to allocate payment.");
    } finally {
      setAllocating(false);
    }
  }

  const filteredCreditNotes = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return creditNotes;
    return creditNotes.filter(
      (cn) =>
        cn.creditNoteNumber.toLowerCase().includes(q) ||
        (cn.shop?.legalName || cn.shopId).toLowerCase().includes(q) ||
        (cn.invoice?.invoiceNumber || cn.invoiceId).toLowerCase().includes(q)
    );
  }, [creditNotes, searchQuery]);

  const creditNoteTotal = useMemo(
    () => creditNotes.reduce((acc, cn) => acc + (Number(cn.grandTotal) || 0), 0),
    [creditNotes]
  );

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

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Reconciliation KPI summary">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">UTR Matched</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{utrBatch ? utrBatch.matchedRows : 0}</div>
          <div className="pf-stat-card__meta"><span>{utrBatch ? `Batch ${utrBatch.batchNo}` : "Run UTR batch"}</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Unmatched UTRs</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{utrBatch ? utrBatch.unmatchedRows : 0}</div>
          <div className="pf-stat-card__meta"><span>{utrBatch ? `Of ${utrBatch.totalRows} rows` : "Pending statement"}</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Session Allocations</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{allocations.length}</div>
          <div className="pf-stat-card__meta"><span>Invoice settlement links</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Credit Notes</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{creditNotes.length}</div>
          <div className="pf-stat-card__meta"><span>{formatInr(creditNoteTotal)} total</span></div>
        </article>
      </section>

      <div className="pf-grid-2">
        <div className="pf-card">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">Bank Statement UTR Reconciliation</h2>
              <p className="pf-card__subtitle">Match uploaded bank statement lines against recorded payments by UTR.</p>
            </div>
          </div>
          <div className="pf-card__body pf-section-stack">
            <form className="pf-auth-form" onSubmit={handleReconcileUtr}>
              <div className="pf-field">
                <label htmlFor="utr-file-id" className="pf-label">Statement File ID *</label>
                <input
                  id="utr-file-id"
                  className="pf-input pf-font-mono"
                  placeholder="UUID of uploaded bank statement file"
                  value={utrFileId}
                  onChange={(e) => setUtrFileId(e.target.value)}
                  required
                />
              </div>
              <div className="pf-toolbar-group">
                <button type="submit" className="pf-btn pf-btn--primary" disabled={reconciling}>
                  <Scale size={15} aria-hidden="true" />
                  <span>{reconciling ? "Reconciling..." : "Reconcile UTR"}</span>
                </button>
              </div>
            </form>

            {utrBatch && (
              <div className="pf-auth-card__meta-box">
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Batch No.</span>
                  <span className="pf-table__cell-mono">{utrBatch.batchNo}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Status</span>
                  <span className="pf-badge pf-badge--info">{utrBatch.status}</span>
                </div>
                <div className="pf-auth-card__meta-row">
                  <span className="pf-auth-card__meta-label">Matched / Unmatched / Total</span>
                  <span className="pf-tabular-nums">
                    {utrBatch.matchedRows} / {utrBatch.unmatchedRows} / {utrBatch.totalRows}
                  </span>
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="pf-card">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">Allocate Payment to Invoice</h2>
              <p className="pf-card__subtitle">Apply an unallocated payment or advance to a specific invoice.</p>
            </div>
          </div>
          <div className="pf-card__body pf-section-stack">
            <form className="pf-auth-form" onSubmit={handleAllocatePayment}>
              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="alloc-pay-id" className="pf-label">Payment ID *</label>
                  <input id="alloc-pay-id" className="pf-input pf-font-mono" value={paymentId} onChange={(e) => setPaymentId(e.target.value)} required />
                </div>
                <div className="pf-field">
                  <label htmlFor="alloc-inv-id" className="pf-label">Invoice ID *</label>
                  <input id="alloc-inv-id" className="pf-input pf-font-mono" value={invoiceId} onChange={(e) => setInvoiceId(e.target.value)} required />
                </div>
              </div>
              <div className="pf-field">
                <label htmlFor="alloc-amt" className="pf-label">Amount (INR) *</label>
                <input id="alloc-amt" className="pf-input pf-tabular-nums" placeholder="1500.00" value={allocAmount} onChange={(e) => setAllocAmount(e.target.value)} required />
              </div>
              <div className="pf-toolbar-group">
                <button type="submit" className="pf-btn pf-btn--primary" disabled={allocating}>
                  <CheckCircle2 size={15} aria-hidden="true" />
                  <span>{allocating ? "Allocating..." : "Allocate Payment"}</span>
                </button>
              </div>
            </form>

            {allocations.length > 0 && (
              <div className="pf-table-wrap">
                <table className="pf-table">
                  <thead className="pf-table__head">
                    <tr>
                      <th className="pf-table__th">Allocation ID</th>
                      <th className="pf-table__th">Type</th>
                      <th className="pf-table__th">Invoice ID</th>
                      <th className="pf-table__th pf-table__th--numeric">Amount</th>
                    </tr>
                  </thead>
                  <tbody>
                    {allocations.map((a) => (
                      <tr key={a.id} className="pf-table__row">
                        <td className="pf-table__td pf-table__cell-mono">{a.id}</td>
                        <td className="pf-table__td">{a.allocationType}</td>
                        <td className="pf-table__td pf-table__cell-mono">{a.invoiceId || "—"}</td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{formatInr(a.amount)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </div>

      <section className="pf-table-card">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <div>
              <h2 className="pf-card__title">Issued Credit Notes</h2>
              <p className="pf-card__subtitle">Tax-split credit notes issued from approved sales returns.</p>
            </div>
          </div>
          <div className="pf-table-toolbar__actions">
            <div className="pf-search">
              <Search size={15} className="pf-search__icon" aria-hidden="true" />
              <input
                type="search"
                className="pf-input"
                aria-label="Search credit notes"
                placeholder="Search CN #, chemist, invoice..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
            <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void loadCreditNotes()}>
              <RefreshCw size={14} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {loadingNotes ? (
          <section aria-label="Loading credit notes" aria-busy="true" className="pf-state-panel">
            <div className="pf-state-panel__skel-stack">
              <div className="pf-skel-bar pf-skel-bar--title" />
              <div className="pf-skel-bar pf-skel-bar--full" />
            </div>
          </section>
        ) : filteredCreditNotes.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <h3 className="pf-state-panel__title">No Credit Notes</h3>
            <p className="pf-state-panel__desc">
              {creditNotes.length === 0 ? "No credit notes have been issued yet." : "Try clearing your search filter."}
            </p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Credit Note #</th>
                  <th className="pf-table__th">Shop</th>
                  <th className="pf-table__th">Invoice #</th>
                  <th className="pf-table__th">Issue Date</th>
                  <th className="pf-table__th pf-table__th--numeric">Taxable</th>
                  <th className="pf-table__th pf-table__th--numeric">Grand Total</th>
                  <th className="pf-table__th">Reason</th>
                </tr>
              </thead>
              <tbody>
                {filteredCreditNotes.map((cn) => (
                  <tr key={cn.id} className="pf-table__row">
                    <td className="pf-table__td pf-table__cell-mono">{cn.creditNoteNumber}</td>
                    <td className="pf-table__td">{cn.shop?.legalName || cn.shopId}</td>
                    <td className="pf-table__td pf-table__cell-mono">{cn.invoice?.invoiceNumber || cn.invoiceId}</td>
                    <td className="pf-table__td pf-tabular-nums">{cn.issueDate}</td>
                    <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{formatInr(cn.taxableTotal)}</td>
                    <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{formatInr(cn.grandTotal)}</td>
                    <td className="pf-table__td">{cn.reason || "—"}</td>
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

export default function WhReconcilePage() {
  return (
    <AppShell
      roleLabel="Warehouse Operator"
      allowedRoles={["WAREHOUSE", "ADMIN", "SUPER_ADMIN"]}
      navGroups={WH_NAV_GROUPS}
      pageTitle="UTR Reconciliation & Credit Notes"
      breadcrumbs={[{ label: "Warehouse", href: "/wh" }, { label: "WH-60 Reconcile" }]}
    >
      {(session) => <WhReconcileContent session={session} />}
    </AppShell>
  );
}

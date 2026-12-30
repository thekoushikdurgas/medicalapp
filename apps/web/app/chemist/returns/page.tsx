"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { Inbox, RefreshCw, RotateCcw, WifiOff } from "lucide-react";
import { AppShell } from "../../../components/AppShell";
import { CHEMIST_NAV_GROUPS } from "../../../components/chemistNav";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  createChemistSalesReturn,
  fetchChemistLedgerAndInvoices,
  fetchChemistReturnRequests,
  type ChemistInvoiceItem,
  type ReturnReasonCode,
  type SalesReturnRequestItem,
} from "../../../lib/chemist";

const REASON_OPTIONS: Array<{ value: ReturnReasonCode; label: string }> = [
  { value: "DAMAGED", label: "Damaged in transit" },
  { value: "EXPIRED", label: "Expired stock" },
  { value: "SHORT_SHELF_LIFE", label: "Short shelf life" },
  { value: "WRONG_ITEM", label: "Wrong item delivered" },
  { value: "QUALITY", label: "Quality issue" },
  { value: "NOT_ORDERED", label: "Not ordered" },
  { value: "OTHER", label: "Other" },
];

function returnStatusBadgeClass(status: string): string {
  switch (status) {
    case "APPROVED":
    case "CREDITED":
    case "COMPLETED":
      return "pf-badge pf-badge--success";
    case "REQUESTED":
    case "PENDING":
    case "INSPECTING":
      return "pf-badge pf-badge--warning";
    case "REJECTED":
    case "CANCELLED":
      return "pf-badge pf-badge--danger";
    default:
      return "pf-badge pf-badge--info";
  }
}

function ChemistReturnsContent({ session }: { session: AuthPayload }) {
  const [returns, setReturns] = useState<SalesReturnRequestItem[]>([]);
  const [invoices, setInvoices] = useState<ChemistInvoiceItem[]>([]);
  const [selectedInvoiceId, setSelectedInvoiceId] = useState<string>("");
  const [reasonCode, setReasonCode] = useState<ReturnReasonCode>("DAMAGED");
  const [note, setNote] = useState("");
  const [lineQuantities, setLineQuantities] = useState<Record<string, number>>({});

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);
  const [isOnline, setIsOnline] = useState(true);

  useEffect(() => {
    setIsOnline(typeof navigator !== "undefined" ? navigator.onLine : true);
    const onOnline = () => setIsOnline(true);
    const onOffline = () => setIsOnline(false);
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    return () => {
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
    };
  }, []);

  const loadData = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [retList, ledgerRes] = await Promise.all([
        fetchChemistReturnRequests(session.accessToken, 50),
        fetchChemistLedgerAndInvoices(session.accessToken, 50),
      ]);
      setReturns(retList);
      setInvoices(ledgerRes.invoices);
      if (ledgerRes.invoices.length > 0) {
        setSelectedInvoiceId((prev) => prev || ledgerRes.invoices[0].id);
      }
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load sales returns.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const selectedInvoice = useMemo(
    () => invoices.find((inv) => inv.id === selectedInvoiceId) ?? null,
    [invoices, selectedInvoiceId]
  );

  async function handleSubmitReturn(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedInvoice) {
      setErrorMessage("Please select an invoice.");
      return;
    }

    const items = selectedInvoice.lines
      .map((line) => ({
        lineId: line.id,
        quantity: lineQuantities[line.id] ?? 0,
        batchId: line.batchId,
      }))
      .filter((item) => item.quantity > 0);

    if (items.length === 0) {
      setErrorMessage("Enter a return quantity greater than 0 for at least one invoice line.");
      return;
    }

    setSubmitting(true);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const created = await createChemistSalesReturn(
        {
          invoiceId: selectedInvoice.id,
          reasonCode,
          note,
          items,
        },
        session.accessToken
      );
      setActionMessage(`Sales Return ${created.returnNumber} submitted (${created.status}).`);
      setNote("");
      setLineQuantities({});
      await loadData();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to submit sales return.");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading sales returns" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && returns.length === 0 && invoices.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Sales Returns</h2>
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
      {!isOnline && (
        <div role="status" className="pf-alert pf-alert--warning">
          <WifiOff size={16} aria-hidden="true" />
          <span>Offline mode detected. Submitting a sales return requires connectivity.</span>
        </div>
      )}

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

      <section className="pf-card pf-card--padded" aria-label="Request Sales Return">
        <div className="pf-card__header">
          <h2 className="pf-card__title">Create Sales Return Request</h2>
          <p className="pf-card__subtitle">
            Select a billed GST invoice and specify quantities to return.
          </p>
        </div>

        {invoices.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={24} strokeWidth={1.5} aria-hidden="true" />
            <p className="pf-state-panel__desc">
              No billed invoices available for sales return requests.
            </p>
          </div>
        ) : (
          <form onSubmit={(e) => void handleSubmitReturn(e)} className="pf-card__body pf-stack-md">
            <div className="pf-form-grid">
              <div className="pf-field">
                <label htmlFor="return-invoice" className="pf-label">
                  GST Invoice
                </label>
                <select
                  id="return-invoice"
                  className="pf-select"
                  value={selectedInvoiceId}
                  onChange={(e) => {
                    setSelectedInvoiceId(e.target.value);
                    setLineQuantities({});
                  }}
                >
                  {invoices.map((inv) => (
                    <option key={inv.id} value={inv.id}>
                      {inv.invoiceNumber} ({new Date(inv.invoiceDate).toLocaleDateString("en-IN")})
                    </option>
                  ))}
                </select>
              </div>

              <div className="pf-field">
                <label htmlFor="return-reason" className="pf-label">
                  Return Reason
                </label>
                <select
                  id="return-reason"
                  className="pf-select"
                  value={reasonCode}
                  onChange={(e) => setReasonCode(e.target.value as ReturnReasonCode)}
                >
                  {REASON_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="pf-field">
              <label htmlFor="return-note" className="pf-label">
                Inspection / Batch Note (Optional)
              </label>
              <input
                id="return-note"
                type="text"
                className="pf-input"
                placeholder="Describe damage, expiry mismatch, or batch issue..."
                value={note}
                onChange={(e) => setNote(e.target.value)}
              />
            </div>

            {selectedInvoice && (
              <div className="pf-table-wrap">
                <table className="pf-table">
                  <thead className="pf-table__head">
                    <tr>
                      <th className="pf-table__th">Line</th>
                      <th className="pf-table__th">Item Description</th>
                      <th className="pf-table__th">Batch</th>
                      <th className="pf-table__th pf-table__th--numeric">Billed Qty</th>
                      <th className="pf-table__th pf-table__th--numeric">Return Qty</th>
                    </tr>
                  </thead>
                  <tbody>
                    {selectedInvoice.lines.map((line) => (
                      <tr key={line.id} className="pf-table__row">
                        <td className="pf-table__td pf-tabular-nums">{line.lineNo}</td>
                        <td className="pf-table__td">{line.description}</td>
                        <td className="pf-table__td pf-table__cell-mono">{line.batchNo || "—"}</td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          {line.quantity}
                        </td>
                        <td className="pf-table__td pf-table__td--numeric">
                          <input
                            type="number"
                            min={0}
                            max={line.quantity}
                            className="pf-input pf-input--sm pf-tabular-nums"
                            aria-label={`Return quantity for ${line.description}`}
                            value={lineQuantities[line.id] ?? 0}
                            onChange={(e) => {
                              const parsed = Math.max(
                                0,
                                Math.min(line.quantity, Number(e.target.value) || 0)
                              );
                              setLineQuantities((prev) => ({ ...prev, [line.id]: parsed }));
                            }}
                          />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            <div className="pf-table-toolbar__actions">
              <button
                type="submit"
                className="pf-btn pf-btn--primary"
                disabled={submitting || !isOnline}
              >
                <RotateCcw size={15} aria-hidden="true" />
                <span>{submitting ? "Submitting Return..." : "Submit Sales Return"}</span>
              </button>
            </div>
          </form>
        )}
      </section>

      <section className="pf-table-card" aria-label="Sales Return Requests">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <h2 className="pf-card__title">Return Requests History</h2>
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{returns.length}</span>
          </div>
          <div className="pf-table-toolbar__actions">
            <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadData()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {returns.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <RotateCcw size={26} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Sales Returns Submitted</h3>
            <p className="pf-state-panel__desc">
              Submitted sales return requests and their credit note approvals appear here.
            </p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Return #</th>
                  <th className="pf-table__th">Invoice #</th>
                  <th className="pf-table__th">Reason</th>
                  <th className="pf-table__th">Status</th>
                  <th className="pf-table__th pf-table__th--numeric">Requested</th>
                  <th className="pf-table__th pf-table__th--numeric">Approved</th>
                  <th className="pf-table__th">Eligible Until</th>
                </tr>
              </thead>
              <tbody>
                {returns.map((ret) => {
                  const reqQty = ret.items.reduce((sum, i) => sum + i.requestedQty, 0);
                  const appQty = ret.items.reduce((sum, i) => sum + (i.approvedQty ?? 0), 0);
                  return (
                    <tr key={ret.id} className="pf-table__row">
                      <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">
                        {ret.returnNumber}
                      </td>
                      <td className="pf-table__td pf-table__cell-mono">
                        {ret.invoice?.invoiceNumber ?? ret.invoiceId}
                      </td>
                      <td className="pf-table__td">
                        <span className="pf-badge pf-badge--neutral">{ret.reasonCode}</span>
                      </td>
                      <td className="pf-table__td">
                        <span className={returnStatusBadgeClass(ret.status)}>{ret.status}</span>
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{reqQty}</td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{appQty}</td>
                      <td className="pf-table__td pf-tabular-nums">
                        {new Date(ret.eligibleUntil).toLocaleDateString("en-IN")}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default function ChemistReturnsPage() {
  return (
    <AppShell
      roleLabel="Retail Chemist"
      allowedRoles={["SHOPKEEPER", "ADMIN", "SUPER_ADMIN"]}
      navGroups={CHEMIST_NAV_GROUPS}
      pageTitle="Sales Returns"
      breadcrumbs={[
        { label: "Retail Chemist", href: "/chemist" },
        { label: "Sales Returns" },
      ]}
    >
      {(session) => <ChemistReturnsContent session={session} />}
    </AppShell>
  );
}

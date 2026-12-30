"use client";

import { useCallback, useEffect, useState } from "react";
import { FileText, Inbox, Receipt, RefreshCw, WifiOff, X } from "lucide-react";
import { AppShell } from "../../../components/AppShell";
import { CHEMIST_NAV_GROUPS } from "../../../components/chemistNav";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  fetchChemistLedgerAndInvoices,
  formatInr,
  type ChemistInvoiceItem,
  type ChemistLedgerData,
} from "../../../lib/chemist";

function ChemistLedgerContent({ session }: { session: AuthPayload }) {
  const [ledger, setLedger] = useState<ChemistLedgerData | null>(null);
  const [invoices, setInvoices] = useState<ChemistInvoiceItem[]>([]);
  const [activeTab, setActiveTab] = useState<"INVOICES" | "LEDGER">("INVOICES");
  const [selectedInvoice, setSelectedInvoice] = useState<ChemistInvoiceItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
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
      const res = await fetchChemistLedgerAndInvoices(session.accessToken, 50);
      setLedger(res.ledger);
      setInvoices(res.invoices);
    } catch (err) {
      setErrorMessage(
        err instanceof ApiClientError ? err.message : "Unable to load ledger and GST invoices."
      );
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  if (loading) {
    return (
      <section aria-label="Loading ledger and invoices" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && !ledger) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Ledger &amp; Invoices</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadData()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  const entries = ledger?.entries ?? [];

  return (
    <div className="pf-section-stack">
      {!isOnline && (
        <div role="status" className="pf-alert pf-alert--warning">
          <WifiOff size={16} aria-hidden="true" />
          <span>Offline mode detected. Account balances may not reflect latest settlements.</span>
        </div>
      )}

      {errorMessage && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{errorMessage}</span>
        </div>
      )}

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Credit & Ledger KPIs">
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Current Balance</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">
            {formatInr(ledger?.currentBalance ?? 0)}
          </div>
          <div className="pf-stat-card__meta">
            <span>Reserved: {formatInr(ledger?.reservedAmount ?? 0)}</span>
          </div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Available Credit</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">
            {formatInr(ledger?.availableCredit ?? 0)}
          </div>
          <div className="pf-stat-card__meta"><span>Ready for new orders</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Credit Limit</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">
            {formatInr(ledger?.creditLimit ?? 0)}
          </div>
          <div className="pf-stat-card__meta">
            <span>Terms: {ledger?.paymentTermsDays ?? 0} days</span>
          </div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">GST Invoices</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{invoices.length}</div>
          <div className="pf-stat-card__meta"><span>{entries.length} ledger postings</span></div>
        </article>
      </section>

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Ledger and Invoice views">
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "INVOICES"}
          className={`pf-tabs__tab ${activeTab === "INVOICES" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("INVOICES")}
        >
          GST Invoices ({invoices.length})
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "LEDGER"}
          className={`pf-tabs__tab ${activeTab === "LEDGER" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("LEDGER")}
        >
          Credit Ledger ({entries.length})
        </button>
      </div>

      {activeTab === "INVOICES" ? (
        <section className="pf-table-card" aria-label="GST Invoices Table">
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <h2 className="pf-card__title">GST Tax Invoices</h2>
            </div>
            <div className="pf-table-toolbar__actions">
              <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadData()}>
                <RefreshCw size={15} aria-hidden="true" />
                <span>Refresh</span>
              </button>
            </div>
          </div>

          {invoices.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <FileText size={26} strokeWidth={1.5} aria-hidden="true" />
              <h3 className="pf-state-panel__title">No GST Invoices Yet</h3>
              <p className="pf-state-panel__desc">
                GST tax invoices appear here once your wholesale orders are packed and billed.
              </p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">Invoice #</th>
                    <th className="pf-table__th">Invoice Date</th>
                    <th className="pf-table__th">Due Date</th>
                    <th className="pf-table__th pf-table__th--numeric">Grand Total</th>
                    <th className="pf-table__th pf-table__th--numeric">Paid / Credited</th>
                    <th className="pf-table__th pf-table__th--numeric">Due Balance</th>
                    <th className="pf-table__th pf-table__th--actions">Lines</th>
                  </tr>
                </thead>
                <tbody>
                  {invoices.map((inv) => {
                    const total = Number(inv.balance?.invoiceTotal ?? inv.grandTotal ?? 0);
                    const paid = Number(inv.balance?.amountPaid ?? 0);
                    const credited = Number(inv.balance?.amountCredited ?? 0);
                    const due = Math.max(0, total - paid - credited);

                    return (
                      <tr key={inv.id} className="pf-table__row">
                        <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">
                          {inv.invoiceNumber}
                        </td>
                        <td className="pf-table__td pf-tabular-nums">
                          {new Date(inv.invoiceDate).toLocaleDateString("en-IN")}
                        </td>
                        <td className="pf-table__td pf-tabular-nums">
                          {inv.dueDate ? new Date(inv.dueDate).toLocaleDateString("en-IN") : "—"}
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          <strong>{formatInr(inv.grandTotal)}</strong>
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          {formatInr(paid + credited)}
                        </td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          <span className={`pf-badge ${due > 0 ? "pf-badge--warning" : "pf-badge--success"}`}>
                            {formatInr(due)}
                          </span>
                        </td>
                        <td className="pf-table__td pf-table__td--actions">
                          <button
                            type="button"
                            className="pf-btn pf-btn--ghost pf-btn--sm"
                            onClick={() => setSelectedInvoice(inv)}
                          >
                            View ({inv.lines.length})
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
        <section className="pf-table-card" aria-label="Retailer Credit Ledger Table">
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <h2 className="pf-card__title">Retailer Credit Ledger</h2>
            </div>
            <div className="pf-table-toolbar__actions">
              <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadData()}>
                <RefreshCw size={15} aria-hidden="true" />
                <span>Refresh</span>
              </button>
            </div>
          </div>

          {entries.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <Inbox size={26} strokeWidth={1.5} aria-hidden="true" />
              <h3 className="pf-state-panel__title">No Ledger Entries Yet</h3>
              <p className="pf-state-panel__desc">
                Invoices, payments, and credit notes will appear in your chronological ledger.
              </p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">Date</th>
                    <th className="pf-table__th">Type</th>
                    <th className="pf-table__th">Reference</th>
                    <th className="pf-table__th">Narration</th>
                    <th className="pf-table__th pf-table__th--numeric">Debit</th>
                    <th className="pf-table__th pf-table__th--numeric">Credit</th>
                    <th className="pf-table__th pf-table__th--numeric">Balance</th>
                  </tr>
                </thead>
                <tbody>
                  {entries.map((entry) => (
                    <tr key={entry.id} className="pf-table__row">
                      <td className="pf-table__td pf-tabular-nums">
                        {new Date(entry.entryDate).toLocaleDateString("en-IN")}
                      </td>
                      <td className="pf-table__td">
                        <span className="pf-badge pf-badge--neutral">{entry.entryType}</span>
                      </td>
                      <td className="pf-table__td pf-table__cell-mono">
                        {entry.referenceType}
                      </td>
                      <td className="pf-table__td">{entry.narration || "—"}</td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        {Number(entry.debit) > 0 ? formatInr(entry.debit) : "—"}
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        {Number(entry.credit) > 0 ? formatInr(entry.credit) : "—"}
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        <strong>{formatInr(entry.balanceAfter)}</strong>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      {selectedInvoice && (
        <section className="pf-card pf-card--padded" aria-label={`Invoice ${selectedInvoice.invoiceNumber} Line Items`}>
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <Receipt size={18} aria-hidden="true" />
              <h2 className="pf-card__title">
                Invoice <span className="pf-font-mono">{selectedInvoice.invoiceNumber}</span> Line Items
              </h2>
            </div>
            <div className="pf-table-toolbar__actions">
              <button
                type="button"
                className="pf-icon-btn pf-icon-btn--sm pf-icon-btn--ghost"
                aria-label="Close invoice lines"
                onClick={() => setSelectedInvoice(null)}
              >
                <X size={16} aria-hidden="true" />
              </button>
            </div>
          </div>

          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">#</th>
                  <th className="pf-table__th">Description</th>
                  <th className="pf-table__th">Batch</th>
                  <th className="pf-table__th pf-table__th--numeric">Qty</th>
                  <th className="pf-table__th pf-table__th--numeric">Unit Price</th>
                  <th className="pf-table__th pf-table__th--numeric">Line Total</th>
                </tr>
              </thead>
              <tbody>
                {selectedInvoice.lines.map((line) => (
                  <tr key={line.id} className="pf-table__row">
                    <td className="pf-table__td pf-tabular-nums">{line.lineNo}</td>
                    <td className="pf-table__td">{line.description}</td>
                    <td className="pf-table__td pf-table__cell-mono">{line.batchNo || "—"}</td>
                    <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{line.quantity}</td>
                    <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                      {formatInr(line.unitPrice)}
                    </td>
                    <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                      <strong>{formatInr(line.lineTotal)}</strong>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}

export default function ChemistLedgerPage() {
  return (
    <AppShell
      roleLabel="Retail Chemist"
      allowedRoles={["SHOPKEEPER", "ADMIN", "SUPER_ADMIN"]}
      navGroups={CHEMIST_NAV_GROUPS}
      pageTitle="Ledger & GST Invoices"
      breadcrumbs={[
        { label: "Retail Chemist", href: "/chemist" },
        { label: "Ledger & GST Invoices" },
      ]}
    >
      {(session) => <ChemistLedgerContent session={session} />}
    </AppShell>
  );
}

"use client";

import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import {
  Boxes,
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
import { fetchRetailers, type RetailerItem } from "../../../lib/admin";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  confirmWarehousePayment,
  fetchPayments,
  recordWarehousePayment,
  type PaymentItem,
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

function PaymentCollectionContent({ session }: { session: AuthPayload }) {
  const [payments, setPayments] = useState<PaymentItem[]>([]);
  const [retailers, setRetailers] = useState<RetailerItem[]>([]);
  const [shopId, setShopId] = useState("");
  const [amount, setAmount] = useState("");
  const [method, setMethod] = useState<"CASH" | "UPI" | "NEFT" | "IMPS" | "RTGS" | "CHEQUE">("UPI");
  const [utr, setUtr] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("ALL");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const canReadRetailers = session.user.roleCode !== "WAREHOUSE";
      const [payRes, retRes] = await Promise.allSettled([
        fetchPayments(session.accessToken),
        canReadRetailers
          ? fetchRetailers(session.accessToken)
          : Promise.resolve({ totalCount: 0, nodes: [] }),
      ]);
      if (payRes.status === "fulfilled") {
        setPayments(payRes.value);
      } else {
        throw payRes.reason;
      }
      if (retRes.status === "fulfilled") {
        setRetailers(retRes.value.nodes);
        if (!shopId && retRes.value.nodes[0]?.id) {
          setShopId(retRes.value.nodes[0].id);
        }
      } else {
        setRetailers([]);
      }
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load payment records.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken, shopId]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  async function handleRecord(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setActionMessage(null);
    if (!shopId || !amount.trim() || Number(amount) <= 0) {
      setErrorMessage("Please select a retailer and enter a valid positive INR amount.");
      return;
    }
    setSubmitting(true);
    try {
      const res = await recordWarehousePayment(
        {
          shopId,
          amount: amount.trim(),
          method,
          utr: utr.trim() ? utr.trim() : null,
          receivedOn: new Date().toISOString().slice(0, 10),
          source: "ADMIN_ENTRY",
        },
        session.accessToken
      );
      setActionMessage(`Recorded payment ${res.paymentNumber} (${res.status}).`);
      setAmount("");
      setUtr("");
      await loadData();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to record payment.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleConfirm(id: string, decision: "APPROVE" | "REJECT") {
    setBusyId(id);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const res = await confirmWarehousePayment(
        id,
        decision,
        decision === "REJECT" ? "Rejected by Finance/Warehouse" : null,
        session.accessToken
      );
      setActionMessage(`Payment status updated to ${res.status}.`);
      await loadData();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to confirm payment.");
    } finally {
      setBusyId(null);
    }
  }

  const retailerById = useMemo(() => {
    const map = new Map<string, RetailerItem>();
    for (const r of retailers) {
      map.set(r.id, r);
    }
    return map;
  }, [retailers]);

  const filteredPayments = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return payments.filter((pay) => {
      if (statusFilter !== "ALL" && pay.status !== statusFilter) return false;
      if (!q) return true;
      const shop = retailerById.get(pay.shopId);
      const shopLabel = shop ? `${shop.code} ${shop.tradeName || shop.legalName}`.toLowerCase() : pay.shopId.toLowerCase();
      return (
        pay.paymentNumber.toLowerCase().includes(q) ||
        (pay.utr || "").toLowerCase().includes(q) ||
        pay.method.toLowerCase().includes(q) ||
        shopLabel.includes(q)
      );
    });
  }, [payments, retailerById, searchQuery, statusFilter]);

  const confirmedSum = useMemo(
    () =>
      payments
        .filter((p) => p.status === "CONFIRMED")
        .reduce((acc, p) => acc + (Number(p.amount) || 0), 0),
    [payments]
  );

  const pendingPayments = useMemo(
    () => payments.filter((p) => p.status === "PENDING_CONFIRMATION"),
    [payments]
  );

  const pendingSum = useMemo(
    () => pendingPayments.reduce((acc, p) => acc + (Number(p.amount) || 0), 0),
    [pendingPayments]
  );

  if (loading) {
    return (
      <section aria-label="Loading payments" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && payments.length === 0 && retailers.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Payment Collection</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadData()}>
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

      <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Payment collection KPIs">
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Confirmed Receipts</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{formatInr(confirmedSum)}</div>
          <div className="pf-stat-card__meta"><span>Settled in INR ledger</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Pending Confirmation</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{pendingPayments.length}</div>
          <div className="pf-stat-card__meta"><span>{formatInr(pendingSum)} awaiting review</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Total Receipts</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{payments.length}</div>
          <div className="pf-stat-card__meta"><span>UPI / NEFT / Cash / Cheque</span></div>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Active Retailers</span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">{retailers.length}</div>
          <div className="pf-stat-card__meta"><span>Eligible chemist accounts</span></div>
        </article>
      </section>

      <div className="pf-grid-7-5">
        <section className="pf-table-card">
          <div className="pf-table-toolbar">
            <div className="pf-table-toolbar__filters">
              <div>
                <h2 className="pf-card__title">Payment Collection Ledger</h2>
                <p className="pf-card__subtitle">Verify and confirm incoming retailer payments.</p>
              </div>
            </div>
            <div className="pf-table-toolbar__actions">
              <div className="pf-search">
                <Search size={15} className="pf-search__icon" aria-hidden="true" />
                <input
                  type="search"
                  className="pf-input"
                  aria-label="Search payments"
                  placeholder="Search receipt #, UTR, chemist..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>
              <select
                aria-label="Filter payment status"
                className="pf-select"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
              >
                <option value="ALL">All Statuses</option>
                <option value="PENDING_CONFIRMATION">Pending</option>
                <option value="CONFIRMED">Confirmed</option>
                <option value="REJECTED">Rejected</option>
              </select>
              <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void loadData()}>
                <RefreshCw size={15} aria-hidden="true" />
                <span>Refresh</span>
              </button>
            </div>
          </div>
          {filteredPayments.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <h3 className="pf-state-panel__title">No Payment Entries</h3>
              <p className="pf-state-panel__desc">
                {payments.length === 0 ? "No payments recorded yet." : "Try adjusting your search or status filter."}
              </p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">Payment #</th>
                    <th className="pf-table__th">Retailer</th>
                    <th className="pf-table__th">Method</th>
                    <th className="pf-table__th">UTR</th>
                    <th className="pf-table__th pf-table__th--numeric">Amount</th>
                    <th className="pf-table__th">Status</th>
                    <th className="pf-table__th">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredPayments.map((pay) => {
                    const shop = retailerById.get(pay.shopId);
                    return (
                      <tr key={pay.id} className="pf-table__row">
                        <td className="pf-table__td pf-table__cell-mono">{pay.paymentNumber}</td>
                        <td className="pf-table__td">
                          {shop ? `${shop.code} — ${shop.tradeName || shop.legalName}` : pay.shopId}
                        </td>
                        <td className="pf-table__td">{pay.method}</td>
                        <td className="pf-table__td pf-table__cell-mono">{pay.utr || "—"}</td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">{formatInr(pay.amount)}</td>
                        <td className="pf-table__td">
                          <span
                            className={`pf-badge ${
                              pay.status === "CONFIRMED"
                                ? "pf-badge--success"
                                : pay.status === "REJECTED"
                                ? "pf-badge--danger"
                                : "pf-badge--warning"
                            }`}
                          >
                            {pay.status}
                          </span>
                        </td>
                        <td className="pf-table__td">
                          {pay.status === "PENDING_CONFIRMATION" && (
                            <div className="pf-btn-group pf-btn-group--attached">
                              <button
                                type="button"
                                disabled={busyId === pay.id}
                                className="pf-btn pf-btn--primary pf-btn--sm"
                                onClick={() => void handleConfirm(pay.id, "APPROVE")}
                              >
                                Confirm
                              </button>
                              <button
                                type="button"
                                disabled={busyId === pay.id}
                                className="pf-btn pf-btn--danger pf-btn--sm"
                                onClick={() => void handleConfirm(pay.id, "REJECT")}
                              >
                                Reject
                              </button>
                            </div>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <section className="pf-card">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">Record Payment Receipt</h2>
              <p className="pf-card__subtitle">Log offline or bank collection against a retailer account.</p>
            </div>
            <span className="pf-badge pf-badge--info">INR Ledger</span>
          </div>
          <div className="pf-card__body">
            <form onSubmit={handleRecord} noValidate className="pf-auth-form">
              <div className="pf-field">
                <label htmlFor="pay-shop" className="pf-label">Retailer Shop</label>
                <select
                  id="pay-shop"
                  className="pf-select"
                  value={shopId}
                  onChange={(e) => setShopId(e.target.value)}
                  disabled={submitting}
                >
                  {retailers.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.code} — {r.tradeName || r.legalName}
                    </option>
                  ))}
                </select>
              </div>

              <div className="pf-grid-2">
                <div className="pf-field">
                  <label htmlFor="pay-amount" className="pf-label">Amount (₹)</label>
                  <input
                    id="pay-amount"
                    type="number"
                    step="0.01"
                    className="pf-input pf-tabular-nums"
                    placeholder="12450.00"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    disabled={submitting}
                    required
                  />
                </div>

                <div className="pf-field">
                  <label htmlFor="pay-method" className="pf-label">Method</label>
                  <select
                    id="pay-method"
                    className="pf-select"
                    value={method}
                    onChange={(e) => setMethod(e.target.value as typeof method)}
                    disabled={submitting}
                  >
                    <option value="UPI">UPI</option>
                    <option value="NEFT">NEFT</option>
                    <option value="IMPS">IMPS</option>
                    <option value="RTGS">RTGS</option>
                    <option value="CASH">CASH</option>
                    <option value="CHEQUE">CHEQUE</option>
                  </select>
                </div>
              </div>

              <div className="pf-field">
                <label htmlFor="pay-utr" className="pf-label">UTR / Reference</label>
                <input
                  id="pay-utr"
                  type="text"
                  className="pf-input pf-font-mono"
                  placeholder="UTR4092817263"
                  value={utr}
                  onChange={(e) => setUtr(e.target.value)}
                  disabled={submitting}
                />
              </div>

              <div className="pf-toolbar-group">
                <button
                  type="submit"
                  disabled={submitting}
                  className={`pf-btn pf-btn--primary ${submitting ? "is-loading" : ""}`}
                >
                  {submitting ? "Recording..." : "Confirm Collection"}
                </button>
              </div>
            </form>
          </div>
        </section>
      </div>
    </div>
  );
}

export default function WarehousePaymentsPage() {
  return (
    <AppShell
      roleLabel="Warehouse Operator"
      allowedRoles={["WAREHOUSE", "ADMIN", "SUPER_ADMIN"]}
      navGroups={WH_NAV_GROUPS}
      pageTitle="Payment Collection"
      breadcrumbs={[{ label: "Warehouse Hub", href: "/wh" }, { label: "WH-39 Payments" }]}
    >
      {(session) => <PaymentCollectionContent session={session} />}
    </AppShell>
  );
}

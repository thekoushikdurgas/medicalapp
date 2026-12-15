"use client";

import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { INVOICES_QUERY } from "@/lib/graphql-queries";

interface InvoiceRow {
  id: string;
  invoiceNumber: string;
  orderId: string;
  invoiceDate: string;
  taxableValue: string;
  totalTax: string;
  grandTotal: string;
  isPosted: boolean;
}

function InvoicesContent() {
  const { data, loading, error, refetch } = useQuery<{ invoices: InvoiceRow[] }>(
    INVOICES_QUERY,
    { fetchPolicy: "network-only" }
  );

  const rows = data?.invoices ?? [];

  if (loading) {
    return (
      <section className="panel" aria-busy="true">
        <p className="muted">Loading invoices...</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="panel">
        <p className="alert alert-error">{error.message}</p>
        <button type="button" className="btn btn-primary" onClick={() => refetch()}>
          Retry
        </button>
      </section>
    );
  }

  if (rows.length === 0) {
    return (
      <section className="panel">
        <p className="muted">No invoices found.</p>
        <button type="button" className="btn btn-secondary" onClick={() => refetch()}>
          Refresh
        </button>
      </section>
    );
  }

  return (
    <section className="panel">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
        <h2 style={{ margin: 0 }}>GST Tax Invoices</h2>
        <button type="button" className="btn btn-secondary" onClick={() => refetch()}>
          Refresh
        </button>
      </div>
      <div className="table-scroll-container">
        <table className="table-header-sticky">
          <thead>
            <tr>
              <th scope="col">Invoice #</th>
              <th scope="col">Order ID</th>
              <th scope="col">Date</th>
              <th scope="col">Taxable</th>
              <th scope="col">Total Tax</th>
              <th scope="col">Grand Total</th>
              <th scope="col">Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((inv) => (
              <tr key={inv.id}>
                <td><strong>{inv.invoiceNumber}</strong></td>
                <td className="tabular-nums">{inv.orderId}</td>
                <td className="tabular-nums">{inv.invoiceDate}</td>
                <td className="tabular-nums">₹{inv.taxableValue}</td>
                <td className="tabular-nums">₹{inv.totalTax}</td>
                <td className="tabular-nums"><strong>₹{inv.grandTotal}</strong></td>
                <td>
                  <span className={`badge ${inv.isPosted ? "badge-success" : "badge-warning"}`}>
                    {inv.isPosted ? "POSTED" : "DRAFT"}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default function InvoicesPage() {
  return (
    <AuthGuard allowedRoles={["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"]}>
      {(user) => (
        <AppShell
          user={user}
          title="Invoices & Financial Documents"
          subtitle="Immutable GST tax invoices and posted financial records."
        >
          <InvoicesContent />
        </AppShell>
      )}
    </AuthGuard>
  );
}

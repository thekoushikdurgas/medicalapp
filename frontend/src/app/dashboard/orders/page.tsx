"use client";

import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { ORDERS_QUERY, WAREHOUSE_QUEUE_QUERY } from "@/lib/graphql-queries";

interface OrderRow {
  id: string;
  orderNumber: string;
  status: string;
  netAmount: string;
  placedAt: string;
  confirmedAt: string | null;
}

function OrdersContent({ role }: { role: string }) {
  const isStaff = role === "SUPER_ADMIN" || role === "ADMIN" || role === "WAREHOUSE";
  const query = isStaff ? WAREHOUSE_QUEUE_QUERY : ORDERS_QUERY;
  const { data, loading, error, refetch } = useQuery<{
    orders?: OrderRow[];
    warehouseQueue?: OrderRow[];
  }>(query, { fetchPolicy: "network-only" });

  const rows = isStaff ? data?.warehouseQueue ?? [] : data?.orders ?? [];

  if (loading) {
    return (
      <section className="panel" aria-busy="true">
        <p className="muted">Loading orders...</p>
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
        <p className="muted">No orders found.</p>
        <button type="button" className="btn btn-secondary" onClick={() => refetch()}>
          Refresh
        </button>
      </section>
    );
  }

  return (
    <section className="panel">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
        <h2 style={{ margin: 0 }}>{isStaff ? "Warehouse Order Queue" : "My Wholesale Orders"}</h2>
        <button type="button" className="btn btn-secondary" onClick={() => refetch()}>
          Refresh
        </button>
      </div>
      <div className="table-scroll-container">
        <table className="table-header-sticky">
          <thead>
            <tr>
              <th scope="col">Order #</th>
              <th scope="col">Status</th>
              <th scope="col">Net Amount</th>
              <th scope="col">Placed At</th>
              <th scope="col">Confirmed At</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((o) => (
              <tr key={o.id}>
                <td><strong>{o.orderNumber}</strong></td>
                <td><span className="badge badge-info">{o.status}</span></td>
                <td className="tabular-nums">₹{o.netAmount}</td>
                <td className="tabular-nums">{o.placedAt}</td>
                <td className="tabular-nums">{o.confirmedAt ?? "Pending"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default function OrdersPage() {
  return (
    <AuthGuard allowedRoles={["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"]}>
      {(user) => (
        <AppShell
          user={user}
          title="Wholesale Orders"
          subtitle="24x7 order intake and warehouse FEFO fulfilment queue."
        >
          <OrdersContent role={user.role} />
        </AppShell>
      )}
    </AuthGuard>
  );
}

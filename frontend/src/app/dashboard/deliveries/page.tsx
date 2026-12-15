"use client";

import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { MY_DELIVERIES_QUERY } from "@/lib/graphql-queries";

interface DeliveryRow {
  id: string;
  orderId: string;
  status: string;
  assignedAt: string;
  deliveredAt: string | null;
  failureReason: string | null;
}

function DeliveriesContent() {
  const { data, loading, error, refetch } = useQuery<{ myDeliveries: DeliveryRow[] }>(
    MY_DELIVERIES_QUERY,
    { fetchPolicy: "network-only" }
  );

  const rows = data?.myDeliveries ?? [];

  if (loading) {
    return (
      <section className="panel" aria-busy="true">
        <p className="muted">Loading delivery assignments...</p>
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
        <p className="muted">No delivery assignments found.</p>
        <button type="button" className="btn btn-secondary" onClick={() => refetch()}>
          Refresh
        </button>
      </section>
    );
  }

  return (
    <section className="panel">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
        <h2 style={{ margin: 0 }}>Assigned Deliveries &amp; POD Status</h2>
        <button type="button" className="btn btn-secondary" onClick={() => refetch()}>
          Refresh
        </button>
      </div>
      <div className="table-scroll-container">
        <table className="table-header-sticky">
          <thead>
            <tr>
              <th scope="col">Assignment ID</th>
              <th scope="col">Order ID</th>
              <th scope="col">Status</th>
              <th scope="col">Assigned At</th>
              <th scope="col">Delivered At</th>
              <th scope="col">Failure Reason</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((d) => (
              <tr key={d.id}>
                <td className="tabular-nums">{d.id}</td>
                <td className="tabular-nums">{d.orderId}</td>
                <td>
                  <span
                    className={`badge ${
                      d.status === "DELIVERED"
                        ? "badge-success"
                        : d.status === "FAILED"
                        ? "badge-error"
                        : "badge-info"
                    }`}
                  >
                    {d.status}
                  </span>
                </td>
                <td className="tabular-nums">{d.assignedAt}</td>
                <td className="tabular-nums">{d.deliveredAt ?? "—"}</td>
                <td>{d.failureReason ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default function DeliveriesPage() {
  return (
    <AuthGuard allowedRoles={["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY"]}>
      {(user) => (
        <AppShell
          user={user}
          title="Deliveries & Proof of Delivery"
          subtitle="Assigned courier trips, transit status, and validated POD completion."
        >
          <DeliveriesContent />
        </AppShell>
      )}
    </AuthGuard>
  );
}

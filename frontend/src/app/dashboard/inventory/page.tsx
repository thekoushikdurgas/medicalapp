"use client";

import { useState } from "react";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { EXPIRY_ALERTS_QUERY, LOW_STOCK_ALERTS_QUERY } from "@/lib/graphql-queries";

interface ExpiryBatchRow {
  id: string;
  productId: string;
  batchNumber: string;
  expiryDate: string;
  quantityAvailable: number;
  quantityReserved: number;
  isQuarantined: boolean;
  isRecalled: boolean;
  isDamaged: boolean;
}

interface LowStockRow {
  id: string;
  productId: string;
  batchNumber: string;
  expiryDate: string;
  quantityAvailable: number;
  quantityReserved: number;
}

export default function InventoryPage() {
  const [daysAhead, setDaysAhead] = useState(90);
  const [threshold, setThreshold] = useState(20);

  const expiryQuery = useQuery<{ expiryAlerts: ExpiryBatchRow[] }>(EXPIRY_ALERTS_QUERY, {
    variables: { daysAhead },
    fetchPolicy: "network-only",
  });

  const lowStockQuery = useQuery<{ lowStockAlerts: LowStockRow[] }>(LOW_STOCK_ALERTS_QUERY, {
    variables: { threshold },
    fetchPolicy: "network-only",
  });

  const expiryBatches = expiryQuery.data?.expiryAlerts ?? [];
  const lowStockBatches = lowStockQuery.data?.lowStockAlerts ?? [];

  return (
    <AuthGuard allowedRoles={["SUPER_ADMIN", "ADMIN", "WAREHOUSE"]}>
      {(user) => (
        <AppShell
          user={user}
          title="Warehouse Inventory & FEFO Alerts"
          subtitle="Batch-level expiry monitoring, quarantine flags, and low-stock thresholds."
        >
          <section className="panel" style={{ marginBottom: "1rem" }}>
            <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap", alignItems: "flex-end" }}>
              <label className="field" style={{ flex: "0 1 180px" }}>
                <span>Expiry Window (days)</span>
                <input
                  type="number"
                  min={1}
                  max={365}
                  value={daysAhead}
                  onChange={(e) => setDaysAhead(Number(e.target.value) || 90)}
                />
              </label>
              <label className="field" style={{ flex: "0 1 180px" }}>
                <span>Low-Stock Threshold</span>
                <input
                  type="number"
                  min={1}
                  max={1000}
                  value={threshold}
                  onChange={(e) => setThreshold(Number(e.target.value) || 20)}
                />
              </label>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => {
                  expiryQuery.refetch();
                  lowStockQuery.refetch();
                }}
              >
                Refresh
              </button>
            </div>
          </section>

          <section className="panel" style={{ marginBottom: "1rem" }}>
            <h2 style={{ marginTop: 0 }}>Expiry Alerts ({daysAhead} days)</h2>
            {expiryQuery.loading ? (
              <p className="muted" aria-busy="true">Loading expiry alerts...</p>
            ) : expiryQuery.error ? (
              <div>
                <p className="alert alert-error">{expiryQuery.error.message}</p>
                <button type="button" className="btn btn-primary" onClick={() => expiryQuery.refetch()}>
                  Retry
                </button>
              </div>
            ) : expiryBatches.length === 0 ? (
              <p className="muted">No batches expiring within {daysAhead} days.</p>
            ) : (
              <div className="table-scroll-container">
                <table className="table-header-sticky">
                  <thead>
                    <tr>
                      <th scope="col">Batch</th>
                      <th scope="col">Product ID</th>
                      <th scope="col">Expiry</th>
                      <th scope="col">Available</th>
                      <th scope="col">Reserved</th>
                      <th scope="col">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {expiryBatches.map((b) => (
                      <tr key={b.id}>
                        <td><strong>{b.batchNumber}</strong></td>
                        <td className="tabular-nums">{b.productId}</td>
                        <td className="tabular-nums">{b.expiryDate}</td>
                        <td className="tabular-nums">{b.quantityAvailable}</td>
                        <td className="tabular-nums">{b.quantityReserved}</td>
                        <td>
                          {b.isRecalled ? (
                            <span className="badge badge-error">RECALLED</span>
                          ) : b.isQuarantined ? (
                            <span className="badge badge-warning">QUARANTINED</span>
                          ) : b.isDamaged ? (
                            <span className="badge badge-error">DAMAGED</span>
                          ) : (
                            <span className="badge badge-info">ACTIVE</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          <section className="panel">
            <h2 style={{ marginTop: 0 }}>Low-Stock Batches (&le; {threshold})</h2>
            {lowStockQuery.loading ? (
              <p className="muted" aria-busy="true">Loading low-stock alerts...</p>
            ) : lowStockQuery.error ? (
              <div>
                <p className="alert alert-error">{lowStockQuery.error.message}</p>
                <button type="button" className="btn btn-primary" onClick={() => lowStockQuery.refetch()}>
                  Retry
                </button>
              </div>
            ) : lowStockBatches.length === 0 ? (
              <p className="muted">No batches below threshold {threshold}.</p>
            ) : (
              <div className="table-scroll-container">
                <table className="table-header-sticky">
                  <thead>
                    <tr>
                      <th scope="col">Batch</th>
                      <th scope="col">Product ID</th>
                      <th scope="col">Expiry</th>
                      <th scope="col">Available</th>
                      <th scope="col">Reserved</th>
                    </tr>
                  </thead>
                  <tbody>
                    {lowStockBatches.map((b) => (
                      <tr key={b.id}>
                        <td><strong>{b.batchNumber}</strong></td>
                        <td className="tabular-nums">{b.productId}</td>
                        <td className="tabular-nums">{b.expiryDate}</td>
                        <td className="tabular-nums">{b.quantityAvailable}</td>
                        <td className="tabular-nums">{b.quantityReserved}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </AppShell>
      )}
    </AuthGuard>
  );
}

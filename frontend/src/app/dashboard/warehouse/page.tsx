"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatCard } from "@/components/ui/StatCard";
import { EXPIRY_ALERTS_QUERY, LOW_STOCK_ALERTS_QUERY, WAREHOUSE_QUEUE_QUERY } from "@/lib/graphql-queries";

export default function WarehouseDashboardPage() {
  const queue = useQuery(WAREHOUSE_QUEUE_QUERY, { fetchPolicy: "cache-and-network" });
  const low = useQuery(LOW_STOCK_ALERTS_QUERY, { fetchPolicy: "cache-and-network" });
  const expiry = useQuery(EXPIRY_ALERTS_QUERY, { fetchPolicy: "cache-and-network" });
  const loading = queue.loading || low.loading || expiry.loading;
  const error = queue.error || low.error || expiry.error;

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Warehouse dashboard"
          subtitle="Picking queue, low stock, and expiry alerts."
          rightRail
        >
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => { queue.refetch(); low.refetch(); expiry.refetch(); }} /> : null}

          <section aria-label="Warehouse KPIs" className="grid grid-cols-1 sm:grid-cols-3 gap-space-4">
            <StatCard label="Queue" value={queue.data?.warehouseQueue?.length ?? 0} href="/dashboard/orders/pending" sub="Awaiting fulfilment" />
            <StatCard label="Low stock" value={low.data?.lowStockAlerts?.length ?? 0} href="/dashboard/inventory/low-stock" sub="Batches below threshold" />
            <StatCard label="Expiry" value={expiry.data?.expiryAlerts?.length ?? 0} href="/dashboard/expiry" sub="Near-expiry lots" />
          </section>

          <section className="space-y-space-3 mb-space-6">
            <div className="flex justify-between items-center">
              <h2 className="font-headline text-headline-sm">Order queue</h2>
              <Link href="/dashboard/orders/picking" className="font-label text-label-md text-light-primary">Picking</Link>
            </div>
            {!queue.data?.warehouseQueue?.length ? (
              <EmptyState title="Queue empty" />
            ) : (
              <DataTable
                columns={[
                  { key: "order", label: "Order" },
                  { key: "status", label: "Status" },
                  { key: "amount", label: "Amount", align: "right" },
                ]}
                rows={(queue.data.warehouseQueue as Array<{ id: string; orderNumber: string; status: string; netAmount: string }>).map((o) => ({
                  order: <Link href={`/dashboard/orders/${o.id}`} className="text-light-primary">{o.orderNumber}</Link>,
                  status: o.status,
                  amount: `₹${Number(o.netAmount).toLocaleString("en-IN")}`,
                }))}
              />
            )}
          </section>

          <div className="grid grid-cols-1 xl:grid-cols-2 gap-space-4">
            <section className="space-y-space-3">
              <h2 className="font-headline text-headline-sm">Low stock</h2>
              {!low.data?.lowStockAlerts?.length ? <EmptyState title="No low-stock alerts" /> : (
                <DataTable
                  columns={[{ key: "batch", label: "Batch" }, { key: "qty", label: "Qty", align: "right" }]}
                  rows={(low.data.lowStockAlerts as Array<{ id: string; batchNumber: string; quantityAvailable: number }>).map((b) => ({
                    batch: b.batchNumber,
                    qty: b.quantityAvailable,
                  }))}
                />
              )}
            </section>
            <section className="space-y-space-3">
              <h2 className="font-headline text-headline-sm">Expiry alerts</h2>
              {!expiry.data?.expiryAlerts?.length ? <EmptyState title="No near-expiry batches" /> : (
                <DataTable
                  columns={[{ key: "batch", label: "Batch" }, { key: "expiry", label: "Expiry" }]}
                  rows={(expiry.data.expiryAlerts as Array<{ id: string; batchNumber: string; expiryDate: string }>).map((b) => ({
                    batch: b.batchNumber,
                    expiry: b.expiryDate,
                  }))}
                />
              )}
            </section>
          </div>
        </AppShell>
      )}
    </AuthGuard>
  );
}

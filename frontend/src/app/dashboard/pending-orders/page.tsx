"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { ORDERS_QUERY } from "@/lib/graphql-queries";

export default function PendingOrdersPage() {
  const { data, loading, error, refetch } = useQuery(ORDERS_QUERY, { fetchPolicy: "cache-and-network" });
  const rows = (data?.orders ?? []).filter((o: { status: string }) =>
    ["PLACED", "CONFIRMED", "PICKING"].includes(o.status)
  );

  return (
    <AuthGuard>
      {(user) => (
        <AppShell user={user} title="Pending orders" subtitle="Orders awaiting warehouse progress.">
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? <EmptyState title="No pending orders" /> : null}
          {!loading && !error && rows.length ? (
            <DataTable
              columns={[
                { key: "order", label: "Order" },
                { key: "chemist", label: "Chemist" },
                { key: "status", label: "Status" },
                { key: "amount", label: "Amount", align: "right" },
              ]}
              rows={rows.map((o: { id: string; orderNumber: string; shopName?: string; status: string; netAmount: string }) => ({
                order: <Link href={`/dashboard/orders/${o.id}`} className="text-light-primary">{o.orderNumber}</Link>,
                chemist: o.shopName || "—",
                status: o.status,
                amount: `₹${Number(o.netAmount).toLocaleString("en-IN")}`,
              }))}
            />
          ) : null}
        </AppShell>
      )}
    </AuthGuard>
  );
}

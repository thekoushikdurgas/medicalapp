"use client";

import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { EXPIRY_ALERTS_QUERY } from "@/lib/graphql-queries";

export default function ExpiryPage() {
  const { data, loading, error, refetch } = useQuery(EXPIRY_ALERTS_QUERY, {
    variables: { daysAhead: 90 },
    fetchPolicy: "cache-and-network",
  });
  const rows = data?.expiryAlerts ?? [];

  return (
    <AuthGuard>
      {(user) => (
        <AppShell user={user} title="Expiry monitoring" subtitle="Batches expiring within 90 days.">
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? <EmptyState title="No expiry alerts" /> : null}
          {!loading && !error && rows.length ? (
            <DataTable
              columns={[
                { key: "batch", label: "Batch" },
                { key: "product", label: "Product" },
                { key: "expiry", label: "Expiry" },
                { key: "qty", label: "Available", align: "right" },
                { key: "quality", label: "Quality" },
              ]}
              rows={rows.map((b: { id: string; batchNumber: string; productId: string; expiryDate: string; quantityAvailable: number; qualityStatus: string }) => ({
                batch: b.batchNumber,
                product: b.productId.slice(0, 8),
                expiry: b.expiryDate,
                qty: b.quantityAvailable,
                quality: b.qualityStatus,
              }))}
            />
          ) : null}
        </AppShell>
      )}
    </AuthGuard>
  );
}

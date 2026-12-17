"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { STOCK_BATCHES_QUERY } from "@/lib/graphql-queries";

export default function BatchesPage() {
  const [onlySellable, setOnlySellable] = useState(false);
  const { data, loading, error, refetch } = useQuery(STOCK_BATCHES_QUERY, {
    variables: { includeUnallocatable: !onlySellable, limit: 100 },
    fetchPolicy: "cache-and-network",
  });
  const rows = data?.stockBatches ?? [];

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Batch inventory"
          subtitle="WH-09 · FEFO-relevant batch stock."
          actions={
            <div className="flex gap-space-3 items-center">
              <label className="inline-flex items-center gap-space-2 font-label text-label-md">
                <input type="checkbox" checked={onlySellable} onChange={(e) => setOnlySellable(e.target.checked)} />
                Sellable only
              </label>
              <Link href="/dashboard/batches/create" className="font-label text-label-md text-light-primary">Add batch</Link>
            </div>
          }
        >
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? <EmptyState title="No batches" /> : null}
          {!loading && !error && rows.length ? (
            <DataTable
              columns={[
                { key: "batch", label: "Batch" },
                { key: "expiry", label: "Expiry" },
                { key: "available", label: "Available", align: "right" },
                { key: "quality", label: "Quality" },
              ]}
              rows={rows.map((b: { id: string; batchNumber: string; expiryDate: string; quantityAvailable: number; qualityStatus: string }) => ({
                batch: <Link href={`/dashboard/batches/${b.id}`} className="text-light-primary">{b.batchNumber}</Link>,
                expiry: b.expiryDate,
                available: b.quantityAvailable,
                quality: b.qualityStatus,
              }))}
            />
          ) : null}
        </AppShell>
      )}
    </AuthGuard>
  );
}

"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { BillImportPanel } from "@/components/BillImportPanel";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { STOCK_BATCHES_QUERY } from "@/lib/graphql-queries";

function expiryTone(expiryDate: string): { label: string; tone: "danger" | "warning" | "info" | "success" } {
  const days = Math.ceil((new Date(expiryDate).getTime() - Date.now()) / (1000 * 60 * 60 * 24));
  if (days < 30) return { label: `Critical (${days}d)`, tone: "danger" };
  if (days < 60) return { label: `Warning (${days}d)`, tone: "warning" };
  if (days < 90) return { label: `Advisory (${days}d)`, tone: "info" };
  return { label: "Healthy", tone: "success" };
}

export default function InventoryPage() {
  const { data, loading, error, refetch } = useQuery(STOCK_BATCHES_QUERY, {
    variables: { includeUnallocatable: true, limit: 100 },
    fetchPolicy: "cache-and-network",
  });
  const rows = data?.stockBatches ?? [];

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Inventory overview"
          subtitle="Batch-level stock from live GraphQL — FEFO health badges."
          rightRail="inventory"
          actions={
            <div className="flex gap-space-2">
              <Link href="/dashboard/inventory/inward" className="h-10 px-space-3 inline-flex items-center rounded border border-light-border-strong no-underline hover:no-underline font-label text-label-md">
                Inward
              </Link>
              <Link href="/dashboard/inventory/adjustments" className="h-10 px-space-3 inline-flex items-center rounded border border-light-border-strong no-underline hover:no-underline font-label text-label-md">
                Adjustments
              </Link>
            </div>
          }
        >
          {["SUPER_ADMIN", "ADMIN", "WAREHOUSE"].includes(String(user.role)) ? <BillImportPanel /> : null}

          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? (
            <EmptyState title="No stock batches" description="Accepted goods receipts create sellable batches." />
          ) : null}
          {!loading && !error && rows.length ? (
            <section aria-label="Batch inventory" className="space-y-space-3">
              <div className="flex items-center justify-between gap-space-3">
                <h2 className="font-headline text-headline-sm">Batches</h2>
                <p className="font-caption text-caption text-light-on-surface-muted tabular-nums">
                  {rows.length} shown
                </p>
              </div>
            <DataTable
              columns={[
                { key: "batch", label: "Batch" },
                { key: "product", label: "Product ID" },
                { key: "expiry", label: "Expiry" },
                { key: "health", label: "Expiry health" },
                { key: "available", label: "Available", align: "right" },
                { key: "reserved", label: "Reserved", align: "right" },
                { key: "quality", label: "Quality" },
              ]}
              rows={rows.map(
                (b: {
                  id: string;
                  batchNumber: string;
                  productId: string;
                  expiryDate: string;
                  quantityAvailable: number;
                  quantityReserved: number;
                  qualityStatus: string;
                }) => {
                  const health = expiryTone(b.expiryDate);
                  return {
                    batch: b.batchNumber,
                    product: b.productId.slice(0, 8),
                    expiry: b.expiryDate,
                    health: <StatusBadge label={health.label} tone={health.tone} />,
                    available: b.quantityAvailable,
                    reserved: b.quantityReserved,
                    quality: b.qualityStatus,
                  };
                },
              )}
            />
            </section>
          ) : null}
        </AppShell>
      )}
    </AuthGuard>
  );
}

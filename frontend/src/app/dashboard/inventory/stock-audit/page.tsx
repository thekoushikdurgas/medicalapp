"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { STOCK_BATCHES_QUERY, STOCK_MOVEMENTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Stock audit" subtitle="WH-18">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const batches = useQuery(STOCK_BATCHES_QUERY, { variables: { includeUnallocatable: true, limit: 50 }, fetchPolicy: "network-only" });
  const moves = useQuery(STOCK_MOVEMENTS_QUERY, { variables: { limit: 30 }, fetchPolicy: "network-only" });
  const loading = batches.loading || moves.loading;
  const error = batches.error || moves.error;
  return (
    <div className="space-y-space-6">
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => { batches.refetch(); moves.refetch(); }} /> : null}
      <section>
        <div className="flex justify-between mb-space-3">
          <h2 className="font-headline text-headline-sm">Batch snapshot</h2>
          <Link href="/dashboard/inventory/adjustments" className="font-label text-label-md text-light-primary">Adjust</Link>
        </div>
        {!batches.data?.stockBatches?.length ? <EmptyState title="No batches" /> : (
          <DataTable
            columns={[
              { key: "batch", label: "Batch" },
              { key: "avail", label: "Available", align: "right" },
              { key: "quality", label: "Quality" },
            ]}
            rows={(batches.data?.stockBatches || []).map((b: any) => ({
              batch: <Link href={`/dashboard/batches/${b.id}`} className="text-light-primary">{b.batchNumber}</Link>,
              avail: b.quantityAvailable,
              quality: b.qualityStatus,
            }))}
          />
        )}
      </section>
      <section>
        <h2 className="font-headline text-headline-sm mb-space-3">Recent movements</h2>
        {!moves.data?.stockMovements?.length ? <EmptyState title="No movements" /> : (
          <DataTable
            columns={[
              { key: "type", label: "Type" },
              { key: "delta", label: "Delta", align: "right" },
              { key: "reason", label: "Reason" },
            ]}
            rows={(moves.data?.stockMovements || []).slice(0, 15).map((m: any) => ({
              type: m.movementType,
              delta: m.quantityDelta,
              reason: m.reason || "—",
            }))}
          />
        )}
      </section>
    </div>
  );
}

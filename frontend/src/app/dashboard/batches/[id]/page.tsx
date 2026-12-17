"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { STOCK_BATCH_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Batch details" subtitle="WH-10">
      {() => <Detail />}
    </OpsAdminGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(STOCK_BATCH_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const b = data?.stockBatch;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!b) return <p>Batch not found. <Link href="/dashboard/batches">Back</Link></p>;
  return (
    <div className="space-y-space-4 max-w-3xl">
      <Link href="/dashboard/batches" className="font-label text-label-md text-light-primary">Batch inventory</Link>
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Batch</dt><dd>{b.batchNumber}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Quality</dt><dd><StatusBadge status={b.qualityStatus} /></dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Expiry</dt><dd>{b.expiryDate}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Available</dt><dd>{b.quantityAvailable}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Reserved</dt><dd>{b.quantityReserved}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Product</dt><dd><Link href={`/dashboard/products/${b.productId}`} className="text-light-primary">{b.productId.slice(0, 8)}</Link></dd></div>
      </dl>
      <Link href="/dashboard/inventory/adjustments" className="font-label text-label-md text-light-primary">Stock adjustment</Link>
    </div>
  );
}

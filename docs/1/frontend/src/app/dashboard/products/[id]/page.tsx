"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { PRODUCT_QUERY, STOCK_BATCHES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Product details" subtitle="WH-03">
      {() => <Detail />}
    </OpsAdminGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const product = useQuery(PRODUCT_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const batches = useQuery(STOCK_BATCHES_QUERY, {
    variables: { productId: id, includeUnallocatable: true, limit: 50 },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const p = product.data?.product;
  if (product.loading) return <LoadingSkeleton rows={4} />;
  if (product.error) return <ErrorPanel message={product.error.message} onRetry={() => product.refetch()} />;
  if (!p) return <p className="font-body text-body-md">Product not found. <Link href="/dashboard/products">Back</Link></p>;
  return (
    <div className="space-y-space-4 max-w-3xl">
      <div className="flex flex-wrap gap-space-3">
        <Link href="/dashboard/products" className="font-label text-label-md text-light-primary">Catalogue</Link>
        <Link href={`/dashboard/products/${id}/edit`} className="font-label text-label-md text-light-primary">Edit</Link>
      </div>
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Name</dt><dd className="font-body text-body-md">{p.name}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Pack</dt><dd className="font-body text-body-md">{p.packSize}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Manufacturer</dt><dd className="font-body text-body-md">{p.manufacturer || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Category</dt><dd className="font-body text-body-md">{p.category || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">HSN</dt><dd className="font-body text-body-md">{p.hsnCode || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">MRP</dt><dd className="font-body text-body-md">{p.mrp != null ? `₹${p.mrp}` : "—"}</dd></div>
        <div className="sm:col-span-2"><dt className="font-caption text-caption text-light-on-surface-muted">Composition</dt><dd className="font-body text-body-md">{p.composition || "—"}</dd></div>
      </dl>
      <section>
        <h2 className="font-headline text-headline-sm mb-space-3">Batches</h2>
        {batches.loading ? <LoadingSkeleton rows={3} /> : null}
        {!batches.loading && !(batches.data?.stockBatches?.length) ? (
          <p className="font-body text-body-md text-light-on-surface-muted">No batches for this SKU.</p>
        ) : (
          <ul className="space-y-space-2">
            {(batches.data?.stockBatches || []).map((b: any) => (
              <li key={b.id}>
                <Link href={`/dashboard/batches/${b.id}`} className="text-light-primary">
                  {b.batchNumber} · exp {b.expiryDate} · avail {b.quantityAvailable}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}

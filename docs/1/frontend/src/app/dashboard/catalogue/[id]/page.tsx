"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { upsertCartLine } from "@/lib/chemist-cart";
import { PRODUCT_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Medicine details" subtitle="RS-05">
      {() => <Detail />}
    </ChemistGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(PRODUCT_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const p = data?.product;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!p) return <p>Not found</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <h2 className="font-headline text-headline-sm">{p.name}</h2>
      <p className="font-body text-body-md">{p.composition || "—"}</p>
      <dl className="grid gap-space-3 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Pack</dt><dd>{p.packSize}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">MRP</dt><dd>{p.mrp != null ? `₹${p.mrp}` : "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Manufacturer</dt><dd>{p.manufacturer || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Availability</dt><dd><StatusBadge label={p.availability} tone={p.availability === "IN_STOCK" ? "success" : "danger"} /></dd></div>
      </dl>
      <div className="flex flex-wrap gap-space-3">
        <Link href={`/dashboard/catalogue/${id}/pricing`} className="font-label text-label-md text-light-primary">Trade price</Link>
        <Link href={`/dashboard/catalogue/${id}/availability`} className="font-label text-label-md text-light-primary">Availability</Link>
        <Link href={`/dashboard/cart/quantity?productId=${id}`} className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline"
          onClick={() => upsertCartLine({ productId: id, name: p.name, packSize: p.packSize, quantity: 1 })}
        >Add to cart</Link>
      </div>
    </div>
  );
}

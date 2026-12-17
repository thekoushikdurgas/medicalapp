"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ORDER_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Order details" subtitle="RS-16">
      {() => <Detail />}
    </ChemistGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(ORDER_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const o = data?.order;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!o) return <p>Not found</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-3 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Order</dt><dd>{o.orderNumber}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Status</dt><dd><StatusBadge status={o.status} /></dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Net</dt><dd>₹{Number(o.netAmount).toLocaleString("en-IN")}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Placed</dt><dd>{o.placedAt ? new Date(o.placedAt).toLocaleString() : "—"}</dd></div>
      </dl>
      <div className="flex flex-wrap gap-space-3">
        <Link href={`/dashboard/my-orders/${id}/tracking`} className="font-label text-label-md text-light-primary">Live tracking</Link>
        <Link href={`/dashboard/my-orders/${id}/delivery`} className="font-label text-label-md text-light-primary">Delivery</Link>
        <Link href={`/dashboard/my-orders/${id}/delivered`} className="font-label text-label-md text-light-primary">Confirmation</Link>
      </div>
    </div>
  );
}

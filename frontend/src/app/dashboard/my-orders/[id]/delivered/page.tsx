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
    <ChemistGate title="Delivery confirmation" subtitle="RS-19">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(ORDER_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const o = data?.order;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!o) return <p>Not found</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <p>{o.orderNumber} · <StatusBadge status={o.status} /></p>
      <p className="font-body text-body-md">When status is DELIVERED, POD has been validated on the delivery run.</p>
      <ul className="list-disc pl-space-5 font-body text-body-md space-y-space-1">
        <li>Placed: {o.placedAt ? new Date(o.placedAt).toLocaleString() : "—"}</li>
        <li>Confirmed: {o.confirmedAt ? new Date(o.confirmedAt).toLocaleString() : "—"}</li>
        <li>Current status: {o.status}</li>
      </ul>
      <Link href={`/dashboard/my-orders/${id}`} className="font-label text-label-md text-light-primary">Order details</Link>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { DELIVERY_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Arrival confirmation" subtitle="DB-10">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(DELIVERY_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const d = data?.delivery;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!d) return <p>Not found</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <p>{d.orderNumber} · <StatusBadge status={d.status} /></p>
      <p className="font-body text-body-md">You have arrived at {d.shopName || "the shop"} ({d.area || "—"}). Proceed to item verification and POD capture.</p>
      <div className="flex flex-wrap gap-space-3">
        <Link href={`/dashboard/deliveries/${id}/verify`} className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline">Verify items</Link>
        <Link href={`/dashboard/deliveries/${id}/contact`} className="font-label text-label-md text-light-primary self-center">Call shop</Link>
      </div>
    </div>
  );
}

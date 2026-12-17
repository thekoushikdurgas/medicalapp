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
    <DeliveryBoyGate title="Pickup verification" subtitle="DB-04">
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
      <p className="font-body text-body-md">Verify carton count and challan against warehouse handover before confirming pickup.</p>
      <ul className="list-disc pl-space-5 font-body text-body-md space-y-space-1">
        <li>Shop: {d.shopName || "—"}</li>
        <li>Area: {d.area || "—"}</li>
        <li>Amount: {d.netAmount != null ? `₹${Number(d.netAmount).toLocaleString("en-IN")}` : "—"}</li>
      </ul>
      <Link href={`/dashboard/deliveries/${id}/pickup-confirm`} className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline">
        Continue to confirmation
      </Link>
    </div>
  );
}

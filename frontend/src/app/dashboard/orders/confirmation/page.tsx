"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ORDER_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Order confirmation" subtitle="RS-14">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const search = useSearchParams();
  const id = search.get("orderId") || (typeof window !== "undefined" ? sessionStorage.getItem("pf_last_order_id") : "") || "";
  const { data, loading, error, refetch } = useQuery(ORDER_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const o = data?.order;
  if (!id) return <p>No recent order. <Link href="/dashboard/my-orders">My orders</Link></p>;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!o) return <p>Order not found</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <p className="font-headline text-headline-sm">Thank you — {o.orderNumber}</p>
      <StatusBadge status={o.status} />
      <p className="font-body text-body-md">Net amount ₹{Number(o.netAmount).toLocaleString("en-IN")}</p>
      <div className="flex flex-wrap gap-space-3">
        <Link href={`/dashboard/my-orders/${o.id}`} className="font-label text-label-md text-light-primary">Order details</Link>
        <Link href="/dashboard/catalogue" className="font-label text-label-md text-light-primary">Continue shopping</Link>
      </div>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ORDER_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Picking verification" subtitle="WH-26">
      {() => <Detail />}
    </OpsAdminGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(ORDER_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const o = data?.order;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!o) return <p>Order not found.</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <p className="font-body text-body-md">{o.orderNumber} · <StatusBadge status={o.status} /></p>
      <p className="font-body text-body-md text-light-on-surface-muted">
        Verify picked quantities against FEFO allocations before packing. Short picks require a reason on the order item.
      </p>
      <div className="flex flex-wrap gap-space-3">
        <Link href="/dashboard/orders/packing" className="font-label text-label-md text-light-primary">Packing</Link>
        <Link href={`/dashboard/orders/${id}`} className="font-label text-label-md text-light-primary">Order details</Link>
      </div>
    </div>
  );
}

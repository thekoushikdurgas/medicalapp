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
    <OpsAdminGate title="Order details" subtitle="OA-03 / WH-23">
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
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!o) {
    return (
      <p className="font-body text-body-md">
        Order not found. <Link href="/dashboard/orders">Back to orders</Link>
      </p>
    );
  }
  return (
    <div className="space-y-space-4 max-w-3xl">
      <Link href="/dashboard/orders" className="font-label text-label-md text-light-primary">
        Back to orders
      </Link>
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2">
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Order</dt>
          <dd className="font-body text-body-md">{o.orderNumber}</dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Status</dt>
          <dd><StatusBadge status={o.status} /></dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Chemist</dt>
          <dd className="font-body text-body-md">{o.shopName || o.shopkeeperId}</dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Area</dt>
          <dd className="font-body text-body-md">{o.area || "—"}</dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Net amount</dt>
          <dd className="font-body text-body-md">{o.netAmount}</dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Placed</dt>
          <dd className="font-body text-body-md">{o.placedAt ? new Date(o.placedAt).toLocaleString() : "—"}</dd>
        </div>
      </dl>
      <div className="flex flex-wrap gap-space-3">
        <Link href="/dashboard/deliveries" className="font-label text-label-md text-light-primary">
          Delivery board
        </Link>
        <Link href="/dashboard/pending-orders" className="font-label text-label-md text-light-primary">
          Pending orders
        </Link>
      </div>
    </div>
  );
}

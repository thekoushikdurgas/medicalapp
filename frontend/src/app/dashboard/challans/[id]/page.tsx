"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { DELIVERY_CHALLAN_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Challan details" subtitle="WH-31">
      {() => <Detail />}
    </OpsAdminGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(DELIVERY_CHALLAN_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const c = data?.deliveryChallan;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!c) return <p>Challan not found. <Link href="/dashboard/challans/returns">Returns</Link></p>;
  return (
    <div className="space-y-space-4 max-w-3xl">
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Challan</dt><dd>{c.challanNumber}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Status</dt><dd><StatusBadge status={c.status} /></dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Date</dt><dd>{c.challanDate || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Cartons</dt><dd>{c.totalCartons}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Transporter</dt><dd>{c.transporterName || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Vehicle</dt><dd>{c.vehicleNumber || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Order</dt><dd><Link href={`/dashboard/orders/${c.orderId}`} className="text-light-primary">{c.orderId.slice(0, 8)}</Link></dd></div>
      </dl>
    </div>
  );
}

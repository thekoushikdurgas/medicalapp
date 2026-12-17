"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { PURCHASE_ORDER_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Purchase details" subtitle="WH-16">
      {() => <Detail />}
    </OpsAdminGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(PURCHASE_ORDER_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const po = data?.purchaseOrder;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!po) return <p>PO not found. <Link href="/dashboard/suppliers">Suppliers</Link></p>;
  return (
    <div className="space-y-space-4 max-w-3xl">
      <Link href="/dashboard/inventory/inward" className="font-label text-label-md text-light-primary">Stock inward</Link>
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">PO</dt><dd>{po.poNumber}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Status</dt><dd><StatusBadge status={po.status} /></dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Total</dt><dd>₹{Number(po.totalAmount).toLocaleString("en-IN")}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Supplier</dt><dd>{po.supplierId.slice(0, 8)}</dd></div>
      </dl>
    </div>
  );
}

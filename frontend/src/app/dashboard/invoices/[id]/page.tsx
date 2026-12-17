"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { INVOICE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Invoice details" subtitle="WH-34">
      {() => <Detail />}
    </OpsAdminGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(INVOICE_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const inv = data?.invoice;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!inv) return <p>Invoice not found. <Link href="/dashboard/invoices">Invoices</Link></p>;
  return (
    <div className="space-y-space-4 max-w-3xl">
      <div className="flex flex-wrap gap-space-3">
        <Link href="/dashboard/invoices" className="font-label text-label-md text-light-primary">All invoices</Link>
        <Link href={`/dashboard/invoices/${id}/print`} className="font-label text-label-md text-light-primary">PDF preview</Link>
      </div>
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Invoice</dt><dd>{inv.invoiceNumber}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Status</dt><dd><StatusBadge status={inv.status} /></dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Grand total</dt><dd>₹{Number(inv.grandTotal).toLocaleString("en-IN")}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Order</dt><dd>{inv.orderId ? <Link href={`/dashboard/orders/${inv.orderId}`} className="text-light-primary">{String(inv.orderId).slice(0, 8)}</Link> : "—"}</dd></div>
      </dl>
    </div>
  );
}

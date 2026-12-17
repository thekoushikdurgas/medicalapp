"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { INVOICE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Invoice details" subtitle="RS-21">
      {() => <Detail />}
    </ChemistGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(INVOICE_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const inv = data?.invoice;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!inv) return <p>Not found</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-3 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Invoice</dt><dd>{inv.invoiceNumber}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Status</dt><dd><StatusBadge status={inv.status} /></dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Grand total</dt><dd>₹{Number(inv.grandTotal).toLocaleString("en-IN")}</dd></div>
      </dl>
      <Link href={`/dashboard/my-invoices/${id}/print`} className="font-label text-label-md text-light-primary">Download / print</Link>
    </div>
  );
}

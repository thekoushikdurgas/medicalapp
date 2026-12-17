"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { INVOICE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Invoice PDF preview" subtitle="WH-35">
      {() => <Preview />}
    </OpsAdminGate>
  );
}

function Preview() {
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
  if (!inv) return <p>Invoice not found.</p>;
  return (
    <div className="max-w-2xl border border-light-border rounded-lg p-space-8 bg-white print:border-0">
      <p className="font-caption text-caption text-light-on-surface-muted mb-space-2">Tax invoice preview (print-ready layout)</p>
      <h2 className="font-headline text-headline-md mb-space-4">{inv.invoiceNumber}</h2>
      <dl className="grid gap-space-3 sm:grid-cols-2 font-body text-body-md">
        <div><dt className="text-light-on-surface-muted">Status</dt><dd>{inv.status}</dd></div>
        <div><dt className="text-light-on-surface-muted">Grand total</dt><dd>₹{Number(inv.grandTotal).toLocaleString("en-IN")}</dd></div>
        <div><dt className="text-light-on-surface-muted">Shopkeeper</dt><dd>{String(inv.shopkeeperId).slice(0, 8)}</dd></div>
        <div><dt className="text-light-on-surface-muted">Order</dt><dd>{inv.orderId ? String(inv.orderId).slice(0, 8) : "—"}</dd></div>
      </dl>
      <div className="mt-space-6 flex gap-space-3 print:hidden">
        <button type="button" onClick={() => window.print()} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">Print</button>
        <Link href={`/dashboard/invoices/${id}`} className="font-label text-label-md text-light-primary self-center">Back</Link>
      </div>
    </div>
  );
}

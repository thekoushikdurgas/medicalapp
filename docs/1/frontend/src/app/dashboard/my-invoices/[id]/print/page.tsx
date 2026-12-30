"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { INVOICE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Invoice download" subtitle="RS-22">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(INVOICE_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const inv = data?.invoice;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!inv) return <p>Not found</p>;
  return (
    <div className="max-w-xl border border-light-border rounded-lg p-space-8 bg-white print:border-0 space-y-space-3">
      <h2 className="font-headline text-headline-md">{inv.invoiceNumber}</h2>
      <p className="font-body text-body-md">Status {inv.status}</p>
      <p className="font-body text-body-md">Grand total ₹{Number(inv.grandTotal).toLocaleString("en-IN")}</p>
      <div className="flex gap-space-3 print:hidden">
        <button type="button" onClick={() => window.print()} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">Print</button>
        <Link href={`/dashboard/my-invoices/${id}`} className="font-label text-label-md text-light-primary self-center">Back</Link>
      </div>
    </div>
  );
}

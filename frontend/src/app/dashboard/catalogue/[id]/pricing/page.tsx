"use client";

import { useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { PRODUCT_PRICING_QUERY, PRODUCT_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Trade price details" subtitle="RS-06">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const [qty, setQty] = useState(10);
  const product = useQuery(PRODUCT_QUERY, { variables: { id }, skip: !id });
  const pricing = useQuery(PRODUCT_PRICING_QUERY, {
    variables: { productId: id, quantity: qty },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const pr = pricing.data?.productPricing;
  if (product.loading || pricing.loading) return <LoadingSkeleton rows={4} />;
  if (pricing.error) return <ErrorPanel message={pricing.error.message} onRetry={() => pricing.refetch()} />;
  return (
    <div className="space-y-space-4 max-w-xl">
      <p className="font-body text-body-md">{product.data?.product?.name}</p>
      <label className="block space-y-space-1">
        <span className="font-label text-label-md">Quantity</span>
        <input type="number" min={1} value={qty} onChange={(e) => setQty(Number(e.target.value) || 1)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      </label>
      {pr ? (
        <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-3 sm:grid-cols-2">
          <div><dt className="font-caption text-caption text-light-on-surface-muted">Unit trade rate</dt><dd>₹{pr.unitTradeRate}</dd></div>
          <div><dt className="font-caption text-caption text-light-on-surface-muted">Free qty</dt><dd>{pr.freeQuantity}</dd></div>
          <div><dt className="font-caption text-caption text-light-on-surface-muted">Taxable</dt><dd>₹{pr.taxableAmount}</dd></div>
          <div><dt className="font-caption text-caption text-light-on-surface-muted">Tax</dt><dd>₹{pr.totalTax}</dd></div>
          <div className="sm:col-span-2"><dt className="font-caption text-caption text-light-on-surface-muted">Grand total</dt><dd className="font-headline text-headline-sm">₹{pr.grandTotal}</dd></div>
        </dl>
      ) : null}
      <p className="font-caption text-caption text-light-on-surface-muted">Staff-only cost and margin are never shown to chemists.</p>
      <Link href={`/dashboard/catalogue/${id}`} className="font-label text-label-md text-light-primary">Back to details</Link>
    </div>
  );
}

"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { readCart, upsertCartLine } from "@/lib/chemist-cart";
import { PRODUCT_QUERY, PRODUCTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Quantity selection" subtitle="RS-10">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const router = useRouter();
  const search = useSearchParams();
  const preselect = search.get("productId") || "";
  const products = useQuery(PRODUCTS_QUERY, { variables: { page: 1, perPage: 40 } });
  const [productId, setProductId] = useState(preselect);
  const [qty, setQty] = useState(1);
  const detail = useQuery(PRODUCT_QUERY, { variables: { id: productId }, skip: !productId });
  useEffect(() => {
    const existing = readCart().find((l) => l.productId === productId);
    if (existing) setQty(existing.quantity);
  }, [productId]);

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    const p = detail.data?.product || products.data?.products?.find((x: any) => x.id === productId);
    if (!p) return;
    upsertCartLine({ productId, name: p.name, packSize: p.packSize, quantity: qty });
    router.push("/dashboard/cart");
  }

  return (
    <form onSubmit={onSubmit} className="max-w-md space-y-space-3">
      {products.loading ? <LoadingSkeleton rows={2} /> : null}
      {products.error ? <ErrorPanel message={products.error.message} /> : null}
      <select required value={productId} onChange={(e) => setProductId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
        <option value="">Select medicine…</option>
        {(products.data?.products || []).map((p: any) => (
          <option key={p.id} value={p.id}>{p.name}</option>
        ))}
      </select>
      <input type="number" min={1} value={qty} onChange={(e) => setQty(Number(e.target.value) || 1)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      <button type="submit" className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">Save quantity</button>
      <Link href="/dashboard/cart" className="block font-label text-label-md text-light-primary">Back to cart</Link>
    </form>
  );
}

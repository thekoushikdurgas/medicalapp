"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { CartLine, readCart, writeCart } from "@/lib/chemist-cart";

export default function Page() {
  return (
    <ChemistGate title="Cart" subtitle="RS-09">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const [lines, setLines] = useState<CartLine[]>([]);
  useEffect(() => { setLines(readCart()); }, []);
  function remove(id: string) {
    const next = lines.filter((l) => l.productId !== id);
    writeCart(next);
    setLines(next);
  }
  return (
    <div className="space-y-space-4">
      {!lines.length ? <EmptyState title="Cart empty" description="Add medicines from the catalogue." actionLabel="Catalogue" actionHref="/dashboard/catalogue" /> : (
        <DataTable
          columns={[
            { key: "name", label: "Medicine" },
            { key: "qty", label: "Qty", align: "right" },
            { key: "act", label: "" },
          ]}
          rows={lines.map((l) => ({
            name: <Link href={`/dashboard/catalogue/${l.productId}`} className="text-light-primary">{l.name}</Link>,
            qty: l.quantity,
            act: <button type="button" className="text-light-primary" onClick={() => remove(l.productId)}>Remove</button>,
          }))}
        />
      )}
      <div className="flex flex-wrap gap-space-3">
        <Link href="/dashboard/cart/quantity" className="font-label text-label-md text-light-primary">Adjust quantity</Link>
        <Link href="/dashboard/checkout" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline">Checkout</Link>
      </div>
    </div>
  );
}

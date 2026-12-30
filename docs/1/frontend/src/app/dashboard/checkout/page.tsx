"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { CartLine, readCart } from "@/lib/chemist-cart";

export default function Page() {
  return (
    <ChemistGate title="Order summary" subtitle="RS-11">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const [lines, setLines] = useState<CartLine[]>([]);
  useEffect(() => { setLines(readCart()); }, []);
  return (
    <div className="space-y-space-4">
      {!lines.length ? <EmptyState title="Nothing to checkout" actionLabel="Catalogue" actionHref="/dashboard/catalogue" /> : (
        <DataTable
          columns={[{ key: "name", label: "Medicine" }, { key: "qty", label: "Qty", align: "right" }]}
          rows={lines.map((l) => ({ name: l.name, qty: l.quantity }))}
        />
      )}
      <div className="flex flex-wrap gap-space-3">
        <Link href="/dashboard/checkout/credit" className="font-label text-label-md text-light-primary">Check credit</Link>
        <Link href="/dashboard/checkout/place" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline">Place order</Link>
      </div>
    </div>
  );
}

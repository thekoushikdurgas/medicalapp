"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { PRODUCTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Medicine catalogue" subtitle="RS-02" actions={<Link href="/dashboard/catalogue/search" className="font-label text-label-md text-light-primary">Search</Link>}>
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const [search, setSearch] = useState("");
  const { data, loading, error, refetch } = useQuery(PRODUCTS_QUERY, {
    variables: { search: search.trim() || null, page: 1, perPage: 50 },
    fetchPolicy: "cache-and-network",
  });
  const rows = data?.products || [];
  return (
    <div className="space-y-space-4">
      <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Filter catalogue…" className="w-full max-w-md h-10 px-space-3 rounded border border-light-border-strong" />
      {loading ? <LoadingSkeleton /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !rows.length ? <EmptyState title="No medicines" /> : null}
      {rows.length ? (
        <DataTable
          columns={[
            { key: "name", label: "Medicine" },
            { key: "pack", label: "Pack" },
            { key: "mrp", label: "MRP", align: "right" },
            { key: "avail", label: "Availability" },
          ]}
          rows={rows.map((p: any) => ({
            name: <Link href={`/dashboard/catalogue/${p.id}`} className="text-light-primary">{p.name}</Link>,
            pack: p.packSize,
            mrp: p.mrp != null ? `₹${p.mrp}` : "—",
            avail: <StatusBadge label={p.availability} tone={p.availability === "IN_STOCK" ? "success" : "danger"} />,
          }))}
        />
      ) : null}
      <Link href="/dashboard/catalogue/categories" className="font-label text-label-md text-light-primary">Browse categories</Link>
    </div>
  );
}

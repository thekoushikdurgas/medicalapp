"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { PRODUCTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Search results" subtitle="RS-03">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const [q, setQ] = useState("dolo");
  const { data, loading, error, refetch } = useQuery(PRODUCTS_QUERY, {
    variables: { search: q.trim() || null, page: 1, perPage: 30 },
    fetchPolicy: "network-only",
  });
  const rows = data?.products || [];
  return (
    <div className="space-y-space-4 max-w-xl">
      <input value={q} onChange={(e) => setQ(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" placeholder="Search brand, salt, manufacturer" />
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !rows.length ? <EmptyState title="No matches" description="Try another brand or salt name." /> : null}
      <ul className="space-y-space-2">
        {rows.map((p: any) => (
          <li key={p.id}>
            <Link href={`/dashboard/catalogue/${p.id}`} className="text-light-primary">{p.name}</Link>
            <span className="block font-caption text-caption text-light-on-surface-muted">{p.composition || p.manufacturer} · {p.availability}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

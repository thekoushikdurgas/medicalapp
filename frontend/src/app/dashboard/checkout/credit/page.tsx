"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { MY_SHOPKEEPER_PROFILE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Credit availability" subtitle="RS-12">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(MY_SHOPKEEPER_PROFILE_QUERY, { fetchPolicy: "network-only" });
  const p = data?.myShopkeeperProfile;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  const available = Number(p?.creditLimit || 0) - Number(p?.outstandingBalance || 0);
  return (
    <div className="space-y-space-4 max-w-xl">
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-3 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Credit limit</dt><dd>₹{Number(p?.creditLimit || 0).toLocaleString("en-IN")}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Outstanding</dt><dd>₹{Number(p?.outstandingBalance || 0).toLocaleString("en-IN")}</dd></div>
        <div className="sm:col-span-2"><dt className="font-caption text-caption text-light-on-surface-muted">Available headroom</dt><dd className="font-headline text-headline-sm">₹{available.toLocaleString("en-IN")}</dd></div>
      </dl>
      <Link href="/dashboard/checkout/place" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline">Continue to place order</Link>
    </div>
  );
}

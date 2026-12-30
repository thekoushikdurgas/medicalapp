"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { MY_SHOPKEEPER_PROFILE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Outstanding balance" subtitle="RS-24">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(MY_SHOPKEEPER_PROFILE_QUERY, { fetchPolicy: "network-only" });
  const p = data?.myShopkeeperProfile;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  return (
    <div className="space-y-space-4 max-w-xl">
      <p className="font-headline text-headline-md">₹{Number(p?.outstandingBalance || 0).toLocaleString("en-IN")}</p>
      <p className="font-body text-body-md">Current outstanding for {p?.shopName}.</p>
      <Link href="/dashboard/my-account/ledger" className="font-label text-label-md text-light-primary">Open ledger</Link>
    </div>
  );
}

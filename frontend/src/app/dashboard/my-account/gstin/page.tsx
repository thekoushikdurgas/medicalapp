"use client";

import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { MY_SHOPKEEPER_PROFILE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="GSTIN details" subtitle="RS-30">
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
    <div className="max-w-xl space-y-space-3">
      <p className="font-body text-body-md">GSTIN</p>
      <p className="font-headline text-headline-sm">{p?.gstin || "Not on file"}</p>
      <p className="font-caption text-caption text-light-on-surface-muted">Registered shop: {p?.shopName}</p>
    </div>
  );
}

"use client";

import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { MY_SHOPKEEPER_PROFILE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Credit limit details" subtitle="RS-25">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(MY_SHOPKEEPER_PROFILE_QUERY, { fetchPolicy: "network-only" });
  const p = data?.myShopkeeperProfile;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  const headroom = Number(p?.creditLimit || 0) - Number(p?.outstandingBalance || 0);
  return (
    <dl className="max-w-xl bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-3 sm:grid-cols-2">
      <div><dt className="font-caption text-caption text-light-on-surface-muted">Credit limit</dt><dd>₹{Number(p?.creditLimit || 0).toLocaleString("en-IN")}</dd></div>
      <div><dt className="font-caption text-caption text-light-on-surface-muted">Outstanding</dt><dd>₹{Number(p?.outstandingBalance || 0).toLocaleString("en-IN")}</dd></div>
      <div className="sm:col-span-2"><dt className="font-caption text-caption text-light-on-surface-muted">Available</dt><dd>₹{headroom.toLocaleString("en-IN")}</dd></div>
      <div className="sm:col-span-2"><dt className="font-caption text-caption text-light-on-surface-muted">Verification</dt><dd>{p?.verificationStatus}</dd></div>
    </dl>
  );
}

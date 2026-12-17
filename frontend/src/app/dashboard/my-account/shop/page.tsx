"use client";

import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { MY_SHOPKEEPER_PROFILE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Shop profile" subtitle="RS-28">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(MY_SHOPKEEPER_PROFILE_QUERY, { fetchPolicy: "network-only" });
  const p = data?.myShopkeeperProfile;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  return (
    <dl className="max-w-xl bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-3 sm:grid-cols-2">
      <div><dt className="font-caption text-caption text-light-on-surface-muted">Shop</dt><dd>{p?.shopName}</dd></div>
      <div><dt className="font-caption text-caption text-light-on-surface-muted">Owner</dt><dd>{p?.ownerName}</dd></div>
      <div className="sm:col-span-2"><dt className="font-caption text-caption text-light-on-surface-muted">Address</dt><dd>{p?.shopAddress}</dd></div>
      <div><dt className="font-caption text-caption text-light-on-surface-muted">Area</dt><dd>{p?.area || "—"}</dd></div>
      <div><dt className="font-caption text-caption text-light-on-surface-muted">Phone</dt><dd>{p?.phone || "—"}</dd></div>
      <div><dt className="font-caption text-caption text-light-on-surface-muted">Status</dt><dd><StatusBadge status={p?.verificationStatus || "—"} /></dd></div>
    </dl>
  );
}

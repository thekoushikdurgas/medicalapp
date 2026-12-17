"use client";

import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { CHEMIST_STATEMENT_REPORT_QUERY, MY_SHOPKEEPER_PROFILE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Account statement" subtitle="RS-27">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const profile = useQuery(MY_SHOPKEEPER_PROFILE_QUERY, { fetchPolicy: "network-only" });
  const pid = profile.data?.myShopkeeperProfile?.id;
  const statement = useQuery(CHEMIST_STATEMENT_REPORT_QUERY, {
    variables: { shopkeeperProfileId: pid },
    skip: !pid,
    fetchPolicy: "network-only",
  });
  if (profile.loading || statement.loading) return <LoadingSkeleton rows={4} />;
  if (profile.error || statement.error) {
    return <ErrorPanel message={(profile.error || statement.error)!.message} onRetry={() => { profile.refetch(); statement.refetch(); }} />;
  }
  const report = statement.data?.chemistStatementReport;
  return (
    <div className="max-w-2xl space-y-space-3">
      <p className="font-body text-body-md">{profile.data?.myShopkeeperProfile?.shopName}</p>
      <pre className="font-mono text-mono-sm whitespace-pre-wrap bg-light-surface-card border border-light-border rounded-lg p-space-4 overflow-auto">
        {JSON.stringify(report, null, 2)}
      </pre>
    </div>
  );
}

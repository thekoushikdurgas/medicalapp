"use client";

import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { CHEMIST_STATEMENT_REPORT_QUERY, MY_SHOPKEEPER_PROFILE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Ledger" subtitle="RS-26">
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
  if (profile.error) return <ErrorPanel message={profile.error.message} onRetry={() => profile.refetch()} />;
  if (statement.error) return <ErrorPanel message={statement.error.message} onRetry={() => statement.refetch()} />;
  const report = statement.data?.chemistStatementReport;
  const rows = report?.rows || [];
  return (
    <div className="space-y-space-4">
      <p className="font-body text-body-md">Running balance ₹{Number(report?.current_balance || report?.currentBalance || 0).toLocaleString("en-IN")}</p>
      {!rows.length ? <EmptyState title="No ledger rows" /> : (
        <DataTable
          columns={[
            { key: "type", label: "Type" },
            { key: "amount", label: "Amount", align: "right" },
            { key: "desc", label: "Description" },
          ]}
          rows={rows.map((r: any) => ({
            type: r.entry_type || r.entryType,
            amount: r.amount,
            desc: r.description || "—",
          }))}
        />
      )}
    </div>
  );
}

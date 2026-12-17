"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { CHEMIST_STATEMENT_REPORT_QUERY, SHOPKEEPERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminGate title="Retailer details" subtitle="SA-10">
      {() => <Detail />}
    </SuperAdminGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const list = useQuery(SHOPKEEPERS_QUERY, { variables: { limit: 100 }, fetchPolicy: "network-only" });
  const row = (list.data?.shopkeepers || []).find((r: any) => r.id === id);
  const statement = useQuery(CHEMIST_STATEMENT_REPORT_QUERY, {
    variables: { shopkeeperProfileId: id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  if (list.loading) return <LoadingSkeleton rows={4} />;
  if (list.error) return <ErrorPanel message={list.error.message} onRetry={() => list.refetch()} />;
  if (!row) {
    return (
      <p className="font-body text-body-md">
        Retailer not found. <Link href="/dashboard/super-admin/retailers">Back</Link>
      </p>
    );
  }
  const report = statement.data?.chemistStatementReport;
  return (
    <div className="space-y-space-6 max-w-3xl">
      <Link href="/dashboard/super-admin/retailers" className="font-label text-label-md text-light-primary">
        Back to directory
      </Link>
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2">
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Shop</dt>
          <dd className="font-body text-body-md">{row.shopName}</dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Owner</dt>
          <dd className="font-body text-body-md">{row.ownerName}</dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Status</dt>
          <dd><StatusBadge status={row.verificationStatus} /></dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">GSTIN</dt>
          <dd className="font-body text-body-md">{row.gstin || "—"}</dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Credit limit</dt>
          <dd className="font-body text-body-md">{row.creditLimit}</dd>
        </div>
        <div>
          <dt className="font-caption text-caption text-light-on-surface-muted">Outstanding</dt>
          <dd className="font-body text-body-md">{row.outstandingBalance}</dd>
        </div>
      </dl>
      {statement.loading ? <LoadingSkeleton rows={2} /> : null}
      {report ? (
        <p className="font-body text-body-md">
          Ledger balance (statement): <span className="font-mono">{String(report.current_balance)}</span>
        </p>
      ) : null}
    </div>
  );
}

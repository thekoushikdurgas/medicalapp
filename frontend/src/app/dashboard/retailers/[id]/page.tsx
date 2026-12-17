"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { CHEMIST_STATEMENT_REPORT_QUERY, SHOPKEEPER_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Retailer details" subtitle="OA-08">
      {() => <Detail />}
    </OpsAdminGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(SHOPKEEPER_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const statement = useQuery(CHEMIST_STATEMENT_REPORT_QUERY, {
    variables: { shopkeeperProfileId: id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const r = data?.shopkeeper;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!r) {
    return (
      <p className="font-body text-body-md">
        Retailer not found. <Link href="/dashboard/retailers">Back</Link>
      </p>
    );
  }
  const report = statement.data?.chemistStatementReport;
  return (
    <div className="space-y-space-6 max-w-3xl">
      <Link href="/dashboard/retailers" className="font-label text-label-md text-light-primary">Back to directory</Link>
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Shop</dt><dd className="font-body text-body-md">{r.shopName}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Owner</dt><dd className="font-body text-body-md">{r.ownerName}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Status</dt><dd><StatusBadge status={r.verificationStatus} /></dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Phone</dt><dd className="font-body text-body-md">{r.phone || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">GSTIN</dt><dd className="font-body text-body-md">{r.gstin || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Drug licence</dt><dd className="font-body text-body-md">{r.drugLicenseNo || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Credit</dt><dd className="font-body text-body-md">{r.creditLimit}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Outstanding</dt><dd className="font-body text-body-md">{r.outstandingBalance}</dd></div>
      </dl>
      {report ? (
        <p className="font-body text-body-md">Statement balance: <span className="font-mono">{String(report.current_balance)}</span></p>
      ) : null}
      <div className="flex flex-wrap gap-space-3">
        <Link href="/dashboard/credit-limits" className="font-label text-label-md text-light-primary">Credit limits</Link>
        <Link href="/dashboard/retailer-verification" className="font-label text-label-md text-light-primary">Verification</Link>
      </div>
    </div>
  );
}

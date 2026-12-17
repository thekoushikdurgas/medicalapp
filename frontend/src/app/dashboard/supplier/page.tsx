"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { SUPPLIERS_QUERY } from "@/lib/graphql-queries";

export default function SupplierDirectoryPage() {
  const { data, loading, error, refetch } = useQuery(SUPPLIERS_QUERY, {
    variables: { limit: 50 },
    fetchPolicy: "cache-and-network",
  });
  const rows = data?.suppliers ?? [];

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Supplier directory"
          subtitle="External stockists — offers are not sellable warehouse stock."
          actions={
            <Link href="/supplier" className="h-10 px-space-4 inline-flex items-center rounded border border-light-border no-underline text-light-on-surface">
              Supplier portal
            </Link>
          }
        >
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? <EmptyState title="No suppliers" description="Onboard suppliers before procurement." /> : null}
          {!loading && !error && rows.length ? (
            <DataTable
              columns={[
                { key: "code", label: "Code" },
                { key: "name", label: "Business" },
                { key: "status", label: "Status" },
                { key: "active", label: "Active" },
              ]}
              rows={rows.map((s: { id: string; code: string; businessName: string; verificationStatus: string; isActive: boolean }) => ({
                code: s.code,
                name: <Link href={`/dashboard/suppliers`} className="text-light-primary">{s.businessName}</Link>,
                status: <StatusBadge label={s.verificationStatus} tone={s.verificationStatus === "APPROVED" ? "success" : "warning"} />,
                active: s.isActive ? "Yes" : "No",
              }))}
            />
          ) : null}
        </AppShell>
      )}
    </AuthGuard>
  );
}

"use client";

import Link from "next/link";
import { DocumentNode, useQuery } from "@apollo/client";
import { ReactNode } from "react";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { AuthUser } from "@/lib/auth";

export function SuperAdminGate({
  title,
  subtitle,
  actions,
  rightRail,
  children,
}: {
  title: string;
  subtitle?: string;
  actions?: ReactNode;
  rightRail?: boolean | string | ReactNode;
  children: (user: AuthUser) => ReactNode;
}) {
  return (
    <AuthGuard>
      {(user) => (
        <AppShell user={user} title={title} subtitle={subtitle} actions={actions} rightRail={rightRail}>
          {user.role !== "SUPER_ADMIN" ? (
            <EmptyState
              title="Access denied"
              description="Super Admin role is required for this workspace."
              actionLabel="Open access denied"
              actionHref="/access-denied"
            />
          ) : (
            children(user)
          )}
        </AppShell>
      )}
    </AuthGuard>
  );
}

function QueryTableBody({
  document,
  variables,
  dataKey,
  columns,
  mapRow,
  emptyTitle,
  emptyDescription,
  extra,
}: {
  document: DocumentNode;
  variables?: Record<string, unknown>;
  dataKey: string;
  columns: { key: string; label: string; align?: "left" | "right" }[];
  mapRow: (row: any) => Record<string, ReactNode>;
  emptyTitle: string;
  emptyDescription: string;
  extra?: (data: any) => ReactNode;
}) {
  const { data, loading, error, refetch } = useQuery(document, {
    variables,
    fetchPolicy: "network-only",
  });
  const rows = (data?.[dataKey] as unknown[]) || [];
  return (
    <>
      {loading ? <LoadingSkeleton rows={5} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !error && extra ? extra(data) : null}
      {!loading && !error && rows.length === 0 ? (
        <EmptyState title={emptyTitle} description={emptyDescription} />
      ) : null}
      {!loading && !error && rows.length > 0 ? (
        <DataTable columns={columns} rows={rows.map(mapRow)} />
      ) : null}
    </>
  );
}

export function SuperAdminQueryTable({
  title,
  subtitle,
  screenId,
  document,
  variables,
  dataKey,
  columns,
  mapRow,
  emptyTitle = "No rows yet",
  emptyDescription = "Seed or create records to populate this Super Admin view.",
  actions,
  extra,
}: {
  title: string;
  subtitle?: string;
  screenId: string;
  document: DocumentNode;
  variables?: Record<string, unknown>;
  dataKey: string;
  columns: { key: string; label: string; align?: "left" | "right" }[];
  mapRow: (row: any) => Record<string, ReactNode>;
  emptyTitle?: string;
  emptyDescription?: string;
  actions?: ReactNode;
  extra?: (data: any) => ReactNode;
}) {
  return (
    <SuperAdminGate title={title} subtitle={`${screenId}${subtitle ? ` · ${subtitle}` : ""}`} actions={actions}>
      {() => (
        <QueryTableBody
          document={document}
          variables={variables}
          dataKey={dataKey}
          columns={columns}
          mapRow={mapRow}
          emptyTitle={emptyTitle}
          emptyDescription={emptyDescription}
          extra={extra}
        />
      )}
    </SuperAdminGate>
  );
}

function JsonReportBody({ document, dataKey }: { document: DocumentNode; dataKey: string }) {
  const { data, loading, error, refetch } = useQuery(document, { fetchPolicy: "network-only" });
  const report = data?.[dataKey];
  return (
    <>
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !error && !report ? (
        <EmptyState title="No report data" description="Post invoices or stock movements, then refresh." />
      ) : null}
      {!loading && !error && report ? (
        <div className="space-y-space-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-space-4">
            {Object.entries(report)
              .filter(([, v]) => v !== null && typeof v !== "object")
              .slice(0, 8)
              .map(([k, v]) => (
                <div key={k} className="bg-light-surface-card border border-light-border rounded-lg p-space-4">
                  <p className="font-caption text-caption text-light-on-surface-muted">{k}</p>
                  <p className="font-kpi text-kpi-value tabular-nums pt-space-1">{String(v)}</p>
                </div>
              ))}
          </div>
          {Array.isArray(report.rows) && report.rows.length > 0 ? (
            <DataTable
              columns={Object.keys(report.rows[0]).map((k) => ({ key: k, label: k }))}
              rows={report.rows.map((r: Record<string, unknown>) =>
                Object.fromEntries(Object.entries(r).map(([k, v]) => [k, String(v ?? "—")]))
              )}
            />
          ) : null}
        </div>
      ) : null}
    </>
  );
}

export function JsonReportPanel({
  title,
  subtitle,
  screenId,
  document,
  dataKey,
}: {
  title: string;
  subtitle?: string;
  screenId: string;
  document: DocumentNode;
  dataKey: string;
}) {
  return (
    <SuperAdminGate title={title} subtitle={`${screenId}${subtitle ? ` · ${subtitle}` : ""}`}>
      {() => <JsonReportBody document={document} dataKey={dataKey} />}
    </SuperAdminGate>
  );
}

export function SaNav({ items }: { items: { href: string; label: string }[] }) {
  return (
    <div className="flex flex-wrap gap-space-2">
      {items.map((item) => (
        <Link
          key={item.href}
          href={item.href}
          className="h-9 px-space-3 inline-flex items-center rounded border border-light-border-strong font-label text-label-md no-underline"
        >
          {item.label}
        </Link>
      ))}
    </div>
  );
}

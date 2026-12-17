"use client";

import { DocumentNode, useQuery } from "@apollo/client";
import { ReactNode } from "react";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { AuthUser } from "@/lib/auth";

const CHEMIST_ROLES = ["SHOPKEEPER"];

export function ChemistGate({
  title,
  subtitle,
  actions,
  children,
}: {
  title: string;
  subtitle?: string;
  actions?: ReactNode;
  children: (user: AuthUser) => ReactNode;
}) {
  return (
    <AuthGuard allowedRoles={CHEMIST_ROLES}>
      {(user) => (
        <AppShell user={user} title={title} subtitle={subtitle} actions={actions}>
          {children(user)}
        </AppShell>
      )}
    </AuthGuard>
  );
}

export function ChemistQueryTable(props: {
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
  filterRows?: (rows: any[]) => any[];
  actions?: ReactNode;
}) {
  return (
    <ChemistGate
      title={props.title}
      subtitle={`${props.screenId}${props.subtitle ? ` · ${props.subtitle}` : ""}`}
      actions={props.actions}
    >
      {() => <TableBody {...props} />}
    </ChemistGate>
  );
}

function TableBody(props: {
  document: DocumentNode;
  variables?: Record<string, unknown>;
  dataKey: string;
  columns: { key: string; label: string; align?: "left" | "right" }[];
  mapRow: (row: any) => Record<string, ReactNode>;
  emptyTitle?: string;
  emptyDescription?: string;
  filterRows?: (rows: any[]) => any[];
}) {
  const { data, loading, error, refetch } = useQuery(props.document, {
    variables: props.variables,
    fetchPolicy: "network-only",
  });
  let rows = (data?.[props.dataKey] as unknown[]) || [];
  if (props.filterRows) rows = props.filterRows(rows as any[]);
  return (
    <>
      {loading ? <LoadingSkeleton rows={5} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !error && rows.length === 0 ? (
        <EmptyState
          title={props.emptyTitle || "No rows yet"}
          description={props.emptyDescription || "Records appear after orders or payments post."}
        />
      ) : null}
      {!loading && !error && rows.length > 0 ? (
        <DataTable columns={props.columns} rows={rows.map(props.mapRow)} />
      ) : null}
    </>
  );
}

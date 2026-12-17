"use client";

import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { AuthUser } from "@/lib/auth";
import { ACTIVITY_TIMELINE_QUERY } from "@/lib/graphql-queries";

export default function ActivityTimelinePage() {
  return (
    <AuthGuard>
      {(user) => <Timeline user={user} />}
    </AuthGuard>
  );
}

function Timeline({ user }: { user: AuthUser }) {
  const { data, loading, error, refetch } = useQuery(ACTIVITY_TIMELINE_QUERY, {
    variables: { limit: 50 },
    fetchPolicy: "network-only",
  });
  const rows = data?.activityTimeline ?? [];

  return (
    <AppShell user={user} title="Activity timeline" subtitle="COM-03 · Audit events visible to your role">
      {loading ? <LoadingSkeleton rows={6} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !error && rows.length === 0 ? (
        <EmptyState title="No activity yet" description="Sensitive actions will appear here with actor and timestamp context." />
      ) : null}
      {!loading && !error && rows.length > 0 ? (
        <DataTable
          columns={[
            { key: "when", label: "When" },
            { key: "action", label: "Action" },
            { key: "entity", label: "Entity" },
            { key: "role", label: "Actor role" },
            { key: "reason", label: "Reason" },
          ]}
          rows={rows.map((e: { id: string; occurredAt: string; action: string; entityType: string; entityId?: string; actorRole?: string; reason?: string }) => ({
            when: e.occurredAt ? new Date(e.occurredAt).toLocaleString() : "—",
            action: e.action,
            entity: `${e.entityType}${e.entityId ? ` · ${e.entityId}` : ""}`,
            role: e.actorRole || "—",
            reason: e.reason || "—",
          }))}
        />
      ) : null}
    </AppShell>
  );
}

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
import { AuthUser } from "@/lib/auth";
import { MY_NOTIFICATIONS_QUERY } from "@/lib/graphql-queries";

export default function NotificationsInboxPage() {
  return (
    <AuthGuard>
      {(user) => <Inbox user={user} />}
    </AuthGuard>
  );
}

function Inbox({ user }: { user: AuthUser }) {
  const { data, loading, error, refetch } = useQuery(MY_NOTIFICATIONS_QUERY, {
    fetchPolicy: "network-only",
  });
  const rows = data?.myNotifications ?? [];

  return (
    <AppShell user={user} title="Notifications" subtitle="COM-01 · In-app inbox for your account">
      {loading ? <LoadingSkeleton rows={5} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !error && rows.length === 0 ? (
        <EmptyState title="No notifications" description="Order, inventory, and account alerts will appear here." />
      ) : null}
      {!loading && !error && rows.length > 0 ? (
        <DataTable
          columns={[
            { key: "title", label: "Title" },
            { key: "category", label: "Category" },
            { key: "status", label: "Status" },
            { key: "when", label: "Created" },
          ]}
          rows={rows.map((n: { id: string; title: string; category: string; isRead: boolean; createdAt?: string }) => ({
            title: <Link href={`/dashboard/notifications/${n.id}`} className="text-light-primary">{n.title}</Link>,
            category: n.category || "—",
            status: <StatusBadge status={n.isRead ? "READ" : "UNREAD"} />,
            when: n.createdAt ? new Date(n.createdAt).toLocaleString() : "—",
          }))}
        />
      ) : null}
    </AppShell>
  );
}

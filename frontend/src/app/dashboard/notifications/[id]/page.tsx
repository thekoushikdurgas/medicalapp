"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { AuthUser } from "@/lib/auth";
import { MARK_NOTIFICATION_READ_MUTATION, NOTIFICATION_QUERY } from "@/lib/graphql-queries";

export default function NotificationDetailPage() {
  return (
    <AuthGuard>
      {(user) => <Detail user={user} />}
    </AuthGuard>
  );
}

function Detail({ user }: { user: AuthUser }) {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(NOTIFICATION_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const [markRead] = useMutation(MARK_NOTIFICATION_READ_MUTATION);
  const n = data?.notification;

  useEffect(() => {
    if (n && !n.isRead) {
      markRead({ variables: { notificationId: n.id } }).then(() => refetch()).catch(() => undefined);
    }
  }, [n, markRead, refetch]);

  return (
    <AppShell
      user={user}
      title="Notification"
      subtitle="COM-02 · Detail"
      actions={
        <Link href="/dashboard/notifications" className="font-label text-label-md text-light-primary no-underline">
          Back to inbox
        </Link>
      }
    >
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !error && n ? (
        <article className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-4 max-w-3xl">
          <div className="flex flex-wrap items-center gap-space-3">
            <StatusBadge status={n.isRead ? "READ" : "UNREAD"} />
            <span className="font-caption text-caption text-light-on-surface-muted">{n.category}</span>
            {n.createdAt ? (
              <span className="font-caption text-caption text-light-on-surface-muted">
                {new Date(n.createdAt).toLocaleString()}
              </span>
            ) : null}
          </div>
          <h2 className="font-headline text-headline-sm">{n.title}</h2>
          <p className="font-body text-body-md text-light-on-surface-secondary whitespace-pre-wrap">{n.message}</p>
        </article>
      ) : null}
    </AppShell>
  );
}

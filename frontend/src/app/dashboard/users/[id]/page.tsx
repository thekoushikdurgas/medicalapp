"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { USER_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminGate title="Staff details" subtitle="SA-12">
      {() => <Detail />}
    </SuperAdminGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(USER_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const u = data?.user;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!u) return <p className="font-body text-body-md">User not found.</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <Link href="/dashboard/users" className="font-label text-label-md text-light-primary">Back to staff</Link>
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Name</dt><dd className="font-body text-body-md">{u.fullName}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Role</dt><dd className="font-body text-body-md">{u.role}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Email</dt><dd className="font-body text-body-md">{u.email || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Phone</dt><dd className="font-body text-body-md">{u.phone || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Status</dt><dd><StatusBadge status={u.isActive ? "ACTIVE" : "INACTIVE"} /></dd></div>
      </dl>
      <Link href="/dashboard/users/roles" className="font-label text-label-md text-light-primary">Manage roles</Link>
    </div>
  );
}

"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { USERS_QUERY } from "@/lib/graphql-queries";

export default function StaffPage() {
  const [search, setSearch] = useState("");
  const { data, loading, error, refetch } = useQuery(USERS_QUERY, {
    variables: { search: search.trim() || null, limit: 50 },
    fetchPolicy: "cache-and-network",
  });
  const rows = data?.users ?? [];

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Staff directory"
          subtitle="Internal users (Admin cannot list Super Admin)."
          actions={
            <div className="flex gap-space-2">
              <input
                type="search"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search by name, staff ID, or phone..."
                className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card"
              />
              <Link href="/dashboard/staff/create" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline">
                Add staff
              </Link>
            </div>
          }
        >
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? <EmptyState title="No staff users" /> : null}
          {!loading && !error && rows.length ? (
            <DataTable
              columns={[
                { key: "name", label: "Name" },
                { key: "role", label: "Role" },
                { key: "contact", label: "Contact" },
                { key: "active", label: "Status" },
              ]}
              rows={rows.map((s: { id: string; fullName: string; role: string; email?: string; phone?: string; isActive: boolean }) => ({
                name: <Link href={`/dashboard/staff/${s.id}`} className="text-light-primary">{s.fullName}</Link>,
                role: s.role,
                contact: s.phone || s.email || "—",
                active: <StatusBadge label={s.isActive ? "Active" : "Inactive"} tone={s.isActive ? "success" : "danger"} />,
              }))}
            />
          ) : null}
        </AppShell>
      )}
    </AuthGuard>
  );
}

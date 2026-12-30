"use client";

import { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { SideDrawer } from "@/components/ui/SideDrawer";
import { StatusBadge } from "@/components/ui/StatusBadge";
import {
  ACTIVITY_TIMELINE_QUERY,
  TRIGGER_USER_PASSWORD_RESET_MUTATION,
  UPDATE_USER_ROLE_MUTATION,
  USERS_QUERY,
} from "@/lib/graphql-queries";

type StaffUser = {
  id: string;
  fullName: string;
  email?: string;
  phone?: string;
  role: string;
  isActive: boolean;
};

const ROLES = ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER"];

export default function UsersPage() {
  const [roleFilter, setRoleFilter] = useState("ALL");
  const [selected, setSelected] = useState<StaffUser | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  const users = useQuery(USERS_QUERY, {
    variables: { role: roleFilter === "ALL" ? null : roleFilter, limit: 50 },
    fetchPolicy: "cache-and-network",
  });
  const activity = useQuery(ACTIVITY_TIMELINE_QUERY, {
    variables: { limit: 20 },
    skip: !selected,
    fetchPolicy: "network-only",
  });
  const [updateRole, roleState] = useMutation(UPDATE_USER_ROLE_MUTATION);
  const [triggerReset, resetState] = useMutation(TRIGGER_USER_PASSWORD_RESET_MUTATION);

  const rows: StaffUser[] = users.data?.users ?? [];

  async function onRoleChange(role: string) {
    if (!selected) return;
    setMsg(null);
    const res = await updateRole({ variables: { userId: selected.id, role } });
    const payload = res.data?.updateUserRole;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    setMsg(`Role updated to ${payload?.role}`);
    setSelected(payload ? { ...selected, role: payload.role } : selected);
    users.refetch();
  }

  async function onReset() {
    if (!selected) return;
    setMsg(null);
    const identifier = selected.email || selected.phone;
    if (!identifier) {
      setMsg("User has no email or phone for password reset.");
      return;
    }
    const res = await triggerReset({ variables: { identifier } });
    const payload = res.data?.triggerUserPasswordReset;
    setMsg(payload?.message || payload?.code || "Reset requested");
  }

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Staff directory"
          subtitle="Internal users from live RBAC directory."
          actions={
            <div className="flex gap-space-2">
              <select
                aria-label="Filter by role"
                value={roleFilter}
                onChange={(e) => setRoleFilter(e.target.value)}
                className="h-10 px-space-3 rounded border border-light-border-strong"
              >
                <option value="ALL">All roles</option>
                {ROLES.map((r) => (
                  <option key={r} value={r}>
                    {r}
                  </option>
                ))}
              </select>
              <Link
                href="/dashboard/users/create"
                className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline font-label text-label-md"
              >
                Create user
              </Link>
            </div>
          }
        >
          {users.loading ? <LoadingSkeleton /> : null}
          {users.error ? <ErrorPanel message={users.error.message} onRetry={() => users.refetch()} /> : null}
          {!users.loading && !users.error && !rows.length ? <EmptyState title="No users" /> : null}
          {!users.loading && !users.error && rows.length ? (
            <DataTable
              columns={[
                { key: "name", label: "Name" },
                { key: "role", label: "Role" },
                { key: "email", label: "Email" },
                { key: "status", label: "Status" },
                { key: "actions", label: "" },
              ]}
              rows={rows.map((u) => ({
                name: (
                  <Link href={`/dashboard/users/${u.id}`} className="text-light-primary">
                    {u.fullName}
                  </Link>
                ),
                role: u.role,
                email: u.email || "—",
                status: <StatusBadge status={u.isActive ? "ACTIVE" : "INACTIVE"} />,
                actions: (
                  <button type="button" className="font-label text-label-md text-light-primary" onClick={() => { setSelected(u); setMsg(null); }}>
                    Manage
                  </button>
                ),
              }))}
            />
          ) : null}

          <SideDrawer open={!!selected} onClose={() => setSelected(null)} title={selected?.fullName || "User"}>
            {selected ? (
              <div className="space-y-space-4">
                <p className="font-body text-body-md">
                  {selected.email || selected.phone || "No contact"} · {selected.role}
                </p>
                {["SUPER_ADMIN", "ADMIN"].includes(String(user.role)) ? (
                  <>
                    <label className="block space-y-space-1 font-label text-label-md">
                      Assign role
                      <select
                        value={selected.role}
                        disabled={roleState.loading}
                        onChange={(e) => onRoleChange(e.target.value)}
                        className="w-full h-10 px-space-3 rounded border border-light-border-strong"
                      >
                        {ROLES.map((r) => (
                          <option key={r} value={r}>
                            {r}
                          </option>
                        ))}
                      </select>
                    </label>
                    <button
                      type="button"
                      disabled={resetState.loading}
                      onClick={onReset}
                      className="h-10 px-space-4 rounded border border-light-border-strong font-label text-label-md"
                    >
                      {resetState.loading ? "Sending…" : "Trigger password reset"}
                    </button>
                  </>
                ) : null}
                {msg ? <p className="font-label text-label-md">{msg}</p> : null}
                <div>
                  <h3 className="font-headline text-headline-sm">Recent activity</h3>
                  {activity.loading ? <LoadingSkeleton rows={2} /> : null}
                  {!activity.loading && !(activity.data?.activityTimeline || []).length ? (
                    <EmptyState title="No activity events" />
                  ) : (
                    <ul className="space-y-space-2 font-caption text-caption">
                      {(activity.data?.activityTimeline || []).slice(0, 8).map(
                        (ev: { id: string; action: string; occurredAt: string }) => (
                          <li key={ev.id} className="border-b border-light-border pb-space-1">
                            {ev.action} · {ev.occurredAt}
                          </li>
                        ),
                      )}
                    </ul>
                  )}
                </div>
              </div>
            ) : null}
          </SideDrawer>
        </AppShell>
      )}
    </AuthGuard>
  );
}

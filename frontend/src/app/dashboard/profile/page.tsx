"use client";

import Link from "next/link";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { getRoleLabel } from "@/lib/auth";

export default function ProfilePage() {
  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Profile"
          subtitle={user.role === "DELIVERY" ? "DB-21 · Delivery profile" : "ACC-01 · Account identity from the live session"}
          actions={
            <Link href="/dashboard/profile/edit" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline font-label text-label-md">
              Edit profile
            </Link>
          }
        >
          <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2 max-w-3xl">
            <div>
              <dt className="font-caption text-caption text-light-on-surface-muted">Full name</dt>
              <dd className="font-body text-body-md">{user.fullName}</dd>
            </div>
            <div>
              <dt className="font-caption text-caption text-light-on-surface-muted">Role</dt>
              <dd className="font-body text-body-md">{getRoleLabel(String(user.role))}</dd>
            </div>
            <div>
              <dt className="font-caption text-caption text-light-on-surface-muted">Email</dt>
              <dd className="font-body text-body-md">{user.email || "—"}</dd>
            </div>
            <div>
              <dt className="font-caption text-caption text-light-on-surface-muted">Phone</dt>
              <dd className="font-body text-body-md">{user.phone || "—"}</dd>
            </div>
            <div>
              <dt className="font-caption text-caption text-light-on-surface-muted">Status</dt>
              <dd className="font-body text-body-md">{user.isActive ? "Active" : "Inactive"}</dd>
            </div>
            <div>
              <dt className="font-caption text-caption text-light-on-surface-muted">User ID</dt>
              <dd className="font-mono text-mono-sm break-all">{user.id}</dd>
            </div>
          </dl>
          <div className="flex flex-wrap gap-space-3 mt-space-4">
            <Link href="/dashboard/profile/password" className="font-label text-label-md text-light-primary">
              Change password
            </Link>
            {user.role === "DELIVERY" ? (
              <Link href="/dashboard/deliveries/my-runs" className="font-label text-label-md text-light-primary">
                Delivery dashboard
              </Link>
            ) : null}
          </div>
        </AppShell>
      )}
    </AuthGuard>
  );
}

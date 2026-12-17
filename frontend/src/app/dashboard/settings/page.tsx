"use client";

import Link from "next/link";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";

const LINKS = [
  { href: "/dashboard/settings/language", title: "Language", body: "Choose English or Bangla display preference on this device." },
  { href: "/dashboard/settings/permissions", title: "Device permissions", body: "Review camera, location, and notification expectations for POD and alerts." },
  { href: "/dashboard/profile", title: "Profile", body: "View identity and change password." },
  { href: "/dashboard/notifications", title: "Notifications", body: "Open your in-app inbox." },
];

export default function AppSettingsPage() {
  return (
    <AuthGuard>
      {(user) => (
        <AppShell user={user} title="App settings" subtitle="ACC-04 · Preferences for this workspace">
          <div className="grid gap-space-4 sm:grid-cols-2 max-w-4xl">
            {LINKS.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="block p-space-5 rounded-lg border border-light-border bg-light-surface-card no-underline hover:border-brand-emerald"
              >
                <h2 className="font-title text-title-md text-light-on-surface">{item.title}</h2>
                <p className="font-body text-body-md text-light-on-surface-secondary mt-space-2">{item.body}</p>
              </Link>
            ))}
          </div>
        </AppShell>
      )}
    </AuthGuard>
  );
}

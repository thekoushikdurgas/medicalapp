"use client";

import { PublicPageShell } from "@/components/layout/PublicPageShell";

export default function AccessDeniedPage() {
  return (
    <PublicPageShell
      eyebrow="AUTH-10"
      title="Access denied"
      description="This workspace action is restricted by role-based access control. Ask an operations admin if you need a different role, or return to a screen your account is allowed to use."
      primaryHref="/dashboard"
      primaryLabel="Go to dashboard"
      secondaryHref="/logout"
      secondaryLabel="Switch account"
    />
  );
}

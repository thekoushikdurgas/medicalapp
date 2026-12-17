"use client";

import { useEffect } from "react";
import { PublicPageShell } from "@/components/layout/PublicPageShell";
import { clearAuthSession } from "@/lib/auth";

export default function SessionExpiredPage() {
  useEffect(() => {
    clearAuthSession();
  }, []);

  return (
    <PublicPageShell
      eyebrow="AUTH-09"
      title="Session expired"
      description="Your signed-in session ended for security. Sign in again to continue where you left off. Unsaved draft forms on this device were not submitted."
      primaryHref="/login"
      primaryLabel="Sign in again"
      secondaryHref="/"
      secondaryLabel="Home"
    />
  );
}

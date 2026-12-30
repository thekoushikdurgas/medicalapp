"use client";

import { PublicPageShell } from "@/components/layout/PublicPageShell";

export default function UpdateRequiredPage() {
  return (
    <PublicPageShell
      eyebrow="SYS-03"
      title="Update required"
      description="This client build is behind a required platform change. Refresh the browser to load the latest web app. Mobile installs must update from the store when a blocking version is published."
      primaryHref="/"
      primaryLabel="Reload landing"
      secondaryHref="/help"
      secondaryLabel="Help"
    />
  );
}

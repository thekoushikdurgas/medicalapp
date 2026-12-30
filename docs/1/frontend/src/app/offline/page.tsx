"use client";

import { PublicPageShell } from "@/components/layout/PublicPageShell";

export default function OfflinePage() {
  return (
    <PublicPageShell
      eyebrow="SYS-02"
      title="You appear offline"
      description="Pharmacy Fantasy needs a network connection to load catalogue, reserve FEFO stock, and post ledger entries. Check your connection, then retry."
      primaryHref="/maintenance"
      primaryLabel="Check API health"
      secondaryHref="/login"
      secondaryLabel="Retry sign in"
    />
  );
}

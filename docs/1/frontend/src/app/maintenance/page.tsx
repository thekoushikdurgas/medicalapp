"use client";

import { useEffect, useState } from "react";
import { PublicPageShell } from "@/components/layout/PublicPageShell";

const API_BASE = (process.env.NEXT_PUBLIC_GRAPHQL_URL || "http://127.0.0.1:8010/graphql").replace(/\/graphql$/, "");

export default function MaintenancePage() {
  const [health, setHealth] = useState<string>("Checking…");

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const res = await fetch(`${API_BASE}/health`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const body = await res.json();
        if (!cancelled) setHealth(typeof body?.status === "string" ? body.status : "ok");
      } catch {
        if (!cancelled) setHealth("unreachable");
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <PublicPageShell
      eyebrow="SYS-01"
      title="Maintenance"
      description="Scheduled or emergency maintenance may temporarily pause ordering, receiving, and ledger posting."
      primaryHref="/offline"
      primaryLabel="Offline help"
      secondaryHref="/"
      secondaryLabel="Home"
    >
      <p className="font-body text-body-md">
        API health: <span className="font-mono text-mono-sm">{health}</span>
      </p>
      <p className="font-body text-body-md text-light-on-surface-secondary">
        If health reports ok, the platform is available — return to the landing page or sign in.
      </p>
    </PublicPageShell>
  );
}

"use client";

import { useEffect, useState } from "react";
import { SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";

const API_BASE = (process.env.NEXT_PUBLIC_GRAPHQL_URL || "http://127.0.0.1:8010/graphql").replace(/\/graphql$/, "");

export default function Page() {
  return (
    <SuperAdminGate title="System health" subtitle="SA-25 · /health">
      {() => <Body />}
    </SuperAdminGate>
  );
}

function Body() {
  const [status, setStatus] = useState<string>("Checking…");
  const [raw, setRaw] = useState<string>("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/health`);
      const text = await res.text();
      setRaw(text);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      try {
        const json = JSON.parse(text);
        setStatus(String(json.status || json.ok || "ok"));
      } catch {
        setStatus(text.slice(0, 80));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Health check failed");
      setStatus("unreachable");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="space-y-space-4 max-w-2xl">
      {loading ? <LoadingSkeleton rows={2} /> : null}
      {error ? <ErrorPanel message={error} onRetry={load} /> : null}
      {!loading ? (
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-3">
          <p className="font-label text-label-md">API status: <span className="font-mono">{status}</span></p>
          <pre className="font-mono text-mono-sm whitespace-pre-wrap break-all text-light-on-surface-secondary">{raw}</pre>
          <button type="button" onClick={load} className="h-10 px-space-4 rounded border border-light-border-strong font-label text-label-md">Refresh</button>
        </div>
      ) : null}
    </div>
  );
}

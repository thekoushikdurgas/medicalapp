"use client";

import Link from "next/link";
import { PublicShell } from "../components/PublicShell";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  return (
    <PublicShell>
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <span className="pf-badge pf-badge--danger">PUB-24 · 500 SERVER ERROR</span>
        <h1 className="pf-state-panel__title" style={{ marginTop: "var(--space-3)" }}>
          Unexpected Application Error
        </h1>
        <p className="pf-state-panel__desc">
          An unexpected error interrupted this page. You can retry or return to the portal home.
        </p>
        <div className="pf-btn-group pf-btn-group--attached" style={{ marginTop: "var(--space-4)" }}>
          <button type="button" onClick={reset} className="pf-btn pf-btn--danger">Retry</button>
          <Link href="/" className="pf-btn pf-btn--secondary">Back to Home</Link>
        </div>
      </section>
    </PublicShell>
  );
}

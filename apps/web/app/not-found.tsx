import Link from "next/link";
import { PublicShell } from "../components/PublicShell";

export default function NotFoundPage() {
  return (
    <PublicShell>
      <section className="pf-state-panel pf-state-panel--centered">
        <span className="pf-badge pf-badge--warning">PUB-23 · 404 NOT FOUND</span>
        <h1 className="pf-state-panel__title" style={{ marginTop: "var(--space-3)" }}>
          Page Not Found
        </h1>
        <p className="pf-state-panel__desc">
          The page you requested could not be found in Pharmacy Fantasy.
        </p>
        <div className="pf-btn-group pf-btn-group--attached" style={{ marginTop: "var(--space-4)" }}>
          <Link href="/" className="pf-btn pf-btn--primary">Back to Home</Link>
          <Link href="/guest-hub" className="pf-btn pf-btn--secondary">Public Directory</Link>
        </div>
      </section>
    </PublicShell>
  );
}

"use client";

import Link from "next/link";
import { PublicPageShell } from "@/components/layout/PublicPageShell";

const TOPICS = [
  { title: "Chemist registration", body: "New shops register online; ops verifies licence and GST before ordering is enabled." },
  { title: "FEFO allocation", body: "Warehouse allocates earliest valid expiry batches. Expired and quarantined stock is never sellable." },
  { title: "Delivery POD", body: "Deliveries cannot complete without validated proof of delivery evidence." },
  { title: "Passwords & sessions", body: "Use Forgot Password for resets. Sessions expire for security; re-authenticate when prompted." },
];

export default function HelpCentrePage() {
  return (
    <PublicPageShell
      eyebrow="SUP-01"
      title="Help centre"
      description="Short answers for common wholesale workflows. For account-specific issues, open a support ticket."
      primaryHref="/contact"
      primaryLabel="Contact support"
      secondaryHref="/support/tickets"
      secondaryLabel="Support tickets"
    >
      <div className="space-y-space-4">
        {TOPICS.map((topic) => (
          <div key={topic.title} className="space-y-space-1">
            <h2 className="font-title text-title-md">{topic.title}</h2>
            <p className="font-body text-body-md text-light-on-surface-secondary">{topic.body}</p>
          </div>
        ))}
        <Link href="/privacy" className="font-label text-label-md text-light-primary">
          Privacy policy
        </Link>
      </div>
    </PublicPageShell>
  );
}

"use client";

import { PublicPageShell } from "@/components/layout/PublicPageShell";

export default function TermsPage() {
  return (
    <PublicPageShell
      eyebrow="LEG-02"
      title="Terms and conditions"
      description="Use of Pharmacy Fantasy is limited to authorised wholesale staff, approved chemists, delivery personnel, and linked supplier users."
      primaryHref="/privacy"
      primaryLabel="Privacy"
      secondaryHref="/register"
      secondaryLabel="Register"
    >
      <div className="space-y-space-3 font-body text-body-md text-light-on-surface-secondary">
        <p>Only approved chemists may place orders. Pending or rejected profiles cannot checkout.</p>
        <p>Supplier offers are not inventory. Sellable stock is limited to physically received and accepted batches that are not expired, damaged, recalled, or quarantined.</p>
        <p>Posted invoices and ledger entries are immutable; corrections use reversal or credit-note workflows.</p>
        <p>Delivery completion requires validated proof of delivery. Misuse of accounts may result in suspension.</p>
      </div>
    </PublicPageShell>
  );
}

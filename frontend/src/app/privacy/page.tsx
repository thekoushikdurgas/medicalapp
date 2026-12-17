"use client";

import { PublicPageShell } from "@/components/layout/PublicPageShell";

export default function PrivacyPolicyPage() {
  return (
    <PublicPageShell
      eyebrow="LEG-01"
      title="Privacy policy"
      description="Pharmacy Fantasy processes account, order, delivery, and ledger data required to operate B2B wholesale distribution."
      primaryHref="/terms"
      primaryLabel="Terms"
      secondaryHref="/"
      secondaryLabel="Home"
    >
      <div className="space-y-space-3 font-body text-body-md text-light-on-surface-secondary">
        <p>We collect identity and shop credentials needed for chemist verification, delivery POD, invoicing, and support.</p>
        <p>Exact stock costs and margin views are staff-only. Chemists receive availability and trade pricing appropriate to their role.</p>
        <p>Passwords are stored as scrypt hashes. Access tokens are short-lived; use logout to revoke the active session.</p>
        <p>Contact support to request correction of inaccurate profile data linked to your account.</p>
      </div>
    </PublicPageShell>
  );
}

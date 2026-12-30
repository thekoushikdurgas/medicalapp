"use client";

import { PublicPageShell } from "@/components/layout/PublicPageShell";

export default function AccountActivationPage() {
  return (
    <PublicPageShell
      eyebrow="AUTH-08"
      title="Account activation pending"
      description="Chemist registrations stay inactive for ordering until operations verifies drug licence, GSTIN, and serviceable area. You will receive an in-app notification when the profile is approved or rejected."
      primaryHref="/login"
      primaryLabel="Check again after approval"
      secondaryHref="/verify-account"
      secondaryLabel="Verify contact OTP"
    >
      <ul className="space-y-space-2 font-body text-body-md text-light-on-surface-secondary list-disc pl-space-5">
        <li>Only approved chemists may place orders.</li>
        <li>Pending profiles can sign in to view status but cannot checkout.</li>
        <li>Contact support if documents were already submitted offline.</li>
      </ul>
    </PublicPageShell>
  );
}

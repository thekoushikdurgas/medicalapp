"use client";

import Link from "next/link";

const PORTALS = [
  {
    title: "Operations & Warehouse",
    description: "Approve chemists, allocate FEFO stock, pick, pack, and dispatch.",
    href: "/login",
  },
  {
    title: "Retail Shopkeeper",
    description: "Browse catalogue, place orders within credit, track deliveries and ledger.",
    href: "/login",
  },
  {
    title: "Delivery Staff",
    description: "Confirm pickups, capture POD, and record Cash/UPI settlements.",
    href: "/login",
  },
  {
    title: "Supplier Partner",
    description: "Publish offers and respond to purchase orders from the supplier portal.",
    href: "/login",
  },
];

export default function OnboardingPortalsPage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-emerald-50 to-light-surface text-light-on-surface">
      <main className="max-w-3xl mx-auto px-space-4 sm:px-space-6 py-space-10 space-y-space-8">
        <div className="space-y-space-3">
          <p className="font-caption text-caption uppercase tracking-wider text-light-on-surface-muted">AUTH-02 · Onboarding</p>
          <h1 className="font-headline text-headline-lg">Choose how you work with Pharmacy Fantasy</h1>
          <p className="font-body text-body-md text-light-on-surface-secondary max-w-2xl">
            One platform for Durgapur wholesale distribution. Sign in with the credentials issued for your role, or register as a chemist for ops review.
          </p>
        </div>
        <div className="grid gap-space-4 sm:grid-cols-2">
          {PORTALS.map((portal) => (
            <Link
              key={portal.title}
              href={portal.href}
              className="block p-space-5 rounded-lg border border-light-border bg-light-surface-card no-underline hover:border-brand-emerald transition-colors"
            >
              <h2 className="font-title text-title-md text-light-on-surface">{portal.title}</h2>
              <p className="font-body text-body-md text-light-on-surface-secondary mt-space-2">{portal.description}</p>
            </Link>
          ))}
        </div>
        <div className="flex flex-wrap gap-space-3">
          <Link href="/register" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline font-label text-label-md">
            Register as chemist
          </Link>
          <Link href="/" className="h-10 px-space-4 inline-flex items-center rounded border border-light-border-strong no-underline font-label text-label-md">
            Back to landing
          </Link>
        </div>
      </main>
    </div>
  );
}

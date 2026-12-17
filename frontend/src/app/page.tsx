"use client";

import Link from "next/link";
import { useState } from "react";

const WORKFLOW_STEPS = [
  {
    title: "1. Chemist Order",
    description:
      "Retailers browse permitted trade rates, schemes, and availability within approved credit limits.",
  },
  {
    title: "2. Warehouse Fulfilment",
    description:
      "Staff allocate earliest valid expiry batches (FEFO), verify picking by rack, and pack cartons.",
  },
  {
    title: "3. Delivery & POD",
    description:
      "Assigned couriers confirm pickup, capture shopkeeper signature/photo POD, and record Cash/UPI.",
  },
  {
    title: "4. GST Invoice & Ledger",
    description:
      "Statutory GST invoices, challans, credit notes, advances, and chemist ledgers stay reconciled.",
  },
];

const CAPABILITIES = [
  {
    title: "Trade Catalogue & Schemes",
    description:
      "Search by brand, composition, or HSN with clear trade rates, free-quantity schemes, and stock availability indicators.",
  },
  {
    title: "FEFO Stock & Expiry Control",
    description:
      "Batch-level traceability with 30/60/90-day expiry alerts and automatic exclusion of expired stock from dispatch.",
  },
  {
    title: "GST Billing & Challans",
    description:
      "Statutory GST invoices with batch, expiry, HSN, SGST/CGST breakdowns, plus separate challan returns and credit notes.",
  },
  {
    title: "Delivery Tracking & POD",
    description:
      "Assign packed runs, track stops from pickup to delivery, capture digital signatures, and log failed attempts with reasons.",
  },
  {
    title: "Account Ledger & Credit",
    description:
      "Track approved credit limits, advance payments, invoice debits, and running chemist balances in real time.",
  },
];

const ROLE_PORTALS = [
  {
    title: "Retail Shopkeeper",
    description: "Browse catalogue, place orders, track deliveries & ledger.",
  },
  {
    title: "Delivery Boy",
    description: "Assigned runs, pickup verification, POD & collections.",
  },
  {
    title: "Warehouse Staff",
    description: "Inward stock, FEFO allocation, picking, packing & billing.",
  },
  {
    title: "Operations Admin",
    description: "Chemist KYC, credit limits, dispatch & daily oversight.",
  },
  {
    title: "Super Admin",
    description: "Global governance, RBAC permissions, audit & finance.",
  },
];

export default function HomePage() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div id="top" className="min-h-screen flex flex-col bg-light-surface text-light-on-surface">
      {/* Public Header */}
      <header className="bg-light-surface-card border-b border-light-border sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-space-4 sm:px-space-6 lg:px-space-8 h-16 flex items-center justify-between gap-space-4">
          <Link href="/" className="flex items-center gap-space-3 no-underline hover:no-underline">
            <div className="w-9 h-9 rounded bg-light-primary text-light-on-primary flex items-center justify-center font-bold text-sm">
              PF
            </div>
            <div className="leading-tight">
              <span className="font-title text-title-md block text-light-on-surface">
                Pharmacy Fantasy
              </span>
              <span className="font-caption text-caption text-light-on-surface-muted">
                West Bengal B2B Wholesale
              </span>
            </div>
          </Link>

          <nav
            aria-label="Public navigation"
            className="hidden md:flex items-center gap-space-6 font-label text-label-md text-light-on-surface-secondary"
          >
            <a href="#workflow" className="hover:text-light-on-surface">
              Workflow
            </a>
            <a href="#features" className="hover:text-light-on-surface">
              Capabilities
            </a>
            <a href="#portals" className="hover:text-light-on-surface">
              Role Portals
            </a>
            <a href="#contact" className="hover:text-light-on-surface">
              Contact
            </a>
          </nav>

          <div className="hidden md:flex items-center gap-space-3">
            <Link
              href="/login"
              className="inline-flex items-center justify-center h-10 px-space-4 rounded border border-light-border-strong font-label text-label-md text-light-on-surface hover:bg-light-surface no-underline hover:no-underline"
            >
              Sign In
            </Link>
            <Link
              href="/register"
              className="inline-flex items-center justify-center h-10 px-space-4 rounded bg-light-primary text-light-on-primary hover:bg-brand-emerald-hover font-label text-label-lg no-underline hover:no-underline"
            >
              Register Chemist / Rider
            </Link>
          </div>

          <button
            type="button"
            onClick={() => setMobileMenuOpen((prev) => !prev)}
            aria-label="Toggle menu"
            className="md:hidden inline-flex items-center justify-center w-10 h-10 rounded border border-light-border text-light-on-surface"
          >
            {mobileMenuOpen ? "✕" : "☰"}
          </button>
        </div>

        {mobileMenuOpen ? (
          <div className="md:hidden border-t border-light-border bg-light-surface-card px-space-4 py-space-4 space-y-space-3">
            <a href="#workflow" className="block font-label text-label-md py-space-1 text-light-on-surface">
              Workflow
            </a>
            <a href="#features" className="block font-label text-label-md py-space-1 text-light-on-surface">
              Capabilities
            </a>
            <a href="#portals" className="block font-label text-label-md py-space-1 text-light-on-surface">
              Role Portals
            </a>
            <div className="flex flex-col gap-space-2 pt-space-2 border-t border-light-border">
              <Link
                href="/login"
                className="inline-flex items-center justify-center h-10 rounded border border-light-border-strong font-label text-label-md text-light-on-surface no-underline"
              >
                Sign In
              </Link>
              <Link
                href="/register"
                className="inline-flex items-center justify-center h-10 rounded bg-light-primary text-light-on-primary font-label text-label-lg no-underline"
              >
                Register Chemist / Rider
              </Link>
            </div>
          </div>
        ) : null}
      </header>

      <main className="flex-1">
        {/* Hero Section */}
        <section className="bg-light-surface-card border-b border-light-border py-space-12 px-space-4 sm:px-space-6 lg:px-space-8">
          <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-space-8 items-center">
            <div className="lg:col-span-7 space-y-space-5">
              <span className="inline-flex items-center gap-space-2 px-space-3 py-space-1 rounded-full bg-light-primary-container text-light-on-primary-container font-caption text-caption font-medium">
                B2B Pharmaceutical Supply Chain · West Bengal
              </span>
              <h1 className="font-display text-display-lg-mobile md:text-display-lg text-light-on-surface">
                Compliant pharmaceutical wholesale distribution from warehouse to retail chemist.
              </h1>
              <p className="font-body text-body-lg text-light-on-surface-secondary max-w-prose">
                Pharmacy Fantasy connects central warehouse operations, retail chemists, delivery
                personnel, and finance teams on one auditable platform—enforcing FEFO batch
                allocation, credit-checked ordering, GST invoicing, and proof of delivery.
              </p>
              <div className="flex flex-wrap items-center gap-space-3 pt-space-2">
                <Link
                  href="/login"
                  className="inline-flex items-center gap-space-2 h-11 px-space-5 rounded bg-light-primary text-light-on-primary hover:bg-brand-emerald-hover font-label text-label-lg no-underline hover:no-underline"
                >
                  <span>Sign In to Portal</span>
                  <span aria-hidden="true">→</span>
                </Link>
                <Link
                  href="/register"
                  className="inline-flex items-center gap-space-2 h-11 px-space-5 rounded border border-light-border-strong font-label text-label-lg text-light-on-surface hover:bg-light-surface no-underline hover:no-underline"
                >
                  <span>Register as Chemist or Delivery Staff</span>
                </Link>
              </div>
            </div>

            {/* Capability highlights — static product messaging only (no invented KPIs) */}
            <div className="lg:col-span-5 bg-light-surface border border-light-border rounded-lg p-space-6 space-y-space-4">
              <div className="flex items-center justify-between border-b border-light-border pb-space-3">
                <span className="font-title text-title-md">Built for compliant wholesale</span>
                <span className="font-caption text-caption text-light-on-surface-muted">Product capabilities</span>
              </div>
              <div className="grid grid-cols-2 gap-space-3">
                <div className="bg-light-surface-card border border-light-border rounded p-space-3">
                  <p className="font-caption text-caption text-light-on-surface-muted">Batch Traceability</p>
                  <p className="font-title text-title-md text-light-on-primary-container mt-space-1">FEFO allocation</p>
                </div>
                <div className="bg-light-surface-card border border-light-border rounded p-space-3">
                  <p className="font-caption text-caption text-light-on-surface-muted">GST &amp; Challans</p>
                  <p className="font-title text-title-md text-light-on-surface mt-space-1">CGST / SGST</p>
                </div>
                <div className="bg-light-surface-card border border-light-border rounded p-space-3">
                  <p className="font-caption text-caption text-light-on-surface-muted">Delivery Evidence</p>
                  <p className="font-title text-title-md text-light-on-surface mt-space-1">Signature + Photo</p>
                </div>
                <div className="bg-light-surface-card border border-light-border rounded p-space-3">
                  <p className="font-caption text-caption text-light-on-surface-muted">Role Workspaces</p>
                  <p className="font-title text-title-md text-light-on-surface mt-space-1">Five scoped roles</p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Workflow Explanation */}
        <section id="workflow" className="py-space-10 px-space-4 sm:px-space-6 lg:px-space-8 max-w-7xl mx-auto space-y-space-6">
          <div>
            <h2 className="font-headline text-headline-md">End-to-End Distribution Workflow</h2>
            <p className="font-body text-body-md text-light-on-surface-secondary mt-space-1">
              Every wholesale order is credit-checked, FEFO-allocated, verified, and financially reconciled.
            </p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-space-4">
            {WORKFLOW_STEPS.map((step) => (
              <div
                key={step.title}
                className="bg-light-surface-card border border-light-border rounded-lg p-space-5 space-y-space-2"
              >
                <h3 className="font-title text-title-md">{step.title}</h3>
                <p className="font-body text-body-md text-light-on-surface-secondary">{step.description}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Feature Cards (5 Core Modules) */}
        <section id="features" className="py-space-8 px-space-4 sm:px-space-6 lg:px-space-8 max-w-7xl mx-auto space-y-space-6">
          <h2 className="font-headline text-headline-md">Core Platform Capabilities</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-space-4">
            {CAPABILITIES.map((cap) => (
              <article
                key={cap.title}
                className="bg-light-surface-card border border-light-border rounded-lg p-space-5 space-y-space-2"
              >
                <h3 className="font-title text-title-md text-light-on-primary-container">{cap.title}</h3>
                <p className="font-body text-body-md text-light-on-surface-secondary">{cap.description}</p>
              </article>
            ))}
          </div>
        </section>

        {/* Role Portal Entry Points */}
        <section id="portals" className="py-space-8 px-space-4 sm:px-space-6 lg:px-space-8 max-w-7xl mx-auto space-y-space-6">
          <div>
            <h2 className="font-headline text-headline-md">Role Portal Entry Points</h2>
            <p className="font-body text-body-md text-light-on-surface-secondary mt-space-1">
              One unified platform with five server-enforced operational workspaces.
            </p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-space-4">
            {ROLE_PORTALS.map((portal) => (
              <Link
                key={portal.title}
                href="/login"
                className="bg-light-surface-card border border-light-border rounded-lg p-space-4 hover:border-brand-emerald space-y-space-2 block no-underline hover:no-underline"
              >
                <p className="font-title text-title-md text-light-on-surface">{portal.title}</p>
                <p className="font-caption text-caption text-light-on-surface-muted">{portal.description}</p>
                <span className="inline-flex items-center gap-space-1 font-label text-label-md text-light-on-primary-container">
                  Sign In →
                </span>
              </Link>
            ))}
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer id="contact" className="bg-light-surface-card border-t border-light-border py-space-6 px-space-4 sm:px-space-6 lg:px-space-8">
        <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-space-4 font-caption text-caption text-light-on-surface-muted">
          <span>Pharmacy Fantasy · B2B Pharmaceutical Distribution Platform (West Bengal)</span>
          <div className="flex items-center gap-space-4">
            <Link href="/login" className="hover:text-light-on-surface text-light-on-surface-muted">
              Portal Login
            </Link>
            <Link href="/register" className="hover:text-light-on-surface text-light-on-surface-muted">
              Register
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}

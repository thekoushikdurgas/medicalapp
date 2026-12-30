"use client";

import Link from "next/link";
import { ReactNode } from "react";

interface PublicPageShellProps {
  title: string;
  description?: string;
  children?: ReactNode;
  primaryHref?: string;
  primaryLabel?: string;
  secondaryHref?: string;
  secondaryLabel?: string;
  eyebrow?: string;
}

export function PublicPageShell({
  title,
  description,
  children,
  primaryHref,
  primaryLabel = "Sign in",
  secondaryHref,
  secondaryLabel = "Home",
  eyebrow = "Pharmacy Fantasy",
}: PublicPageShellProps) {
  const primary = primaryHref === undefined ? "/login" : primaryHref;
  const secondary = secondaryHref === undefined ? "/" : secondaryHref;
  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-b from-emerald-50 via-light-surface to-slate-100 text-light-on-surface">
      <header className="px-space-4 sm:px-space-6 pt-space-4">
        <div className="max-w-lg mx-auto flex items-center justify-between">
          <Link href="/" className="font-title text-title-md text-light-on-surface no-underline">
            Pharmacy Fantasy
          </Link>
          <Link href="/help" className="font-label text-label-md text-light-on-surface-secondary no-underline">
            Help
          </Link>
        </div>
      </header>
      <main className="flex-1 flex items-center px-space-4 sm:px-space-6 py-space-8">
        <div className="max-w-lg w-full mx-auto bg-light-surface-card border border-light-border rounded-lg p-space-6 sm:p-space-8 space-y-space-5 shadow-sm">
          <div className="space-y-space-2">
            <p className="font-caption text-caption uppercase tracking-wider text-light-on-surface-muted">{eyebrow}</p>
            <h1 className="font-headline text-headline-lg">{title}</h1>
            {description ? (
              <p className="font-body text-body-md text-light-on-surface-secondary">{description}</p>
            ) : null}
          </div>
          {children}
          <div className="flex flex-wrap gap-space-3 pt-space-2">
            {primary ? (
              <Link
                href={primary}
                className="inline-flex h-10 px-space-4 items-center rounded bg-light-primary text-light-on-primary no-underline font-label text-label-md"
              >
                {primaryLabel}
              </Link>
            ) : null}
            {secondary ? (
              <Link
                href={secondary}
                className="inline-flex h-10 px-space-4 items-center rounded border border-light-border-strong no-underline font-label text-label-md"
              >
                {secondaryLabel}
              </Link>
            ) : null}
          </div>
        </div>
      </main>
    </div>
  );
}

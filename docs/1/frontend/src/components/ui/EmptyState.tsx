"use client";

import Link from "next/link";

export function EmptyState({
  title,
  description,
  actionLabel,
  actionHref,
  blocked,
}: {
  title: string;
  description?: string;
  actionLabel?: string;
  actionHref?: string;
  blocked?: boolean;
}) {
  return (
    <div className="bg-light-surface-card border border-light-border rounded-lg p-space-8 text-center space-y-space-3">
      <h2 className="font-headline text-headline-sm text-light-on-surface">{title}</h2>
      {description ? (
        <p className="font-body text-body-md text-light-on-surface-secondary max-w-xl mx-auto">
          {description}
        </p>
      ) : null}
      {blocked ? (
        <StatusBlocked />
      ) : null}
      {actionLabel && actionHref ? (
        <Link
          href={actionHref}
          className="inline-flex h-10 px-space-4 items-center rounded bg-light-primary text-light-on-primary font-label text-label-md no-underline hover:no-underline hover:bg-brand-emerald-hover"
        >
          {actionLabel}
        </Link>
      ) : null}
    </div>
  );
}

function StatusBlocked() {
  return (
    <p className="font-caption text-caption text-warning">
      Blocked pending API, compliance, or business decision — no demo data is shown.
    </p>
  );
}

"use client";

import Link from "next/link";

export function StatCard({
  label,
  value,
  sub,
  href,
  onClick,
}: {
  label: string;
  value: string | number;
  sub?: string;
  href?: string;
  onClick?: () => void;
}) {
  const body = (
    <>
      <p className="font-label text-label-md uppercase tracking-wide text-light-on-surface-secondary">
        {label}
      </p>
      <p className="font-kpi text-kpi-value tabular-nums text-light-on-surface pt-space-1">{value}</p>
      {sub ? <p className="font-caption text-caption text-light-on-surface-muted pt-space-1">{sub}</p> : null}
    </>
  );

  const className =
    "bg-light-surface-card border border-light-border hover:border-light-primary rounded-lg p-space-5 block no-underline hover:no-underline border-t-[3px] border-t-light-primary";

  if (href) {
    return (
      <Link href={href} className={className}>
        {body}
      </Link>
    );
  }

  return (
    <button type="button" onClick={onClick} className={`${className} text-left w-full`}>
      {body}
    </button>
  );
}

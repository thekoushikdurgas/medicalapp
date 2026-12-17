"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { QuickAction } from "@/lib/quick-actions";
import { useShellOptional } from "@/components/layout/ShellContext";

interface RightQuickRailProps {
  actions: QuickAction[];
  title?: string;
  /** When true, show as mobile overlay sheet below lg. */
  mobileOpen?: boolean;
  onMobileClose?: () => void;
}

export function RightQuickRail({
  actions,
  title = "Quick actions",
  mobileOpen,
  onMobileClose,
}: RightQuickRailProps) {
  const pathname = usePathname();
  const shell = useShellOptional();
  const isMobileOpen = mobileOpen ?? shell?.mobileRailOpen ?? false;
  const closeMobile = onMobileClose ?? (() => shell?.setMobileRailOpen(false));

  if (!actions.length) return null;

  const list = (
    <nav aria-label={title} className="flex flex-col gap-space-1 p-space-3">
      <p className="px-space-2 pb-space-2 font-caption text-caption text-light-on-surface-muted uppercase tracking-wider">
        {title}
      </p>
      {actions.map((action) => {
        const active = pathname === action.href || pathname.startsWith(`${action.href}/`);
        return (
          <Link
            key={action.href}
            href={action.href}
            onClick={() => closeMobile()}
            aria-current={active ? "page" : undefined}
            className={`flex items-center justify-between gap-space-2 px-space-3 py-space-2 rounded no-underline hover:no-underline transition-colors ${active
                ? "bg-light-primary-container text-light-on-primary-container font-medium"
                : "text-light-on-surface-secondary hover:bg-light-surface hover:text-light-on-surface"
              }`}
          >
            <span className="font-label text-label-md">{action.label}</span>
            {action.hotkey ? (
              <kbd className="font-caption text-caption px-space-2 py-0.5 rounded border border-light-border text-light-on-surface-muted">
                {action.hotkey}
              </kbd>
            ) : null}
          </Link>
        );
      })}
    </nav>
  );

  return (
    <>
      {/* Desktop docked rail */}
      <aside
        aria-label={title}
        className="hidden lg:flex w-56 xl:w-64 shrink-0 flex-col border-l border-light-border bg-light-surface-card min-h-0 sticky top-16 self-start max-h-[calc(100vh-4rem)] overflow-y-auto"
      >
        {list}
      </aside>

      {/* Mobile / tablet sheet */}
      {isMobileOpen ? (
        <div className="lg:hidden fixed inset-0 z-40" role="dialog" aria-modal="true" aria-label={title}>
          <div
            className="absolute inset-0 bg-light-on-surface/40"
            onClick={() => closeMobile()}
            aria-hidden="true"
          />
          <aside className="absolute bottom-0 inset-x-0 max-h-[70vh] overflow-y-auto rounded-t-xl bg-light-surface-card border-t border-light-border shadow-lg">
            <div className="flex items-center justify-between px-space-4 py-space-3 border-b border-light-border">
              <p className="font-headline text-headline-sm">{title}</p>
              <button
                type="button"
                onClick={() => closeMobile()}
                aria-label="Close quick actions"
                className="inline-flex items-center justify-center w-8 h-8 rounded border border-light-border"
              >
                ✕
              </button>
            </div>
            {list}
          </aside>
        </div>
      ) : null}
    </>
  );
}

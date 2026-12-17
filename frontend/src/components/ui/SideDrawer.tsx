"use client";

import { useEffect } from "react";

export function SideDrawer({
  open,
  title,
  onClose,
  children,
}: {
  open: boolean;
  title: string;
  onClose: () => void;
  children: React.ReactNode;
}) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <button
        type="button"
        aria-label="Close drawer overlay"
        className="absolute inset-0 bg-light-on-surface/40 border-0"
        onClick={onClose}
      />
      <aside
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className="relative w-full max-w-lg h-full bg-light-surface-card border-l border-light-border shadow-lg p-space-6 overflow-y-auto"
      >
        <div className="flex items-center justify-between gap-space-3 mb-space-4">
          <h2 className="font-headline text-headline-sm text-light-on-surface">{title}</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close drawer"
            className="h-10 w-10 rounded border border-light-border font-label text-label-md"
          >
            ✕
          </button>
        </div>
        {children}
      </aside>
    </div>
  );
}

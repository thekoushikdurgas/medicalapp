"use client";

import { AuthUser, getRoleLabel } from "@/lib/auth";
import { useShellOptional } from "@/components/layout/ShellContext";
import { roleSupportsQuickRail } from "@/lib/quick-actions";

interface DashboardNavbarProps {
  user: AuthUser;
  showRailToggle?: boolean;
  mobileNavOpen?: boolean;
  mobileRailOpen?: boolean;
  onOpenMobileNav?: () => void;
  onToggleCollapsed?: () => void;
  onToggleMobileRail?: () => void;
}

export function DashboardNavbar({
  user,
  showRailToggle = false,
  mobileNavOpen = false,
  mobileRailOpen = false,
  onOpenMobileNav,
  onToggleCollapsed,
  onToggleMobileRail,
}: DashboardNavbarProps) {
  const shell = useShellOptional();
  const initials = user.fullName
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? "")
    .join("");

  const openNav = onOpenMobileNav ?? (() => shell?.setMobileNavOpen(true));
  const toggleCollapsed =
    onToggleCollapsed ?? (() => shell?.toggleSidebarCollapsed());
  const toggleRail =
    onToggleMobileRail ?? (() => shell?.setMobileRailOpen(!(shell?.mobileRailOpen ?? false)));

  const canShowRail =
    showRailToggle && roleSupportsQuickRail(String(user.role));

  return (
    <header className="sticky top-0 z-30 h-16 bg-light-surface-card border-b border-light-border px-space-4 lg:px-space-6 flex items-center justify-between gap-space-4">
      <div className="flex items-center gap-space-3 flex-1 max-w-xl">
        <button
          type="button"
          onClick={() => openNav()}
          aria-label="Open navigation menu"
          aria-expanded={mobileNavOpen}
          aria-controls="workspace-nav"
          className="md:hidden inline-flex items-center justify-center w-10 h-10 rounded border border-light-border text-light-on-surface"
        >
          ☰
        </button>
        <button
          type="button"
          onClick={() => toggleCollapsed()}
          aria-label="Toggle sidebar width"
          className="hidden md:inline-flex items-center justify-center w-10 h-10 rounded border border-light-border text-light-on-surface"
        >
          ⇤
        </button>
        <label className="relative flex-1">
          <span className="sr-only">Global search</span>
          <input
            type="search"
            placeholder="Search order #, chemist, challan or delivery run..."
            className="w-full h-10 px-space-4 rounded border border-light-border bg-light-surface font-body text-body-md focus:border-brand-emerald focus:outline-none"
          />
        </label>
      </div>

      <div className="flex items-center gap-space-2 sm:gap-space-3">
        {canShowRail ? (
          <button
            type="button"
            onClick={() => toggleRail()}
            aria-label="Toggle quick actions"
            aria-expanded={mobileRailOpen}
            className="lg:hidden inline-flex items-center justify-center h-10 px-space-3 rounded border border-light-border font-label text-label-md text-light-on-surface"
          >
            Actions
          </button>
        ) : null}
        <div className="flex items-center gap-space-2 pl-space-2 pr-space-3 py-space-1 rounded border border-light-border bg-light-surface-card">
          <div className="w-8 h-8 rounded-full bg-light-primary-container text-light-on-primary-container flex items-center justify-center font-label text-label-md">
            {initials || "PF"}
          </div>
          <div className="hidden lg:block text-left leading-tight">
            <p className="font-label text-label-md text-light-on-surface">{user.fullName}</p>
            <p className="font-caption text-caption text-light-on-surface-muted">
              {getRoleLabel(String(user.role))}
            </p>
          </div>
        </div>
      </div>
    </header>
  );
}

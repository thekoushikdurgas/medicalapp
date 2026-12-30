"use client";

import { useEffect, useMemo, useState, type ReactNode } from "react";
import { AuthUser } from "@/lib/auth";
import {
  MODULE_QUICK_ACTIONS,
  quickActionsForRole,
  roleSupportsQuickRail,
  type QuickAction,
} from "@/lib/quick-actions";
import { LeftNav } from "@/components/layout/LeftNav";
import { DashboardNavbar } from "@/components/layout/DashboardNavbar";
import { RightQuickRail } from "@/components/layout/RightQuickRail";
import { ShellProvider, useShellOptional } from "@/components/layout/ShellContext";

export interface AppShellProps {
  user: AuthUser;
  title: string;
  subtitle?: string;
  actions?: ReactNode;
  children: ReactNode;
  /**
   * Quick actions rail:
   * - true → role defaults
   * - QuickAction[] | ReactNode → custom
   * - string module key → MODULE_QUICK_ACTIONS
   * - false/undefined → hidden
   */
  rightRail?: boolean | string | QuickAction[] | ReactNode;
}

function resolveActions(
  user: AuthUser,
  rightRail: AppShellProps["rightRail"],
): { mode: "none" | "list" | "custom"; actions: QuickAction[]; custom?: ReactNode } {
  if (!rightRail) return { mode: "none", actions: [] };
  if (rightRail === true) {
    if (!roleSupportsQuickRail(String(user.role))) return { mode: "none", actions: [] };
    return { mode: "list", actions: quickActionsForRole(String(user.role)) };
  }
  if (typeof rightRail === "string") {
    if (!roleSupportsQuickRail(String(user.role))) return { mode: "none", actions: [] };
    return { mode: "list", actions: MODULE_QUICK_ACTIONS[rightRail] ?? [] };
  }
  if (Array.isArray(rightRail)) {
    return { mode: "list", actions: rightRail };
  }
  return { mode: "custom", actions: [], custom: rightRail };
}

function AppShellInner({ user, title, subtitle, actions, children, rightRail }: AppShellProps) {
  const shell = useShellOptional();
  const [localMobileNav, setLocalMobileNav] = useState(false);
  const [localCollapsed, setLocalCollapsed] = useState(false);
  const [localMobileRail, setLocalMobileRail] = useState(false);

  const mobileNavOpen = shell?.mobileNavOpen ?? localMobileNav;
  const setMobileNavOpen = shell?.setMobileNavOpen ?? setLocalMobileNav;
  const sidebarCollapsed = shell?.sidebarCollapsed ?? localCollapsed;
  const toggleCollapsed =
    shell?.toggleSidebarCollapsed ?? (() => setLocalCollapsed((v) => !v));
  const mobileRailOpen = shell?.mobileRailOpen ?? localMobileRail;
  const setMobileRailOpen = shell?.setMobileRailOpen ?? setLocalMobileRail;

  const resolved = useMemo(() => resolveActions(user, rightRail), [user, rightRail]);
  const showRail = resolved.mode !== "none" && (resolved.mode === "custom" || resolved.actions.length > 0);

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key !== "Escape") return;
      setMobileNavOpen(false);
      setMobileRailOpen(false);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [setMobileNavOpen, setMobileRailOpen]);

  function openMobileNav() {
    setMobileRailOpen(false);
    setMobileNavOpen(true);
  }

  function toggleMobileRail() {
    setMobileNavOpen(false);
    setMobileRailOpen(!mobileRailOpen);
  }

  return (
    <div className="min-h-screen flex bg-light-surface text-light-on-surface">
      <a href="#main-content" className="skip-link">
        Skip to content
      </a>

      {mobileNavOpen ? (
        <div
          onClick={() => setMobileNavOpen(false)}
          className="fixed inset-0 z-40 bg-light-on-surface/40 md:hidden"
          aria-hidden="true"
        />
      ) : null}

      <LeftNav
        user={user}
        mobileOpen={mobileNavOpen}
        onMobileClose={() => setMobileNavOpen(false)}
        collapsed={sidebarCollapsed}
      />

      <div className="flex-1 flex flex-col min-w-0">
        <DashboardNavbar
          user={user}
          showRailToggle={showRail}
          mobileNavOpen={mobileNavOpen}
          mobileRailOpen={mobileRailOpen}
          onOpenMobileNav={openMobileNav}
          onToggleCollapsed={toggleCollapsed}
          onToggleMobileRail={toggleMobileRail}
        />

        <div className="flex-1 flex min-w-0 min-h-0">
          <main id="main-content" tabIndex={-1} className="flex-1 min-w-0 p-space-4 sm:p-space-6 lg:p-space-8">
            <div className={`mx-auto space-y-space-6 ${showRail ? "max-w-6xl" : "max-w-7xl"}`}>
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-space-4 pb-space-4 border-b border-light-border">
                <div>
                  <h1 className="font-headline text-headline-lg text-light-on-surface">{title}</h1>
                  {subtitle ? (
                    <p className="font-body text-body-md text-light-on-surface-secondary mt-space-1">
                      {subtitle}
                    </p>
                  ) : null}
                </div>
                {actions ? <div className="flex flex-wrap items-center gap-space-3">{actions}</div> : null}
              </div>
              {children}
            </div>
          </main>

          {showRail && resolved.mode === "list" ? (
            <RightQuickRail
              actions={resolved.actions}
              mobileOpen={mobileRailOpen}
              onMobileClose={() => setMobileRailOpen(false)}
            />
          ) : null}
          {showRail && resolved.mode === "custom" ? (
            <aside
              aria-label="Contextual panel"
              className="hidden lg:flex w-56 xl:w-64 shrink-0 flex-col border-l border-light-border bg-light-surface-card sticky top-16 self-start max-h-[calc(100vh-4rem)] overflow-y-auto p-space-3"
            >
              {resolved.custom}
            </aside>
          ) : null}
        </div>
      </div>
    </div>
  );
}

export function AppShell(props: AppShellProps) {
  const existing = useShellOptional();
  if (existing) {
    return <AppShellInner {...props} />;
  }
  return (
    <ShellProvider>
      <AppShellInner {...props} />
    </ShellProvider>
  );
}

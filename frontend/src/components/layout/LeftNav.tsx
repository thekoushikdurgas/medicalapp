"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useApolloClient } from "@apollo/client";
import { AuthUser, clearAuthSession, getRoleLabel } from "@/lib/auth";
import { groupedNavForRole } from "@/lib/nav-items";
import { useShellOptional } from "@/components/layout/ShellContext";

interface LeftNavProps {
  user: AuthUser;
  mobileOpen?: boolean;
  onMobileClose?: () => void;
  collapsed?: boolean;
}

export function LeftNav({ user, mobileOpen, onMobileClose, collapsed }: LeftNavProps) {
  const pathname = usePathname();
  const router = useRouter();
  const client = useApolloClient();
  const shell = useShellOptional();

  const isOpen = mobileOpen ?? shell?.mobileNavOpen ?? false;
  const isCollapsed = collapsed ?? shell?.sidebarCollapsed ?? false;
  const closeMobile = onMobileClose ?? (() => shell?.setMobileNavOpen(false));

  const groups = groupedNavForRole(String(user.role));

  async function handleLogout() {
    clearAuthSession();
    await client.clearStore();
    router.replace("/login");
  }

  function isActive(href: string): boolean {
    if (href === "/dashboard") return pathname === "/dashboard";
    return pathname === href || pathname.startsWith(`${href}/`);
  }

  return (
    <aside
      aria-label="Workspace navigation"
      className={`fixed inset-y-0 left-0 z-50 flex flex-col min-h-screen bg-light-surface-card border-r border-light-border transition-all duration-200 shrink-0 md:static md:translate-x-0 ${
        isCollapsed ? "md:w-[4.5rem]" : "md:w-64"
      } w-64 ${isOpen ? "translate-x-0" : "-translate-x-full"}`}
    >
      <div className="h-16 px-space-3 flex items-center justify-between border-b border-light-border gap-space-2">
        <Link
          href="/dashboard"
          onClick={() => closeMobile()}
          className="flex items-center gap-space-3 min-w-0 no-underline hover:no-underline"
        >
          <div className="w-9 h-9 rounded bg-light-primary text-light-on-primary flex items-center justify-center font-bold text-sm shrink-0">
            PF
          </div>
          {!isCollapsed ? (
            <div className="leading-tight min-w-0 hidden md:block">
              <span className="font-title text-title-md block truncate text-light-on-surface">
                Pharmacy Fantasy
              </span>
              <span className="font-caption text-caption text-light-on-surface-muted block truncate">
                {getRoleLabel(String(user.role))}
              </span>
            </div>
          ) : null}
          <div className="leading-tight min-w-0 md:hidden">
            <span className="font-title text-title-md block truncate text-light-on-surface">
              Pharmacy Fantasy
            </span>
            <span className="font-caption text-caption text-light-on-surface-muted block truncate">
              {getRoleLabel(String(user.role))}
            </span>
          </div>
        </Link>
        <button
          type="button"
          onClick={() => closeMobile()}
          aria-label="Close navigation"
          className="md:hidden inline-flex items-center justify-center w-8 h-8 rounded border border-light-border text-light-on-surface"
        >
          ✕
        </button>
      </div>

      <nav id="workspace-nav" className="flex-1 p-space-2 space-y-space-3 overflow-y-auto" aria-label="Primary">
        {groups.map((group) => (
          <div key={group.section} className="space-y-space-1">
            {!isCollapsed ? (
              <p className="px-space-3 pt-space-2 pb-space-1 font-caption text-caption text-light-on-surface-muted uppercase tracking-wider">
                {group.label}
              </p>
            ) : (
              <p className="sr-only">{group.label}</p>
            )}
            {group.items.map((item) => {
              const active = isActive(item.href);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  title={item.label}
                  onClick={() => closeMobile()}
                  aria-current={active ? "page" : undefined}
                  className={`flex items-center justify-between px-space-3 py-space-2 rounded no-underline hover:no-underline transition-colors ${active
                      ? "bg-light-primary-container text-light-on-primary-container font-medium"
                      : "text-light-on-surface-secondary hover:bg-light-surface hover:text-light-on-surface"
                    }`}
                >
                  <span className={`font-label text-label-md truncate ${isCollapsed ? "md:sr-only" : ""}`}>
                    {item.label}
                  </span>
                  {isCollapsed ? (
                    <span className="hidden md:inline font-label text-label-md" aria-hidden="true">
                      {item.label.slice(0, 1)}
                    </span>
                  ) : null}
                  {item.badge && !isCollapsed ? (
                    <span className="px-space-2 py-0.5 rounded-full bg-warning-container text-on-warning-container font-caption text-caption tabular-nums">
                      {item.badge}
                    </span>
                  ) : null}
                </Link>
              );
            })}
          </div>
        ))}
      </nav>

      <div className="p-space-3 border-t border-light-border">
        <button
          type="button"
          onClick={handleLogout}
          className="w-full flex items-center justify-center h-9 rounded border border-light-border-strong font-label text-label-md text-light-on-surface hover:bg-light-surface transition-colors"
        >
          {isCollapsed ? <span className="md:inline hidden" title="Sign out">⎋</span> : null}
          <span className={isCollapsed ? "md:hidden" : ""}>Sign out</span>
        </button>
      </div>
    </aside>
  );
}

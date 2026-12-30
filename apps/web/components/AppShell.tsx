"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { LogOut, Menu, PanelLeftClose, PanelLeftOpen, Pill, X } from "lucide-react";
import type { RoleCode } from "../../../packages/contracts/src/index";
import { clearAuthSession, loadAuthSession, type AuthPayload } from "../lib/auth";
import { ThemeLangBar } from "./ThemeLangBar";

export interface NavItem {
  label: string;
  href: string;
  icon?: React.ReactNode;
}

export interface NavGroup {
  title: string;
  items: NavItem[];
}

interface AppShellProps {
  roleLabel: string;
  allowedRoles: RoleCode[];
  navGroups: NavGroup[];
  pageTitle: string;
  breadcrumbs?: Array<{ label: string; href?: string }>;
  headerActions?: React.ReactNode;
  children: (session: AuthPayload) => React.ReactNode;
}

export function AppShell({
  roleLabel,
  allowedRoles,
  navGroups,
  pageTitle,
  breadcrumbs = [],
  headerActions,
  children,
}: AppShellProps) {
  const router = useRouter();
  const pathname = usePathname();
  const [session, setSession] = useState<AuthPayload | null>(null);
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    const current = loadAuthSession();
    if (!current) {
      router.replace("/login");
      return;
    }
    if (!allowedRoles.includes(current.user.roleCode)) {
      router.replace("/access-denied");
      return;
    }
    setSession(current);
    setCheckingAuth(false);
  }, [allowedRoles, router]);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape" && mobileOpen) {
        setMobileOpen(false);
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [mobileOpen]);

  function handleSignOut() {
    clearAuthSession();
    router.push("/login");
  }

  if (checkingAuth || !session) {
    return (
      <div className="pf-auth-shell">
        <main className="pf-auth-shell__main">
          <section aria-label="Checking session" aria-busy="true" className="pf-state-panel">
            <div className="pf-state-panel__skel-stack">
              <div className="pf-skel-bar pf-skel-bar--title" />
              <div className="pf-skel-bar pf-skel-bar--full" />
              <div className="pf-skel-bar pf-skel-bar--lg" />
            </div>
          </section>
        </main>
      </div>
    );
  }

  return (
    <div className={`pf-shell ${collapsed ? "pf-shell--collapsed" : ""}`}>
      {mobileOpen && (
        <div
          className="pf-sidebar-backdrop pf-sidebar-backdrop--visible"
          onClick={() => setMobileOpen(false)}
          aria-hidden="true"
        />
      )}

      <aside
        className={`pf-sidebar ${collapsed ? "pf-sidebar--collapsed" : ""} ${mobileOpen ? "pf-sidebar--mobile-open" : ""}`}
        aria-label={`${roleLabel} navigation`}
      >
        <div className="pf-sidebar__header">
          <Link href="/" className="pf-sidebar__brand">
            <span className="pf-sidebar__brand-mark" aria-hidden="true">
              <Pill size={18} strokeWidth={1.75} />
            </span>
            {!collapsed && (
              <span className="pf-sidebar__brand-text">
                <span className="pf-sidebar__brand-name">Pharmacy Fantasy</span>
                <span className="pf-sidebar__brand-sub">{roleLabel}</span>
              </span>
            )}
          </Link>
          <button
            type="button"
            className="pf-icon-btn pf-icon-btn--sm pf-icon-btn--ghost pf-desktop-only"
            onClick={() => setCollapsed((prev) => !prev)}
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            aria-expanded={!collapsed}
          >
            {collapsed ? <PanelLeftOpen size={16} /> : <PanelLeftClose size={16} />}
          </button>
          <button
            type="button"
            className="pf-icon-btn pf-icon-btn--sm pf-icon-btn--ghost pf-mobile-only"
            onClick={() => setMobileOpen(false)}
            aria-label="Close navigation"
          >
            <X size={16} />
          </button>
        </div>

        <nav className="pf-sidebar__nav">
          {navGroups.map((group) => (
            <div key={group.title} className="pf-sidebar__group">
              {!collapsed && <div className="pf-sidebar__group-title">{group.title}</div>}
              <ul className="pf-sidebar__list">
                {group.items.map((item) => {
                  const isActive = pathname === item.href;
                  return (
                    <li key={item.href}>
                      <Link
                        href={item.href}
                        aria-current={isActive ? "page" : undefined}
                        title={collapsed ? item.label : undefined}
                        data-tooltip={collapsed ? item.label : undefined}
                        className={`pf-sidebar__item ${isActive ? "pf-sidebar__item--active" : ""}`}
                        onClick={() => setMobileOpen(false)}
                      >
                        {item.icon && (
                          <span className="pf-sidebar__item-icon" aria-hidden="true">
                            {item.icon}
                          </span>
                        )}
                        {!collapsed && <span className="pf-sidebar__item-label">{item.label}</span>}
                      </Link>
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </nav>

        <div className="pf-sidebar__footer">
          <div className="pf-sidebar__user">
            <span className="pf-sidebar__user-avatar" aria-hidden="true">
              {session.user.displayName
                .split(/\s+/)
                .filter(Boolean)
                .slice(0, 2)
                .map((part) => part[0]?.toUpperCase() ?? "")
                .join("") || "PF"}
            </span>
            {!collapsed && (
              <div className="pf-sidebar__user-meta">
                <div className="pf-sidebar__user-name">{session.user.displayName}</div>
                <div className="pf-sidebar__user-role">{session.user.roleCode}</div>
              </div>
            )}
            <button
              type="button"
              onClick={handleSignOut}
              className="pf-btn pf-btn--ghost pf-btn--sm"
              aria-label="Sign out"
              title="Sign out"
            >
              <LogOut size={15} strokeWidth={1.75} aria-hidden="true" />
              {!collapsed && <span>Sign Out</span>}
            </button>
          </div>
        </div>
      </aside>

      <div className="pf-shell__main">
        <header className="pf-shell__header">
          <div className="pf-shell__header-left">
            <button
              type="button"
              className="pf-icon-btn pf-icon-btn--ghost pf-shell__mobile-trigger"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation"
            >
              <Menu size={18} />
            </button>
            <div className="pf-shell__context">
              <span className="pf-shell__header-title">{pageTitle}</span>
              <span className="pf-shell__header-badges">
                <span className="pf-badge pf-badge--success">{roleLabel}</span>
              </span>
            </div>
          </div>

          <div className="pf-shell__header-right">
            <ThemeLangBar iconOnlyTheme />
          </div>
        </header>

        <main id="main-content" className="pf-shell__content">
          {breadcrumbs.length > 0 && (
            <div className="pf-shell__breadcrumbs" style={{ padding: 0, marginBottom: "var(--space-2)" }}>
              <nav aria-label="Breadcrumb" className="pf-breadcrumbs" style={{ marginInline: 0 }}>
                {breadcrumbs.map((crumb, idx) => (
                  <span key={crumb.label} className="pf-breadcrumbs__item">
                    {idx > 0 && <span aria-hidden="true"> / </span>}
                    {crumb.href ? (
                      <Link href={crumb.href} className="pf-link pf-link--subtle">
                        {crumb.label}
                      </Link>
                    ) : (
                      <span>{crumb.label}</span>
                    )}
                  </span>
                ))}
              </nav>
            </div>
          )}

          <div className="pf-shell__page-header" style={{ padding: "0 0 var(--space-4)" }}>
            <h1 className="pf-page-title">{pageTitle}</h1>
            {headerActions ? <div className="pf-btn-group">{headerActions}</div> : null}
          </div>

          {children(session)}
        </main>
      </div>
    </div>
  );
}

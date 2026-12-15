"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useApolloClient } from "@apollo/client";
import { AuthUser, clearAuthSession, getRoleLabel } from "@/lib/auth";

interface NavItem {
  href: string;
  label: string;
  roles: string[];
}

const NAV_ITEMS: NavItem[] = [
  { href: "/dashboard", label: "Overview", roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "SUPPLIER"] },
  { href: "/dashboard/products", label: "Products", roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"] },
  { href: "/dashboard/inventory", label: "Inventory", roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE"] },
  { href: "/dashboard/orders", label: "Orders", roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"] },
  { href: "/dashboard/deliveries", label: "Deliveries", roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY"] },
  { href: "/dashboard/invoices", label: "Invoices", roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"] },
  { href: "/dashboard/supplier", label: "Supplier Portal", roles: ["SUPPLIER", "ADMIN", "SUPER_ADMIN"] },
];

interface AppShellProps {
  user: AuthUser;
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}

export function AppShell({ user, title, subtitle, children }: AppShellProps) {
  const pathname = usePathname();
  const router = useRouter();
  const client = useApolloClient();

  const visibleNav = NAV_ITEMS.filter((item) => item.roles.includes(user.role));

  async function handleLogout() {
    clearAuthSession();
    await client.clearStore();
    router.replace("/login");
  }

  return (
    <>
      <a href="#main-content" className="skip-link">
        Skip to content
      </a>
      <div className="dashboard-shell">
        <aside className="sidebar" aria-label="Workspace navigation">
          <Link className="brand" href="/dashboard">
            Pharmacy <span>Fantasy</span>
          </Link>
          <p className="nav-label">{getRoleLabel(user.role)}</p>
          {visibleNav.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              aria-current={pathname === item.href ? "page" : undefined}
            >
              {item.label}
            </Link>
          ))}
        </aside>
        <div>
          <header className="topbar">
            <div>
              <strong>{user.fullName}</strong>{" "}
              <span className="badge badge-info">{getRoleLabel(user.role)}</span>
            </div>
            <button type="button" className="btn btn-secondary" onClick={handleLogout}>
              Sign out
            </button>
          </header>
          <main id="main-content" className="dashboard-main">
            <header className="dashboard-header">
              <div>
                <p className="eyebrow">{getRoleLabel(user.role)}</p>
                <h1>{title}</h1>
                {subtitle ? <p className="muted">{subtitle}</p> : null}
              </div>
            </header>
            {children}
          </main>
        </div>
      </div>
    </>
  );
}

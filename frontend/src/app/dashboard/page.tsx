"use client";

import Link from "next/link";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";

export default function DashboardPage() {
  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Workspace overview"
          subtitle="Authenticated operations hub connected to GraphQL."
        >
          <div className="dashboard-grid">
            <article className="card">
              <h3>Account Status</h3>
              <p className="muted">
                Signed in as <strong>{user.fullName}</strong> ({user.role})
              </p>
              <span className="badge badge-success">
                {user.isActive ? "Active" : "Inactive"}
              </span>
            </article>
            <article className="card">
              <h3>Medicine Catalogue</h3>
              <p className="muted">Browse active SKUs, composition, MRP, and availability.</p>
              <Link href="/dashboard/products" className="btn btn-secondary">
                Open Catalogue
              </Link>
            </article>
            <article className="card">
              <h3>Orders & Fulfilment</h3>
              <p className="muted">Track placed orders, FEFO allocation, and warehouse queues.</p>
              <Link href="/dashboard/orders" className="btn btn-secondary">
                Open Orders
              </Link>
            </article>
            <article className="card">
              <h3>Deliveries & POD</h3>
              <p className="muted">Manage assigned runs, transit updates, and proof of delivery.</p>
              <Link href="/dashboard/deliveries" className="btn btn-secondary">
                Open Deliveries
              </Link>
            </article>
          </div>
        </AppShell>
      )}
    </AuthGuard>
  );
}

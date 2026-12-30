"use client";

import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import Link from "next/link";
import {
  Activity,
  FileSpreadsheet,
  LayoutDashboard,
  RefreshCw,
  ScrollText,
  Search,
  Settings,
  Shield,
  UserPlus,
  Users,
  X,
} from "lucide-react";
import type { RoleCode } from "../../../../../packages/contracts/src/index";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import {
  createStaffUser,
  deactivateStaffUser,
  fetchUsers,
  type AdminUserItem,
} from "../../../lib/admin";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";

const SA_NAV_GROUPS: NavGroup[] = [
  {
    title: "Governance & Overview",
    items: [
      { label: "Super Admin Dashboard", href: "/sa", icon: <LayoutDashboard size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Staff Directory", href: "/sa/staff", icon: <Users size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Roles & Permissions", href: "/sa/roles", icon: <Shield size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Org & Tax Settings", href: "/sa/settings", icon: <Settings size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
  {
    title: "Compliance & Operations",
    items: [
      { label: "GST Reports", href: "/sa/gst", icon: <FileSpreadsheet size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Audit Logs", href: "/sa/audit", icon: <ScrollText size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "System Health", href: "/sa/health", icon: <Activity size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
];

function roleBadgeClass(role: RoleCode): string {
  switch (role) {
    case "SUPER_ADMIN":
      return "pf-badge pf-badge--primary";
    case "ADMIN":
      return "pf-badge pf-badge--info";
    case "WAREHOUSE":
      return "pf-badge pf-badge--neutral";
    case "DELIVERY":
      return "pf-badge pf-badge--warning";
    case "SHOPKEEPER":
      return "pf-badge pf-badge--success";
    default:
      return "pf-badge pf-badge--neutral";
  }
}

function statusBadgeClass(status: string): string {
  if (status === "ACTIVE") return "pf-badge pf-badge--success";
  if (status === "PENDING_VERIFICATION") return "pf-badge pf-badge--warning";
  return "pf-badge pf-badge--danger";
}

function formatLastLogin(value?: string | null): string {
  if (!value) return "Never";
  const dt = new Date(value);
  if (Number.isNaN(dt.getTime())) return value;
  return dt.toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" });
}

function StaffDirectoryContent({ session }: { session: AuthPayload }) {
  const [users, setUsers] = useState<AdminUserItem[]>([]);
  const [totalCount, setTotalCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [busyUserId, setBusyUserId] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const [searchQuery, setSearchQuery] = useState("");
  const [roleFilter, setRoleFilter] = useState<string>("ALL");
  const [statusFilter, setStatusFilter] = useState<string>("ALL");

  const [createDrawerOpen, setCreateDrawerOpen] = useState(false);
  const [confirmDeactivateUser, setConfirmDeactivateUser] = useState<AdminUserItem | null>(null);

  const [displayName, setDisplayName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [roleCode, setRoleCode] = useState<RoleCode>("WAREHOUSE");

  const loadUsers = useCallback(async (searchTerm = "") => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const res = await fetchUsers(session.accessToken, { search: searchTerm, first: 100 });
      setUsers(res.nodes);
      setTotalCount(res.totalCount);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load staff directory.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    const timer = setTimeout(() => {
      void loadUsers(searchQuery);
    }, 200);
    return () => clearTimeout(timer);
  }, [loadUsers, searchQuery]);

  const filteredUsers = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return users.filter((u) => {
      if (roleFilter !== "ALL" && u.roleCode !== roleFilter) return false;
      if (statusFilter !== "ALL" && u.status !== statusFilter) return false;
      if (!q) return true;
      return (
        u.displayName.toLowerCase().includes(q) ||
        (u.email ?? "").toLowerCase().includes(q) ||
        (u.phone ?? "").toLowerCase().includes(q) ||
        u.roleCode.toLowerCase().includes(q)
      );
    });
  }, [roleFilter, searchQuery, statusFilter, users]);

  const activeCount = useMemo(
    () => users.filter((u) => u.status === "ACTIVE").length,
    [users]
  );

  async function handleCreateUser(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setActionMessage(null);

    if (!displayName.trim() || (!email.trim() && !phone.trim())) {
      setErrorMessage("Display name and at least an email or mobile number are required.");
      return;
    }

    setSubmitting(true);
    try {
      const created = await createStaffUser(
        {
          displayName: displayName.trim(),
          email: email.trim() ? email.trim() : null,
          phone: phone.trim() ? phone.trim() : null,
          roleCode,
        },
        session.accessToken
      );
      setActionMessage(`Created staff account ${created.displayName} (${created.roleCode}).`);
      setDisplayName("");
      setEmail("");
      setPhone("");
      setCreateDrawerOpen(false);
      await loadUsers();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to create staff user.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDeactivate(user: AdminUserItem) {
    setBusyUserId(user.id);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      await deactivateStaffUser(user.id, "Deactivated via Super Admin Staff Directory", session.accessToken);
      setActionMessage(`Account ${user.displayName} deactivated and audit-logged.`);
      setConfirmDeactivateUser(null);
      await loadUsers();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to deactivate user.");
    } finally {
      setBusyUserId(null);
    }
  }

  function resetFilters() {
    setSearchQuery("");
    setRoleFilter("ALL");
    setStatusFilter("ALL");
  }

  if (loading) {
    return (
      <section aria-label="Loading staff directory" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
          <div className="pf-skel-bar pf-skel-bar--md" />
        </div>
      </section>
    );
  }

  if (errorMessage && users.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load User Directory</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadUsers()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      <header className="pf-page-head">
        <div>
          <h2 className="pf-card__title" style={{ fontSize: "var(--text-h2)" }}>User Directory</h2>
          <p className="pf-page-subtitle">
            Manage all five roles: SUPER_ADMIN, ADMIN, WAREHOUSE, DELIVERY, and SHOPKEEPER.
          </p>
        </div>
        <div className="pf-cluster-sm">
          <Link href="/sa/roles" className="pf-btn pf-btn--outline">
            <Shield size={15} aria-hidden="true" />
            <span>Roles &amp; Matrix</span>
          </Link>
          <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void loadUsers()}>
            <RefreshCw size={15} aria-hidden="true" />
            <span>Refresh</span>
          </button>
          <button
            type="button"
            className="pf-btn pf-btn--primary"
            onClick={() => setCreateDrawerOpen(true)}
          >
            <UserPlus size={15} aria-hidden="true" />
            <span>Create User</span>
          </button>
        </div>
      </header>

      {errorMessage && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{errorMessage}</span>
        </div>
      )}
      {actionMessage && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{actionMessage}</span>
        </div>
      )}

      <div className="pf-toolbar-group">
        <div className="pf-toolbar-group__filters">
          <div className="pf-search">
            <Search size={16} className="pf-search__icon" aria-hidden="true" />
            <input
              type="search"
              aria-label="Search users"
              className="pf-search__input"
              placeholder="Search name, phone, email, or role..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
          <select
            aria-label="Filter by role"
            className="pf-select"
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value)}
          >
            <option value="ALL">All 5 Roles</option>
            <option value="SUPER_ADMIN">SUPER_ADMIN</option>
            <option value="ADMIN">ADMIN (Ops Admin)</option>
            <option value="WAREHOUSE">WAREHOUSE</option>
            <option value="DELIVERY">DELIVERY</option>
            <option value="SHOPKEEPER">SHOPKEEPER</option>
          </select>
          <select
            aria-label="Filter by status"
            className="pf-select"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="ALL">All Statuses</option>
            <option value="ACTIVE">ACTIVE</option>
            <option value="INACTIVE">INACTIVE</option>
            <option value="SUSPENDED">SUSPENDED</option>
            <option value="PENDING_VERIFICATION">PENDING_VERIFICATION</option>
          </select>
        </div>
        <div className="pf-toolbar-group__actions">
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">
            {activeCount} / {totalCount} active
          </span>
        </div>
      </div>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Staff &amp; Account Directory</h2>
            <p className="pf-card__subtitle">RBAC-scoped platform accounts with live audit enforcement.</p>
          </div>
          <span className="pf-badge pf-badge--info pf-tabular-nums">
            {filteredUsers.length} shown
          </span>
        </div>

        {filteredUsers.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <h3 className="pf-state-panel__title">No Matching Records</h3>
            <p className="pf-state-panel__desc">
              No accounts match the current search or filter criteria. Reset filters or reload the directory.
            </p>
            <button type="button" className="pf-btn pf-btn--primary" onClick={resetFilters}>
              Reset Filters
            </button>
          </div>
        ) : (
          <>
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">User</th>
                    <th className="pf-table__th">Role</th>
                    <th className="pf-table__th">Contact</th>
                    <th className="pf-table__th">Last Login</th>
                    <th className="pf-table__th">Status</th>
                    <th className="pf-table__th pf-table__th--actions">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredUsers.map((u) => (
                    <tr key={u.id} className="pf-table__row">
                      <td className="pf-table__td">
                        <div className="pf-table__entity">
                          <span className="pf-table__entity-name">{u.displayName}</span>
                          <span className="pf-table__entity-meta pf-font-mono">{u.id}</span>
                        </div>
                      </td>
                      <td className="pf-table__td">
                        <span className={roleBadgeClass(u.roleCode)}>{u.roleCode}</span>
                      </td>
                      <td className="pf-table__td pf-table__cell-mono pf-tabular-nums">
                        {u.email || u.phone || "—"}
                      </td>
                      <td className="pf-table__td pf-tabular-nums">
                        {formatLastLogin(u.lastLoginAt)}
                      </td>
                      <td className="pf-table__td">
                        <span className={statusBadgeClass(u.status)}>{u.status}</span>
                      </td>
                      <td className="pf-table__td pf-table__td--actions">
                        <div className="pf-table__actions">
                          <Link href="/sa/roles" className="pf-btn pf-btn--ghost pf-btn--sm">
                            Permissions
                          </Link>
                          {u.status === "ACTIVE" && u.id !== session.user.id && (
                            <button
                              type="button"
                              disabled={busyUserId === u.id}
                              className="pf-btn pf-btn--danger pf-btn--sm"
                              onClick={() => setConfirmDeactivateUser(u)}
                            >
                              {busyUserId === u.id ? "Deactivating..." : "Deactivate"}
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="pf-card__footer">
              <span className="pf-tabular-nums">
                Showing {filteredUsers.length} of {totalCount} accounts across all 5 roles
              </span>
            </div>
          </>
        )}
      </section>

      {createDrawerOpen && (
        <>
          <div
            className="pf-backdrop"
            aria-hidden="true"
            onClick={() => !submitting && setCreateDrawerOpen(false)}
          />
          <aside
            role="dialog"
            aria-modal="true"
            aria-labelledby="sa-create-user-title"
            className="pf-drawer"
          >
            <div className="pf-drawer__header">
              <div>
                <h2 id="sa-create-user-title" className="pf-drawer__title">
                  Create User Account
                </h2>
                <span className="pf-badge pf-badge--primary">Super Admin</span>
              </div>
              <button
                type="button"
                aria-label="Close create user panel"
                className="pf-btn pf-btn--ghost pf-btn--sm"
                onClick={() => setCreateDrawerOpen(false)}
                disabled={submitting}
              >
                <X size={16} aria-hidden="true" />
              </button>
            </div>
            <div className="pf-drawer__body">
              <form id="sa-create-user-form" onSubmit={handleCreateUser} noValidate className="pf-section-stack">
                <p className="pf-page-subtitle">
                  Provision staff or admin accounts with role-scoped access.
                </p>

                <div className="pf-field">
                  <label htmlFor="staff-role" className="pf-label">
                    Assign Platform Role <span className="pf-label__required">*</span>
                  </label>
                  <select
                    id="staff-role"
                    className="pf-select"
                    value={roleCode}
                    onChange={(e) => setRoleCode(e.target.value as RoleCode)}
                    disabled={submitting}
                  >
                    <option value="WAREHOUSE">WAREHOUSE — Inventory, FEFO &amp; Billing</option>
                    <option value="ADMIN">ADMIN — Operations Admin</option>
                    <option value="DELIVERY">DELIVERY — Courier &amp; POD</option>
                    <option value="SUPER_ADMIN">SUPER_ADMIN — Global Governance</option>
                  </select>
                </div>

                <div className="pf-field">
                  <label htmlFor="staff-name" className="pf-label">
                    Full Name <span className="pf-label__required">*</span>
                  </label>
                  <input
                    id="staff-name"
                    type="text"
                    className="pf-input"
                    placeholder="e.g. Anirban Sen"
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                    disabled={submitting}
                    required
                  />
                </div>

                <div className="pf-field">
                  <label htmlFor="staff-email" className="pf-label">Email Address</label>
                  <input
                    id="staff-email"
                    type="email"
                    className="pf-input"
                    placeholder="staff@pharmacyfantasy.in"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    disabled={submitting}
                  />
                </div>

                <div className="pf-field">
                  <label htmlFor="staff-phone" className="pf-label">Mobile Number</label>
                  <input
                    id="staff-phone"
                    type="tel"
                    className="pf-input pf-tabular-nums"
                    placeholder="+919830012345"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    disabled={submitting}
                  />
                </div>
              </form>
            </div>
            <div className="pf-drawer__footer">
              <button
                type="button"
                className="pf-btn pf-btn--outline"
                onClick={() => setCreateDrawerOpen(false)}
                disabled={submitting}
              >
                Cancel
              </button>
              <button
                type="submit"
                form="sa-create-user-form"
                disabled={submitting}
                className={`pf-btn pf-btn--primary ${submitting ? "is-loading" : ""}`}
              >
                <UserPlus size={15} aria-hidden="true" />
                <span>{submitting ? "Creating..." : "Create & Invite"}</span>
              </button>
            </div>
          </aside>
        </>
      )}

      {confirmDeactivateUser && (
        <div className="pf-modal" role="dialog" aria-modal="true" aria-labelledby="deactivate-modal-title">
          <div className="pf-backdrop" aria-hidden="true" onClick={() => setConfirmDeactivateUser(null)} />
          <div className="pf-modal__dialog pf-modal__dialog--sm" style={{ position: "relative", zIndex: 1 }}>
            <div className="pf-modal__header">
              <h3 id="deactivate-modal-title" className="pf-modal__title">
                Confirm Deactivate Account
              </h3>
            </div>
            <div className="pf-modal__body">
              <p>
                Are you sure you want to deactivate <strong>{confirmDeactivateUser.displayName}</strong> (
                <span className="pf-font-mono">{confirmDeactivateUser.roleCode}</span>)? Active sessions will be
                revoked and this action is audit-logged.
              </p>
            </div>
            <div className="pf-modal__footer">
              <button
                type="button"
                className="pf-btn pf-btn--outline"
                onClick={() => setConfirmDeactivateUser(null)}
                disabled={busyUserId === confirmDeactivateUser.id}
              >
                Cancel
              </button>
              <button
                type="button"
                className="pf-btn pf-btn--danger"
                disabled={busyUserId === confirmDeactivateUser.id}
                onClick={() => void handleDeactivate(confirmDeactivateUser)}
              >
                {busyUserId === confirmDeactivateUser.id ? "Deactivating..." : "Confirm Deactivate"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function StaffDirectoryPage() {
  return (
    <AppShell
      roleLabel="Super Admin"
      allowedRoles={["SUPER_ADMIN"]}
      navGroups={SA_NAV_GROUPS}
      pageTitle="Staff Directory"
      breadcrumbs={[{ label: "Governance", href: "/sa" }, { label: "SA-11 Staff Directory" }]}
    >
      {(session) => <StaffDirectoryContent session={session} />}
    </AppShell>
  );
}

"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import {
  Activity,
  FileSpreadsheet,
  LayoutDashboard,
  RefreshCw,
  Save,
  ScrollText,
  Settings,
  Shield,
  Users,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  fetchRolesWithPermissions,
  updateRolePermissions,
  type RoleWithPermissionsItem,
  type ScopeRule,
} from "../../../lib/governance";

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

const SCOPE_RULES: ScopeRule[] = [
  "ALL",
  "ASSIGNED_SCOPE",
  "OWN_SHOP",
  "SELF",
  "ASSIGNED_ONLY",
  "PUBLIC_SUBSET",
];

type RolesViewMode = "overview" | "matrix";

function SaRolesContent({ session }: { session: AuthPayload }) {
  const [roles, setRoles] = useState<RoleWithPermissionsItem[]>([]);
  const [viewMode, setViewMode] = useState<RolesViewMode>("overview");
  const [selectedRoleId, setSelectedRoleId] = useState("");
  const [draftGrants, setDraftGrants] = useState<Record<string, ScopeRule>>({});
  const [reason, setReason] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const syncRoleSelection = useCallback((list: RoleWithPermissionsItem[], targetId?: string) => {
    const active = list.find((r) => r.role.id === targetId) ?? list[0];
    if (!active) return;
    setSelectedRoleId(active.role.id);
    const nextGrants: Record<string, ScopeRule> = {};
    for (const gp of active.permissions) {
      nextGrants[gp.permission.id] = gp.scopeRule;
    }
    setDraftGrants(nextGrants);
  }, []);

  const loadRoles = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const list = await fetchRolesWithPermissions(session.accessToken);
      setRoles(list);
      syncRoleSelection(list, selectedRoleId || undefined);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load roles and permissions.");
    } finally {
      setLoading(false);
    }
  }, [selectedRoleId, session.accessToken, syncRoleSelection]);

  useEffect(() => {
    void loadRoles();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const activeRole = roles.find((r) => r.role.id === selectedRoleId) ?? null;

  function openMatrixForRole(roleId: string) {
    syncRoleSelection(roles, roleId);
    setViewMode("matrix");
  }

  async function handleSave(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!activeRole) return;
    setErrorMessage(null);
    setStatusMessage(null);

    if (!reason.trim()) {
      setErrorMessage("Please provide an audit reason for updating role permissions.");
      return;
    }

    setSaving(true);
    try {
      const grants = activeRole.permissions.map((gp) => ({
        permissionId: gp.permission.id,
        scopeRule: draftGrants[gp.permission.id] ?? gp.scopeRule,
      }));
      const updated = await updateRolePermissions(activeRole.role.id, grants, reason.trim(), session.accessToken);
      const nextRoles = roles.map((r) => (r.role.id === updated.role.id ? updated : r));
      setRoles(nextRoles);
      syncRoleSelection(nextRoles, updated.role.id);
      setReason("");
      setStatusMessage(`Updated ${updated.permissions.length} permission grants for ${updated.role.name} and audit-logged.`);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to update role permissions.");
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading roles" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && roles.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Roles</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadRoles()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  if (roles.length === 0) {
    return (
      <section className="pf-state-panel pf-state-panel--centered">
        <h2 className="pf-state-panel__title">No System Roles Found</h2>
        <p className="pf-state-panel__desc">No RBAC roles were returned by the governance API.</p>
        <button type="button" className="pf-btn pf-btn--primary" onClick={() => void loadRoles()}>
          Reload Roles
        </button>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      <header className="pf-page-head">
        <div>
          <h2 className="pf-card__title" style={{ fontSize: "var(--text-h2)" }}>
            {viewMode === "overview" ? "Role Management" : "Permission Management"}
          </h2>
          <p className="pf-page-subtitle">
            {viewMode === "overview"
              ? "Review all five system roles, operational scopes, and capability groups."
              : "Configure granular permission scope rules across roles with mandatory audit logging."}
          </p>
        </div>
        <div className="pf-cluster-sm">
          <Link href="/sa/audit" className="pf-btn pf-btn--outline">
            <ScrollText size={15} aria-hidden="true" />
            <span>View Audit Logs</span>
          </Link>
          <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void loadRoles()}>
            <RefreshCw size={15} aria-hidden="true" />
            <span>Refresh</span>
          </button>
          <button
            type="button"
            className="pf-btn pf-btn--primary"
            onClick={() => setViewMode(viewMode === "overview" ? "matrix" : "overview")}
          >
            <Shield size={15} aria-hidden="true" />
            <span>{viewMode === "overview" ? "Edit Permission Matrix" : "Roles Overview"}</span>
          </button>
        </div>
      </header>

      {errorMessage && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{errorMessage}</span>
        </div>
      )}
      {statusMessage && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{statusMessage}</span>
        </div>
      )}

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Role governance views">
        <button
          type="button"
          role="tab"
          aria-selected={viewMode === "overview"}
          className={`pf-tabs__tab ${viewMode === "overview" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setViewMode("overview")}
        >
          <span>SA-14 Role Overview</span>
          <span className="pf-tabs__count pf-tabular-nums">{roles.length}</span>
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={viewMode === "matrix"}
          className={`pf-tabs__tab ${viewMode === "matrix" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setViewMode("matrix")}
        >
          <span>SA-15 Permission Matrix</span>
          <span className="pf-tabs__count pf-tabular-nums">
            {activeRole ? activeRole.permissions.length : 0}
          </span>
        </button>
      </div>

      {viewMode === "overview" ? (
        <div className="pf-section-stack">
          <section className="pf-card">
            <div className="pf-card__header">
              <div>
                <h2 className="pf-card__title">System Roles Directory</h2>
                <p className="pf-card__subtitle">Authoritative RBAC roles and permission group assignments.</p>
              </div>
              <span className="pf-badge pf-badge--danger">ADMIN → SUPER_ADMIN Promotion Blocked</span>
            </div>
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">Role</th>
                    <th className="pf-table__th">Operational Scope</th>
                    <th className="pf-table__th pf-table__th--numeric">Permissions</th>
                    <th className="pf-table__th">Groups</th>
                    <th className="pf-table__th pf-table__th--actions">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {roles.map((r) => (
                    <tr key={r.role.id} className="pf-table__row">
                      <td className="pf-table__td">
                        <div className="pf-table__entity">
                          <span className="pf-table__entity-name">{r.role.name}</span>
                          <span className="pf-table__entity-meta pf-font-mono">{r.role.code}</span>
                        </div>
                      </td>
                      <td className="pf-table__td">
                        {r.role.description || "Role-scoped platform capabilities."}
                      </td>
                      <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                        {r.permissions.length}
                      </td>
                      <td className="pf-table__td">
                        <div className="pf-cluster-xs">
                          {r.groups.length > 0 ? (
                            r.groups.map((g) => (
                              <span key={g.id} className="pf-badge pf-badge--neutral">
                                {g.name}
                              </span>
                            ))
                          ) : (
                            <span className="pf-badge pf-badge--neutral">Core</span>
                          )}
                        </div>
                      </td>
                      <td className="pf-table__td pf-table__td--actions">
                        <button
                          type="button"
                          className="pf-btn pf-btn--outline pf-btn--sm"
                          onClick={() => openMatrixForRole(r.role.id)}
                        >
                          Permissions
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      ) : (
        <div className="pf-section-stack">
          <div className="pf-toolbar-group">
            <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Select system role">
              {roles.map((r) => (
                <button
                  key={r.role.id}
                  type="button"
                  role="tab"
                  aria-selected={r.role.id === selectedRoleId}
                  className={`pf-tabs__tab ${r.role.id === selectedRoleId ? "pf-tabs__tab--active" : ""}`}
                  onClick={() => syncRoleSelection(roles, r.role.id)}
                >
                  <span>{r.role.name}</span>
                  <span className="pf-tabs__count pf-tabular-nums">{r.permissions.length}</span>
                </button>
              ))}
            </div>
          </div>

          {activeRole && (
            <section className="pf-card">
              <div className="pf-card__header">
                <div>
                  <h2 className="pf-card__title">
                    {activeRole.role.name}{" "}
                    <span className="pf-font-mono">({activeRole.role.code})</span>
                  </h2>
                  <p className="pf-card__subtitle">
                    {activeRole.role.description || "Configure capability scope rules for this role."}
                  </p>
                </div>
                <div className="pf-cluster-xs">
                  {activeRole.groups.map((g) => (
                    <span key={g.id} className="pf-badge pf-badge--neutral">
                      {g.name}
                    </span>
                  ))}
                </div>
              </div>

              <div className="pf-card__body">
                {activeRole.permissions.length === 0 ? (
                  <p className="pf-state-panel__desc">No permissions assigned to this role.</p>
                ) : (
                  <form className="pf-section-stack" onSubmit={handleSave}>
                    <div className="pf-table-wrap">
                      <table className="pf-table">
                        <thead className="pf-table__head">
                          <tr>
                            <th className="pf-table__th">Permission Code</th>
                            <th className="pf-table__th">Capability</th>
                            <th className="pf-table__th">Access</th>
                            <th className="pf-table__th">Scope Rule</th>
                          </tr>
                        </thead>
                        <tbody>
                          {activeRole.permissions.map((gp) => (
                            <tr key={gp.permission.id} className="pf-table__row">
                              <td className="pf-table__td pf-table__cell-mono">{gp.permission.code}</td>
                              <td className="pf-table__td pf-table__cell-mono">{gp.permission.capabilityId}</td>
                              <td className="pf-table__td">
                                <span className="pf-badge pf-badge--info">{gp.permission.access}</span>
                              </td>
                              <td className="pf-table__td">
                                <select
                                  aria-label={`Scope rule for ${gp.permission.code}`}
                                  className="pf-select pf-select--sm"
                                  value={draftGrants[gp.permission.id] ?? gp.scopeRule}
                                  onChange={(e) =>
                                    setDraftGrants((prev) => ({
                                      ...prev,
                                      [gp.permission.id]: e.target.value as ScopeRule,
                                    }))
                                  }
                                >
                                  {SCOPE_RULES.map((rule) => (
                                    <option key={rule} value={rule}>
                                      {rule}
                                    </option>
                                  ))}
                                </select>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>

                    <div className="pf-toolbar-group">
                      <div className="pf-toolbar-group__filters">
                        <div className="pf-field" style={{ flex: "1 1 280px" }}>
                          <label htmlFor="role-reason" className="pf-label">
                            Audit Reason <span className="pf-label__required">*</span>
                          </label>
                          <input
                            id="role-reason"
                            className="pf-input"
                            placeholder="Reason for permission scope change..."
                            value={reason}
                            onChange={(e) => setReason(e.target.value)}
                            required
                          />
                        </div>
                      </div>
                      <div className="pf-toolbar-group__actions">
                        <button type="submit" className="pf-btn pf-btn--primary" disabled={saving}>
                          <Save size={15} aria-hidden="true" />
                          <span>{saving ? "Saving..." : "Save Role Permissions"}</span>
                        </button>
                      </div>
                    </div>
                  </form>
                )}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}

export default function SuperAdminRolesPage() {
  return (
    <AppShell
      roleLabel="Super Admin"
      allowedRoles={["SUPER_ADMIN"]}
      navGroups={SA_NAV_GROUPS}
      pageTitle="Roles & Permissions Matrix"
      breadcrumbs={[{ label: "Governance", href: "/sa" }, { label: "SA-14 / SA-15 Roles" }]}
    >
      {(session) => <SaRolesContent session={session} />}
    </AppShell>
  );
}

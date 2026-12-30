"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  Activity,
  Download,
  FileSpreadsheet,
  Inbox,
  LayoutDashboard,
  RefreshCw,
  ScrollText,
  Search,
  Settings,
  Shield,
  Users,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { fetchAuditLogs, type AuditLogItem } from "../../../lib/admin";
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

function escapeCsv(value: string): string {
  if (value.includes(",") || value.includes('"') || value.includes("\n")) {
    return `"${value.replace(/"/g, '""')}"`;
  }
  return value;
}

function AuditLogsContent({ session }: { session: AuthPayload }) {
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [search, setSearch] = useState("");
  const [outcomeFilter, setOutcomeFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const list = await fetchAuditLogs(search, session.accessToken);
      setLogs(list);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load audit logs.");
    } finally {
      setLoading(false);
    }
  }, [search, session.accessToken]);

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const filteredLogs = useMemo(() => {
    if (!outcomeFilter) return logs;
    return logs.filter((row) =>
      outcomeFilter === "SUCCESS" ? row.outcome === "SUCCESS" : row.outcome !== "SUCCESS"
    );
  }, [logs, outcomeFilter]);

  function handleExportCsv() {
    const header = ["Timestamp", "Actor Role", "Action", "Entity Type", "Outcome", "Reason"];
    const lines = [
      header.join(","),
      ...filteredLogs.map((row) =>
        [
          escapeCsv(new Date(row.createdAt).toISOString()),
          escapeCsv(row.actorRole || "SYSTEM"),
          escapeCsv(row.action),
          escapeCsv(row.entityType),
          escapeCsv(row.outcome),
          escapeCsv(row.reason || ""),
        ].join(",")
      ),
    ];
    const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `audit-logs-${new Date().toISOString().slice(0, 10)}.csv`;
    anchor.click();
    URL.revokeObjectURL(url);
  }

  if (loading) {
    return (
      <section aria-label="Loading audit logs" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && logs.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Audit Logs</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void load()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      {errorMessage && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{errorMessage}</span>
        </div>
      )}

      <header className="pf-page-head">
        <div>
          <Link href="/sa/roles" className="pf-link pf-link--subtle pf-link--sm">
            ← Back to Roles &amp; Permissions
          </Link>
          <h2 className="pf-page-title">Immutable Audit Trail</h2>
          <p className="pf-page-subtitle">
            Actor, action, target entity, outcome, and timestamp across all system mutations.
          </p>
        </div>
        <div className="pf-toolbar-group">
          <button
            type="button"
            className="pf-btn pf-btn--secondary"
            onClick={handleExportCsv}
            disabled={filteredLogs.length === 0}
          >
            <Download size={15} aria-hidden="true" />
            <span>Export Audit CSV</span>
          </button>
        </div>
      </header>

      <section className="pf-table-card" aria-labelledby="sa19-table-title">
        <form
          className="pf-table-toolbar"
          onSubmit={(e) => {
            e.preventDefault();
            void load();
          }}
        >
          <div className="pf-table-toolbar__filters">
            <div className="pf-search">
              <span className="pf-search__icon" aria-hidden="true">
                <Search size={15} strokeWidth={1.75} />
              </span>
              <input
                id="audit-search"
                type="search"
                className="pf-search__input pf-search__input--sm"
                placeholder="Filter by action, entity, or role (e.g. auth.login)"
                aria-label="Filter by action, entity, or role"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <select
              className="pf-select pf-select--sm"
              aria-label="Filter by outcome"
              value={outcomeFilter}
              onChange={(e) => setOutcomeFilter(e.target.value)}
            >
              <option value="">All Outcomes</option>
              <option value="SUCCESS">Success Only</option>
              <option value="NON_SUCCESS">Denied / Failed</option>
            </select>
            <button type="submit" className="pf-btn pf-btn--primary pf-btn--sm">
              <RefreshCw size={14} aria-hidden="true" />
              <span>Search</span>
            </button>
          </div>
          <div className="pf-table-toolbar__actions">
            <span id="sa19-table-title" className="pf-badge pf-badge--neutral pf-tabular-nums">
              {filteredLogs.length} events
            </span>
          </div>
        </form>

        {filteredLogs.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={20} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Matching Audit Events</h3>
            <p className="pf-state-panel__desc">No audit log entries match the current filter criteria.</p>
            {(search || outcomeFilter) && (
              <button
                type="button"
                className="pf-btn pf-btn--secondary pf-btn--sm"
                onClick={() => {
                  setSearch("");
                  setOutcomeFilter("");
                }}
              >
                Reset Filters
              </button>
            )}
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table--cards-mobile">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th" scope="col">Timestamp (IST)</th>
                  <th className="pf-table__th" scope="col">Actor Role</th>
                  <th className="pf-table__th" scope="col">Action</th>
                  <th className="pf-table__th" scope="col">Entity</th>
                  <th className="pf-table__th" scope="col">Outcome</th>
                  <th className="pf-table__th" scope="col">Reason</th>
                </tr>
              </thead>
              <tbody>
                {filteredLogs.map((row) => (
                  <tr key={row.id} className="pf-table__row">
                    <td className="pf-table__td pf-tabular-nums" data-label="Timestamp (IST)">
                      {new Date(row.createdAt).toLocaleString("en-IN")}
                    </td>
                    <td className="pf-table__td" data-label="Actor Role">
                      {row.actorRole || "SYSTEM"}
                    </td>
                    <td className="pf-table__td pf-table__cell-mono" data-label="Action">
                      {row.action}
                    </td>
                    <td className="pf-table__td pf-table__cell-mono" data-label="Entity">
                      {row.entityType}
                    </td>
                    <td className="pf-table__td" data-label="Outcome">
                      <span className={`pf-badge ${row.outcome === "SUCCESS" ? "pf-badge--success" : "pf-badge--danger"}`}>
                        {row.outcome}
                      </span>
                    </td>
                    <td className="pf-table__td" data-label="Reason">
                      {row.reason || "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default function AuditLogsPage() {
  return (
    <AppShell
      roleLabel="Super Admin"
      allowedRoles={["SUPER_ADMIN"]}
      navGroups={SA_NAV_GROUPS}
      pageTitle="Audit Logs"
      breadcrumbs={[{ label: "Governance", href: "/sa" }, { label: "SA-19 Audit Logs" }]}
    >
      {(session) => <AuditLogsContent session={session} />}
    </AppShell>
  );
}

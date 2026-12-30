"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Activity,
  FileSpreadsheet,
  Inbox,
  LayoutDashboard,
  RefreshCw,
  ScrollText,
  Settings,
  Shield,
  Users,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { fetchSystemHealth, type SystemHealthData } from "../../../lib/admin";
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

function SystemHealthContent({ session }: { session: AuthPayload }) {
  const [health, setHealth] = useState<SystemHealthData | null>(null);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const res = await fetchSystemHealth(session.accessToken);
      setHealth(res);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load system health.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void load();
  }, [load]);

  if (loading) {
    return (
      <section aria-label="Loading system health" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load System Health</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void load()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  const components = health?.components ?? [];
  const healthyCount = components.filter((c) => c.ok).length;
  const allHealthy = components.length > 0 && healthyCount === components.length;
  const recentJobs = health?.recentJobs ?? [];
  const secEntries = Object.entries(health?.securityEvents24h ?? {});
  const totalSecEvents = secEntries.reduce((sum, [, count]) => sum + Number(count || 0), 0);

  return (
    <div className="pf-section-stack">
      <header className="pf-page-head">
        <div>
          <h2 className="pf-page-title">Core Infrastructure &amp; Queues</h2>
          <p className="pf-page-subtitle">
            Real-time operational status of core API, database, background workers, and outbox queues.
          </p>
        </div>
        <div className="pf-toolbar-group">
          <span className={`pf-badge ${allHealthy ? "pf-badge--success" : "pf-badge--warning"}`}>
            {allHealthy ? "All Core Services Operational" : `${healthyCount}/${components.length} Services Healthy`}
          </span>
          <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void load()}>
            <RefreshCw size={15} aria-hidden="true" />
            <span>Refresh Telemetry</span>
          </button>
        </div>
      </header>

      <section className="pf-kpi-grid pf-kpi-grid--3 pf-kpi-grid--flush" aria-label="System health summary">
        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Core Components</span>
          </div>
          <p className="pf-dash-card-value">
            {healthyCount} / {components.length}
          </p>
          <div className="pf-dash-card-meta">
            <span>{allHealthy ? "All checks passing" : "Attention required"}</span>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Outbox Pending</span>
          </div>
          <p className="pf-dash-card-value">{health?.outboxPending ?? 0}</p>
          <div className="pf-dash-card-meta">
            <span>
              {health?.outboxOldestAgeSeconds != null
                ? `Oldest age: ${health.outboxOldestAgeSeconds}s`
                : "Queue Empty"}
            </span>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">24h Security Events</span>
          </div>
          <p className="pf-dash-card-value">{totalSecEvents}</p>
          <div className="pf-dash-card-meta">
            <span>{secEntries.length} distinct event types</span>
          </div>
        </article>
      </section>

      <section className="pf-table-card" aria-labelledby="sa25-services-title">
        <div className="pf-card__header">
          <h3 id="sa25-services-title" className="pf-card__title">Service Status Checks</h3>
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">{components.length} services</span>
        </div>
        {components.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={20} aria-hidden="true" />
            <p className="pf-state-panel__desc">No service health checks reported.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table--cards-mobile">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th" scope="col">Component</th>
                  <th className="pf-table__th" scope="col">Status</th>
                  <th className="pf-table__th" scope="col">Detail</th>
                  <th className="pf-table__th pf-table__th--numeric" scope="col">Checked At</th>
                </tr>
              </thead>
              <tbody>
                {components.map((comp) => (
                  <tr key={comp.name} className="pf-table__row">
                    <td className="pf-table__td pf-table__cell-mono" data-label="Component">
                      {comp.name.toUpperCase()}
                    </td>
                    <td className="pf-table__td" data-label="Status">
                      <span className={`pf-badge ${comp.ok ? "pf-badge--success" : "pf-badge--danger"}`}>
                        {comp.ok ? "Healthy" : "Degraded"}
                      </span>
                    </td>
                    <td className="pf-table__td" data-label="Detail">
                      {comp.detail || (comp.ok ? "OK" : "Unavailable")}
                    </td>
                    <td className="pf-table__td pf-table__td--numeric" data-label="Checked At">
                      {new Date(comp.checkedAt).toLocaleString("en-IN")}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {recentJobs.length > 0 && (
        <section className="pf-table-card" aria-labelledby="sa25-jobs-title">
          <div className="pf-card__header">
            <h3 id="sa25-jobs-title" className="pf-card__title">Recent Background Jobs</h3>
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{recentJobs.length} jobs</span>
          </div>
          <div className="pf-table-wrap">
            <table className="pf-table pf-table--cards-mobile">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th" scope="col">Job Name</th>
                  <th className="pf-table__th" scope="col">Status</th>
                  <th className="pf-table__th pf-table__th--numeric" scope="col">Started At</th>
                </tr>
              </thead>
              <tbody>
                {recentJobs.map((job) => (
                  <tr key={job.id} className="pf-table__row">
                    <td className="pf-table__td pf-table__cell-mono" data-label="Job Name">{job.jobName}</td>
                    <td className="pf-table__td" data-label="Status">
                      <span className={`pf-badge ${job.status === "SUCCEEDED" || job.status === "OK" ? "pf-badge--success" : "pf-badge--info"}`}>
                        {job.status}
                      </span>
                    </td>
                    <td className="pf-table__td pf-table__td--numeric" data-label="Started At">
                      {new Date(job.startedAt).toLocaleString("en-IN")}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <section className="pf-table-card" aria-labelledby="sa25-sec-title">
        <div className="pf-card__header">
          <h3 id="sa25-sec-title" className="pf-card__title">24h Security Events</h3>
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">{secEntries.length} types</span>
        </div>
        {secEntries.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={20} aria-hidden="true" />
            <p className="pf-state-panel__desc">No security events recorded in the last 24 hours.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table--cards-mobile">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th" scope="col">Event Type</th>
                  <th className="pf-table__th pf-table__th--numeric" scope="col">Count (24h)</th>
                </tr>
              </thead>
              <tbody>
                {secEntries.map(([evt, count]) => (
                  <tr key={evt} className="pf-table__row">
                    <td className="pf-table__td pf-table__cell-mono" data-label="Event Type">{evt}</td>
                    <td className="pf-table__td pf-table__td--numeric" data-label="Count (24h)">{count}</td>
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

export default function SystemHealthPage() {
  return (
    <AppShell
      roleLabel="Super Admin"
      allowedRoles={["SUPER_ADMIN"]}
      navGroups={SA_NAV_GROUPS}
      pageTitle="System Health"
      breadcrumbs={[{ label: "Governance", href: "/sa" }, { label: "SA-25 System Health" }]}
    >
      {(session) => <SystemHealthContent session={session} />}
    </AppShell>
  );
}

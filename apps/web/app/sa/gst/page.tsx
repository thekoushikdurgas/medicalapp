"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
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
import { fetchGstSummaryReport, type GstSummaryRow } from "../../../lib/admin";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import { fetchWarehouses, type WarehouseItem } from "../../../lib/warehouse";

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

function formatInr(value: string | number): string {
  const num = typeof value === "number" ? value : Number(value);
  if (Number.isNaN(num)) return `₹${value}`;
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
}

function downloadFile(filename: string, content: string, mimeType: string) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function GstReportsContent({ session }: { session: AuthPayload }) {
  const today = new Date().toISOString().slice(0, 10);
  const monthStart = `${today.slice(0, 8)}01`;

  const [dateFrom, setDateFrom] = useState(monthStart);
  const [dateTo, setDateTo] = useState(today);
  const [warehouseId, setWarehouseId] = useState("");
  const [hsnQuery, setHsnQuery] = useState("");
  const [warehouses, setWarehouses] = useState<WarehouseItem[]>([]);
  const [rows, setRows] = useState<GstSummaryRow[]>([]);
  const [generatedAt, setGeneratedAt] = useState<string | null>(null);
  const [truncated, setTruncated] = useState(false);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadReport = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [whList, report] = await Promise.all([
        warehouses.length > 0 ? Promise.resolve(warehouses) : fetchWarehouses(session.accessToken),
        fetchGstSummaryReport(dateFrom, dateTo, warehouseId || null, session.accessToken),
      ]);
      if (warehouses.length === 0) setWarehouses(whList);
      setRows(report.rows);
      setGeneratedAt(report.generatedAt);
      setTruncated(report.truncated);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load GST summary report.");
    } finally {
      setLoading(false);
    }
  }, [dateFrom, dateTo, session.accessToken, warehouseId, warehouses]);

  useEffect(() => {
    void loadReport();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const filteredRows = useMemo(() => {
    const q = hsnQuery.trim().toLowerCase();
    if (!q) return rows;
    return rows.filter((row) => row.hsnCode.toLowerCase().includes(q));
  }, [hsnQuery, rows]);

  const totalTaxable = rows.reduce((sum, r) => sum + Number(r.taxableValue || 0), 0);
  const totalCgst = rows.reduce((sum, r) => sum + Number(r.cgstAmount || 0), 0);
  const totalSgst = rows.reduce((sum, r) => sum + Number(r.sgstAmount || 0), 0);
  const totalIgst = rows.reduce((sum, r) => sum + Number(r.igstAmount || 0), 0);
  const totalTax = totalCgst + totalSgst + totalIgst;

  function handleExportCsv() {
    const header = ["HSN Code", "Lines", "Taxable Value", "CGST", "SGST", "IGST", "Total Tax"];
    const lines = [
      header.join(","),
      ...filteredRows.map((r) =>
        [r.hsnCode, r.lineCount, r.taxableValue, r.cgstAmount, r.sgstAmount, r.igstAmount, r.totalTax].join(",")
      ),
    ];
    downloadFile(`gst-hsn-summary-${dateFrom}-to-${dateTo}.csv`, lines.join("\n"), "text/csv;charset=utf-8;");
  }

  function handleExportJson() {
    const payload = {
      period: { dateFrom, dateTo, warehouseId: warehouseId || "ALL" },
      generatedAt,
      totals: {
        taxableValue: totalTaxable.toFixed(2),
        cgstAmount: totalCgst.toFixed(2),
        sgstAmount: totalSgst.toFixed(2),
        igstAmount: totalIgst.toFixed(2),
        totalTax: totalTax.toFixed(2),
      },
      hsnSummary: filteredRows,
    };
    downloadFile(`gstr1-summary-${dateFrom}-to-${dateTo}.json`, JSON.stringify(payload, null, 2), "application/json");
  }

  if (loading) {
    return (
      <section aria-label="Loading GST report" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && rows.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load GST Report</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadReport()}>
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

      {truncated && (
        <div role="status" className="pf-alert pf-alert--warning">
          <span>Result set was truncated at the server limit. Narrow the date range or filter by warehouse for complete totals.</span>
        </div>
      )}

      <header className="pf-page-head">
        <div>
          <h2 className="pf-page-title">B2B Wholesale GST Summary</h2>
          <p className="pf-page-subtitle">
            CGST/SGST and IGST output tax liability grouped by HSN code across issued invoices.
          </p>
        </div>
        <div className="pf-toolbar-group">
          <button
            type="button"
            className="pf-btn pf-btn--primary"
            onClick={handleExportJson}
            disabled={filteredRows.length === 0}
          >
            <Download size={15} aria-hidden="true" />
            <span>Download GSTR-1 JSON</span>
          </button>
        </div>
      </header>

      <div className="pf-toolbar-group">
        <div className="pf-field">
          <label htmlFor="gst-from" className="pf-label">From Date</label>
          <input
            id="gst-from"
            type="date"
            className="pf-input pf-tabular-nums"
            value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)}
          />
        </div>
        <div className="pf-field">
          <label htmlFor="gst-to" className="pf-label">To Date</label>
          <input
            id="gst-to"
            type="date"
            className="pf-input pf-tabular-nums"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
          />
        </div>
        <div className="pf-field">
          <label htmlFor="gst-wh" className="pf-label">Warehouse</label>
          <select
            id="gst-wh"
            className="pf-select"
            value={warehouseId}
            onChange={(e) => setWarehouseId(e.target.value)}
          >
            <option value="">All Warehouses</option>
            {warehouses.map((wh) => (
              <option key={wh.id} value={wh.id}>
                {wh.code} — {wh.name}
              </option>
            ))}
          </select>
        </div>
        <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void loadReport()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Run Report</span>
        </button>
      </div>

      <section className="pf-kpi-grid pf-kpi-grid--3 pf-kpi-grid--flush" aria-label="GST Summary KPIs">
        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Taxable Wholesale Value</span>
          </div>
          <p className="pf-dash-card-value">{formatInr(totalTaxable)}</p>
          <div className="pf-dash-card-meta">
            <span>{rows.length} HSN groups</span>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Output CGST + SGST</span>
          </div>
          <p className="pf-dash-card-value">{formatInr(totalCgst + totalSgst)}</p>
          <div className="pf-dash-card-meta">
            <span>CGST {formatInr(totalCgst)} · SGST {formatInr(totalSgst)}</span>
          </div>
        </article>

        <article className="pf-dash-card">
          <div className="pf-dash-card-head">
            <span className="pf-dash-card-eyebrow">Total GST (incl. IGST)</span>
          </div>
          <p className="pf-dash-card-value">{formatInr(totalTax)}</p>
          <div className="pf-dash-card-meta">
            <span>IGST {formatInr(totalIgst)}</span>
          </div>
        </article>
      </section>

      <section className="pf-table-card" aria-labelledby="sa18-table-title">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <div className="pf-search">
              <span className="pf-search__icon" aria-hidden="true">
                <Search size={15} strokeWidth={1.75} />
              </span>
              <input
                type="search"
                className="pf-search__input pf-search__input--sm"
                placeholder="Filter HSN code..."
                aria-label="Filter HSN code"
                value={hsnQuery}
                onChange={(e) => setHsnQuery(e.target.value)}
              />
            </div>
          </div>
          <div className="pf-table-toolbar__actions">
            <span id="sa18-table-title" className="pf-badge pf-badge--info pf-tabular-nums">
              {filteredRows.length} HSN groups
            </span>
            <button
              type="button"
              className="pf-btn pf-btn--secondary pf-btn--sm"
              onClick={handleExportCsv}
              disabled={filteredRows.length === 0}
            >
              <Download size={14} aria-hidden="true" />
              <span>Export HSN CSV</span>
            </button>
          </div>
        </div>

        {filteredRows.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={20} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Matching HSN Records</h3>
            <p className="pf-state-panel__desc">
              {rows.length === 0
                ? "No issued invoice lines found in this date range."
                : "No HSN groups match your current search filter."}
            </p>
            {hsnQuery && (
              <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => setHsnQuery("")}>
                Clear Search
              </button>
            )}
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table--cards-mobile">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th" scope="col">HSN Code</th>
                  <th className="pf-table__th pf-table__th--numeric" scope="col">Lines</th>
                  <th className="pf-table__th pf-table__th--numeric" scope="col">Taxable Value</th>
                  <th className="pf-table__th pf-table__th--numeric" scope="col">CGST</th>
                  <th className="pf-table__th pf-table__th--numeric" scope="col">SGST</th>
                  <th className="pf-table__th pf-table__th--numeric" scope="col">IGST</th>
                  <th className="pf-table__th pf-table__th--numeric" scope="col">Total Tax</th>
                </tr>
              </thead>
              <tbody>
                {filteredRows.map((row) => (
                  <tr key={row.hsnCode} className="pf-table__row">
                    <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary" data-label="HSN Code">
                      {row.hsnCode}
                    </td>
                    <td className="pf-table__td pf-table__td--numeric" data-label="Lines">
                      {row.lineCount}
                    </td>
                    <td className="pf-table__td pf-table__td--numeric" data-label="Taxable Value">
                      {formatInr(row.taxableValue)}
                    </td>
                    <td className="pf-table__td pf-table__td--numeric" data-label="CGST">
                      {formatInr(row.cgstAmount)}
                    </td>
                    <td className="pf-table__td pf-table__td--numeric" data-label="SGST">
                      {formatInr(row.sgstAmount)}
                    </td>
                    <td className="pf-table__td pf-table__td--numeric" data-label="IGST">
                      {formatInr(row.igstAmount)}
                    </td>
                    <td className="pf-table__td pf-table__td--numeric" data-label="Total Tax">
                      {formatInr(row.totalTax)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <div className="pf-pagination" aria-label="HSN GST summary summary">
          <span className="pf-pagination__summary pf-tabular-nums">
            Showing {filteredRows.length} of {rows.length} HSN groups
            {generatedAt ? ` · Generated ${new Date(generatedAt).toLocaleString("en-IN")}` : ""}
          </span>
        </div>
      </section>
    </div>
  );
}

export default function GstReportsPage() {
  return (
    <AppShell
      roleLabel="Super Admin"
      allowedRoles={["SUPER_ADMIN"]}
      navGroups={SA_NAV_GROUPS}
      pageTitle="GST Reports"
      breadcrumbs={[{ label: "Governance", href: "/sa" }, { label: "SA-18 GST Reports" }]}
    >
      {(session) => <GstReportsContent session={session} />}
    </AppShell>
  );
}

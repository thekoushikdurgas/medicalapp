"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  Activity,
  Building2,
  FileSpreadsheet,
  GitBranch,
  LayoutDashboard,
  Percent,
  RefreshCw,
  Save,
  ScrollText,
  Settings,
  Shield,
  Users,
} from "lucide-react";
import type { ActiveStatus } from "../../../../../packages/contracts/src/index";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  fetchBranches,
  fetchOrganizationProfile,
  updateTaxAndSystemSettings,
  upsertBranch,
  upsertOrganization,
  type BranchItem,
  type OrganizationItem,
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

type SettingsTab = "organization" | "branches" | "tax";

function SaSettingsContent({ session }: { session: AuthPayload }) {
  const [activeTab, setActiveTab] = useState<SettingsTab>("organization");
  const [org, setOrg] = useState<OrganizationItem | null>(null);
  const [branches, setBranches] = useState<BranchItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  // Organization form state
  const [legalName, setLegalName] = useState("");
  const [tradeName, setTradeName] = useState("");
  const [pan, setPan] = useState("");
  const [drugLicenceNo, setDrugLicenceNo] = useState("");
  const [orgEmail, setOrgEmail] = useState("");
  const [orgPhone, setOrgPhone] = useState("");
  const [orgCity, setOrgCity] = useState("");
  const [orgStateCode, setOrgStateCode] = useState("");
  const [orgPincode, setOrgPincode] = useState("");
  const [savingOrg, setSavingOrg] = useState(false);

  // Branch form state
  const [branchId, setBranchId] = useState<string | null>(null);
  const [branchExpectedVersion, setBranchExpectedVersion] = useState<number | null>(null);
  const [branchCode, setBranchCode] = useState("");
  const [branchName, setBranchName] = useState("");
  const [branchStatus, setBranchStatus] = useState<ActiveStatus>("ACTIVE");
  const [branchPhone, setBranchPhone] = useState("");
  const [branchCity, setBranchCity] = useState("");
  const [branchStateCode, setBranchStateCode] = useState("");
  const [savingBranch, setSavingBranch] = useState(false);

  // Tax & system setting update state
  const [taxCode, setTaxCode] = useState("");
  const [taxName, setTaxName] = useState("");
  const [taxRate, setTaxRate] = useState("");
  const [taxEffectiveFrom, setTaxEffectiveFrom] = useState(new Date().toISOString().slice(0, 10));
  const [settingKey, setSettingKey] = useState("");
  const [settingValue, setSettingValue] = useState("");
  const [settingsReason, setSettingsReason] = useState("");
  const [savingSettings, setSavingSettings] = useState(false);

  const loadData = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [orgRes, branchRes] = await Promise.allSettled([
        fetchOrganizationProfile(session.accessToken),
        fetchBranches(session.accessToken),
      ]);
      if (orgRes.status === "fulfilled") {
        const orgProfile = orgRes.value;
        setOrg(orgProfile);
        setLegalName(orgProfile.legalName);
        setTradeName(orgProfile.tradeName || "");
        setPan(orgProfile.pan || "");
        setDrugLicenceNo(orgProfile.drugLicenceNo || "");
        setOrgEmail(orgProfile.email || "");
        setOrgPhone(orgProfile.phone || "");
        setOrgCity(orgProfile.city || "");
        setOrgStateCode(orgProfile.stateCode || "");
        setOrgPincode(orgProfile.pincode || "");
      } else {
        setOrg(null);
      }
      if (branchRes.status === "fulfilled") {
        setBranches(branchRes.value);
      } else {
        setErrorMessage(
          branchRes.reason instanceof ApiClientError
            ? branchRes.reason.message
            : "Unable to load branches."
        );
      }
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load governance settings.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  async function handleSaveOrg(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);
    if (!legalName.trim()) {
      setErrorMessage("Organization legal name is required.");
      return;
    }
    setSavingOrg(true);
    try {
      const saved = await upsertOrganization(
        {
          expectedVersion: org?.version ?? null,
          legalName: legalName.trim(),
          tradeName: tradeName.trim() || null,
          pan: pan.trim() || null,
          drugLicenceNo: drugLicenceNo.trim() || null,
          email: orgEmail.trim() || null,
          phone: orgPhone.trim() || null,
          city: orgCity.trim() || null,
          stateCode: orgStateCode.trim() || null,
          pincode: orgPincode.trim() || null,
        },
        session.accessToken
      );
      setOrg(saved);
      setStatusMessage(`Organization profile "${saved.legalName}" saved (v${saved.version}).`);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to save organization profile.");
    } finally {
      setSavingOrg(false);
    }
  }

  function editBranch(b: BranchItem) {
    setBranchId(b.id);
    setBranchExpectedVersion(b.version);
    setBranchCode(b.code);
    setBranchName(b.name);
    setBranchStatus(b.status);
    setBranchPhone(b.phone || "");
    setBranchCity(b.city || "");
    setBranchStateCode(b.stateCode || "");
  }

  function resetBranchForm() {
    setBranchId(null);
    setBranchExpectedVersion(null);
    setBranchCode("");
    setBranchName("");
    setBranchStatus("ACTIVE");
    setBranchPhone("");
    setBranchCity("");
    setBranchStateCode("");
  }

  async function handleSaveBranch(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);
    if (!branchCode.trim() || !branchName.trim()) {
      setErrorMessage("Branch code and name are required.");
      return;
    }
    setSavingBranch(true);
    try {
      const saved = await upsertBranch(
        {
          id: branchId,
          expectedVersion: branchExpectedVersion,
          code: branchCode.trim(),
          name: branchName.trim(),
          status: branchStatus,
          phone: branchPhone.trim() || null,
          city: branchCity.trim() || null,
          stateCode: branchStateCode.trim() || null,
        },
        session.accessToken
      );
      setStatusMessage(`Branch "${saved.code} — ${saved.name}" saved.`);
      resetBranchForm();
      const updatedBranches = await fetchBranches(session.accessToken);
      setBranches(updatedBranches);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to save branch.");
    } finally {
      setSavingBranch(false);
    }
  }

  async function handleSaveTaxAndSettings(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);

    if (!settingsReason.trim()) {
      setErrorMessage("An audit reason is required to update tax rates or system settings.");
      return;
    }

    const taxRates =
      taxCode.trim() && taxName.trim() && taxRate.trim()
        ? [
            {
              code: taxCode.trim(),
              name: taxName.trim(),
              rate: taxRate.trim(),
              effectiveFrom: taxEffectiveFrom,
            },
          ]
        : undefined;

    let settings: Array<{ key: string; value: unknown }> | undefined;
    if (settingKey.trim()) {
      let parsedValue: unknown = settingValue.trim();
      try {
        parsedValue = JSON.parse(settingValue);
      } catch {
        // Keep string value if not JSON
      }
      settings = [{ key: settingKey.trim(), value: parsedValue }];
    }

    if (!taxRates && !settings) {
      setErrorMessage("Enter a tax rate slab or a system setting key/value to update.");
      return;
    }

    setSavingSettings(true);
    try {
      const payload = await updateTaxAndSystemSettings(
        { taxRates, settings, reason: settingsReason.trim() },
        session.accessToken
      );
      setStatusMessage(
        `Settings updated (${payload.taxRates.length} tax slabs, ${payload.settings.length} settings returned).`
      );
      setTaxCode("");
      setTaxName("");
      setTaxRate("");
      setSettingKey("");
      setSettingValue("");
      setSettingsReason("");
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to update tax/system settings.");
    } finally {
      setSavingSettings(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading governance settings" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && !org) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Platform Settings</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadData()}>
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
          <p className="pf-page-subtitle">
            Configure organization identity, operating branches, GST tax slabs, and audited system policies.
          </p>
        </div>
        <div className="pf-cluster-sm">
          <button type="button" className="pf-btn pf-btn--outline" onClick={() => void loadData()}>
            <RefreshCw size={15} aria-hidden="true" />
            <span>Reload</span>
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

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Platform settings sections">
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "organization"}
          className={`pf-tabs__tab ${activeTab === "organization" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("organization")}
        >
          <Building2 size={15} aria-hidden="true" />
          <span>Organization &amp; Identity</span>
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "branches"}
          className={`pf-tabs__tab ${activeTab === "branches" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("branches")}
        >
          <GitBranch size={15} aria-hidden="true" />
          <span>Branches &amp; Hubs</span>
          <span className="pf-tabs__count pf-tabular-nums">{branches.length}</span>
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "tax"}
          className={`pf-tabs__tab ${activeTab === "tax" ? "pf-tabs__tab--active" : ""}`}
          onClick={() => setActiveTab("tax")}
        >
          <Percent size={15} aria-hidden="true" />
          <span>Tax &amp; System Rules</span>
        </button>
      </div>

      {activeTab === "organization" && (
        <section className="pf-card" role="tabpanel" aria-label="Organization profile">
          <div className="pf-card__header">
            <div className="pf-cluster-sm">
              <Building2 size={18} aria-hidden="true" />
              <div>
                <h2 className="pf-card__title">Organization &amp; Legal Identity</h2>
                <p className="pf-card__subtitle">
                  Company legal identity, drug licence, and tax registration metadata.
                </p>
              </div>
            </div>
            {org && (
              <span className="pf-badge pf-badge--neutral pf-font-mono pf-tabular-nums">
                v{org.version}
              </span>
            )}
          </div>

          <div className="pf-card__body">
            <form className="pf-section-stack" onSubmit={handleSaveOrg}>
              <div className="pf-form-grid">
                <div className="pf-field">
                  <label htmlFor="org-legal" className="pf-label">
                    Legal Name <span className="pf-label__required">*</span>
                  </label>
                  <input
                    id="org-legal"
                    className="pf-input"
                    value={legalName}
                    onChange={(e) => setLegalName(e.target.value)}
                    required
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="org-trade" className="pf-label">Trade Name</label>
                  <input
                    id="org-trade"
                    className="pf-input"
                    value={tradeName}
                    onChange={(e) => setTradeName(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="org-pan" className="pf-label">PAN</label>
                  <input
                    id="org-pan"
                    className="pf-input pf-font-mono"
                    value={pan}
                    onChange={(e) => setPan(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="org-dl" className="pf-label">Drug Licence No.</label>
                  <input
                    id="org-dl"
                    className="pf-input pf-font-mono"
                    value={drugLicenceNo}
                    onChange={(e) => setDrugLicenceNo(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="org-email" className="pf-label">Email</label>
                  <input
                    id="org-email"
                    type="email"
                    className="pf-input"
                    value={orgEmail}
                    onChange={(e) => setOrgEmail(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="org-phone" className="pf-label">Phone</label>
                  <input
                    id="org-phone"
                    className="pf-input pf-tabular-nums"
                    value={orgPhone}
                    onChange={(e) => setOrgPhone(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="org-city" className="pf-label">City</label>
                  <input
                    id="org-city"
                    className="pf-input"
                    value={orgCity}
                    onChange={(e) => setOrgCity(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="org-state" className="pf-label">State Code</label>
                  <input
                    id="org-state"
                    className="pf-input pf-font-mono"
                    value={orgStateCode}
                    onChange={(e) => setOrgStateCode(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="org-pin" className="pf-label">Pincode</label>
                  <input
                    id="org-pin"
                    className="pf-input pf-tabular-nums"
                    value={orgPincode}
                    onChange={(e) => setOrgPincode(e.target.value)}
                  />
                </div>
              </div>
              <div className="pf-form-actions">
                <button type="submit" className="pf-btn pf-btn--primary" disabled={savingOrg}>
                  <Save size={15} aria-hidden="true" />
                  <span>{savingOrg ? "Saving..." : "Save Organization"}</span>
                </button>
              </div>
            </form>
          </div>
        </section>
      )}

      {activeTab === "branches" && (
        <section className="pf-card" role="tabpanel" aria-label="Operating branches">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">Operating Branches</h2>
              <p className="pf-card__subtitle">Manage regional branches above distribution warehouses.</p>
            </div>
            {branchId && (
              <button type="button" className="pf-btn pf-btn--ghost pf-btn--sm" onClick={resetBranchForm}>
                New Branch
              </button>
            )}
          </div>
          <div className="pf-card__body pf-section-stack">
            <form className="pf-section-stack" onSubmit={handleSaveBranch}>
              <div className="pf-form-grid">
                <div className="pf-field">
                  <label htmlFor="br-code" className="pf-label">
                    Branch Code <span className="pf-label__required">*</span>
                  </label>
                  <input
                    id="br-code"
                    className="pf-input pf-font-mono"
                    value={branchCode}
                    onChange={(e) => setBranchCode(e.target.value)}
                    required
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="br-name" className="pf-label">
                    Branch Name <span className="pf-label__required">*</span>
                  </label>
                  <input
                    id="br-name"
                    className="pf-input"
                    value={branchName}
                    onChange={(e) => setBranchName(e.target.value)}
                    required
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="br-status" className="pf-label">Status</label>
                  <select
                    id="br-status"
                    className="pf-select"
                    value={branchStatus}
                    onChange={(e) => setBranchStatus(e.target.value as ActiveStatus)}
                  >
                    <option value="ACTIVE">ACTIVE</option>
                    <option value="INACTIVE">INACTIVE</option>
                  </select>
                </div>
                <div className="pf-field">
                  <label htmlFor="br-city" className="pf-label">City</label>
                  <input
                    id="br-city"
                    className="pf-input"
                    value={branchCity}
                    onChange={(e) => setBranchCity(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="br-state" className="pf-label">State Code</label>
                  <input
                    id="br-state"
                    className="pf-input pf-font-mono"
                    value={branchStateCode}
                    onChange={(e) => setBranchStateCode(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="br-phone" className="pf-label">Phone</label>
                  <input
                    id="br-phone"
                    className="pf-input pf-tabular-nums"
                    value={branchPhone}
                    onChange={(e) => setBranchPhone(e.target.value)}
                  />
                </div>
              </div>
              <div className="pf-form-actions">
                <button type="submit" className="pf-btn pf-btn--primary" disabled={savingBranch}>
                  <Save size={15} aria-hidden="true" />
                  <span>{savingBranch ? "Saving..." : branchId ? "Update Branch" : "Add Branch"}</span>
                </button>
              </div>
            </form>

            {branches.length === 0 ? (
              <div className="pf-state-panel pf-state-panel--centered">
                <p className="pf-state-panel__desc">No operating branches configured yet.</p>
              </div>
            ) : (
              <div className="pf-table-wrap">
                <table className="pf-table">
                  <thead className="pf-table__head">
                    <tr>
                      <th className="pf-table__th">Code</th>
                      <th className="pf-table__th">Name</th>
                      <th className="pf-table__th">City / State</th>
                      <th className="pf-table__th">Status</th>
                      <th className="pf-table__th pf-table__th--actions">Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {branches.map((b) => (
                      <tr key={b.id} className="pf-table__row">
                        <td className="pf-table__td pf-table__cell-mono">{b.code}</td>
                        <td className="pf-table__td">{b.name}</td>
                        <td className="pf-table__td">
                          {[b.city, b.stateCode].filter(Boolean).join(", ") || "—"}
                        </td>
                        <td className="pf-table__td">
                          <span className={`pf-badge ${b.status === "ACTIVE" ? "pf-badge--success" : "pf-badge--neutral"}`}>
                            {b.status}
                          </span>
                        </td>
                        <td className="pf-table__td pf-table__td--actions">
                          <button
                            type="button"
                            className="pf-btn pf-btn--outline pf-btn--sm"
                            onClick={() => editBranch(b)}
                          >
                            Edit
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </section>
      )}

      {activeTab === "tax" && (
        <section className="pf-card" role="tabpanel" aria-label="Tax slabs and system settings">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">Tax Slabs &amp; System Settings</h2>
              <p className="pf-card__subtitle">Every governance change is audited with an explicit reason.</p>
            </div>
          </div>
          <div className="pf-card__body">
            <form className="pf-section-stack" onSubmit={handleSaveTaxAndSettings}>
              <div className="pf-form-grid">
                <div className="pf-field">
                  <label htmlFor="tax-code" className="pf-label">Tax Slab Code</label>
                  <input
                    id="tax-code"
                    className="pf-input pf-font-mono"
                    placeholder="e.g. GST12"
                    value={taxCode}
                    onChange={(e) => setTaxCode(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="tax-name" className="pf-label">Tax Slab Name</label>
                  <input
                    id="tax-name"
                    className="pf-input"
                    placeholder="e.g. GST 12%"
                    value={taxName}
                    onChange={(e) => setTaxName(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="tax-rate" className="pf-label">Rate (%)</label>
                  <input
                    id="tax-rate"
                    className="pf-input pf-tabular-nums"
                    placeholder="12.00"
                    value={taxRate}
                    onChange={(e) => setTaxRate(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="tax-from" className="pf-label">Effective From</label>
                  <input
                    id="tax-from"
                    type="date"
                    className="pf-input pf-tabular-nums"
                    value={taxEffectiveFrom}
                    onChange={(e) => setTaxEffectiveFrom(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="sys-key" className="pf-label">System Setting Key</label>
                  <input
                    id="sys-key"
                    className="pf-input pf-font-mono"
                    placeholder="e.g. delivery.sla_minutes"
                    value={settingKey}
                    onChange={(e) => setSettingKey(e.target.value)}
                  />
                </div>
                <div className="pf-field">
                  <label htmlFor="sys-val" className="pf-label">System Setting Value (JSON or text)</label>
                  <input
                    id="sys-val"
                    className="pf-input pf-font-mono"
                    placeholder="e.g. 120"
                    value={settingValue}
                    onChange={(e) => setSettingValue(e.target.value)}
                  />
                </div>
                <div className="pf-field" style={{ gridColumn: "1 / -1" }}>
                  <label htmlFor="settings-reason" className="pf-label">
                    Audit Reason <span className="pf-label__required">*</span>
                  </label>
                  <input
                    id="settings-reason"
                    className="pf-input"
                    placeholder="Reason for governance configuration change..."
                    value={settingsReason}
                    onChange={(e) => setSettingsReason(e.target.value)}
                    required
                  />
                </div>
              </div>

              <div className="pf-form-actions">
                <button type="submit" className="pf-btn pf-btn--primary" disabled={savingSettings}>
                  <Save size={15} aria-hidden="true" />
                  <span>{savingSettings ? "Applying..." : "Apply Settings"}</span>
                </button>
              </div>
            </form>
          </div>
        </section>
      )}
    </div>
  );
}

export default function SuperAdminSettingsPage() {
  return (
    <AppShell
      roleLabel="Super Admin"
      allowedRoles={["SUPER_ADMIN"]}
      navGroups={SA_NAV_GROUPS}
      pageTitle="Platform Settings Hub"
      breadcrumbs={[{ label: "Governance", href: "/sa" }, { label: "SA-20 Settings" }]}
    >
      {(session) => <SaSettingsContent session={session} />}
    </AppShell>
  );
}

"use client";

import { useState, type FormEvent } from "react";
import { Bell, KeyRound, LifeBuoy, Palette, Save, Settings } from "lucide-react";
import type { RoleCode, ThemeMode } from "../../../../packages/contracts/src/index";
import { AppShell, type NavGroup } from "../../components/AppShell";
import { ApiClientError } from "../../lib/api";
import type { AuthPayload } from "../../lib/auth";
import { changeMyPassword, updateMyPreferences } from "../../lib/public";

const ALL_ROLES: RoleCode[] = ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER"];

const ACCOUNT_NAV_GROUPS: NavGroup[] = [
  {
    title: "Account & Support",
    items: [
      { label: "Preferences & Security", href: "/settings", icon: <Settings size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Notifications Inbox", href: "/notifications", icon: <Bell size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Help & Support", href: "/support", icon: <LifeBuoy size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
];

function AccountSettingsContent({ session }: { session: AuthPayload }) {
  const [theme, setTheme] = useState<ThemeMode>("light");
  const [language, setLanguage] = useState<"en" | "bn">("en");
  const [compactTables, setCompactTables] = useState(false);
  const [prefSaving, setPrefSaving] = useState(false);
  const [prefMessage, setPrefMessage] = useState<string | null>(null);
  const [prefError, setPrefError] = useState<string | null>(null);

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [pwdSaving, setPwdSaving] = useState(false);
  const [pwdMessage, setPwdMessage] = useState<string | null>(null);
  const [pwdError, setPwdError] = useState<string | null>(null);

  async function handlePreferencesSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setPrefError(null);
    setPrefMessage(null);
    setPrefSaving(true);
    try {
      const updated = await updateMyPreferences(
        theme,
        { language, compactTables },
        session.accessToken
      );
      if (updated.theme === "dark" || updated.theme === "light") {
        document.documentElement.setAttribute("data-theme", updated.theme);
        try {
          localStorage.setItem("pf-theme", updated.theme);
        } catch {
          // Ignore storage errors
        }
      }
      document.documentElement.lang = language;
      try {
        localStorage.setItem("pf-lang", language);
      } catch {
        // Ignore storage errors
      }
      setPrefMessage(`Preferences saved (theme: ${updated.theme}).`);
    } catch (err) {
      setPrefError(err instanceof ApiClientError ? err.message : "Unable to update preferences.");
    } finally {
      setPrefSaving(false);
    }
  }

  async function handlePasswordSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setPwdError(null);
    setPwdMessage(null);

    if (!currentPassword || !newPassword) {
      setPwdError("Current password and new password are required.");
      return;
    }
    if (newPassword.length < 8) {
      setPwdError("New password must be at least 8 characters.");
      return;
    }
    if (newPassword !== confirmPassword) {
      setPwdError("New password and confirmation do not match.");
      return;
    }

    setPwdSaving(true);
    try {
      const ok = await changeMyPassword(currentPassword, newPassword, session.accessToken);
      if (ok) {
        setPwdMessage("Password updated successfully.");
        setCurrentPassword("");
        setNewPassword("");
        setConfirmPassword("");
      } else {
        setPwdError("Password change was rejected.");
      }
    } catch (err) {
      setPwdError(err instanceof ApiClientError ? err.message : "Unable to change password.");
    } finally {
      setPwdSaving(false);
    }
  }

  return (
    <div className="pf-section-stack">
      <div className="pf-card">
        <div className="pf-card__header">
          <div className="pf-cluster-sm">
            <Palette size={18} aria-hidden="true" />
            <div>
              <h2 className="pf-card__title">Display &amp; Locale Preferences</h2>
              <p className="pf-card__subtitle">
                Signed in as {session.user.displayName} ({session.user.roleCode})
              </p>
            </div>
          </div>
        </div>

        <div className="pf-card__body">
          {prefError && (
            <div role="alert" className="pf-alert pf-alert--danger">
              <span>{prefError}</span>
            </div>
          )}
          {prefMessage && (
            <div role="status" className="pf-alert pf-alert--success">
              <span>{prefMessage}</span>
            </div>
          )}

          <form className="pf-section-stack" onSubmit={handlePreferencesSubmit}>
            <div className="pf-form-grid">
              <div className="pf-field">
                <label htmlFor="pref-theme" className="pf-label">Theme Mode</label>
                <select
                  id="pref-theme"
                  className="pf-select"
                  value={theme}
                  onChange={(e) => setTheme(e.target.value as ThemeMode)}
                >
                  <option value="light">Light (Slate / Emerald)</option>
                  <option value="dark">Dark (Slate Night)</option>
                  <option value="system">System Default</option>
                </select>
              </div>

              <div className="pf-field">
                <label htmlFor="pref-lang" className="pf-label">Interface Language</label>
                <select
                  id="pref-lang"
                  className="pf-select"
                  value={language}
                  onChange={(e) => setLanguage(e.target.value as "en" | "bn")}
                >
                  <option value="en">English (en)</option>
                  <option value="bn">বাংলা (bn)</option>
                </select>
              </div>
            </div>

            <label className="pf-checkbox">
              <input
                type="checkbox"
                className="pf-checkbox__control"
                checked={compactTables}
                onChange={(e) => setCompactTables(e.target.checked)}
              />
              <span>Prefer compact table density</span>
            </label>

            <div>
              <button type="submit" className="pf-btn pf-btn--primary" disabled={prefSaving}>
                <Save size={15} aria-hidden="true" />
                <span>{prefSaving ? "Saving..." : "Save Preferences"}</span>
              </button>
            </div>
          </form>
        </div>
      </div>

      <div className="pf-card">
        <div className="pf-card__header">
          <div className="pf-cluster-sm">
            <KeyRound size={18} aria-hidden="true" />
            <div>
              <h2 className="pf-card__title">Change Password</h2>
              <p className="pf-card__subtitle">Update your account password. Minimum 8 characters.</p>
            </div>
          </div>
        </div>

        <div className="pf-card__body">
          {pwdError && (
            <div role="alert" className="pf-alert pf-alert--danger">
              <span>{pwdError}</span>
            </div>
          )}
          {pwdMessage && (
            <div role="status" className="pf-alert pf-alert--success">
              <span>{pwdMessage}</span>
            </div>
          )}

          <form className="pf-section-stack" onSubmit={handlePasswordSubmit}>
            <div className="pf-form-grid">
              <div className="pf-field">
                <label htmlFor="pwd-current" className="pf-label">Current Password</label>
                <input
                  id="pwd-current"
                  type="password"
                  className="pf-input"
                  value={currentPassword}
                  onChange={(e) => setCurrentPassword(e.target.value)}
                  required
                />
              </div>
              <div className="pf-field">
                <label htmlFor="pwd-new" className="pf-label">New Password</label>
                <input
                  id="pwd-new"
                  type="password"
                  className="pf-input"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  required
                />
              </div>
              <div className="pf-field">
                <label htmlFor="pwd-confirm" className="pf-label">Confirm New Password</label>
                <input
                  id="pwd-confirm"
                  type="password"
                  className="pf-input"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                />
              </div>
            </div>

            <div>
              <button type="submit" className="pf-btn pf-btn--primary" disabled={pwdSaving}>
                <KeyRound size={15} aria-hidden="true" />
                <span>{pwdSaving ? "Updating..." : "Change Password"}</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

export default function SettingsPage() {
  return (
    <AppShell
      roleLabel="Account"
      allowedRoles={ALL_ROLES}
      navGroups={ACCOUNT_NAV_GROUPS}
      pageTitle="Account Settings"
      breadcrumbs={[{ label: "Home", href: "/" }, { label: "Settings" }]}
    >
      {(session) => <AccountSettingsContent session={session} />}
    </AppShell>
  );
}

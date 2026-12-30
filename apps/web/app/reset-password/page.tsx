"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { ArrowLeft, Check, Eye, EyeOff, KeyRound, Lock, ShieldCheck } from "lucide-react";
import { ThemeLangBar } from "../../components/ThemeLangBar";
import { ApiClientError } from "../../lib/api";
import { completePasswordReset } from "../../lib/auth";

type ResetTab = "form" | "rules";

export default function ResetPasswordPage() {
  const [activeTab, setActiveTab] = useState<ResetTab>("form");
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setSuccessMessage(null);

    if (!token.trim() || !newPassword) {
      setErrorMessage("Please enter your reset token and new password.");
      return;
    }
    if (newPassword.length < 8) {
      setErrorMessage("Password must be at least 8 characters long.");
      return;
    }
    if (newPassword !== confirmPassword) {
      setErrorMessage("Passwords do not match.");
      return;
    }

    setLoading(true);
    try {
      await completePasswordReset(token.trim(), newPassword);
      setSuccessMessage("Password updated. Existing active sessions have been signed out.");
    } catch (err) {
      if (err instanceof ApiClientError) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Unable to reset password. Please retry.");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="pf-auth-shell">
      <header className="pf-auth-shell__topbar">
        <Link href="/login" className="pf-link pf-link--subtle">
          <ArrowLeft className="pf-btn__icon" size={16} strokeWidth={1.75} aria-hidden="true" />
          <span>Back to Sign In</span>
        </Link>
        <ThemeLangBar />
      </header>

      <main id="rp-main" className="pf-auth-shell__main">
        <div className="pf-card">
          <div className="pf-auth-card__body">
            <div className="pf-auth-card__brand-mark">
              <ShieldCheck className="pf-icon pf-btn__icon" size={20} strokeWidth={1.75} aria-hidden="true" />
            </div>
            <div>
              <h1 className="pf-auth-card__title">Set a new password</h1>
              <p className="pf-auth-card__subtitle pf-auth-card__subtitle--spaced">
                Choose a strong password. Existing active sessions will be signed out once updated.
              </p>
            </div>

            <div className="pf-tabs pf-tabs--pills pf-tabs--full" role="tablist" aria-label="Password reset view">
              <button
                type="button"
                role="tab"
                id="rp-btn-form"
                aria-selected={activeTab === "form"}
                aria-controls="rp-tab-form"
                className={`pf-tabs__tab ${activeTab === "form" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setActiveTab("form")}
              >
                <span>New Password</span>
              </button>
              <button
                type="button"
                role="tab"
                id="rp-btn-rules"
                aria-selected={activeTab === "rules"}
                aria-controls="rp-tab-rules"
                className={`pf-tabs__tab ${activeTab === "rules" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setActiveTab("rules")}
              >
                <span>Security Rules</span>
              </button>
            </div>

            <div className="pf-tab-panels">
              {activeTab === "form" && (
                <div id="rp-tab-form" className="pf-tabpanel pf-tabpanel--flush" role="tabpanel" aria-labelledby="rp-btn-form">
                  <form onSubmit={handleSubmit} noValidate className="pf-auth-card__form">
                    {errorMessage && (
                      <div role="alert" className="pf-alert pf-alert--danger">
                        <span>{errorMessage}</span>
                      </div>
                    )}
                    {successMessage && (
                      <div role="status" className="pf-alert pf-alert--success">
                        <span>
                          {successMessage}{" "}
                          <Link href="/login" className="pf-link">
                            Sign in
                          </Link>
                        </span>
                      </div>
                    )}

                    <div className="pf-field">
                      <label htmlFor="rp-token" className="pf-label">
                        Reset Token <span className="pf-label__required">*</span>
                      </label>
                      <input
                        id="rp-token"
                        type="text"
                        placeholder="Paste reset token"
                        value={token}
                        onChange={(e) => setToken(e.target.value)}
                        disabled={loading}
                        required
                        className="pf-input pf-font-mono"
                      />
                    </div>

                    <div className="pf-field">
                      <label htmlFor="rp-new-password" className="pf-label">
                        New Password <span className="pf-label__required">*</span>
                      </label>
                      <div className="pf-input-group">
                        <span className="pf-input-group__addon" aria-hidden="true">
                          <Lock size={14} strokeWidth={1.75} />
                        </span>
                        <input
                          id="rp-new-password"
                          type={showNewPassword ? "text" : "password"}
                          autoComplete="new-password"
                          minLength={8}
                          placeholder="Minimum 8 characters"
                          value={newPassword}
                          onChange={(e) => setNewPassword(e.target.value)}
                          disabled={loading}
                          required
                          className="pf-input"
                        />
                        <button
                          type="button"
                          className="pf-input-group__addon"
                          aria-label={showNewPassword ? "Hide new password" : "Show new password"}
                          aria-pressed={showNewPassword}
                          onClick={() => setShowNewPassword((prev) => !prev)}
                        >
                          {showNewPassword ? <EyeOff size={14} strokeWidth={1.75} aria-hidden="true" /> : <Eye size={14} strokeWidth={1.75} aria-hidden="true" />}
                        </button>
                      </div>
                      <span className="pf-label__hint">
                        Include uppercase, lowercase, and at least one number.
                      </span>
                    </div>

                    <div className="pf-field">
                      <label htmlFor="rp-confirm-password" className="pf-label">
                        Confirm New Password <span className="pf-label__required">*</span>
                      </label>
                      <div className="pf-input-group">
                        <span className="pf-input-group__addon" aria-hidden="true">
                          <Check size={14} strokeWidth={1.75} />
                        </span>
                        <input
                          id="rp-confirm-password"
                          type={showConfirmPassword ? "text" : "password"}
                          autoComplete="new-password"
                          minLength={8}
                          placeholder="Re-enter new password"
                          value={confirmPassword}
                          onChange={(e) => setConfirmPassword(e.target.value)}
                          disabled={loading}
                          required
                          className="pf-input"
                        />
                        <button
                          type="button"
                          className="pf-input-group__addon"
                          aria-label={showConfirmPassword ? "Hide confirm password" : "Show confirm password"}
                          aria-pressed={showConfirmPassword}
                          onClick={() => setShowConfirmPassword((prev) => !prev)}
                        >
                          {showConfirmPassword ? <EyeOff size={14} strokeWidth={1.75} aria-hidden="true" /> : <Eye size={14} strokeWidth={1.75} aria-hidden="true" />}
                        </button>
                      </div>
                    </div>

                    <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Password update actions">
                      <button
                        type="submit"
                        disabled={loading}
                        className={`pf-btn pf-btn--primary pf-btn--flex ${loading ? "is-loading" : ""}`}
                      >
                        {loading ? "Updating Password..." : "Update Password"}
                      </button>
                      <Link href="/login" className="pf-btn pf-btn--outline">
                        Sign In
                      </Link>
                    </div>
                  </form>
                </div>
              )}

              {activeTab === "rules" && (
                <div id="rp-tab-rules" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="rp-btn-rules">
                  <div className="pf-item-group pf-item-group--cards">
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media" aria-hidden="true">
                          <KeyRound size={15} strokeWidth={1.75} />
                        </span>
                        <div className="pf-item-group__body">
                          <div className="pf-item-group__title">8+ Characters &amp; Mixed Case</div>
                          <div className="pf-item-group__meta">
                            Active sessions on other devices are revoked immediately upon reset.
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </main>

      <footer className="pf-auth-shell__footer">
        <span className="pf-auth-copyright">© 2026 Pharmacy Fantasy</span>
      </footer>
    </div>
  );
}

"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { ArrowLeft, Check, Eye, EyeOff, KeyRound, Lock, Mail, ShieldCheck } from "lucide-react";
import { ThemeLangBar } from "../../components/ThemeLangBar";
import { ApiClientError } from "../../lib/api";
import { completePasswordReset, requestPasswordReset } from "../../lib/auth";

type RecoveryChannel = "email" | "sms";

export default function ForgotPasswordPage() {
  const [step, setStep] = useState<1 | 2>(1);
  const [step1Done, setStep1Done] = useState(false);
  const [channel, setChannel] = useState<RecoveryChannel>("email");
  const [identifier, setIdentifier] = useState("");
  const [phone, setPhone] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  async function handleRequestReset(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setSuccessMessage(null);

    const target =
      channel === "email"
        ? identifier.trim()
        : phone.trim().replace(/\s+/g, "");

    if (!target) {
      setErrorMessage(
        channel === "email"
          ? "Please enter your registered email address or mobile number."
          : "Please enter your registered 10-digit mobile number."
      );
      return;
    }

    const normalizedTarget =
      channel === "sms" && !target.startsWith("+") ? `+91${target}` : target;

    setLoading(true);
    try {
      await requestPasswordReset(normalizedTarget);
      setStep1Done(true);
      setSuccessMessage("If an account matches, a recovery code/token has been dispatched.");
      setStep(2);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Unable to request password reset. Please retry.");
      }
    } finally {
      setLoading(false);
    }
  }

  async function handleCompleteReset(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setSuccessMessage(null);

    if (!resetToken.trim() || !newPassword) {
      setErrorMessage("Please enter the recovery token and your new password.");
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
      await completePasswordReset(resetToken.trim(), newPassword);
      setSuccessMessage("Password updated! Existing active sessions have been signed out. You can now sign in.");
    } catch (err) {
      if (err instanceof ApiClientError) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Unable to complete password reset. Please retry.");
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

      <main id="fp-main" className="pf-auth-shell__main">
        <div className="pf-card">
          <div className="pf-card__body pf-auth-card__body">
            <header className="pf-auth-card__header">
              <span className="pf-auth-card__status-icon pf-auth-card__status-icon--info" aria-hidden="true">
                <KeyRound size={22} strokeWidth={1.75} />
              </span>
              <h1 className="pf-auth-card__title pf-auth-card__title--lg">Password Recovery</h1>
              <p className="pf-auth-card__subtitle pf-auth-card__subtitle--spaced">
                Verify your account, enter your recovery token, and set a new password in one guided flow.
              </p>
            </header>

            <nav className="pf-recovery-stepper" aria-label="Password recovery steps">
              <button
                type="button"
                className={`pf-step-pill ${step === 1 ? "is-active" : step1Done ? "is-done" : ""}`}
                aria-current={step === 1 ? "step" : undefined}
                onClick={() => {
                  setStep(1);
                  setErrorMessage(null);
                }}
              >
                <span className="pf-step-num">
                  {step !== 1 && step1Done ? <Check size={12} strokeWidth={2.25} aria-hidden="true" /> : "1"}
                </span>
                <span>Identify</span>
              </button>
              <button
                type="button"
                className={`pf-step-pill ${step === 2 ? "is-active" : ""}`}
                aria-current={step === 2 ? "step" : undefined}
                onClick={() => {
                  setStep(2);
                  setErrorMessage(null);
                }}
              >
                <span className="pf-step-num">2</span>
                <span>New Password</span>
              </button>
            </nav>

            {errorMessage && (
              <div role="alert" className="pf-alert pf-alert--danger">
                <span>{errorMessage}</span>
              </div>
            )}
            {successMessage && (
              <div role="status" className="pf-alert pf-alert--success">
                <span>
                  {successMessage}{" "}
                  {step === 2 && (
                    <Link href="/login" className="pf-link">
                      Sign in
                    </Link>
                  )}
                </span>
              </div>
            )}

            {step === 1 ? (
              <section className="pf-step-panel" aria-label="Identify account">
                <div className="pf-tabs pf-tabs--pills pf-tabs--full" role="tablist" aria-label="Recovery channel">
                  <button
                    type="button"
                    role="tab"
                    id="fp-btn-email"
                    aria-selected={channel === "email"}
                    aria-controls="fp-tab-email"
                    className={`pf-tabs__tab ${channel === "email" ? "pf-tabs__tab--active" : ""}`}
                    onClick={() => {
                      setChannel("email");
                      setErrorMessage(null);
                    }}
                  >
                    <span>Email / Mobile</span>
                  </button>
                  <button
                    type="button"
                    role="tab"
                    id="fp-btn-otp"
                    aria-selected={channel === "sms"}
                    aria-controls="fp-tab-otp"
                    className={`pf-tabs__tab ${channel === "sms" ? "pf-tabs__tab--active" : ""}`}
                    onClick={() => {
                      setChannel("sms");
                      setErrorMessage(null);
                    }}
                  >
                    <span>SMS OTP</span>
                  </button>
                </div>

                <div className="pf-tab-panels">
                  {channel === "email" ? (
                    <div id="fp-tab-email" className="pf-tabpanel pf-tabpanel--flush" role="tabpanel" aria-labelledby="fp-btn-email">
                      <form className="pf-auth-form" onSubmit={handleRequestReset} noValidate>
                        <div className="pf-field">
                          <label htmlFor="fp-identifier" className="pf-label">
                            Email or mobile number <span className="pf-label__required">*</span>
                          </label>
                          <div className="pf-input-group">
                            <span className="pf-input-group__addon" aria-hidden="true">
                              <Mail size={14} strokeWidth={1.75} />
                            </span>
                            <input
                              id="fp-identifier"
                              type="text"
                              autoComplete="username"
                              className="pf-input"
                              placeholder="name@pharmacy.in or +91 98XXXXXXXX"
                              value={identifier}
                              onChange={(e) => setIdentifier(e.target.value)}
                              disabled={loading}
                              required
                            />
                          </div>
                        </div>
                        <button
                          type="submit"
                          disabled={loading}
                          className={`pf-btn pf-btn--primary pf-btn--full ${loading ? "is-loading" : ""}`}
                        >
                          {loading ? "Sending Recovery Request..." : "Send Recovery Code"}
                        </button>
                      </form>
                    </div>
                  ) : (
                    <div id="fp-tab-otp" className="pf-tabpanel pf-tabpanel--flush" role="tabpanel" aria-labelledby="fp-btn-otp">
                      <form className="pf-auth-form" onSubmit={handleRequestReset} noValidate>
                        <div className="pf-field">
                          <label htmlFor="fp-phone" className="pf-label">
                            Registered Mobile Number <span className="pf-label__required">*</span>
                          </label>
                          <div className="pf-input-group">
                            <span className="pf-input-group__addon">+91</span>
                            <input
                              id="fp-phone"
                              type="tel"
                              inputMode="numeric"
                              autoComplete="tel-national"
                              className="pf-input pf-tabular-nums"
                              placeholder="98XXXXXXXX"
                              value={phone}
                              onChange={(e) => setPhone(e.target.value)}
                              disabled={loading}
                              required
                            />
                          </div>
                        </div>
                        <button
                          type="submit"
                          disabled={loading}
                          className={`pf-btn pf-btn--primary pf-btn--full ${loading ? "is-loading" : ""}`}
                        >
                          {loading ? "Dispatching Recovery OTP..." : "Dispatch Recovery OTP"}
                        </button>
                      </form>
                    </div>
                  )}
                </div>
              </section>
            ) : (
              <section className="pf-step-panel" aria-label="Set new password">
                <form className="pf-auth-form" onSubmit={handleCompleteReset} noValidate>
                  <div className="pf-field">
                    <label htmlFor="fp-token" className="pf-label">
                      Recovery Token <span className="pf-label__required">*</span>
                    </label>
                    <input
                      id="fp-token"
                      type="text"
                      className="pf-input pf-font-mono"
                      placeholder="Paste recovery token"
                      value={resetToken}
                      onChange={(e) => setResetToken(e.target.value)}
                      disabled={loading}
                      required
                    />
                  </div>

                  <div className="pf-field">
                    <label htmlFor="fp-new-password" className="pf-label">
                      New Password <span className="pf-label__required">*</span>
                    </label>
                    <div className="pf-input-group">
                      <span className="pf-input-group__addon" aria-hidden="true">
                        <Lock size={14} strokeWidth={1.75} />
                      </span>
                      <input
                        id="fp-new-password"
                        type={showNewPassword ? "text" : "password"}
                        autoComplete="new-password"
                        minLength={8}
                        className="pf-input"
                        placeholder="Minimum 8 characters"
                        value={newPassword}
                        onChange={(e) => setNewPassword(e.target.value)}
                        disabled={loading}
                        required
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
                    <span className="pf-label__hint pf-label__hint--spaced">
                      Include uppercase, lowercase, and at least one number.
                    </span>
                  </div>

                  <div className="pf-field">
                    <label htmlFor="fp-confirm-password" className="pf-label">
                      Confirm New Password <span className="pf-label__required">*</span>
                    </label>
                    <div className="pf-input-group">
                      <span className="pf-input-group__addon" aria-hidden="true">
                        <Check size={14} strokeWidth={1.75} />
                      </span>
                      <input
                        id="fp-confirm-password"
                        type={showConfirmPassword ? "text" : "password"}
                        autoComplete="new-password"
                        minLength={8}
                        className="pf-input"
                        placeholder="Re-enter new password"
                        value={confirmPassword}
                        onChange={(e) => setConfirmPassword(e.target.value)}
                        disabled={loading}
                        required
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

                  <div className="pf-rules-box">
                    <div className="pf-rules-row">
                      <ShieldCheck size={14} strokeWidth={1.75} aria-hidden="true" />
                      <span>8+ characters with mixed case. Other active sessions are revoked on reset.</span>
                    </div>
                  </div>

                  <div className="pf-step-actions-row">
                    <button
                      type="button"
                      className="pf-btn pf-btn--secondary"
                      onClick={() => {
                        setStep(1);
                        setErrorMessage(null);
                      }}
                      disabled={loading}
                    >
                      Back
                    </button>
                    <button
                      type="submit"
                      disabled={loading}
                      className={`pf-btn pf-btn--primary pf-btn--flex ${loading ? "is-loading" : ""}`}
                    >
                      {loading ? "Updating Password..." : "Update Password"}
                    </button>
                  </div>
                </form>
              </section>
            )}

            <footer className="pf-auth-card__footer">
              <div className="pf-btn-group pf-btn-group--attached pf-btn-group--wrap" role="group" aria-label="Recovery navigation">
                <Link href="/login" className="pf-btn pf-btn--secondary pf-btn--sm">
                  Sign In
                </Link>
                <Link href="/register" className="pf-btn pf-btn--secondary pf-btn--sm">
                  Register
                </Link>
                <Link href="/support" className="pf-btn pf-btn--secondary pf-btn--sm">
                  Help Centre
                </Link>
              </div>
            </footer>
          </div>
        </div>
      </main>

      <footer className="pf-auth-shell__footer">
        <span className="pf-auth-copyright">© 2026 Pharmacy Fantasy</span>
      </footer>
    </div>
  );
}

"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft, Eye, EyeOff, Lock, Mail, Pill, User } from "lucide-react";
import { ThemeLangBar } from "../../components/ThemeLangBar";
import { ApiClientError } from "../../lib/api";
import { getRoleHomeRoute, loginWithCredentials, saveAuthSession } from "../../lib/auth";

type SignInTab = "password" | "mobile-otp" | "email-otp";

export default function LoginPage() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<SignInTab>("password");
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [keepSignedIn, setKeepSignedIn] = useState(false);

  const [otpPhone, setOtpPhone] = useState("");
  const [otpEmail, setOtpEmail] = useState("");

  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [otpNotice, setOtpNotice] = useState<string | null>(null);

  async function handlePasswordSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setSuccessMessage(null);

    const trimmedId = identifier.trim();
    if (!trimmedId || !password) {
      setErrorMessage("Please enter your registered email or mobile number and password.");
      return;
    }

    setLoading(true);
    try {
      const payload = await loginWithCredentials(
        trimmedId,
        password,
        keepSignedIn ? "web-persistent" : "web-session"
      );
      saveAuthSession(payload);
      setSuccessMessage("Credentials verified. Redirecting to your assigned role workspace...");
      const nextRoute = payload.mustChangePassword
        ? "/change-password"
        : getRoleHomeRoute(payload.user.roleCode);
      router.push(nextRoute);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Unable to reach the authentication service. Please retry.");
      }
    } finally {
      setLoading(false);
    }
  }

  function handleOtpUnavailable(channel: "mobile" | "email") {
    setOtpNotice(
      channel === "mobile"
        ? "Mobile OTP login requires the backend login OTP challenge mutation (not yet enabled in schema.graphql). Please use Password Sign-In."
        : "Email OTP login requires the backend login OTP challenge mutation (not yet enabled in schema.graphql). Please use Password Sign-In."
    );
  }

  return (
    <div className="pf-auth-shell">
      <header className="pf-auth-shell__topbar">
        <Link href="/" className="pf-link pf-link--subtle">
          <ArrowLeft className="pf-btn__icon" size={16} strokeWidth={1.75} aria-hidden="true" />
          <span>Back to Portal</span>
        </Link>
        <ThemeLangBar />
      </header>

      <main className="pf-auth-shell__main">
        <div className="pf-card">
          <div className="pf-auth-card__body">
            <div className="pf-auth-card__brand-mark">
              <Pill className="pf-btn__icon" size={20} strokeWidth={1.75} aria-hidden="true" />
            </div>

            <div>
              <h1 className="pf-auth-card__title pf-auth-card__title--lg">
                Sign in to Pharmacy Fantasy
              </h1>
              <p className="pf-auth-card__subtitle pf-auth-card__subtitle--spaced">
                Enter your registered email or mobile number to access your role workspace.
              </p>
            </div>

            <div className="pf-tabs pf-tabs--pills pf-tabs--full" role="tablist" aria-label="Sign-in method">
              <button
                type="button"
                role="tab"
                id="login-btn-pw"
                aria-selected={activeTab === "password"}
                aria-controls="login-tab-pw"
                tabIndex={activeTab === "password" ? 0 : -1}
                className={`pf-tabs__tab ${activeTab === "password" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => {
                  setActiveTab("password");
                  setOtpNotice(null);
                }}
              >
                <span>Password Sign-In</span>
              </button>
              <button
                type="button"
                role="tab"
                id="login-btn-otp"
                aria-selected={activeTab === "mobile-otp"}
                aria-controls="login-tab-otp"
                tabIndex={activeTab === "mobile-otp" ? 0 : -1}
                className={`pf-tabs__tab ${activeTab === "mobile-otp" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => {
                  setActiveTab("mobile-otp");
                  setErrorMessage(null);
                  setOtpNotice(null);
                }}
              >
                <span>Mobile OTP</span>
              </button>
              <button
                type="button"
                role="tab"
                id="login-btn-email-otp"
                aria-selected={activeTab === "email-otp"}
                aria-controls="login-tab-email-otp"
                tabIndex={activeTab === "email-otp" ? 0 : -1}
                className={`pf-tabs__tab ${activeTab === "email-otp" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => {
                  setActiveTab("email-otp");
                  setErrorMessage(null);
                  setOtpNotice(null);
                }}
              >
                <span>Email OTP</span>
              </button>
            </div>

            <div className="pf-tab-panels">
              {activeTab === "password" && (
                <div id="login-tab-pw" className="pf-tabpanel pf-tabpanel--flush" role="tabpanel" aria-labelledby="login-btn-pw">
                  <form onSubmit={handlePasswordSubmit} noValidate className="pf-auth-card__form">
                    {errorMessage && (
                      <div id="login-error" role="alert" className="pf-alert pf-alert--danger">
                        <span>{errorMessage}</span>
                      </div>
                    )}
                    {successMessage && (
                      <div role="status" className="pf-alert pf-alert--success">
                        <span>{successMessage}</span>
                      </div>
                    )}

                    <div className="pf-field">
                      <label htmlFor="login-identifier" className="pf-label">
                        Email or mobile number <span className="pf-label__required">*</span>
                      </label>
                      <div className="pf-input-group">
                        <span className="pf-input-group__addon">
                          <User size={15} strokeWidth={1.75} aria-hidden="true" />
                        </span>
                        <input
                          id="login-identifier"
                          type="text"
                          name="identifier"
                          autoComplete="username"
                          placeholder="name@pharmacy.in or +91 98XXXXXXXX"
                          required
                          disabled={loading}
                          value={identifier}
                          onChange={(e) => setIdentifier(e.target.value)}
                          aria-invalid={Boolean(errorMessage && !identifier.trim())}
                          aria-describedby={errorMessage ? "login-error" : undefined}
                          className={`pf-input pf-input--lg ${errorMessage && !identifier.trim() ? "pf-input--error" : ""}`}
                        />
                      </div>
                    </div>

                    <div className="pf-field">
                      <div className="pf-field__label-row">
                        <label htmlFor="login-password" className="pf-label">
                          Password <span className="pf-label__required">*</span>
                        </label>
                        <Link href="/forgot-password" className="pf-link pf-link--caption">
                          Forgot password?
                        </Link>
                      </div>
                      <div className="pf-password-wrap">
                        <input
                          id="login-password"
                          type={showPassword ? "text" : "password"}
                          name="password"
                          autoComplete="current-password"
                          placeholder="Enter your password"
                          required
                          disabled={loading}
                          value={password}
                          onChange={(e) => setPassword(e.target.value)}
                          aria-invalid={Boolean(errorMessage && !password)}
                          aria-describedby={errorMessage ? "login-error" : undefined}
                          className={`pf-input pf-input--lg ${errorMessage && !password ? "pf-input--error" : ""}`}
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword((prev) => !prev)}
                          aria-label={showPassword ? "Hide password" : "Show password"}
                          aria-pressed={showPassword}
                          className="pf-password-toggle"
                        >
                          {showPassword ? (
                            <EyeOff className="pf-btn__icon" size={16} strokeWidth={1.75} aria-hidden="true" />
                          ) : (
                            <Eye className="pf-btn__icon" size={16} strokeWidth={1.75} aria-hidden="true" />
                          )}
                        </button>
                      </div>
                    </div>

                    <label className="pf-checkbox">
                      <input
                        type="checkbox"
                        className="pf-checkbox__control"
                        checked={keepSignedIn}
                        onChange={(e) => setKeepSignedIn(e.target.checked)}
                        disabled={loading}
                      />
                      <span>Keep me signed in on this device</span>
                    </label>

                    <button
                      type="submit"
                      disabled={loading}
                      className={`pf-btn pf-btn--primary pf-btn--lg pf-btn--full ${loading ? "is-loading" : ""}`}
                    >
                      {loading ? "Signing In..." : "Sign In"}
                    </button>
                  </form>
                </div>
              )}

              {activeTab === "mobile-otp" && (
                <div id="login-tab-otp" className="pf-tabpanel pf-tabpanel--flush" role="tabpanel" aria-labelledby="login-btn-otp">
                  <form
                    className="pf-auth-card__form"
                    onSubmit={(e) => {
                      e.preventDefault();
                      handleOtpUnavailable("mobile");
                    }}
                  >
                    {otpNotice && (
                      <div role="status" className="pf-alert pf-alert--info">
                        <span>{otpNotice}</span>
                      </div>
                    )}
                    <div className="pf-field">
                      <label htmlFor="login-otp-phone" className="pf-label">
                        Registered Mobile Number <span className="pf-label__required">*</span>
                      </label>
                      <div className="pf-input-group">
                        <span className="pf-input-group__addon">+91</span>
                        <input
                          id="login-otp-phone"
                          type="tel"
                          inputMode="numeric"
                          value={otpPhone}
                          onChange={(e) => setOtpPhone(e.target.value)}
                          className="pf-input pf-input--lg pf-tabular-nums"
                          placeholder="98XXXXXXXX"
                          required
                        />
                      </div>
                    </div>
                    <button type="submit" className="pf-btn pf-btn--primary pf-btn--lg pf-btn--full">
                      Send 6-Digit OTP
                    </button>
                  </form>
                </div>
              )}

              {activeTab === "email-otp" && (
                <div id="login-tab-email-otp" className="pf-tabpanel pf-tabpanel--flush" role="tabpanel" aria-labelledby="login-btn-email-otp">
                  <form
                    className="pf-auth-card__form"
                    onSubmit={(e) => {
                      e.preventDefault();
                      handleOtpUnavailable("email");
                    }}
                  >
                    {otpNotice && (
                      <div role="status" className="pf-alert pf-alert--info">
                        <span>{otpNotice}</span>
                      </div>
                    )}
                    <div className="pf-field">
                      <label htmlFor="login-email-otp-address" className="pf-label">
                        Registered Email Address <span className="pf-label__required">*</span>
                      </label>
                      <div className="pf-input-group">
                        <span className="pf-input-group__addon">
                          <Mail size={15} strokeWidth={1.75} aria-hidden="true" />
                        </span>
                        <input
                          id="login-email-otp-address"
                          type="email"
                          name="email"
                          autoComplete="email"
                          value={otpEmail}
                          onChange={(e) => setOtpEmail(e.target.value)}
                          placeholder="name@pharmacy.in"
                          required
                          className="pf-input pf-input--lg"
                        />
                      </div>
                    </div>
                    <button type="submit" className="pf-btn pf-btn--primary pf-btn--lg pf-btn--full">
                      Send Email OTP
                    </button>
                  </form>
                </div>
              )}
            </div>

            <div className="pf-auth-card__meta-box">
              <div className="pf-auth-meta-row">
                <Lock className="pf-btn__icon pf-auth-meta-row__icon" size={16} strokeWidth={1.75} aria-hidden="true" />
                <div className="pf-auth-meta-row__stack">
                  <p className="pf-auth-meta-row__copy">
                    Unified login for Super Admin, Operations Admin, Warehouse, Delivery, and Verified Retail Chemists. Unapproved chemists are routed to verification status.
                  </p>
                  <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Account verification actions">
                    <Link href="/verification-status" className="pf-btn pf-btn--secondary pf-btn--sm">
                      KYC Status
                    </Link>
                    <Link href="/verify-otp" className="pf-btn pf-btn--secondary pf-btn--sm">
                      Verify OTP
                    </Link>
                    <Link href="/register" className="pf-btn pf-btn--secondary pf-btn--sm">
                      Register
                    </Link>
                  </div>
                </div>
              </div>
            </div>

            <p className="pf-auth-footer-note">
              New chemist or delivery partner?{" "}
              <Link href="/register" className="pf-link">
                Register here
              </Link>
            </p>
          </div>
        </div>
      </main>

      <footer className="pf-role-footer pub-role-footer" data-role-footer>
        <div className="pf-role-footer__main">
          <div className="pf-role-footer__left">
            <span className="pf-auth-copyright">© 2026 Pharmacy Fantasy</span>
          </div>
          <div className="pf-role-footer__right">
            <nav className="pf-role-footer__links" aria-label="Footer quick links">
              <Link href="/privacy" className="pf-role-footer__link">Privacy</Link>
              <Link href="/terms" className="pf-role-footer__link">Terms</Link>
              <Link href="/support" className="pf-role-footer__link">Support</Link>
            </nav>
          </div>
        </div>
      </footer>
    </div>
  );
}

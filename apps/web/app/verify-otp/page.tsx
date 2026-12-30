"use client";

import { useEffect, useRef, useState, type ClipboardEvent, type FormEvent, type KeyboardEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { MessageSquare, Pill, Smartphone } from "lucide-react";
import { ThemeLangBar } from "../../components/ThemeLangBar";
import { ApiClientError } from "../../lib/api";
import {
  clearPendingOtp,
  getRoleHomeRoute,
  loadPendingOtp,
  saveAuthSession,
  verifyOtp,
  type RegistrationPayload,
} from "../../lib/auth";

type OtpTab = "sms" | "help";

export default function VerifyOtpPage() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<OtpTab>("sms");
  const [pending, setPending] = useState<RegistrationPayload | null>(null);
  const [challengeId, setChallengeId] = useState("");
  const [digits, setDigits] = useState<string[]>(["", "", "", "", "", ""]);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const inputRefs = useRef<Array<HTMLInputElement | null>>([]);

  useEffect(() => {
    const stored = loadPendingOtp();
    if (stored) {
      setPending(stored);
      setChallengeId(stored.challengeId);
    }
  }, []);

  function handleDigitChange(index: number, value: string) {
    const clean = value.replace(/\D/g, "").slice(-1);
    const next = [...digits];
    next[index] = clean;
    setDigits(next);
    if (clean && index < 5) {
      inputRefs.current[index + 1]?.focus();
    }
  }

  function handleKeyDown(index: number, e: KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Backspace" && !digits[index] && index > 0) {
      inputRefs.current[index - 1]?.focus();
    }
  }

  function handlePaste(e: ClipboardEvent<HTMLInputElement>) {
    const pasted = e.clipboardData.getData("text").replace(/\D/g, "").slice(0, 6);
    if (!pasted) return;
    e.preventDefault();
    const next = ["", "", "", "", "", ""];
    for (let i = 0; i < pasted.length; i += 1) {
      next[i] = pasted[i] ?? "";
    }
    setDigits(next);
    const focusIdx = Math.min(pasted.length, 5);
    inputRefs.current[focusIdx]?.focus();
  }

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setSuccessMessage(null);

    const code = digits.join("");
    if (code.length !== 6) {
      setErrorMessage("Please enter all 6 digits of the verification code.");
      return;
    }
    if (!challengeId.trim()) {
      setErrorMessage("Missing OTP challenge ID. Please register again to receive a fresh OTP.");
      return;
    }

    setLoading(true);
    try {
      const payload = await verifyOtp(challengeId.trim(), code);
      saveAuthSession(payload);
      clearPendingOtp();
      setSuccessMessage("Phone number verified! Redirecting to your workspace...");
      router.push(getRoleHomeRoute(payload.user.roleCode));
    } catch (err) {
      if (err instanceof ApiClientError) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Unable to verify OTP. Please retry.");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="pf-auth-shell pf-auth-shell--centered pf-auth-shell--flush-bottom">
      <header className="pf-role-topbar pub-role-topbar" data-role-topbar>
        <div className="pf-role-topbar__main">
          <div className="pf-role-topbar__left">
            <Link href="/" className="pub-brand">
              <span className="pf-auth-brand__mark" aria-hidden="true">
                <Pill size={18} strokeWidth={1.75} />
              </span>
              <span>
                <span className="pub-brand-title">Pharmacy Fantasy</span>
                <span className="pub-brand-sub pf-role-topbar__hide-collapsed">
                  B2B Pharmaceutical Distribution
                </span>
              </span>
            </Link>
          </div>
          <div className="pf-role-topbar__right">
            <ThemeLangBar />
            <Link href="/" className="pf-btn pf-btn--ghost pf-btn--sm">
              Portal
            </Link>
            <Link href="/login" className="pf-btn pf-btn--outline pf-btn--sm">
              Sign In
            </Link>
            <Link href="/support" className="pf-btn pf-btn--ghost pf-btn--sm">
              Help
            </Link>
          </div>
        </div>
      </header>

      <main className="pf-auth-shell__main pf-auth-shell__main--wide">
        <section className="pf-card">
          <div className="pf-auth-card__body">
            <div className="pf-auth-card__header-group">
              <div className="pf-auth-card__brand-mark">
                <Smartphone className="pf-icon pf-btn__icon" size={20} strokeWidth={1.75} aria-hidden="true" />
              </div>
              <h1 className="pf-auth-card__title">Verify your mobile number</h1>
              <p className="pf-auth-card__subtitle">
                Enter the 6-digit verification code sent to{" "}
                <strong className="pf-tabular-nums">
                  {pending?.destinationMasked ?? "your registered mobile"}
                </strong>
                .
              </p>
            </div>

            <div className="pf-tabs pf-tabs--pills pf-tabs--full" role="tablist" aria-label="Verification channel">
              <button
                type="button"
                role="tab"
                id="otp-btn-sms"
                aria-selected={activeTab === "sms"}
                aria-controls="otp-tab-sms"
                tabIndex={activeTab === "sms" ? 0 : -1}
                className={`pf-tabs__tab ${activeTab === "sms" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setActiveTab("sms")}
              >
                <span>SMS Code</span>
              </button>
              <button
                type="button"
                role="tab"
                id="otp-btn-help"
                aria-selected={activeTab === "help"}
                aria-controls="otp-tab-help"
                tabIndex={activeTab === "help" ? 0 : -1}
                className={`pf-tabs__tab ${activeTab === "help" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => setActiveTab("help")}
              >
                <span>Delivery Help</span>
              </button>
            </div>

            <div className="pf-tab-panels">
              {activeTab === "sms" && (
                <div id="otp-tab-sms" className="pf-tabpanel pf-tabpanel--flush" role="tabpanel" aria-labelledby="otp-btn-sms">
                  <form onSubmit={handleSubmit} noValidate className="pf-auth-card__form">
                    {errorMessage && (
                      <div id="otp-error" className="pf-alert pf-alert--danger" role="alert">
                        <span>{errorMessage}</span>
                      </div>
                    )}
                    {successMessage && (
                      <div id="otp-success" className="pf-alert pf-alert--success" role="status">
                        <span>{successMessage}</span>
                      </div>
                    )}

                    {!pending && (
                      <div className="pf-field">
                        <label htmlFor="otp-challenge-id" className="pf-label">
                          Challenge ID
                        </label>
                        <input
                          id="otp-challenge-id"
                          type="text"
                          className="pf-input pf-font-mono"
                          placeholder="Paste challenge UUID from registration"
                          value={challengeId}
                          onChange={(e) => setChallengeId(e.target.value)}
                          disabled={loading}
                        />
                      </div>
                    )}

                    <div className="pf-field">
                      <span className="pf-label">6-digit verification code</span>
                      <div className="pf-otp-grid" role="group" aria-label="6-digit OTP">
                        {digits.map((digit, index) => (
                          <input
                            key={index}
                            ref={(el) => {
                              inputRefs.current[index] = el;
                            }}
                            type="text"
                            inputMode="numeric"
                            maxLength={1}
                            aria-label={`Digit ${index + 1}`}
                            value={digit}
                            onChange={(e) => handleDigitChange(index, e.target.value)}
                            onKeyDown={(e) => handleKeyDown(index, e)}
                            onPaste={handlePaste}
                            disabled={loading}
                            className="pf-otp-digit"
                          />
                        ))}
                      </div>
                    </div>

                    <button
                      type="submit"
                      disabled={loading}
                      className={`pf-btn pf-btn--primary pf-btn--lg pf-btn--full ${loading ? "is-loading" : ""}`}
                    >
                      {loading ? "Verifying..." : "Verify Code"}
                    </button>
                  </form>
                </div>
              )}

              {activeTab === "help" && (
                <div id="otp-tab-help" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="otp-btn-help">
                  <div className="pf-item-group pf-item-group--cards">
                    <div className="pf-item-group__item">
                      <div className="pf-item-group__lead">
                        <span className="pf-item-group__media">
                          <MessageSquare size={15} strokeWidth={1.75} aria-hidden="true" />
                        </span>
                        <div className="pf-item-group__body">
                          <div className="pf-item-group__title">Check DND / Network Delay</div>
                          <div className="pf-item-group__meta">
                            Transactional SMS codes arrive within 30 seconds. If your challenge expired, register again with the same mobile number to re-send.
                          </div>
                        </div>
                      </div>
                      <div className="pf-item-group__trailing">
                        <Link href="/register" className="pf-btn pf-btn--secondary pf-btn--sm">
                          Register
                        </Link>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="pf-btn-group pf-btn-group--attached pf-btn-group--full" role="group" aria-label="OTP secondary actions">
              <Link href="/verification-status" className="pf-btn pf-btn--secondary pf-btn--sm">
                KYC Status
              </Link>
              <Link href="/register" className="pf-btn pf-btn--secondary pf-btn--sm">
                Change Phone
              </Link>
              <Link href="/login" className="pf-btn pf-btn--secondary pf-btn--sm">
                Sign In
              </Link>
            </div>
          </div>
        </section>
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

"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AlertCircle, ArrowLeft, Mail, Pill, Store, Truck } from "lucide-react";
import { ThemeLangBar } from "../../components/ThemeLangBar";
import { ApiClientError } from "../../lib/api";
import { registerChemist, savePendingOtp } from "../../lib/auth";

type RegRoleTab = "retailer" | "delivery";

export default function RegisterPage() {
  const router = useRouter();
  const [roleTab, setRoleTab] = useState<RegRoleTab>("retailer");

  const [ownerName, setOwnerName] = useState("");
  const [shopLegalName, setShopLegalName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [acceptedTerms, setAcceptedTerms] = useState(false);

  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  async function handleRetailerSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);

    if (!ownerName.trim() || !shopLegalName.trim() || !phone.trim() || !password) {
      setErrorMessage("Please complete owner name, shop legal name, mobile number, and password.");
      return;
    }
    if (!acceptedTerms) {
      setErrorMessage("Please accept the Terms & Conditions and Privacy Policy to continue.");
      return;
    }

    setLoading(true);
    try {
      const normalizedPhone = phone.trim().startsWith("+") ? phone.trim() : `+91${phone.trim()}`;
      const payload = await registerChemist({
        ownerName: ownerName.trim(),
        shopLegalName: shopLegalName.trim(),
        phone: normalizedPhone,
        email: email.trim() ? email.trim() : null,
        password,
        acceptedTermsVersion: "v1.0",
      });
      savePendingOtp(payload);
      router.push("/verify-otp");
    } catch (err) {
      if (err instanceof ApiClientError) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage("Unable to submit registration. Please retry.");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="pf-auth-shell">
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

      <main id="reg-main" className="pf-auth-shell__main pf-auth-shell__main--wide" tabIndex={-1}>
        <div className="pf-card">
          <div className="pf-card__header">
            <Link href="/login" className="pf-btn pf-btn--ghost pf-btn--sm">
              <ArrowLeft size={16} strokeWidth={1.75} aria-hidden="true" />
              <span>Back to Sign In</span>
            </Link>
            <span className="pf-badge pf-badge--primary">Self-Service KYC</span>
          </div>

          <div className="pf-card__body pf-auth-card__body">
            <header className="pf-auth-card__header">
              <div className="pf-auth-brand">
                <span className="pf-auth-brand__mark" aria-hidden="true">
                  <Pill size={20} strokeWidth={1.75} />
                </span>
                <span className="pf-auth-brand__name">Pharmacy Fantasy</span>
              </div>
              <h1 className="pf-auth-card__title">Register for Pharmacy Fantasy</h1>
              <p className="pf-auth-card__subtitle">
                Licensed retail chemists and delivery partners can apply here. Guest browsing never
                exposes wholesale PTR or private partner records until KYC is approved.
              </p>
            </header>

            <div className="pf-tabs pf-tabs--pills pf-tabs--full" role="tablist" aria-label="Registration role">
              <button
                type="button"
                role="tab"
                id="tab-retailer"
                aria-selected={roleTab === "retailer"}
                aria-controls="form-retailer"
                tabIndex={roleTab === "retailer" ? 0 : -1}
                className={`pf-tabs__tab ${roleTab === "retailer" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => {
                  setRoleTab("retailer");
                  setErrorMessage(null);
                }}
              >
                <Store size={15} strokeWidth={1.75} aria-hidden="true" />
                <span>Retail Shopkeeper</span>
              </button>
              <button
                type="button"
                role="tab"
                id="tab-delivery"
                aria-selected={roleTab === "delivery"}
                aria-controls="form-delivery"
                tabIndex={roleTab === "delivery" ? 0 : -1}
                className={`pf-tabs__tab ${roleTab === "delivery" ? "pf-tabs__tab--active" : ""}`}
                onClick={() => {
                  setRoleTab("delivery");
                  setErrorMessage(null);
                }}
              >
                <Truck size={15} strokeWidth={1.75} aria-hidden="true" />
                <span>Delivery Partner</span>
              </button>
            </div>

            <div className="pf-tab-panels">
              {errorMessage && (
                <div id="reg-error" className="pf-alert pf-alert--danger" role="alert">
                  <AlertCircle size={18} strokeWidth={1.75} aria-hidden="true" />
                  <span>{errorMessage}</span>
                </div>
              )}

              {roleTab === "retailer" && (
                <form
                  id="form-retailer"
                  role="tabpanel"
                  aria-labelledby="tab-retailer"
                  className="pf-auth-form pf-tabpanel pf-tabpanel--flush"
                  onSubmit={handleRetailerSubmit}
                  noValidate
                >
                  <div className="pf-grid-2">
                    <div className="pf-field">
                      <label className="pf-label" htmlFor="ret-owner">
                        Owner Full Name <span className="pf-label__required">*</span>
                      </label>
                      <input
                        id="ret-owner"
                        type="text"
                        className={`pf-input pf-input--lg ${errorMessage && !ownerName.trim() ? "pf-input--error" : ""}`}
                        placeholder="e.g. Subhajit Chatterjee"
                        value={ownerName}
                        onChange={(e) => setOwnerName(e.target.value)}
                        disabled={loading}
                        required
                      />
                    </div>

                    <div className="pf-field">
                      <label className="pf-label" htmlFor="ret-shop">
                        Shop Legal Name <span className="pf-label__required">*</span>
                      </label>
                      <input
                        id="ret-shop"
                        type="text"
                        className={`pf-input pf-input--lg ${errorMessage && !shopLegalName.trim() ? "pf-input--error" : ""}`}
                        placeholder="e.g. Maa Tara Medical Hall"
                        value={shopLegalName}
                        onChange={(e) => setShopLegalName(e.target.value)}
                        disabled={loading}
                        required
                      />
                    </div>
                  </div>

                  <div className="pf-grid-2">
                    <div className="pf-field">
                      <label className="pf-label" htmlFor="ret-phone">
                        Registered Mobile Number <span className="pf-label__required">*</span>
                      </label>
                      <div className="pf-input-group">
                        <span className="pf-input-group__addon">+91</span>
                        <input
                          id="ret-phone"
                          type="tel"
                          inputMode="numeric"
                          className={`pf-input pf-input--lg pf-tabular-nums ${errorMessage && !phone.trim() ? "pf-input--error" : ""}`}
                          placeholder="9830012345"
                          value={phone}
                          onChange={(e) => setPhone(e.target.value)}
                          disabled={loading}
                          required
                        />
                      </div>
                    </div>

                    <div className="pf-field">
                      <label className="pf-label" htmlFor="ret-email">
                        Business Email (Optional)
                      </label>
                      <div className="pf-input-group">
                        <span className="pf-input-group__addon">
                          <Mail size={14} strokeWidth={1.75} aria-hidden="true" />
                        </span>
                        <input
                          id="ret-email"
                          type="email"
                          className="pf-input pf-input--lg"
                          placeholder="owner@maatara-pharmacy.in"
                          value={email}
                          onChange={(e) => setEmail(e.target.value)}
                          disabled={loading}
                        />
                      </div>
                    </div>
                  </div>

                  <div className="pf-field">
                    <label className="pf-label" htmlFor="ret-password">
                      Account Password <span className="pf-label__required">*</span>
                    </label>
                    <input
                      id="ret-password"
                      type="password"
                      autoComplete="new-password"
                      className={`pf-input pf-input--lg ${errorMessage && !password ? "pf-input--error" : ""}`}
                      placeholder="Minimum 8 characters"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      disabled={loading}
                      required
                    />
                  </div>

                  <label className="pf-checkbox">
                    <input
                      type="checkbox"
                      className="pf-checkbox__control"
                      checked={acceptedTerms}
                      onChange={(e) => setAcceptedTerms(e.target.checked)}
                      disabled={loading}
                    />
                    <span>
                      I accept the{" "}
                      <Link href="/terms" className="pf-link">
                        Terms &amp; Conditions
                      </Link>{" "}
                      and{" "}
                      <Link href="/privacy" className="pf-link">
                        Privacy Policy
                      </Link>{" "}
                      (v1.0) and confirm valid retail drug licence ownership.
                    </span>
                  </label>

                  <div className="pf-auth-card__actions pf-auth-card__actions--row" role="group" aria-label="Registration submission">
                    <button
                      type="submit"
                      disabled={loading}
                      className={`pf-btn pf-btn--primary pf-btn--lg pf-btn--grow ${loading ? "is-loading" : ""}`}
                    >
                      {loading ? "Creating Account & Sending OTP..." : "Register & Send OTP"}
                    </button>
                    <Link href="/verification-status" className="pf-btn pf-btn--secondary pf-btn--lg">
                      Check Status
                    </Link>
                  </div>
                </form>
              )}

              {roleTab === "delivery" && (
                <div
                  id="form-delivery"
                  role="tabpanel"
                  aria-labelledby="tab-delivery"
                  className="pf-tabpanel pf-tabpanel--flush"
                >
                  <div className="pf-alert pf-alert--info" role="status">
                    <span>
                      Delivery partner onboarding (`submitRiderOnboarding`) is provisioned by Operations Admin or via an authenticated rider account in `apps/mobile`. Please{" "}
                      <Link href="/login" className="pf-link">
                        Sign In
                      </Link>{" "}
                      with your assigned rider credentials or contact your hub coordinator.
                    </span>
                  </div>
                </div>
              )}
            </div>

            <footer className="pf-auth-card__footer">
              <div className="pf-btn-group pf-btn-group--attached" role="group" aria-label="Related auth links">
                <Link href="/login" className="pf-btn pf-btn--secondary pf-btn--sm">
                  Sign In
                </Link>
                <Link href="/verification-status" className="pf-btn pf-btn--secondary pf-btn--sm">
                  Registration Status
                </Link>
                <Link href="/" className="pf-btn pf-btn--secondary pf-btn--sm">
                  Guest Guide
                </Link>
              </div>
            </footer>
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

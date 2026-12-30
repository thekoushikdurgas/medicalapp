"use client";

import { useState, type ChangeEvent } from "react";
import Link from "next/link";
import { AlertCircle, ArrowLeft, CheckCircle2, Clock, Upload, XCircle } from "lucide-react";
import { ThemeLangBar } from "../../components/ThemeLangBar";

type VerificationState = "pending" | "correction" | "rejected" | "approved";

export default function VerificationStatusPage() {
  const [activeState, setActiveState] = useState<VerificationState>("pending");
  const [selectedFile, setSelectedFile] = useState<string | null>(null);
  const [statusNotice, setStatusNotice] = useState<string | null>(null);

  function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    setSelectedFile(file ? file.name : null);
  }

  function handleCorrectionSubmit() {
    setStatusNotice(
      selectedFile
        ? `Correction queued with "${selectedFile}". Operations Admin will re-verify within 24 hours.`
        : "Correction state acknowledged. Please upload a clear Drug License scan or contact onboarding."
    );
    setActiveState("pending");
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

      <main id="vs-main" className="pf-auth-shell__main pf-auth-shell__main--wide">
        <div className="pf-auth-stack">
          <div className="pf-card">
            <div className="pf-card__body pf-auth-card__body">
              <div className="pf-split-row">
                <span className="pf-label">Verification State Preview</span>
                <span className="pf-badge pf-badge--neutral pf-font-mono">AUTH-13</span>
              </div>
              <div className="pf-tabs pf-tabs--pills pf-tabs--scrollable" role="tablist" aria-label="Account verification states">
                <button
                  type="button"
                  role="tab"
                  id="btn-pending"
                  aria-selected={activeState === "pending"}
                  aria-controls="state-pending"
                  className={`pf-tabs__tab ${activeState === "pending" ? "pf-tabs__tab--active" : ""}`}
                  onClick={() => setActiveState("pending")}
                >
                  <span>Pending</span>
                </button>
                <button
                  type="button"
                  role="tab"
                  id="btn-correction"
                  aria-selected={activeState === "correction"}
                  aria-controls="state-correction"
                  className={`pf-tabs__tab ${activeState === "correction" ? "pf-tabs__tab--active" : ""}`}
                  onClick={() => {
                    setActiveState("correction");
                    setStatusNotice(null);
                  }}
                >
                  <span>Correction Required</span>
                </button>
                <button
                  type="button"
                  role="tab"
                  id="btn-rejected"
                  aria-selected={activeState === "rejected"}
                  aria-controls="state-rejected"
                  className={`pf-tabs__tab ${activeState === "rejected" ? "pf-tabs__tab--active" : ""}`}
                  onClick={() => {
                    setActiveState("rejected");
                    setStatusNotice(null);
                  }}
                >
                  <span>Rejected</span>
                </button>
                <button
                  type="button"
                  role="tab"
                  id="btn-approved"
                  aria-selected={activeState === "approved"}
                  aria-controls="state-approved"
                  className={`pf-tabs__tab ${activeState === "approved" ? "pf-tabs__tab--active" : ""}`}
                  onClick={() => {
                    setActiveState("approved");
                    setStatusNotice(null);
                  }}
                >
                  <span>Approved</span>
                </button>
              </div>
            </div>
          </div>

          {statusNotice && (
            <div role="status" className="pf-alert pf-alert--info">
              <span>{statusNotice}</span>
            </div>
          )}

          {activeState === "pending" && (
            <section id="state-pending" role="tabpanel" aria-labelledby="btn-pending" className="pf-card">
              <div className="pf-card__body pf-auth-card__body">
                <div className="pf-split-row">
                  <span className="pf-badge pf-badge--warning">
                    <Clock size={14} strokeWidth={1.75} aria-hidden="true" />
                    <span>Pending KYC Review</span>
                  </span>
                  <span className="pf-font-mono pf-text-caption">PF-KYC-2026-0914</span>
                </div>

                <div className="pf-auth-card__header">
                  <h1 className="pf-auth-card__title pf-auth-card__title--lg">
                    Your account is under verification
                  </h1>
                  <p className="pf-auth-card__subtitle">
                    Operations Admin is verifying your Form 20B/21B Drug License and GSTIN. Wholesale pricing,
                    order placement, and financial ledger access are disabled until approval.
                  </p>
                </div>

                <div className="pf-auth-card__meta-box">
                  <div className="pf-auth-card__meta-row">
                    <span className="pf-auth-card__meta-label">Expected Review SLA</span>
                    <span className="pf-auth-card__meta-value">Within 24 Business Hours</span>
                  </div>
                  <div className="pf-auth-card__meta-row">
                    <span className="pf-auth-card__meta-label">Compliance Scope</span>
                    <span className="pf-auth-card__meta-value">Form 20/21 or 20B/21B + GSTIN</span>
                  </div>
                </div>

                <div className="pf-btn-group pf-btn-group--attached pf-btn-group--full pf-btn-group--wrap" role="group" aria-label="Pending actions">
                  <Link href="/login" className="pf-btn pf-btn--primary">
                    Back to Login
                  </Link>
                  <Link href="/support" className="pf-btn pf-btn--secondary">
                    Contact Onboarding
                  </Link>
                </div>
              </div>
            </section>
          )}

          {activeState === "correction" && (
            <section id="state-correction" role="tabpanel" aria-labelledby="btn-correction" className="pf-card">
              <div className="pf-card__body pf-auth-card__body">
                <div className="pf-split-row">
                  <span className="pf-badge pf-badge--info">
                    <AlertCircle size={14} strokeWidth={1.75} aria-hidden="true" />
                    <span>Correction Required</span>
                  </span>
                  <span className="pf-font-mono pf-text-caption">PF-KYC-2026-0914</span>
                </div>

                <div className="pf-auth-card__header">
                  <h1 className="pf-auth-card__title pf-auth-card__title--lg">
                    Re-upload Drug License document
                  </h1>
                  <p className="pf-auth-card__subtitle">
                    Reviewer note: &ldquo;Form 21B seal and expiry date are cropped in the uploaded scan. Please
                    upload a clear full-page copy.&rdquo;
                  </p>
                </div>

                <div className="pf-auth-card__meta-box">
                  <label htmlFor="kyc-correction-file" className="pf-label">
                    Upload Corrected Document (PDF / JPG / PNG)
                  </label>
                  <div className="pf-input-group">
                    <span className="pf-input-group__addon" aria-hidden="true">
                      <Upload size={14} strokeWidth={1.75} />
                    </span>
                    <input
                      id="kyc-correction-file"
                      type="file"
                      accept=".pdf,.jpg,.jpeg,.png"
                      className="pf-input"
                      onChange={handleFileChange}
                    />
                  </div>
                  {selectedFile && (
                    <span className="pf-label__hint">Selected: {selectedFile}</span>
                  )}
                </div>

                <div className="pf-btn-group pf-btn-group--attached pf-btn-group--full pf-btn-group--wrap" role="group" aria-label="Correction actions">
                  <button type="button" className="pf-btn pf-btn--primary" onClick={handleCorrectionSubmit}>
                    Submit Correction
                  </button>
                  <Link href="/login" className="pf-btn pf-btn--secondary">
                    Back to Login
                  </Link>
                </div>
              </div>
            </section>
          )}

          {activeState === "rejected" && (
            <section id="state-rejected" role="tabpanel" aria-labelledby="btn-rejected" className="pf-card">
              <div className="pf-card__body pf-auth-card__body">
                <div className="pf-split-row">
                  <span className="pf-badge pf-badge--danger">
                    <XCircle size={14} strokeWidth={1.75} aria-hidden="true" />
                    <span>Verification Rejected</span>
                  </span>
                  <span className="pf-font-mono pf-text-caption">PF-KYC-2026-0914</span>
                </div>

                <div className="pf-auth-card__header">
                  <h1 className="pf-auth-card__title pf-auth-card__title--lg">
                    Application could not be approved
                  </h1>
                  <p className="pf-auth-card__subtitle">
                    Reason: Submitted Drug License is expired or GSTIN legal name does not match pharmacy entity.
                    Protected wholesale access remains blocked.
                  </p>
                </div>

                <div className="pf-btn-group pf-btn-group--attached pf-btn-group--full pf-btn-group--wrap" role="group" aria-label="Rejected actions">
                  <Link href="/support" className="pf-btn pf-btn--primary">
                    Contact Support
                  </Link>
                  <Link href="/register" className="pf-btn pf-btn--secondary">
                    New Registration
                  </Link>
                </div>
              </div>
            </section>
          )}

          {activeState === "approved" && (
            <section id="state-approved" role="tabpanel" aria-labelledby="btn-approved" className="pf-card">
              <div className="pf-card__body pf-auth-card__body">
                <div className="pf-split-row">
                  <span className="pf-badge pf-badge--success">
                    <CheckCircle2 size={14} strokeWidth={1.75} aria-hidden="true" />
                    <span>KYC Approved · Active</span>
                  </span>
                  <span className="pf-font-mono pf-text-caption">PF-KYC-2026-0914</span>
                </div>

                <div className="pf-auth-card__header">
                  <h1 className="pf-auth-card__title pf-auth-card__title--lg">
                    Your pharmacy account is active
                  </h1>
                  <p className="pf-auth-card__subtitle">
                    Wholesale trade rates, FEFO stock ordering, and credit ledger are now enabled.
                  </p>
                </div>

                <div className="pf-btn-group pf-btn-group--attached pf-btn-group--full" role="group" aria-label="Approved actions">
                  <Link href="/login" className="pf-btn pf-btn--primary">
                    Sign In to Chemist Workspace
                  </Link>
                </div>
              </div>
            </section>
          )}
        </div>
      </main>

      <footer className="pf-auth-shell__footer">
        <span className="pf-auth-copyright">© 2026 Pharmacy Fantasy</span>
      </footer>
    </div>
  );
}

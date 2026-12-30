"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowLeft, ShieldAlert, ShieldOff, UserCheck } from "lucide-react";
import { ThemeLangBar } from "../../components/ThemeLangBar";

type AccessTab = "reason" | "next";

export default function AccessDeniedPage() {
  const [activeTab, setActiveTab] = useState<AccessTab>("reason");

  return (
    <div className="pf-auth-shell pf-auth-shell--centered pf-auth-shell--flush-bottom">
      <header className="pf-auth-shell__topbar">
        <Link href="/" className="pf-link pf-link--subtle">
          <ArrowLeft className="pf-btn__icon" size={16} strokeWidth={1.75} aria-hidden="true" />
          <span>Back to Portal</span>
        </Link>
        <ThemeLangBar />
      </header>

      <main id="ad-main" className="pf-auth-shell__main pf-auth-shell__main--centered">
        <div className="pf-card">
          <div className="pf-auth-card__body pf-auth-card__body--centered">
            <div className="pf-auth-card__status-icon pf-auth-card__status-icon--danger" aria-hidden="true">
              <ShieldOff className="pf-btn__icon" size={22} strokeWidth={1.75} />
            </div>

            <div className="pf-auth-card__heading-stack pf-auth-card__heading-stack--centered">
              <span className="pf-badge pf-badge--danger">403 · Permission Required</span>
              <h1 className="pf-auth-card__title pf-auth-card__title--lg">Access denied</h1>
              <p className="pf-auth-card__subtitle pf-auth-card__subtitle--balanced">
                Your current role does not have permission to view this page or perform this action.
                Contact a Super Admin or Operations Admin if you believe this is an error.
              </p>
            </div>

            <div className="pf-auth-card__tabs-wrap">
              <div className="pf-tabs pf-tabs--pills pf-tabs--full pf-tabs--spaced" role="tablist" aria-label="Access resolution">
                <button
                  type="button"
                  role="tab"
                  id="ad-btn-reason"
                  aria-selected={activeTab === "reason"}
                  aria-controls="ad-tab-reason"
                  className={`pf-tabs__tab ${activeTab === "reason" ? "pf-tabs__tab--active" : ""}`}
                  onClick={() => setActiveTab("reason")}
                >
                  <span>Role Scope</span>
                </button>
                <button
                  type="button"
                  role="tab"
                  id="ad-btn-next"
                  aria-selected={activeTab === "next"}
                  aria-controls="ad-tab-next"
                  className={`pf-tabs__tab ${activeTab === "next" ? "pf-tabs__tab--active" : ""}`}
                  onClick={() => setActiveTab("next")}
                >
                  <span>Next Steps</span>
                </button>
              </div>

              <div className="pf-tab-panels">
                {activeTab === "reason" && (
                  <div id="ad-tab-reason" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="ad-btn-reason">
                    <div className="pf-item-group pf-item-group--cards">
                      <div className="pf-item-group__item">
                        <div className="pf-item-group__lead">
                          <span className="pf-item-group__media" aria-hidden="true">
                            <ShieldAlert size={15} strokeWidth={1.75} />
                          </span>
                          <div className="pf-item-group__body">
                            <div className="pf-item-group__title">Restricted Portal Route</div>
                            <div className="pf-item-group__meta">
                              Protected operational &amp; wholesale modules require an authorized role session across Super Admin, Operations Admin, Warehouse, Delivery, and Retail Chemist scopes.
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {activeTab === "next" && (
                  <div id="ad-tab-next" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="ad-btn-next">
                    <div className="pf-item-group pf-item-group--cards">
                      <div className="pf-item-group__item">
                        <div className="pf-item-group__lead">
                          <span className="pf-item-group__media" aria-hidden="true">
                            <UserCheck size={15} strokeWidth={1.75} />
                          </span>
                          <div className="pf-item-group__body">
                            <div className="pf-item-group__title">Switch or Request Role</div>
                            <div className="pf-item-group__meta">
                              Sign in with your assigned portal account or contact Operations Admin to review your permission group.
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="pf-btn-group pf-btn-group--attached pf-btn-group--full pf-btn-group--wrap" role="group" aria-label="Access denied actions">
              <Link href="/" className="pf-btn pf-btn--primary">
                <ArrowLeft className="pf-btn__icon" size={16} strokeWidth={1.75} aria-hidden="true" />
                <span>Return to Dashboard</span>
              </Link>
              <Link href="/login" className="pf-btn pf-btn--secondary">
                Switch Account
              </Link>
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

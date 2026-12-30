"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  Bell,
  Building2,
  Clock,
  FileCheck2,
  Handshake,
  HelpCircle,
  KeyRound,
  LifeBuoy,
  LogIn,
  Mail,
  MessageSquare,
  RefreshCw,
  RotateCcw,
  Scale,
  Send,
  Settings,
  ShieldCheck,
  Snowflake,
  Store,
  Truck,
  Workflow,
} from "lucide-react";
import { AppShell, type NavGroup } from "../../components/AppShell";
import { PublicShell } from "../../components/PublicShell";
import { ApiClientError } from "../../lib/api";
import { loadAuthSession, type AuthPayload } from "../../lib/auth";
import {
  createSupportTicket,
  fetchSupportTickets,
  type SupportTicketItem,
} from "../../lib/comms";

const COMMS_NAV_GROUPS: NavGroup[] = [
  {
    title: "Communications & Support",
    items: [
      { label: "Account Settings", href: "/settings", icon: <Settings size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Notifications Inbox", href: "/notifications", icon: <Bell size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Help & Support", href: "/support", icon: <LifeBuoy size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
];

const PUBLIC_SUPPORT_RESOURCES = [
  {
    href: "/faq",
    icon: HelpCircle,
    tone: "neutral" as const,
    badge: "Self-Service",
    badgeTone: "neutral" as const,
    title: "Frequently Asked Questions",
    desc: "Search answers on Drug License KYC, FEFO batches, GST billing, and credit limits.",
    meta: "Public Access",
    cta: "Browse FAQ →",
  },
  {
    href: "/partner-enquiry",
    icon: Mail,
    tone: "success" as const,
    badge: "4 hr SLA",
    badgeTone: "success" as const,
    title: "General & Onboarding Enquiry",
    desc: "Submit a pre-registration or regional coverage enquiry to our operations desk.",
    meta: "Operations Desk",
    cta: "Send Enquiry →",
  },
  {
    href: "/login",
    icon: LifeBuoy,
    tone: "success" as const,
    badge: "Partner Portal",
    badgeTone: "neutral" as const,
    title: "Partner Help Centre",
    desc: "Registered chemists & staff can sign in to raise order or invoice tickets.",
    meta: "Verified Partners",
    cta: "Sign In for Tickets →",
  },
  {
    href: "/register",
    icon: FileCheck2,
    tone: "success" as const,
    badge: "24 hr Review",
    badgeTone: "success" as const,
    title: "Drug License & KYC Guide",
    desc: "Requirements for Form 20, Form 21, GSTIN, and shopfront verification during onboarding.",
    meta: "Form 20B / 21B",
    cta: "Start KYC →",
  },
  {
    href: "/track",
    icon: Snowflake,
    tone: "info" as const,
    badge: "2°C–8°C SLA",
    badgeTone: "info" as const,
    title: "Cold-Chain & Dispatch SLA",
    desc: "Track a delivery token or learn how 2°C–8°C gel-pack boxes and district routes operate.",
    meta: "Validated Hubs",
    cta: "Track & View SLA →",
  },
  {
    href: "/shipping-policy",
    icon: Truck,
    tone: "neutral" as const,
    badge: "Policy",
    badgeTone: "neutral" as const,
    title: "Shipping & Freight Policy",
    desc: "Regional dispatch cut-offs, minimum order terms, and inter-district transit guidelines.",
    meta: "Metro & District",
    cta: "Read Shipping Policy →",
  },
  {
    href: "/refund-policy",
    icon: RotateCcw,
    tone: "neutral" as const,
    badge: "Policy",
    badgeTone: "neutral" as const,
    title: "Refund, Return & Expiry Policy",
    desc: "Guidelines for near-expiry claims, damaged-in-transit credits, and batch recalls.",
    meta: "24 hr Claims",
    cta: "Read Return Policy →",
  },
  {
    href: "/how-it-works",
    icon: Workflow,
    tone: "neutral" as const,
    badge: "Walkthrough",
    badgeTone: "neutral" as const,
    title: "How B2B Ordering Works",
    desc: "Step-by-step walkthrough from chemist verification to FEFO batch allocation and POD.",
    meta: "4-Step Flow",
    cta: "See How It Works →",
  },
  {
    href: "/for-retailers",
    icon: Store,
    tone: "success" as const,
    badge: "Retail Chemists",
    badgeTone: "neutral" as const,
    title: "Chemist Partner Portal",
    desc: "Explore dedicated features for licensed retail chemists, hospitals, and clinic dispensaries.",
    meta: "PTR & Credit",
    cta: "For Pharmacies →",
  },
  {
    href: "/for-distributors",
    icon: Building2,
    tone: "neutral" as const,
    badge: "Stockists",
    badgeTone: "neutral" as const,
    title: "Distributor & Stockist Desk",
    desc: "Onboarding and regional supply-chain support for authorized pharmaceutical stockists.",
    meta: "CFA & Hubs",
    cta: "For Distributors →",
  },
  {
    href: "/partner-enquiry",
    icon: Handshake,
    tone: "success" as const,
    badge: "Onboarding",
    badgeTone: "success" as const,
    title: "Become a Channel Partner",
    desc: "Apply for trade access, regional distribution partnerships, or institutional supply accounts.",
    meta: "B2B Network",
    cta: "Apply Now →",
  },
  {
    href: "/login",
    icon: LogIn,
    tone: "neutral" as const,
    badge: "Account Access",
    badgeTone: "neutral" as const,
    title: "Partner Account Login",
    desc: "Sign in to view live trade rates, track active dispatches, or download GST invoices.",
    meta: "JWT & OTP",
    cta: "Partner Login →",
  },
  {
    href: "/forgot-password",
    icon: KeyRound,
    tone: "neutral" as const,
    badge: "Account Access",
    badgeTone: "neutral" as const,
    title: "Password & Access Recovery",
    desc: "Reset your partner portal password or recover access to a verified chemist account.",
    meta: "OTP Verified",
    cta: "Reset Password →",
  },
  {
    href: "/privacy",
    icon: ShieldCheck,
    tone: "neutral" as const,
    badge: "Compliance",
    badgeTone: "neutral" as const,
    title: "Privacy & Data Protection",
    desc: "Review how Pharmacy Fantasy protects your Drug License records, KYC, and order history.",
    meta: "Encrypted KYC",
    cta: "Read Privacy Policy →",
  },
  {
    href: "/terms",
    icon: Scale,
    tone: "neutral" as const,
    badge: "Compliance",
    badgeTone: "neutral" as const,
    title: "Terms & Compliance Standards",
    desc: "Review B2B trade terms, CDSCO compliance obligations, and GST invoicing rules.",
    meta: "CDSCO & GST",
    cta: "Read Terms →",
  },
];

function SupportContent({ session }: { session: AuthPayload }) {
  const [tickets, setTickets] = useState<SupportTicketItem[]>([]);
  const [category, setCategory] = useState("ORDER_ISSUE");
  const [priority, setPriority] = useState<"LOW" | "NORMAL" | "HIGH" | "URGENT">("NORMAL");
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const list = await fetchSupportTickets(session.accessToken);
      setTickets(list);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load support tickets.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setActionMessage(null);
    if (!subject.trim() || !body.trim()) {
      setErrorMessage("Please enter both subject and description.");
      return;
    }
    setSubmitting(true);
    try {
      const res = await createSupportTicket(
        { category, priority, subject: subject.trim(), body: body.trim() },
        session.accessToken
      );
      setActionMessage(`Support ticket ${res.ticketNumber} created (${res.status}).`);
      setSubject("");
      setBody("");
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to submit support ticket.");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading support tickets" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
        </div>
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
      {actionMessage && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{actionMessage}</span>
        </div>
      )}

      <section className="pf-card">
        <div className="pf-card__header">
          <h2 className="pf-card__title">Raise Support Ticket</h2>
        </div>
        <div className="pf-card__body">
          <form onSubmit={handleSubmit} noValidate className="pf-auth-form">
            <div className="pf-grid-2">
              <div className="pf-field">
                <label htmlFor="tkt-cat" className="pf-label">Category</label>
                <select
                  id="tkt-cat"
                  className="pf-select"
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  disabled={submitting}
                >
                  <option value="ORDER_ISSUE">ORDER_ISSUE</option>
                  <option value="DELIVERY_DELAY">DELIVERY_DELAY</option>
                  <option value="INVOICE_DISPUTE">INVOICE_DISPUTE</option>
                  <option value="KYC_ONBOARDING">KYC_ONBOARDING</option>
                  <option value="GENERAL">GENERAL</option>
                </select>
              </div>
              <div className="pf-field">
                <label htmlFor="tkt-prio" className="pf-label">Priority</label>
                <select
                  id="tkt-prio"
                  className="pf-select"
                  value={priority}
                  onChange={(e) => setPriority(e.target.value as typeof priority)}
                  disabled={submitting}
                >
                  <option value="LOW">LOW</option>
                  <option value="NORMAL">NORMAL</option>
                  <option value="HIGH">HIGH</option>
                  <option value="URGENT">URGENT</option>
                </select>
              </div>
            </div>

            <div className="pf-field">
              <label htmlFor="tkt-subject" className="pf-label">Subject</label>
              <input
                id="tkt-subject"
                type="text"
                className="pf-input"
                placeholder="Brief summary of the issue"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                disabled={submitting}
                required
              />
            </div>

            <div className="pf-field">
              <label htmlFor="tkt-body" className="pf-label">Details</label>
              <textarea
                id="tkt-body"
                className="pf-textarea"
                rows={3}
                placeholder="Include order #, invoice #, or batch details"
                value={body}
                onChange={(e) => setBody(e.target.value)}
                disabled={submitting}
                required
              />
            </div>

            <div className="pf-cluster-sm">
              <button
                type="submit"
                disabled={submitting}
                className={`pf-btn pf-btn--primary ${submitting ? "is-loading" : ""}`}
              >
                <Send size={15} aria-hidden="true" />
                <span>{submitting ? "Submitting..." : "Submit Ticket"}</span>
              </button>
              <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void load()}>
                <RefreshCw size={15} aria-hidden="true" />
                <span>Refresh</span>
              </button>
            </div>
          </form>
        </div>
      </section>

      <section className="pf-card">
        <div className="pf-card__header">
          <h2 className="pf-card__title">Support Tickets</h2>
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">{tickets.length} tickets</span>
        </div>
        {tickets.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <p className="pf-state-panel__desc">No support tickets raised yet.</p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table pf-table-std">
              <thead>
                <tr>
                  <th>Ticket #</th>
                  <th>Category</th>
                  <th>Subject</th>
                  <th>Priority</th>
                  <th>Status</th>
                  <th className="pf-tabular-nums">Created</th>
                </tr>
              </thead>
              <tbody>
                {tickets.map((t) => (
                  <tr key={t.id}>
                    <td className="pf-font-mono">{t.ticketNumber}</td>
                    <td>{t.category}</td>
                    <td>{t.subject}</td>
                    <td>
                      <span className={`pf-badge ${t.priority === "URGENT" || t.priority === "HIGH" ? "pf-badge--danger" : "pf-badge--neutral"}`}>
                        {t.priority}
                      </span>
                    </td>
                    <td>
                      <span className={`pf-badge ${t.status === "RESOLVED" || t.status === "CLOSED" ? "pf-badge--success" : "pf-badge--info"}`}>
                        {t.status}
                      </span>
                    </td>
                    <td className="pf-tabular-nums">
                      {new Date(t.createdAt).toLocaleDateString("en-IN")}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

function PublicSupportDesk() {
  const [activeTab, setActiveTab] = useState<"channels" | "guides">("channels");

  return (
    <div className="pf-section-stack-lg">
      <section className="pub-page-header" aria-labelledby="page-title">
        <div className="pub-page-header-inner">
          <div>
            <nav aria-label="Breadcrumb" className="pub-breadcrumb">
              <Link href="/">Home</Link>
              <span aria-hidden="true">/</span>
              <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Public Support</span>
            </nav>
            <h1 id="page-title" className="pub-page-title">
              Public Support &amp; Help Resources
            </h1>
            <p className="pub-page-lead">
              Find answers on Drug License KYC, FEFO batch allocation, GST billing, or escalate an onboarding enquiry.
            </p>
          </div>
          <div className="pf-btn-group">
            <Link href="/partner-enquiry" className="pf-btn pf-btn--primary">
              Contact Desk
            </Link>
            <Link href="/login" className="pf-btn pf-btn--secondary">
              Sign In for Ticket Portal
            </Link>
          </div>
        </div>
      </section>

      <section className="pub-kit-section" aria-label="Operations and support tabs">
        <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Section views">
          <button
            type="button"
            className={`pf-tabs__tab ${activeTab === "channels" ? "pf-tabs__tab--active" : ""}`}
            role="tab"
            id="tab-pub-17-1"
            aria-selected={activeTab === "channels"}
            aria-controls="panel-pub-17-1"
            onClick={() => setActiveTab("channels")}
          >
            <span>Support Channels</span>
          </button>
          <button
            type="button"
            className={`pf-tabs__tab ${activeTab === "guides" ? "pf-tabs__tab--active" : ""}`}
            role="tab"
            id="tab-pub-17-2"
            aria-selected={activeTab === "guides"}
            aria-controls="panel-pub-17-2"
            onClick={() => setActiveTab("guides")}
          >
            <span>Self-Service Guides</span>
          </button>
        </div>
        <div className="pf-tab-panels">
          {activeTab === "channels" ? (
            <div id="panel-pub-17-1" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="tab-pub-17-1">
              <div className="pf-split-row">
                <p style={{ margin: 0, fontSize: "var(--text-body-sm)", color: "var(--text-secondary)" }}>
                  Reach our public support desk for KYC, ordering, or delivery help.
                </p>
                <div className="pf-btn-group">
                  <Link href="/register" className="pf-btn pf-btn--primary pf-btn--sm">
                    Apply Now
                  </Link>
                  <Link href="/faq" className="pf-btn pf-btn--secondary pf-btn--sm">
                    FAQ
                  </Link>
                </div>
              </div>
            </div>
          ) : (
            <div id="panel-pub-17-2" className="pf-tabpanel pf-tabpanel--card" role="tabpanel" aria-labelledby="tab-pub-17-2">
              <div className="pf-item-group">
                <div className="pf-item-group__item">
                  <div className="pf-item-group__lead">
                    <span className="pf-item-group__media">
                      <Clock size={16} aria-hidden="true" />
                    </span>
                    <div className="pf-item-group__body">
                      <h3 className="pf-item-group__title">Self-Service Guides</h3>
                      <p className="pf-item-group__meta">
                        Browse FAQ, shipping policy, and return guidelines.
                      </p>
                    </div>
                  </div>
                  <div className="pf-item-group__trailing">
                    <span className="pf-badge pf-badge--info">Active SLA</span>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </section>

      <section className="pub-grid-3" aria-label="Support channels">
        {PUBLIC_SUPPORT_RESOURCES.map((item) => {
          const Icon = item.icon;
          const cardClass = item.tone === "info" ? "pf-resource-card pf-resource-card--info" : "pf-resource-card";
          const iconClass =
            item.tone === "success"
              ? "pf-resource-card__icon pf-resource-card__icon--success"
              : item.tone === "info"
                ? "pf-resource-card__icon pf-resource-card__icon--info"
                : "pf-resource-card__icon";
          const badgeClass = `pf-badge pf-badge--${item.badgeTone}`;
          return (
            <Link key={`${item.href}-${item.title}`} href={item.href} className={cardClass}>
              <div className="pf-resource-card__header">
                <span className={iconClass} aria-hidden="true">
                  <Icon size={18} strokeWidth={1.75} />
                </span>
                <span className={badgeClass}>{item.badge}</span>
              </div>
              <div className="pf-resource-card__body">
                <h2 className="pf-resource-card__title">{item.title}</h2>
                <p className="pf-resource-card__desc">{item.desc}</p>
              </div>
              <div className="pf-resource-card__footer">
                <span className="pf-resource-card__meta">{item.meta}</span>
                <span className="pf-resource-card__cta">{item.cta}</span>
              </div>
            </Link>
          );
        })}
      </section>

      <section aria-label="Support SLA metrics" className="pub-grid-4">
        <article className="pf-stat-card pf-stat-card--accent-info">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Enquiry SLA</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--info" aria-hidden="true">
              <MessageSquare size={16} strokeWidth={1.75} />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">4 hrs</div>
          <p className="pf-stat-card__meta">Business-hour response guarantee</p>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-emerald">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">KYC Verification</span>
            <span className="pf-stat-card__icon" aria-hidden="true">
              <ShieldCheck size={16} strokeWidth={1.75} />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">24 hrs</div>
          <p className="pf-stat-card__meta">Form 20/21 &amp; GSTIN review</p>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-warning">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Claims Resolution</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--warning" aria-hidden="true">
              <AlertTriangle size={16} strokeWidth={1.75} />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">24 hrs</div>
          <p className="pf-stat-card__meta">Transit breakage &amp; shortage credits</p>
        </article>
        <article className="pf-stat-card pf-stat-card--accent-neutral">
          <div className="pf-stat-card__top">
            <span className="pf-stat-card__label">Support Hours</span>
            <span className="pf-stat-card__icon pf-stat-card__icon--neutral" aria-hidden="true">
              <Clock size={16} strokeWidth={1.75} />
            </span>
          </div>
          <div className="pf-stat-card__value pf-tabular-nums">8 AM–9 PM</div>
          <p className="pf-stat-card__meta">Mon–Sat IST Operations Desk</p>
        </article>
      </section>

      <section className="pub-cta-strip" aria-label="Direct support actions">
        <p style={{ margin: 0, fontSize: "var(--text-body)", color: "var(--text-secondary)" }}>
          Could not find what you need? Message our Operations &amp; Onboarding Desk directly.
        </p>
        <div className="pf-btn-group">
          <Link href="/partner-enquiry" className="pf-btn pf-btn--primary">
            Send an Enquiry
          </Link>
          <Link href="/faq" className="pf-btn pf-btn--secondary">
            Search FAQs
          </Link>
          <Link href="/register" className="pf-btn pf-btn--ghost">
            Register Pharmacy
          </Link>
        </div>
      </section>
    </div>
  );
}

export default function SupportPage() {
  const [hasSession, setHasSession] = useState(false);

  useEffect(() => {
    setHasSession(Boolean(loadAuthSession()));
  }, []);

  if (!hasSession) {
    return (
      <PublicShell>
        <PublicSupportDesk />
      </PublicShell>
    );
  }

  return (
    <AppShell
      roleLabel="Help & Support"
      allowedRoles={["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER"]}
      navGroups={COMMS_NAV_GROUPS}
      pageTitle="Help & Support"
      breadcrumbs={[{ label: "Support" }, { label: "SUP-01 Tickets" }]}
    >
      {(session) => <SupportContent session={session} />}
    </AppShell>
  );
}

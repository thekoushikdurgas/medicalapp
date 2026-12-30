"use client";

import { useCallback, useEffect, useState } from "react";
import { Bell, CheckCheck, LifeBuoy, RefreshCw, Settings } from "lucide-react";
import { AppShell, type NavGroup } from "../../components/AppShell";
import { ApiClientError } from "../../lib/api";
import type { AuthPayload } from "../../lib/auth";
import {
  fetchNotificationsInbox,
  markNotificationsRead,
  type NotificationItem,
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

function NotificationsInboxContent({ session }: { session: AuthPayload }) {
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [unreadOnly, setUnreadOnly] = useState(false);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const list = await fetchNotificationsInbox(unreadOnly, session.accessToken);
      setItems(list);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load notifications.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken, unreadOnly]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleMarkAllRead() {
    try {
      await markNotificationsRead({ all: true }, session.accessToken);
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to mark notifications read.");
    }
  }

  async function handleMarkOne(id: string) {
    try {
      await markNotificationsRead({ ids: [id] }, session.accessToken);
      await load();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to mark notification read.");
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading notifications" aria-busy="true" className="pf-state-panel">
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

      <div className="pf-toolbar-group">
        <label className="pf-checkbox">
          <input
            type="checkbox"
            className="pf-checkbox__control"
            checked={unreadOnly}
            onChange={(e) => setUnreadOnly(e.target.checked)}
          />
          <span>Unread only</span>
        </label>
        <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void handleMarkAllRead()}>
          <CheckCheck size={15} aria-hidden="true" />
          <span>Mark All Read</span>
        </button>
        <button type="button" className="pf-btn pf-btn--ghost" onClick={() => void load()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Refresh</span>
        </button>
      </div>

      <section className="pf-card">
        <div className="pf-card__header">
          <h2 className="pf-card__title">Notifications Inbox</h2>
          <span className="pf-badge pf-badge--neutral pf-tabular-nums">{items.length} items</span>
        </div>
        {items.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <p className="pf-state-panel__desc">You are all caught up — no notifications found.</p>
          </div>
        ) : (
          <div className="pf-item-group pf-item-group--cards">
            {items.map((item) => (
              <div key={item.id} className="pf-item-group__item">
                <div className="pf-item-group__body">
                  <div className="pf-item-group__title">
                    {item.title}{" "}
                    <span className={`pf-badge ${item.readAt ? "pf-badge--neutral" : "pf-badge--info"}`}>
                      {item.readAt ? "Read" : item.category}
                    </span>
                  </div>
                  <div className="pf-item-group__meta">{item.body}</div>
                </div>
                {!item.readAt && (
                  <div className="pf-item-group__trailing">
                    <button
                      type="button"
                      className="pf-btn pf-btn--secondary pf-btn--sm"
                      onClick={() => void handleMarkOne(item.id)}
                    >
                      Mark Read
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export default function NotificationsInboxPage() {
  return (
    <AppShell
      roleLabel="Workspace Inbox"
      allowedRoles={["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER"]}
      navGroups={COMMS_NAV_GROUPS}
      pageTitle="Notifications Inbox"
      breadcrumbs={[{ label: "Comms" }, { label: "COM-01 Inbox" }]}
    >
      {(session) => <NotificationsInboxContent session={session} />}
    </AppShell>
  );
}

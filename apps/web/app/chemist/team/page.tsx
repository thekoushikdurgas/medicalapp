"use client";

import { useCallback, useEffect, useState } from "react";
import { RefreshCw, Trash2, UserPlus, Users, WifiOff } from "lucide-react";
import { AppShell } from "../../../components/AppShell";
import { CHEMIST_NAV_GROUPS } from "../../../components/chemistNav";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  fetchShopTeamMembers,
  inviteShopTeamMember,
  removeShopTeamMember,
  type ShopTeamMemberItem,
} from "../../../lib/chemist";

function ChemistTeamContent({ session }: { session: AuthPayload }) {
  const [members, setMembers] = useState<ShopTeamMemberItem[]>([]);
  const [displayName, setDisplayName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");

  const [loading, setLoading] = useState(true);
  const [busyKey, setBusyKey] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);
  const [isOnline, setIsOnline] = useState(true);

  useEffect(() => {
    setIsOnline(typeof navigator !== "undefined" ? navigator.onLine : true);
    const onOnline = () => setIsOnline(true);
    const onOffline = () => setIsOnline(false);
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    return () => {
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
    };
  }, []);

  const loadMembers = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const data = await fetchShopTeamMembers(session.accessToken);
      setMembers(data);
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load shop team.");
    } finally {
      setLoading(false);
    }
  }, [session.accessToken]);

  useEffect(() => {
    void loadMembers();
  }, [loadMembers]);

  async function handleInvite(e: React.FormEvent) {
    e.preventDefault();
    if (!displayName.trim()) {
      setErrorMessage("Member name is required.");
      return;
    }
    if (!phone.trim() && !email.trim()) {
      setErrorMessage("Provide at least a phone number or email address.");
      return;
    }

    setBusyKey("invite");
    setErrorMessage(null);
    setActionMessage(null);
    try {
      const invited = await inviteShopTeamMember(
        { displayName, phone, email },
        session.accessToken
      );
      setActionMessage(`Invited ${invited.user?.displayName ?? displayName} to your shop team.`);
      setDisplayName("");
      setPhone("");
      setEmail("");
      await loadMembers();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to invite team member.");
    } finally {
      setBusyKey(null);
    }
  }

  async function handleRemove(member: ShopTeamMemberItem) {
    setBusyKey(`rm-${member.userId}`);
    setErrorMessage(null);
    setActionMessage(null);
    try {
      await removeShopTeamMember(member.userId, session.accessToken);
      setActionMessage(`Removed ${member.user?.displayName ?? member.userId} from shop team.`);
      await loadMembers();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Failed to remove team member.");
    } finally {
      setBusyKey(null);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading shop team" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && members.length === 0) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Shop Team</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadMembers()}>
          <RefreshCw size={15} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      {!isOnline && (
        <div role="status" className="pf-alert pf-alert--warning">
          <WifiOff size={16} aria-hidden="true" />
          <span>Offline mode detected. Team invitations and removals require connectivity.</span>
        </div>
      )}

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

      <section className="pf-card pf-card--padded" aria-label="Invite Shop Team Member">
        <div className="pf-card__header">
          <h2 className="pf-card__title">Invite Shop Staff</h2>
          <p className="pf-card__subtitle">
            Add pharmacists or counter staff to place wholesale orders on behalf of your shop.
          </p>
        </div>

        <form onSubmit={(e) => void handleInvite(e)} className="pf-card__body pf-stack-md">
          <div className="pf-form-grid">
            <div className="pf-field">
              <label htmlFor="member-name" className="pf-label">
                Full Name
              </label>
              <input
                id="member-name"
                type="text"
                className="pf-input"
                placeholder="e.g. Ananya Sen"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                required
              />
            </div>

            <div className="pf-field">
              <label htmlFor="member-phone" className="pf-label">
                Phone Number
              </label>
              <input
                id="member-phone"
                type="tel"
                className="pf-input"
                placeholder="+91 98XXXXXXXX"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
              />
            </div>

            <div className="pf-field">
              <label htmlFor="member-email" className="pf-label">
                Email Address
              </label>
              <input
                id="member-email"
                type="email"
                className="pf-input"
                placeholder="staff@pharmacy.in"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>
          </div>

          <div className="pf-table-toolbar__actions">
            <button
              type="submit"
              className="pf-btn pf-btn--primary"
              disabled={busyKey !== null || !isOnline}
            >
              <UserPlus size={15} aria-hidden="true" />
              <span>{busyKey === "invite" ? "Inviting..." : "Invite Member"}</span>
            </button>
          </div>
        </form>
      </section>

      <section className="pf-table-card" aria-label="Shop Team Roster">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <h2 className="pf-card__title">Shop Team Roster</h2>
            <span className="pf-badge pf-badge--neutral pf-tabular-nums">{members.length} members</span>
          </div>
          <div className="pf-table-toolbar__actions">
            <button type="button" className="pf-btn pf-btn--secondary pf-btn--sm" onClick={() => void loadMembers()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {members.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Users size={26} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Team Members Yet</h3>
            <p className="pf-state-panel__desc">
              Use the invite form above to grant wholesale ordering access to your shop staff.
            </p>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Name</th>
                  <th className="pf-table__th">Shop Role</th>
                  <th className="pf-table__th">Phone</th>
                  <th className="pf-table__th">Email</th>
                  <th className="pf-table__th">Status</th>
                  <th className="pf-table__th">Added</th>
                  <th className="pf-table__th pf-table__th--actions">Action</th>
                </tr>
              </thead>
              <tbody>
                {members.map((member) => {
                  const isOwner = member.memberRole === "OWNER" || member.userId === session.user.id;
                  const isBusy = busyKey === `rm-${member.userId}`;
                  return (
                    <tr key={member.id} className="pf-table__row">
                      <td className="pf-table__td">
                        <strong>{member.user?.displayName ?? member.userId}</strong>
                      </td>
                      <td className="pf-table__td">
                        <span className="pf-badge pf-badge--primary">{member.memberRole}</span>
                      </td>
                      <td className="pf-table__td pf-tabular-nums">
                        {member.user?.phone || "—"}
                      </td>
                      <td className="pf-table__td">{member.user?.email || "—"}</td>
                      <td className="pf-table__td">
                        <span
                          className={`pf-badge ${
                            member.status === "ACTIVE" ? "pf-badge--success" : "pf-badge--warning"
                          }`}
                        >
                          {member.status}
                        </span>
                      </td>
                      <td className="pf-table__td pf-tabular-nums">
                        {new Date(member.createdAt).toLocaleDateString("en-IN")}
                      </td>
                      <td className="pf-table__td pf-table__td--actions">
                        <button
                          type="button"
                          className="pf-btn pf-btn--soft-danger pf-btn--sm"
                          disabled={isOwner || isBusy || !isOnline}
                          onClick={() => void handleRemove(member)}
                        >
                          <Trash2 size={14} aria-hidden="true" />
                          <span>{isBusy ? "Removing..." : "Remove"}</span>
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default function ChemistTeamPage() {
  return (
    <AppShell
      roleLabel="Retail Chemist"
      allowedRoles={["SHOPKEEPER", "ADMIN", "SUPER_ADMIN"]}
      navGroups={CHEMIST_NAV_GROUPS}
      pageTitle="Shop Team"
      breadcrumbs={[
        { label: "Retail Chemist", href: "/chemist" },
        { label: "Shop Team" },
      ]}
    >
      {(session) => <ChemistTeamContent session={session} />}
    </AppShell>
  );
}

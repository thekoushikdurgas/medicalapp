"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useMutation } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { AuthUser, saveAuthSession } from "@/lib/auth";
import { UPDATE_MY_PROFILE_MUTATION } from "@/lib/graphql-queries";
import { getAccessToken } from "@/lib/apollo-client";

export default function EditProfilePage() {
  return (
    <AuthGuard>
      {(user) => <Editor user={user} />}
    </AuthGuard>
  );
}

function Editor({ user }: { user: AuthUser }) {
  const [fullName, setFullName] = useState(user.fullName);
  const [message, setMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [updateProfile, { loading }] = useMutation(UPDATE_MY_PROFILE_MUTATION);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setMessage(null);
    setErrorMessage(null);
    try {
      const { data } = await updateProfile({ variables: { fullName: fullName.trim() } });
      const result = data?.updateMyProfile;
      if (!result) {
        setErrorMessage("Unexpected response.");
        return;
      }
      if (result.__typename === "AuthErrorType") {
        setErrorMessage(result.message);
        return;
      }
      const token = getAccessToken();
      if (token) {
        saveAuthSession(token, {
          id: result.id,
          fullName: result.fullName,
          role: result.role,
          email: result.email,
          phone: result.phone,
          isActive: result.isActive,
        });
      }
      setMessage("Profile updated.");
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Update failed.");
    }
  }

  return (
    <AppShell
      user={user}
      title="Edit profile"
      subtitle="ACC-02 · Update display name (email/phone changes require ops)"
      actions={
        <Link href="/dashboard/profile" className="font-label text-label-md text-light-primary no-underline">
          Back
        </Link>
      }
    >
      <form onSubmit={handleSubmit} className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-4 max-w-xl">
        <label className="block space-y-space-1">
          <span className="font-label text-label-md">Full name</span>
          <input required value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        </label>
        <p className="font-body text-body-md text-light-on-surface-secondary">
          Email and phone remain {user.email || "—"} / {user.phone || "—"} until an admin updates contact identifiers.
        </p>
        {message ? <p className="text-success font-body text-body-md">{message}</p> : null}
        {errorMessage ? <p className="text-danger font-body text-body-md" role="alert">{errorMessage}</p> : null}
        <button type="submit" disabled={loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">
          {loading ? "Saving…" : "Save changes"}
        </button>
      </form>
    </AppShell>
  );
}

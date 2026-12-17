"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useMutation } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { AuthUser, clearAuthSession } from "@/lib/auth";
import { CHANGE_PASSWORD_MUTATION } from "@/lib/graphql-queries";
import { useRouter } from "next/navigation";

export default function ChangePasswordPage() {
  return (
    <AuthGuard>
      {(user) => <Form user={user} />}
    </AuthGuard>
  );
}

function Form({ user }: { user: AuthUser }) {
  const router = useRouter();
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [changePassword, { loading }] = useMutation(CHANGE_PASSWORD_MUTATION);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setErrorMessage(null);
    if (newPassword !== confirm) {
      setErrorMessage("New password and confirmation do not match.");
      return;
    }
    try {
      const { data } = await changePassword({
        variables: { currentPassword, newPassword },
      });
      const result = data?.changePassword;
      if (!result) {
        setErrorMessage("Unexpected response.");
        return;
      }
      if (result.__typename === "AuthErrorType") {
        setErrorMessage(result.message);
        return;
      }
      clearAuthSession();
      router.replace("/login");
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Unable to change password.");
    }
  }

  return (
    <AppShell
      user={user}
      title="Change password"
      subtitle="ACC-03 · Requires current password; other sessions are revoked"
      actions={
        <Link href="/dashboard/profile" className="font-label text-label-md text-light-primary no-underline">
          Back
        </Link>
      }
    >
      <form onSubmit={handleSubmit} className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-4 max-w-xl">
        <label className="block space-y-space-1">
          <span className="font-label text-label-md">Current password</span>
          <input required type="password" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        </label>
        <label className="block space-y-space-1">
          <span className="font-label text-label-md">New password</span>
          <input required type="password" minLength={12} value={newPassword} onChange={(e) => setNewPassword(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        </label>
        <label className="block space-y-space-1">
          <span className="font-label text-label-md">Confirm new password</span>
          <input required type="password" minLength={12} value={confirm} onChange={(e) => setConfirm(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        </label>
        {errorMessage ? <p role="alert" className="text-danger font-body text-body-md">{errorMessage}</p> : null}
        <button type="submit" disabled={loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">
          {loading ? "Updating…" : "Update password"}
        </button>
      </form>
    </AppShell>
  );
}

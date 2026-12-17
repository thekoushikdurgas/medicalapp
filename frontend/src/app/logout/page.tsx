"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useMutation } from "@apollo/client";
import { clearAuthSession, getStoredUser } from "@/lib/auth";
import { LOGOUT_MUTATION } from "@/lib/graphql-queries";

export default function LogoutConfirmationPage() {
  const router = useRouter();
  const user = getStoredUser();
  const [done, setDone] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [logout, { loading }] = useMutation(LOGOUT_MUTATION);

  async function confirmLogout() {
    setErrorMessage(null);
    try {
      await logout();
    } catch {
      // Still clear local session even if network logout fails.
    }
    clearAuthSession();
    setDone(true);
    router.replace("/login");
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-space-4 bg-light-surface text-light-on-surface">
      <div className="max-w-md w-full bg-light-surface-card border border-light-border rounded-lg p-space-6 sm:p-space-8 space-y-space-5">
        <div className="space-y-space-2">
          <p className="font-caption text-caption uppercase tracking-wider text-light-on-surface-muted">AUTH-11</p>
          <h1 className="font-headline text-headline-lg">Sign out?</h1>
          <p className="font-body text-body-md text-light-on-surface-secondary">
            {user
              ? `This will end the active session for ${user.fullName}.`
              : "No active local session was found. You can still clear tokens and return to sign in."}
          </p>
        </div>
        {errorMessage ? <p className="text-danger font-body text-body-md">{errorMessage}</p> : null}
        <div className="flex flex-wrap gap-space-3">
          <button
            type="button"
            disabled={loading || done}
            onClick={confirmLogout}
            className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60"
          >
            {loading ? "Signing out…" : "Confirm logout"}
          </button>
          <Link href="/dashboard" className="h-10 px-space-4 inline-flex items-center rounded border border-light-border-strong no-underline font-label text-label-md">
            Stay signed in
          </Link>
        </div>
      </div>
    </div>
  );
}

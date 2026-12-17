"use client";

import Link from "next/link";
import { FormEvent, useMemo, useState } from "react";
import { useMutation } from "@apollo/client";
import { useSearchParams } from "next/navigation";
import { PasswordStrength } from "@/components/ui/PasswordStrength";
import { RESET_PASSWORD_MUTATION } from "@/lib/graphql-queries";

export function ResetPasswordForm() {
  const params = useSearchParams();
  const tokenFromQuery = useMemo(() => params.get("token") || "", [params]);
  const [token, setToken] = useState(tokenFromQuery);
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [done, setDone] = useState(false);
  const [resetPassword, { loading }] = useMutation(RESET_PASSWORD_MUTATION);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setErrorMessage(null);
    if (password.length < 12) {
      setErrorMessage("Password must be at least 12 characters.");
      return;
    }
    if (password !== confirm) {
      setErrorMessage("Passwords do not match.");
      return;
    }
    try {
      const { data } = await resetPassword({
        variables: { token: token.trim(), newPassword: password },
      });
      const result = data?.resetPassword;
      if (result?.__typename === "AuthErrorType") {
        setErrorMessage(result.message || "Unable to reset password.");
        return;
      }
      setDone(true);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Unable to reset password.");
    }
  }

  if (done) {
    return (
      <div className="space-y-space-3">
        <p className="font-body text-body-md text-success">Password updated. Sign in with your new credentials.</p>
        <Link href="/login" className="inline-flex h-10 px-space-4 items-center rounded bg-light-primary text-light-on-primary no-underline">
          Sign in
        </Link>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-space-4">
      <label className="block space-y-space-1">
        <span className="font-label text-label-md">Reset token</span>
        <input required value={token} onChange={(e) => setToken(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      </label>
      <label className="block space-y-space-1">
        <span className="font-label text-label-md">New password</span>
        <input required type="password" value={password} onChange={(e) => setPassword(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        <PasswordStrength password={password} />
      </label>
      <label className="block space-y-space-1">
        <span className="font-label text-label-md">Confirm password</span>
        <input required type="password" value={confirm} onChange={(e) => setConfirm(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      </label>
      {errorMessage ? <p role="alert" className="text-danger font-body text-body-md">{errorMessage}</p> : null}
      <button type="submit" disabled={loading} className="w-full h-10 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">
        {loading ? "Updating…" : "Update password"}
      </button>
    </form>
  );
}

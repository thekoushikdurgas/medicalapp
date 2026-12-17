"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useMutation } from "@apollo/client";
import { REQUEST_PASSWORD_RESET_MUTATION } from "@/lib/graphql-queries";

export default function ForgotPasswordPage() {
  const [identifier, setIdentifier] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [requestReset, { loading }] = useMutation(REQUEST_PASSWORD_RESET_MUTATION);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!identifier.trim()) return;
    setErrorMessage(null);
    try {
      const { data } = await requestReset({ variables: { identifier: identifier.trim() } });
      const result = data?.requestPasswordReset;
      if (result?.__typename === "AuthErrorType") {
        setErrorMessage(result.message || "Unable to process reset request.");
        return;
      }
      setSubmitted(true);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Unable to process reset request.");
    }
  }

  return (
    <div className="min-h-screen flex flex-col justify-between p-space-4 sm:p-space-6 bg-light-surface text-light-on-surface">
      <header className="max-w-md w-full mx-auto flex items-center justify-between pt-space-2">
        <Link href="/" className="inline-flex items-center gap-space-2 font-label text-label-md text-light-on-surface-secondary hover:text-light-on-surface no-underline hover:no-underline">
          <span aria-hidden="true">←</span>
          <span>Back to Portal</span>
        </Link>
      </header>

      <main className="max-w-md w-full mx-auto my-space-8">
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-6 sm:p-space-8 shadow-sm space-y-space-6">
          <div className="space-y-space-2">
            <h1 className="font-headline text-headline-lg text-light-on-surface">Reset your password</h1>
            <p className="font-body text-body-md text-light-on-surface-secondary">
              Enter your registered email or mobile number. If an active account matches, we will send recovery instructions.
            </p>
          </div>

          {submitted ? (
            <div className="space-y-space-4">
              <p className="font-body text-body-md text-success">
                If an account matches, recovery instructions were sent.
              </p>
              <Link href="/reset-password" className="inline-flex h-10 px-space-4 items-center rounded bg-light-primary text-light-on-primary no-underline">
                Continue to reset
              </Link>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-space-4">
              <label className="block space-y-space-1">
                <span className="font-label text-label-md">Email or phone</span>
                <input
                  required
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="name@pharmacy.in or +91 98XXXXXXXX"
                  className="w-full h-10 px-space-3 rounded border border-light-border-strong bg-light-surface"
                />
              </label>
              {errorMessage ? <p role="alert" className="font-body text-body-md text-danger">{errorMessage}</p> : null}
              <button type="submit" disabled={loading} className="w-full h-10 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">
                {loading ? "Sending…" : "Send recovery instructions"}
              </button>
            </form>
          )}

          <p className="font-body text-body-md text-light-on-surface-secondary">
            Remembered it? <Link href="/login">Sign in</Link>
          </p>
        </div>
      </main>
      <footer />
    </div>
  );
}

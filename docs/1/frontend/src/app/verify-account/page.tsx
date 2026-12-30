"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useMutation } from "@apollo/client";
import { VERIFY_CONTACT_OTP_MUTATION } from "@/lib/graphql-queries";

export default function OtpVerificationPage() {
  const [phone, setPhone] = useState("+919900000006");
  const [code, setCode] = useState("");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [verifyOtp, { loading }] = useMutation(VERIFY_CONTACT_OTP_MUTATION);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setErrorMessage(null);
    setStatus(null);
    try {
      const { data } = await verifyOtp({ variables: { phone: phone.trim(), code: code.trim() } });
      const result = data?.verifyContactOtp;
      if (!result) {
        setErrorMessage("Unexpected response from server.");
        return;
      }
      if (result.__typename === "AuthErrorType") {
        setErrorMessage(result.message || "Verification failed.");
        return;
      }
      setStatus(result.status);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Unable to verify code.");
    }
  }

  return (
    <div className="min-h-screen flex flex-col justify-between p-space-4 sm:p-space-6 bg-light-surface text-light-on-surface">
      <header className="max-w-md w-full mx-auto flex items-center justify-between pt-space-2">
        <Link href="/register" className="font-label text-label-md text-light-on-surface-secondary no-underline">
          ← Registration
        </Link>
      </header>
      <main className="max-w-md w-full mx-auto my-space-8">
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-6 sm:p-space-8 space-y-space-6">
          <div className="space-y-space-2">
            <h1 className="font-headline text-headline-lg">Verify your contact</h1>
            <p className="font-body text-body-md text-light-on-surface-secondary">
              Enter the phone number from registration and the verification code issued for that account.
            </p>
          </div>
          {status ? (
            <div className="space-y-space-4">
              <p className="font-body text-body-md text-success">Contact verified. Registration status: {status}.</p>
              {status === "PENDING" ? (
                <Link href="/account-activation" className="inline-flex h-10 px-space-4 items-center rounded bg-light-primary text-light-on-primary no-underline">
                  View activation status
                </Link>
              ) : (
                <Link href="/login" className="inline-flex h-10 px-space-4 items-center rounded bg-light-primary text-light-on-primary no-underline">
                  Continue to sign in
                </Link>
              )}
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-space-4">
              <label className="block space-y-space-1">
                <span className="font-label text-label-md">Phone</span>
                <input
                  required
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  className="w-full h-10 px-space-3 rounded border border-light-border-strong"
                />
              </label>
              <label className="block space-y-space-1">
                <span className="font-label text-label-md">Verification code</span>
                <input
                  required
                  inputMode="numeric"
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  className="w-full h-10 px-space-3 rounded border border-light-border-strong"
                  placeholder="6-digit code"
                />
              </label>
              {errorMessage ? <p role="alert" className="text-danger font-body text-body-md">{errorMessage}</p> : null}
              <button type="submit" disabled={loading} className="w-full h-10 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">
                {loading ? "Verifying…" : "Verify"}
              </button>
            </form>
          )}
        </div>
      </main>
    </div>
  );
}

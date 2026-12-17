"use client";

import Link from "next/link";
import { Suspense } from "react";
import { ResetPasswordForm } from "./ResetPasswordForm";

export default function ResetPasswordPage() {
  return (
    <div className="min-h-screen flex flex-col justify-center p-space-4 sm:p-space-6 bg-light-surface text-light-on-surface">
      <main className="max-w-md w-full mx-auto bg-light-surface-card border border-light-border rounded-lg p-space-6 sm:p-space-8 space-y-space-6">
        <h1 className="font-headline text-headline-lg">Set a new password</h1>
        <Suspense fallback={<p className="font-body text-body-md">Loading…</p>}>
          <ResetPasswordForm />
        </Suspense>
        <Link href="/forgot-password" className="font-label text-label-md">
          Request a new token
        </Link>
      </main>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { getStoredUser } from "@/lib/auth";

export default function SplashPage() {
  const router = useRouter();
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      const user = getStoredUser();
      if (user) {
        router.replace("/dashboard");
        return;
      }
      setReady(true);
    }, 900);
    return () => window.clearTimeout(timer);
  }, [router]);

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gradient-to-br from-emerald-900 via-teal-800 to-slate-900 text-white p-space-6">
      <div className="w-16 h-16 rounded-2xl bg-white/15 border border-white/25 flex items-center justify-center font-bold text-2xl mb-space-6">
        PF
      </div>
      <h1 className="font-headline text-headline-lg text-center">Pharmacy Fantasy</h1>
      <p className="font-body text-body-md text-white/80 mt-space-2 text-center max-w-sm">
        B2B pharmaceutical wholesale for chemists, warehouse, delivery, and suppliers.
      </p>
      {!ready ? (
        <p className="mt-space-8 font-label text-label-md text-white/70" aria-live="polite">
          Starting…
        </p>
      ) : (
        <div className="mt-space-8 flex flex-wrap gap-space-3 justify-center">
          <Link href="/login" className="h-10 px-space-5 inline-flex items-center rounded bg-white text-emerald-900 no-underline font-label text-label-md">
            Sign in
          </Link>
          <Link href="/portals" className="h-10 px-space-5 inline-flex items-center rounded border border-white/40 text-white no-underline font-label text-label-md">
            Choose portal
          </Link>
        </div>
      )}
    </div>
  );
}

"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { useQuery } from "@apollo/client";
import { AuthUser, clearAuthSession } from "@/lib/auth";
import { ME_QUERY } from "@/lib/graphql-queries";

interface AuthGuardProps {
  allowedRoles?: string[];
  children: (user: AuthUser) => React.ReactNode;
}

export function AuthGuard({ allowedRoles, children }: AuthGuardProps) {
  const router = useRouter();
  const { data, loading, error, refetch } = useQuery(ME_QUERY, {
    fetchPolicy: "network-only",
  });

  const me = data?.me;
  const isAuthError = !loading && !error && (!me || me.__typename === "AuthErrorType");

  useEffect(() => {
    if (isAuthError) {
      clearAuthSession();
      router.replace("/login");
    }
  }, [isAuthError, router]);

  if (loading) {
    return (
      <main className="auth-shell">
        <section className="auth-card" aria-busy="true">
          <p className="eyebrow">VERIFYING SESSION</p>
          <p className="muted">Loading workspace permissions...</p>
        </section>
      </main>
    );
  }

  if (error) {
    return (
      <main className="auth-shell">
        <section className="auth-card">
          <p className="eyebrow">CONNECTION ERROR</p>
          <h1>Unable to verify session</h1>
          <p className="alert alert-error">{error.message}</p>
          <button type="button" className="btn btn-primary full" onClick={() => refetch()}>
            Retry
          </button>
        </section>
      </main>
    );
  }

  if (isAuthError) {
    return null;
  }

  const user = me as AuthUser;
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return (
      <main className="auth-shell">
        <section className="auth-card">
          <p className="eyebrow">ACCESS DENIED</p>
          <h1>Permission required</h1>
          <p className="muted">
            Your role ({user.role}) does not have access to this workspace section.
          </p>
          <Link href="/dashboard" className="btn btn-primary full">
            Return to Dashboard
          </Link>
        </section>
      </main>
    );
  }

  return <>{children(user)}</>;
}

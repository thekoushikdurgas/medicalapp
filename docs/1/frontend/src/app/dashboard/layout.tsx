"use client";

import { ShellProvider } from "@/components/layout/ShellContext";

/**
 * Hybrid dashboard shell context for all `/dashboard/*` routes.
 * Page chrome (LeftNav / Navbar / optional RightQuickRail) is composed by AppShell
 * so existing AuthGuard + gate wrappers keep working without double chrome.
 */
export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return <ShellProvider>{children}</ShellProvider>;
}

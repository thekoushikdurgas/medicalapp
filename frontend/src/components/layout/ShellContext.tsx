"use client";

import { createContext, useContext, useMemo, useState, type ReactNode } from "react";

interface ShellContextValue {
  mobileNavOpen: boolean;
  setMobileNavOpen: (open: boolean) => void;
  sidebarCollapsed: boolean;
  setSidebarCollapsed: (collapsed: boolean) => void;
  toggleSidebarCollapsed: () => void;
  mobileRailOpen: boolean;
  setMobileRailOpen: (open: boolean | ((prev: boolean) => boolean)) => void;
}

const ShellContext = createContext<ShellContextValue | null>(null);

export function ShellProvider({ children }: { children: ReactNode }) {
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileRailOpen, setMobileRailOpen] = useState(false);

  const value = useMemo(
    () => ({
      mobileNavOpen,
      setMobileNavOpen,
      sidebarCollapsed,
      setSidebarCollapsed,
      toggleSidebarCollapsed: () => setSidebarCollapsed((prev) => !prev),
      mobileRailOpen,
      setMobileRailOpen,
    }),
    [mobileNavOpen, sidebarCollapsed, mobileRailOpen],
  );

  return <ShellContext.Provider value={value}>{children}</ShellContext.Provider>;
}

export function useShell(): ShellContextValue {
  const ctx = useContext(ShellContext);
  if (!ctx) {
    throw new Error("useShell must be used within ShellProvider");
  }
  return ctx;
}

/** Local fallback when AppShell is rendered outside layout (tests / supplier). */
export function useShellOptional(): ShellContextValue | null {
  return useContext(ShellContext);
}

"use client";

import { useEffect, useState } from "react";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";

const KEY = "pf_language";

export default function LanguageSettingsPage() {
  return (
    <AuthGuard>
      {(user) => <Picker user={user} />}
    </AuthGuard>
  );
}

function Picker({ user }: { user: { fullName: string; role: string; id: string; isActive: boolean; email?: string | null; phone?: string | null } }) {
  const [language, setLanguage] = useState("en");
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    try {
      setLanguage(window.localStorage.getItem(KEY) || "en");
    } catch {
      setLanguage("en");
    }
  }, []);

  function save(next: string) {
    setLanguage(next);
    try {
      window.localStorage.setItem(KEY, next);
    } catch {
      // ignore
    }
    setSaved(true);
  }

  return (
    <AppShell user={user} title="Language" subtitle="ACC-05 · Device preference (UI strings remain English in V1)">
      <div className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-4 max-w-xl">
        <label className="flex items-center gap-space-3">
          <input type="radio" name="lang" checked={language === "en"} onChange={() => save("en")} />
          <span className="font-body text-body-md">English</span>
        </label>
        <label className="flex items-center gap-space-3">
          <input type="radio" name="lang" checked={language === "bn"} onChange={() => save("bn")} />
          <span className="font-body text-body-md">বাংলা (Bangla)</span>
        </label>
        {saved ? <p className="font-body text-body-md text-success">Preference saved on this device.</p> : null}
      </div>
    </AppShell>
  );
}

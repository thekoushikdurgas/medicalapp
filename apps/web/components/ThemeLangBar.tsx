"use client";

import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";

export function ThemeLangBar({ iconOnlyTheme = false }: { iconOnlyTheme?: boolean }) {
  const [isDark, setIsDark] = useState(false);
  const [lang, setLang] = useState<"en" | "bn">("en");

  useEffect(() => {
    try {
      const savedTheme = localStorage.getItem("pf-theme");
      const dark = savedTheme === "dark";
      setIsDark(dark);
      document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");

      const savedLang = localStorage.getItem("pf-lang");
      if (savedLang === "bn" || savedLang === "en") {
        setLang(savedLang);
      }
    } catch {
      // Ignore storage errors
    }
  }, []);

  const toggleTheme = () => {
    const nextDark = !isDark;
    setIsDark(nextDark);
    document.documentElement.setAttribute("data-theme", nextDark ? "dark" : "light");
    try {
      localStorage.setItem("pf-theme", nextDark ? "dark" : "light");
    } catch {
      // Ignore storage errors
    }
  };

  const toggleLang = () => {
    const next = lang === "en" ? "bn" : "en";
    setLang(next);
    document.documentElement.lang = next;
    try {
      localStorage.setItem("pf-lang", next);
    } catch {
      // Ignore storage errors
    }
  };

  return (
    <div className="pf-auth-shell__actions">
      <button
        type="button"
        className="pf-btn pf-btn--outline pf-btn--sm"
        aria-pressed={lang === "bn"}
        onClick={toggleLang}
      >
        {lang === "en" ? "EN / বাংলা" : "বাংলা / EN"}
      </button>
      <button
        type="button"
        id="theme-toggle"
        className={iconOnlyTheme ? "pf-btn pf-btn--ghost pf-btn--sm" : "pf-btn pf-btn--outline pf-btn--sm"}
        aria-pressed={isDark}
        aria-label={isDark ? "Switch to light mode" : "Toggle dark mode"}
        onClick={toggleTheme}
      >
        {isDark ? (
          <Sun className="pf-btn__icon" size={iconOnlyTheme ? 16 : 15} strokeWidth={1.75} aria-hidden="true" />
        ) : (
          <Moon className="pf-btn__icon" size={iconOnlyTheme ? 16 : 15} strokeWidth={1.75} aria-hidden="true" />
        )}
        {!iconOnlyTheme && <span>{isDark ? "Light" : "Theme"}</span>}
      </button>
    </div>
  );
}

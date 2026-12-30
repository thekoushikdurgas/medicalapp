"use client";

import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";
import { syncLanguageDOM } from "../lib/bn-translator";

export type LangCode = "en" | "bn";

export function useLang(): LangCode {
  const [lang, setLang] = useState<LangCode>("en");

  useEffect(() => {
    const sync = () => {
      try {
        const saved = localStorage.getItem("pf-lang");
        const docLang = document.documentElement.lang;
        if (saved === "bn" || saved === "en") {
          setLang(saved);
        } else if (docLang === "bn" || docLang === "en") {
          setLang(docLang);
        }
      } catch {
        // Ignore storage errors
      }
    };
    sync();
    const onCustom = (e: Event) => {
      const next = (e as CustomEvent<LangCode>).detail;
      if (next === "bn" || next === "en") setLang(next);
    };
    window.addEventListener("pf-lang-change", onCustom);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener("pf-lang-change", onCustom);
      window.removeEventListener("storage", sync);
    };
  }, []);

  return lang;
}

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
        document.documentElement.lang = savedLang;
      }
    } catch {
      // Ignore storage errors
    }
  }, []);

  useEffect(() => {
    return syncLanguageDOM(lang);
  }, [lang]);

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
    window.dispatchEvent(new CustomEvent("pf-lang-change", { detail: next }));
  };

  return (
    <div className="pf-auth-shell__actions" data-no-translate="true">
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
        {!iconOnlyTheme && (
          <span>
            {lang === "bn" ? (isDark ? "লাইট" : "থিম") : isDark ? "Light" : "Theme"}
          </span>
        )}
      </button>
    </div>
  );
}

"use client";

import { useState } from "react";
import Link from "next/link";
import convertedRoutes from "@/lib/converted-routes.json";

export interface ScreenItem {
  slug: string;
  category: string;
  label: string;
}

const CONVERTED_ROUTES: Record<string, string> = convertedRoutes as Record<string, string>;

const CATEGORY_LABELS: Record<string, string> = {
  oa_: "Order & Admin (oa_)",
  wh_: "Warehouse (wh_)",
  sa_: "Sales & Analytics (sa_)",
  auth_: "Auth (auth_)",
  acc_: "Accounts (acc_)",
  com_: "Compliance (com_)",
  sup_: "Supplier (sup_)",
  sys_: "System (sys_)",
  leg_: "Legal (leg_)",
  mobile_: "Mobile (mobile_)",
  other: "Other",
};

export function ScreensGrid({ screens }: { screens: ScreenItem[] }) {
  const [search, setSearch] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("ALL");

  const categories = Array.from(new Set(screens.map((s) => s.category)));
  const filtered = screens.filter((s) => {
    const matchesCat = selectedCategory === "ALL" || s.category === selectedCategory;
    const q = search.trim().toLowerCase();
    const matchesQuery = !q || s.slug.toLowerCase().includes(q) || s.label.toLowerCase().includes(q);
    return matchesCat && matchesQuery;
  });

  const grouped = filtered.reduce<Record<string, ScreenItem[]>>((acc, item) => {
    (acc[item.category] ??= []).push(item);
    return acc;
  }, {});

  return (
    <div className="space-y-space-6">
      <div className="flex flex-col sm:flex-row gap-space-3">
        <input
          type="search"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search screens by slug or name..."
          className="flex-1 h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
        />
        <select
          aria-label="Filter screens by category"
          value={selectedCategory}
          onChange={(e) => setSelectedCategory(e.target.value)}
          className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
        >
          <option value="ALL">All Categories ({screens.length})</option>
          {categories.map((cat) => (
            <option key={cat} value={cat}>
              {CATEGORY_LABELS[cat] ?? cat}
            </option>
          ))}
        </select>
      </div>

      {Object.keys(grouped).length === 0 ? (
        <div className="p-space-6 rounded-lg bg-light-surface-card border border-light-border text-center text-light-on-surface-muted">
          No screens match your filter.
        </div>
      ) : (
        Object.entries(grouped).map(([cat, items]) => (
          <section key={cat} className="space-y-space-3">
            <h2 className="font-title text-title-md text-light-on-surface">
              {CATEGORY_LABELS[cat] ?? cat} ({items.length})
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-space-4">
              {items.map((item) => {
                const route = CONVERTED_ROUTES[item.slug];
                const cardBody = (
                  <>
                    <div className="flex items-center justify-between gap-space-2">
                      <p className="font-mono text-mono-sm text-brand-emerald truncate">
                        {item.slug}
                      </p>
                      <span
                        className={`shrink-0 px-space-2 py-0.5 rounded-full font-caption text-caption ${
                          route
                            ? "bg-success-container text-on-success-container"
                            : "bg-light-surface text-light-on-surface-muted border border-light-border"
                        }`}
                      >
                        {route ? "Converted" : "Pending"}
                      </span>
                    </div>
                    <p className="font-body text-body-md font-medium mt-space-1 text-light-on-surface">
                      {item.label}
                    </p>
                    {route && (
                      <p className="font-mono text-mono-sm text-light-on-surface-secondary mt-space-1 truncate">
                        {route}
                      </p>
                    )}
                  </>
                );

                return route ? (
                  <Link
                    key={item.slug}
                    href={route}
                    className="block p-space-4 rounded-lg bg-light-surface-card border border-light-border hover:border-brand-emerald transition-colors"
                  >
                    {cardBody}
                  </Link>
                ) : (
                  <div
                    key={item.slug}
                    className="p-space-4 rounded-lg bg-light-surface-card border border-light-border opacity-80"
                  >
                    {cardBody}
                  </div>
                );
              })}
            </div>
          </section>
        ))
      )}
    </div>
  );
}

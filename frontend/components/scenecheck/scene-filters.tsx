"use client";

import { Search } from "lucide-react";
import { cn } from "@/lib/utils";
import type { Scene } from "@/lib/types";

export type FilterKey =
  | "ALL"
  | "READY"
  | "NEEDS_REVIEW"
  | "HIGH_RISK"
  | "NIGHT"
  | "EXTERIOR"
  | "RESEARCH"
  | "ACCESSIBILITY"
  | "SAFETY";

const FILTERS: { key: FilterKey; label: string }[] = [
  { key: "ALL", label: "All" },
  { key: "READY", label: "Ready" },
  { key: "NEEDS_REVIEW", label: "Needs Review" },
  { key: "HIGH_RISK", label: "High Risk" },
  { key: "NIGHT", label: "Night" },
  { key: "EXTERIOR", label: "Exterior" },
  { key: "RESEARCH", label: "Research Available" },
  { key: "ACCESSIBILITY", label: "Accessibility" },
  { key: "SAFETY", label: "Safety" },
];

export function matchesFilter(scene: Scene, filter: FilterKey): boolean {
  const pending = scene.recommendations.some((r) => r.status === "PENDING");
  switch (filter) {
    case "ALL":
      return true;
    case "READY":
      return !pending && scene.risk_level !== "CRITICAL";
    case "NEEDS_REVIEW":
      return pending;
    case "HIGH_RISK":
      return scene.risk_level === "HIGH" || scene.risk_level === "CRITICAL";
    case "NIGHT":
      return scene.time_of_day === "NIGHT";
    case "EXTERIOR":
      return scene.interior_exterior !== "INT";
    case "RESEARCH":
      return scene.research.length > 0;
    case "ACCESSIBILITY":
      return scene.findings.some((f) => f.category === "ACCESSIBILITY");
    case "SAFETY":
      return scene.findings.some((f) => f.category === "SAFETY");
  }
}

export function matchesSearch(scene: Scene, query: string): boolean {
  if (!query.trim()) return true;
  const q = query.toLowerCase();
  return (
    scene.heading.toLowerCase().includes(q) ||
    scene.location.toLowerCase().includes(q) ||
    scene.characters.some((c) => c.toLowerCase().includes(q))
  );
}

export function SceneFilters({
  active,
  onChange,
  query,
  onQueryChange,
}: {
  active: FilterKey;
  onChange: (f: FilterKey) => void;
  query: string;
  onQueryChange: (q: string) => void;
}) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex flex-wrap gap-1 rounded-full border border-white/60 bg-white/50 p-1 backdrop-blur">
        {FILTERS.map((f) => (
          <button
            key={f.key}
            onClick={() => onChange(f.key)}
            aria-pressed={active === f.key}
            className={cn(
              "rounded-full px-3 py-1.5 text-xs font-semibold transition-all",
              active === f.key
                ? "bg-white text-ink-950 shadow-card"
                : "text-ink-500 hover:text-ink-900"
            )}
          >
            {f.label}
          </button>
        ))}
      </div>
      <div className="relative w-full sm:w-64">
        <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-300" />
        <input
          value={query}
          onChange={(e) => onQueryChange(e.target.value)}
          placeholder="Search scene, location, character..."
          aria-label="Search scenes"
          className="w-full rounded-full border border-white/60 bg-white/70 py-2 pl-10 pr-4 text-sm shadow-card backdrop-blur focus:border-amber-400"
        />
      </div>
    </div>
  );
}

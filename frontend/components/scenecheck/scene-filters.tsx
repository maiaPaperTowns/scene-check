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
      <div className="flex flex-wrap gap-1.5">
        {FILTERS.map((f) => (
          <button
            key={f.key}
            onClick={() => onChange(f.key)}
            aria-pressed={active === f.key}
            className={cn(
              "rounded-full border px-3 py-1.5 text-xs font-medium transition-colors",
              active === f.key
                ? "border-ink-950 bg-ink-950 text-paper"
                : "border-ink-200 bg-white text-ink-600 hover:border-ink-400"
            )}
          >
            {f.label}
          </button>
        ))}
      </div>
      <div className="relative w-full sm:w-64">
        <Search className="absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-300" />
        <input
          value={query}
          onChange={(e) => onQueryChange(e.target.value)}
          placeholder="Search scene, location, character..."
          aria-label="Search scenes"
          className="w-full rounded-lg border border-ink-200 bg-white py-1.5 pl-8 pr-3 text-sm focus:border-amber-400"
        />
      </div>
    </div>
  );
}

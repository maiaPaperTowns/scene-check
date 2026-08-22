"use client";

import { useState } from "react";
import { Info } from "lucide-react";
import { cn } from "@/lib/utils";
import type { ReadinessBreakdown } from "@/lib/types";

function scoreColor(score: number): string {
  if (score >= 80) return "text-risk-low";
  if (score >= 55) return "text-risk-medium";
  return "text-risk-critical";
}

export function ReadinessGauge({ readiness }: { readiness: ReadinessBreakdown }) {
  const [open, setOpen] = useState(false);
  const pct = readiness.score;
  const circumference = 2 * Math.PI * 42;
  const offset = circumference * (1 - pct / 100);

  return (
    <div className="relative">
      <div className="flex items-center gap-5">
        <div className="relative h-24 w-24 shrink-0">
          <svg viewBox="0 0 100 100" className="h-24 w-24 -rotate-90">
            <circle cx="50" cy="50" r="42" fill="none" strokeWidth="8" className="stroke-ink-100" />
            <circle
              cx="50"
              cy="50"
              r="42"
              fill="none"
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              className={cn(scoreColor(pct), "stroke-current transition-all duration-700 ease-out")}
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className={cn("font-display text-2xl leading-none", scoreColor(pct))}>
              {pct}%
            </span>
          </div>
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-1.5">
            <p className="label-eyebrow">SceneCheck readiness estimate</p>
            <button
              type="button"
              aria-expanded={open}
              aria-label="How is the readiness estimate calculated?"
              onClick={() => setOpen((v) => !v)}
              className="text-ink-300 hover:text-ink-600"
            >
              <Info className="h-3.5 w-3.5" />
            </button>
          </div>
          <p className="mt-1 text-sm text-ink-600">
            Not an objective or scientific score -- a transparent estimate of
            how much AI-flagged risk is still unresolved and how many
            recommendations still need your review.
          </p>
        </div>
      </div>

      {open && (
        <div className="surface-dim mt-4 p-4 text-sm animate-slideIn">
          <p className="font-medium text-ink-800">How this is calculated</p>
          <p className="mt-1 text-ink-600">
            Starts at 100. Unresolved CRITICAL findings subtract 15 each, HIGH
            subtract 8, MEDIUM subtract 3 (a finding is "resolved" once you
            approve or modify a recommendation for that scene). Each
            recommendation still awaiting your review subtracts 2. The score
            can't go below 0.
          </p>
          {readiness.deductions.length > 0 && (
            <ul className="mt-3 flex flex-col gap-1 border-t border-ink-100 pt-3">
              {readiness.deductions.slice(0, 8).map((d, i) => (
                <li key={i} className="flex justify-between gap-2 text-xs text-ink-600">
                  <span>{d.reason}</span>
                  <span className="shrink-0 font-mono text-risk-critical">{d.points}</span>
                </li>
              ))}
              {readiness.deductions.length > 8 && (
                <li className="text-xs text-ink-400">
                  +{readiness.deductions.length - 8} more
                </li>
              )}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}

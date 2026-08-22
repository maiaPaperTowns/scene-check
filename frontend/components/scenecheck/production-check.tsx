import { CheckCircle2, AlertTriangle } from "lucide-react";
import type { ProductionSummary } from "@/lib/types";

export function ProductionCheck({ summary }: { summary: ProductionSummary }) {
  const rows: { ok: boolean; text: string }[] = [
    { ok: summary.cast_count > 0, text: `Cast identified (${summary.cast_count})` },
    { ok: summary.prop_count > 0, text: `Props identified (${summary.prop_count})` },
    { ok: summary.location_count > 0, text: `Locations identified (${summary.location_count})` },
  ];
  const warnings: { count: number; text: string }[] = [
    { count: summary.scheduling_concerns, text: "scheduling concern(s)" },
    { count: summary.safety_concerns, text: "safety concern(s)" },
    { count: summary.accessibility_concerns, text: "accessibility consideration(s)" },
  ].filter((w) => w.count > 0);

  return (
    <div className="flex flex-col gap-2">
      {rows.map((r) => (
        <div key={r.text} className="flex items-center gap-2 text-sm">
          <CheckCircle2 className={`h-4 w-4 shrink-0 ${r.ok ? "text-risk-low" : "text-ink-300"}`} />
          <span className={r.ok ? "text-ink-800" : "text-ink-400"}>{r.text}</span>
        </div>
      ))}
      {warnings.map((w) => (
        <div key={w.text} className="flex items-center gap-2 text-sm">
          <AlertTriangle className="h-4 w-4 shrink-0 text-amber-500" />
          <span className="text-ink-800">
            {w.count} {w.text}
          </span>
        </div>
      ))}
      {warnings.length === 0 && (
        <p className="mt-1 text-sm text-ink-400">
          No scheduling, safety, or accessibility concerns detected.
        </p>
      )}
    </div>
  );
}

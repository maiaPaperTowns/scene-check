import { Check, Loader2, AlertCircle, Circle } from "lucide-react";
import { cn } from "@/lib/utils";
import type { AgentStep } from "@/lib/types";

function formatDuration(ms: number | null): string | null {
  if (ms == null) return null;
  if (ms < 1000) return `${ms}ms`;
  return `${(ms / 1000).toFixed(1)}s`;
}

export function ProgressSteps({ steps }: { steps: AgentStep[] }) {
  return (
    <ol className="flex flex-col gap-0.5">
      {steps.map((step, i) => (
        <li
          key={step.step}
          className={cn(
            "flex items-start gap-3 rounded-2xl px-3 py-3 transition-colors",
            step.status === "running" && "bg-amber-50/80",
            step.status === "error" && "bg-risk-critical/5"
          )}
        >
          <div className="mt-0.5 shrink-0">
            {step.status === "completed" && (
              <span className="flex h-5 w-5 items-center justify-center rounded-full bg-risk-low text-white">
                <Check className="h-3 w-3" strokeWidth={3} />
              </span>
            )}
            {step.status === "running" && (
              <span className="flex h-5 w-5 items-center justify-center rounded-full bg-gradient-to-br from-amber-400 to-amber-500 text-white">
                <Loader2 className="h-3 w-3 animate-spin" strokeWidth={3} />
              </span>
            )}
            {step.status === "error" && (
              <span className="flex h-5 w-5 items-center justify-center rounded-full bg-risk-critical text-white">
                <AlertCircle className="h-3 w-3" strokeWidth={3} />
              </span>
            )}
            {step.status === "pending" && (
              <span className="flex h-5 w-5 items-center justify-center rounded-full border-2 border-ink-200 text-ink-200">
                <Circle className="h-2 w-2 fill-current" />
              </span>
            )}
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-baseline justify-between gap-2">
              <span
                className={cn(
                  "text-sm font-medium",
                  step.status === "pending" ? "text-ink-300" : "text-ink-900"
                )}
              >
                {i + 1}. {step.label}
              </span>
              {step.duration_ms != null && (
                <span className="font-mono text-xs text-ink-300 shrink-0">
                  {formatDuration(step.duration_ms)}
                </span>
              )}
            </div>
            {step.detail && (
              <p className="mt-0.5 text-xs text-ink-500">{step.detail}</p>
            )}
            {step.error && (
              <p className="mt-0.5 text-xs text-risk-critical">{step.error}</p>
            )}
          </div>
        </li>
      ))}
    </ol>
  );
}

"use client";

import { use, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { TopNav } from "@/components/scenecheck/top-nav";
import { ProgressSteps } from "@/components/scenecheck/progress-steps";
import { useAnalysisStream } from "@/lib/useAnalysisStream";
import { startAnalysis, getProductionDetail } from "@/lib/api";
import type { Production } from "@/lib/types";

export default function AnalysisPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const { run } = useAnalysisStream(id);
  const [production, setProduction] = useState<Production | null>(null);
  const started = useRef(false);

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    (async () => {
      try {
        const detail = await getProductionDetail(id);
        setProduction(detail.production);
        if (detail.production.analysis_status === "NOT_STARTED") {
          await startAnalysis(id);
        }
      } catch {
        // getProductionDetail can 404 only if id is wrong; ignore otherwise
      }
    })();
  }, [id]);

  useEffect(() => {
    if (run?.status === "COMPLETED") {
      const t = setTimeout(() => router.push(`/productions/${id}`), 1200);
      return () => clearTimeout(t);
    }
  }, [run?.status, id, router]);

  const completedCount = run?.steps.filter((s) => s.status === "completed").length ?? 0;
  const total = run?.steps.length ?? 8;

  return (
    <div className="min-h-screen">
      <TopNav productionTitle={production?.title} productionId={id} />
      <main className="mx-auto max-w-2xl px-6 py-14">
        <p className="label-eyebrow">Analyzing {production?.title ?? "your screenplay"}</p>
        <h1 className="mt-2 font-display text-3xl font-extrabold text-ink-950">
          Your AI production crew is working
        </h1>
        <p className="mt-2 text-ink-600">
          Each step below reflects real backend work -- not a fake timer.
          This usually takes under a minute.
        </p>

        <div className="surface mt-8 p-2">
          {run ? (
            <ProgressSteps steps={run.steps} />
          ) : (
            <div className="p-6 text-sm text-ink-400">Connecting to analysis stream...</div>
          )}
        </div>

        <div className="mt-4 h-1.5 w-full overflow-hidden rounded-full bg-ink-100">
          <div
            className="h-full rounded-full bg-gradient-to-r from-amber-400 to-amber-500 transition-all duration-500"
            style={{ width: `${(completedCount / total) * 100}%` }}
          />
        </div>

        {run?.status === "COMPLETED" && (
          <div className="mt-6 flex items-center justify-between rounded-3xl border border-risk-low/30 bg-risk-low/5 p-4">
            <p className="text-sm font-medium text-risk-low">
              Analysis complete. Opening your dashboard...
            </p>
            <Button size="sm" onClick={() => router.push(`/productions/${id}`)}>
              View now <ArrowRight className="h-3.5 w-3.5" />
            </Button>
          </div>
        )}

        {run?.status === "FAILED" && (
          <div className="mt-6 flex flex-col gap-3 rounded-3xl border border-risk-critical/30 bg-risk-critical/5 p-4">
            <div className="flex items-start gap-2">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-risk-critical" />
              <div>
                <p className="text-sm font-medium text-risk-critical">Analysis could not complete</p>
                <p className="mt-1 text-sm text-ink-600">{run.error}</p>
                <p className="mt-2 text-xs text-ink-400">
                  If this mentions missing credentials, check GOOGLE_CLOUD_PROJECT /
                  GEMINI_API_KEY and PARALLEL_API_KEY in your backend .env -- see
                  the README for setup instructions.
                </p>
              </div>
            </div>
            <div>
              <Button
                size="sm"
                variant="outline"
                onClick={async () => {
                  await startAnalysis(id);
                }}
              >
                Retry analysis
              </Button>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

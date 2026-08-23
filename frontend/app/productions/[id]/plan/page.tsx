"use client";

import { use, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, Printer, Loader2 } from "lucide-react";
import { TopNav } from "@/components/scenecheck/top-nav";
import { Button } from "@/components/ui/button";
import { Chip } from "@/components/ui/badge";
import { RiskBadge } from "@/components/scenecheck/risk-badge";
import { getFinalPlan } from "@/lib/api";
import { formatDateTime, productionTypeLabel } from "@/lib/utils";
import { ApiError } from "@/lib/api";
import type { FinalPlan } from "@/lib/types";

function Section({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section className="border-t border-ink-100 py-6 first:border-t-0 first:pt-0">
      <h2 className="font-display text-xl font-bold text-ink-950">{title}</h2>
      <div className="mt-3">{children}</div>
    </section>
  );
}

function EmptyNote({ children }: { children: React.ReactNode }) {
  return <p className="text-sm text-ink-400">{children}</p>;
}

export default function FinalPlanPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [plan, setPlan] = useState<FinalPlan | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const p = await getFinalPlan(id);
        if (!cancelled) setPlan(p);
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof ApiError && err.status === 409
              ? "Analysis hasn't finished yet -- the final plan isn't available until it completes."
              : "Couldn't load the final plan."
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [id]);

  if (loading) {
    return (
      <div className="min-h-screen">
        <TopNav />
        <div className="flex h-64 items-center justify-center text-ink-400">
          <Loader2 className="h-5 w-5 animate-spin" />
        </div>
      </div>
    );
  }

  if (error || !plan) {
    return (
      <div className="min-h-screen">
        <TopNav />
        <div className="mx-auto max-w-md px-6 py-24 text-center">
          <p className="text-ink-600">{error}</p>
          <Link href={`/productions/${id}`} className="mt-3 inline-block text-amber-700 hover:underline">
            Back to dashboard
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      <div className="print:hidden">
        <TopNav productionTitle={plan.production.title} productionId={id} />
      </div>

      <main className="mx-auto max-w-3xl px-4 py-8 sm:px-6 print:px-0 print:py-0">
        <div className="flex items-center justify-between print:hidden">
          <Link
            href={`/productions/${id}`}
            className="inline-flex items-center gap-1 text-sm text-ink-500 hover:text-ink-900"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> Back to dashboard
          </Link>
          <Button variant="outline" size="sm" onClick={() => window.print()}>
            <Printer className="h-3.5 w-3.5" /> Print / Save as PDF
          </Button>
        </div>

        <header className="mt-6">
          <p className="label-eyebrow">Final Production Plan</p>
          <h1 className="mt-1 font-display text-3xl font-extrabold text-ink-950">{plan.production.title}</h1>
          <p className="mt-1 text-sm text-ink-500">
            {productionTypeLabel(plan.production)}
            {plan.production.city ? ` · ${plan.production.city}` : ""} · Generated{" "}
            {formatDateTime(plan.generated_at)}
          </p>
          <p className="mt-2 inline-flex items-center gap-2 text-sm">
            <span className="font-medium text-ink-800">
              SceneCheck readiness estimate: {plan.readiness.score}%
            </span>
          </p>
        </header>

        <div className="surface mt-6 flex flex-col p-6 print:border-0 print:bg-transparent print:p-0 print:shadow-none print:backdrop-blur-none sm:p-8">
          <Section title="Production Overview">
            <div className="grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
              <div>
                <p className="text-ink-400">Scenes</p>
                <p className="font-display text-xl font-bold text-ink-950">{plan.scene_breakdown.length}</p>
              </div>
              <div>
                <p className="text-ink-400">Cast</p>
                <p className="font-display text-xl font-bold text-ink-950">{plan.cast.length}</p>
              </div>
              <div>
                <p className="text-ink-400">Locations</p>
                <p className="font-display text-xl font-bold text-ink-950">{plan.locations.length}</p>
              </div>
              <div>
                <p className="text-ink-400">Unresolved risks</p>
                <p className="font-display text-xl font-bold text-ink-950">{plan.unresolved_risks.length}</p>
              </div>
            </div>
          </Section>

          <Section title="Scene Breakdown">
            <div className="flex flex-col gap-2">
              {plan.scene_breakdown
                .slice()
                .sort((a, b) => a.scene_number - b.scene_number)
                .map((s) => (
                  <div key={s.id} className="flex items-center justify-between gap-3 rounded-2xl border border-ink-100 bg-white/50 px-3 py-2 text-sm">
                    <span>
                      <span className="font-mono text-ink-400">#{s.scene_number}</span>{" "}
                      {s.heading}
                    </span>
                    <RiskBadge level={s.risk_level} />
                  </div>
                ))}
            </div>
          </Section>

          <Section title="Cast">
            {plan.cast.length === 0 ? (
              <EmptyNote>No named cast identified.</EmptyNote>
            ) : (
              <div className="flex flex-wrap gap-1.5">
                {plan.cast.map((c) => (
                  <Chip key={c}>{c}</Chip>
                ))}
              </div>
            )}
          </Section>

          <Section title="Locations">
            {plan.locations.length === 0 ? (
              <EmptyNote>No locations identified.</EmptyNote>
            ) : (
              <div className="flex flex-wrap gap-1.5">
                {plan.locations.map((l) => (
                  <Chip key={l}>{l}</Chip>
                ))}
              </div>
            )}
          </Section>

          <Section title="Props">
            {plan.props.length === 0 ? (
              <EmptyNote>No props identified.</EmptyNote>
            ) : (
              <div className="flex flex-wrap gap-1.5">
                {plan.props.map((p) => (
                  <Chip key={p}>{p}</Chip>
                ))}
              </div>
            )}
          </Section>

          <Section title="Equipment">
            {plan.equipment.length === 0 ? (
              <EmptyNote>No special equipment identified.</EmptyNote>
            ) : (
              <div className="flex flex-wrap gap-1.5">
                {plan.equipment.map((e) => (
                  <Chip key={e}>{e}</Chip>
                ))}
              </div>
            )}
          </Section>

          <Section title="Safety Considerations">
            {plan.safety_considerations.length === 0 ? (
              <EmptyNote>No major safety risks detected.</EmptyNote>
            ) : (
              <ul className="flex flex-col gap-1.5 text-sm">
                {plan.safety_considerations.map((f) => (
                  <li key={f.id}>
                    Scene {f.scene_number}: <strong>{f.title}</strong> -- {f.description}
                  </li>
                ))}
              </ul>
            )}
          </Section>

          <Section title="Accessibility Considerations">
            {plan.accessibility_considerations.length === 0 ? (
              <EmptyNote>No accessibility considerations flagged.</EmptyNote>
            ) : (
              <ul className="flex flex-col gap-1.5 text-sm">
                {plan.accessibility_considerations.map((f) => (
                  <li key={f.id}>
                    Scene {f.scene_number}: <strong>{f.title}</strong> -- {f.description}
                  </li>
                ))}
              </ul>
            )}
          </Section>

          <Section title="Scheduling Considerations">
            {plan.scheduling_considerations.length === 0 ? (
              <EmptyNote>No scheduling concerns flagged.</EmptyNote>
            ) : (
              <ul className="flex flex-col gap-1.5 text-sm">
                {plan.scheduling_considerations.map((f) => (
                  <li key={f.id}>
                    Scene {f.scene_number}: <strong>{f.title}</strong> -- {f.description}
                  </li>
                ))}
              </ul>
            )}
          </Section>

          <Section title="External Production Context">
            {plan.external_context.length === 0 ? (
              <EmptyNote>No external research was gathered for this production.</EmptyNote>
            ) : (
              <ul className="flex flex-col gap-1.5 text-sm">
                {plan.external_context.map((r) => (
                  <li key={r.id}>
                    Scene {r.scene_number}: <a href={r.url} className="text-amber-700 hover:underline">{r.title}</a>{" "}
                    <span className="text-ink-400">({r.domain})</span>
                  </li>
                ))}
              </ul>
            )}
          </Section>

          <Section title="Approved Recommendations">
            {plan.approved_recommendations.length === 0 ? (
              <EmptyNote>No recommendations have been approved yet.</EmptyNote>
            ) : (
              <ul className="flex flex-col gap-1.5 text-sm">
                {plan.approved_recommendations.map((r) => (
                  <li key={r.id}>
                    Scene {r.scene_number}: <strong>{r.title}</strong> -- {r.final_decision}
                  </li>
                ))}
              </ul>
            )}
          </Section>

          <Section title="Human-Modified Decisions">
            {plan.modified_decisions.length === 0 ? (
              <EmptyNote>No recommendations have been modified.</EmptyNote>
            ) : (
              <ul className="flex flex-col gap-2 text-sm">
                {plan.modified_decisions.map((r) => (
                  <li key={r.id}>
                    <p>
                      Scene {r.scene_number}: <strong>{r.title}</strong>
                    </p>
                    <p className="text-ink-400 italic">AI suggested: {r.original_recommendation}</p>
                    <p className="text-ink-800">You decided: {r.final_decision}</p>
                  </li>
                ))}
              </ul>
            )}
          </Section>

          <Section title="Unresolved Risks">
            {plan.unresolved_risks.length === 0 ? (
              <EmptyNote>No unresolved risk findings -- nice work.</EmptyNote>
            ) : (
              <ul className="flex flex-col gap-1.5 text-sm">
                {plan.unresolved_risks.map((f) => (
                  <li key={f.id} className="flex items-center gap-2">
                    <RiskBadge level={f.severity} />
                    Scene {f.scene_number}: {f.title}
                  </li>
                ))}
              </ul>
            )}
          </Section>

          <Section title="Rejected AI Suggestions">
            {plan.rejected_suggestions.length === 0 ? (
              <EmptyNote>No recommendations have been rejected.</EmptyNote>
            ) : (
              <ul className="flex flex-col gap-1.5 text-sm">
                {plan.rejected_suggestions.map((r) => (
                  <li key={r.id}>
                    Scene {r.scene_number}: <strong>{r.title}</strong>
                    {r.human_comment ? ` -- ${r.human_comment}` : ""}
                  </li>
                ))}
              </ul>
            )}
          </Section>
        </div>
      </main>
    </div>
  );
}

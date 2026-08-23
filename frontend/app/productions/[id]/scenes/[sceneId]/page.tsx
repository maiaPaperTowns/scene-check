"use client";

import { use, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, ExternalLink, Loader2 } from "lucide-react";
import { TopNav } from "@/components/scenecheck/top-nav";
import { RiskBadge } from "@/components/scenecheck/risk-badge";
import { RecommendationCard } from "@/components/scenecheck/recommendation-card";
import { Chip } from "@/components/ui/badge";
import { getScene, getProductionDetail } from "@/lib/api";
import type { Recommendation, Scene } from "@/lib/types";

const SEVERITY_BORDER: Record<string, string> = {
  LOW: "border-l-risk-low",
  MEDIUM: "border-l-risk-medium",
  HIGH: "border-l-risk-high",
  CRITICAL: "border-l-risk-critical",
};

function BreakdownGroup({ label, items }: { label: string; items: string[] }) {
  if (items.length === 0) return null;
  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-wide text-ink-400">{label}</p>
      <div className="mt-1.5 flex flex-wrap gap-1.5">
        {items.map((item) => (
          <Chip key={item}>{item}</Chip>
        ))}
      </div>
    </div>
  );
}

export default function SceneDetailPage({
  params,
}: {
  params: Promise<{ id: string; sceneId: string }>;
}) {
  const { id, sceneId } = use(params);
  const [scene, setScene] = useState<Scene | null>(null);
  const [productionTitle, setProductionTitle] = useState<string | undefined>();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [s, detail] = await Promise.all([
          getScene(id, sceneId),
          getProductionDetail(id),
        ]);
        if (cancelled) return;
        setScene(s);
        setProductionTitle(detail.production.title);
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [id, sceneId]);

  function handleRecommendationChanged(updated: Recommendation) {
    setScene((prev) =>
      prev
        ? {
            ...prev,
            recommendations: prev.recommendations.map((r) =>
              r.id === updated.id ? updated : r
            ),
          }
        : prev
    );
  }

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

  if (!scene) {
    return (
      <div className="min-h-screen">
        <TopNav />
        <div className="mx-auto max-w-md px-6 py-24 text-center text-ink-600">Scene not found.</div>
      </div>
    );
  }

  const b = scene.breakdown;
  const pendingCount = scene.recommendations.filter((r) => r.status === "PENDING").length;

  return (
    <div className="min-h-screen">
      <TopNav productionTitle={productionTitle} productionId={id} />
      <main className="mx-auto max-w-3xl px-4 py-8 sm:px-6">
        <Link
          href={`/productions/${id}`}
          className="inline-flex items-center gap-1 text-sm text-ink-500 hover:text-ink-900"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> Back to dashboard
        </Link>

        <div className="mt-4 flex items-start justify-between gap-4">
          <div>
            <p className="label-eyebrow">Scene {scene.scene_number}</p>
            <h1 className="mt-1 font-display text-3xl font-extrabold text-ink-950">{scene.heading}</h1>
          </div>
          <div className="flex flex-col items-end gap-2">
            <RiskBadge level={scene.risk_level} />
            <span className="text-xs text-ink-400">Complexity {scene.complexity_score}/10</span>
          </div>
        </div>

        <section className="surface mt-6 p-5">
          <p className="label-eyebrow mb-2">Script evidence</p>
          <p className="whitespace-pre-wrap font-mono text-sm leading-relaxed text-ink-800">
            {scene.raw_text}
          </p>
        </section>

        <section className="surface mt-4 p-5">
          <p className="label-eyebrow mb-3">Production breakdown</p>
          {b ? (
            <div className="grid gap-4 sm:grid-cols-2">
              <BreakdownGroup label="Cast" items={scene.characters} />
              <BreakdownGroup label="Background" items={b.background_actors} />
              <BreakdownGroup label="Props" items={b.props} />
              <BreakdownGroup label="Wardrobe" items={b.wardrobe} />
              <BreakdownGroup label="Vehicles" items={b.vehicles} />
              <BreakdownGroup label="Animals" items={b.animals} />
              <BreakdownGroup label="Makeup/SFX" items={b.makeup_sfx} />
              <BreakdownGroup label="VFX" items={b.vfx} />
              <BreakdownGroup label="Equipment" items={b.equipment} />
              <BreakdownGroup label="Weather/environment" items={b.weather_environment} />
              <BreakdownGroup label="Stunts/action" items={b.stunts_actions} />
              <BreakdownGroup
                label="Location"
                items={[`${scene.interior_exterior} · ${scene.location} · ${scene.time_of_day}`]}
              />
              {b.crowd_requirements && (
                <BreakdownGroup label="Crowd" items={[b.crowd_requirements]} />
              )}
            </div>
          ) : (
            <p className="text-sm text-ink-400">No breakdown data available for this scene.</p>
          )}
          {b?.production_notes && (
            <p className="mt-4 border-t border-ink-100 pt-3 text-sm text-ink-600">
              {b.production_notes}
            </p>
          )}
        </section>

        <section className="mt-8">
          <h2 className="font-display text-xl font-bold text-ink-950">Risk findings</h2>
          {scene.findings.length === 0 ? (
            <p className="surface-dim mt-3 p-4 text-sm text-ink-500">
              No major production risks detected in this scene.
            </p>
          ) : (
            <div className="mt-3 flex flex-col gap-2">
              {scene.findings.map((f) => (
                <div
                  key={f.id}
                  className={`surface border-l-4 p-4 ${SEVERITY_BORDER[f.severity]}`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <p className="font-medium text-ink-900">{f.title}</p>
                    <RiskBadge level={f.severity} />
                  </div>
                  <p className="mt-1 text-sm text-ink-600">{f.description}</p>
                  <p className="mt-2 font-mono text-xs text-ink-400">
                    &ldquo;{f.evidence}&rdquo;
                  </p>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="mt-8">
          <h2 className="font-display text-xl font-bold text-ink-950">External research</h2>
          {scene.research.length === 0 ? (
            <p className="surface-dim mt-3 p-4 text-sm text-ink-500">
              This scene did not trigger external production research.
            </p>
          ) : (
            <div className="mt-3 flex flex-col gap-2">
              <p className="text-xs text-ink-400">
                Sources found with Parallel
                {scene.research[0]?.provider === "parallel_mock_dev_only" && (
                  <span className="ml-2 rounded bg-amber-100 px-1.5 py-0.5 text-amber-700">
                    DEV MOCK DATA
                  </span>
                )}
              </p>
              {scene.research.map((r) => (
                <a
                  key={r.id}
                  href={r.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="surface flex items-start justify-between gap-3 p-4 hover:shadow-raised"
                >
                  <div>
                    <p className="text-xs font-mono uppercase text-ink-400">{r.domain}</p>
                    <p className="mt-0.5 font-medium text-ink-900">{r.title}</p>
                    <p className="mt-1 text-sm text-ink-600">{r.summary}</p>
                  </div>
                  <ExternalLink className="h-4 w-4 shrink-0 text-ink-300" />
                </a>
              ))}
            </div>
          )}
        </section>

        <section className="mt-8 pb-16">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-display text-xl font-bold text-ink-950">AI recommendations</h2>
            {pendingCount > 0 && (
              <span className="text-sm text-amber-700">{pendingCount} awaiting review</span>
            )}
          </div>
          {scene.recommendations.length === 0 ? (
            <p className="surface-dim mt-3 p-4 text-sm text-ink-500">
              No recommendations require review for this scene.
            </p>
          ) : (
            <div className="flex flex-col gap-3">
              {scene.recommendations.map((rec) => (
                <RecommendationCard
                  key={rec.id}
                  productionId={id}
                  recommendation={rec}
                  onChanged={handleRecommendationChanged}
                />
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

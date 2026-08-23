"use client";

import { use, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, FileSearch, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { TopNav } from "@/components/scenecheck/top-nav";
import { ReadinessGauge } from "@/components/scenecheck/readiness-gauge";
import { SummaryCards } from "@/components/scenecheck/summary-cards";
import { ProductionCheck } from "@/components/scenecheck/production-check";
import { SceneCard } from "@/components/scenecheck/scene-card";
import {
  SceneFilters,
  matchesFilter,
  matchesSearch,
  type FilterKey,
} from "@/components/scenecheck/scene-filters";
import { getProductionDetail } from "@/lib/api";
import { productionTypeLabel } from "@/lib/utils";
import type { ProductionDetail } from "@/lib/types";

export default function DashboardPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const [detail, setDetail] = useState<ProductionDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<FilterKey>("ALL");
  const [query, setQuery] = useState("");

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const d = await getProductionDetail(id);
        if (cancelled) return;
        setDetail(d);
        if (d.production.analysis_status === "NOT_STARTED" || d.production.analysis_status === "RUNNING") {
          router.replace(`/productions/${id}/analysis`);
          return;
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [id, router]);

  const filteredScenes = useMemo(() => {
    if (!detail) return [];
    return detail.scenes
      .filter((s) => matchesFilter(s, filter))
      .filter((s) => matchesSearch(s, query))
      .sort((a, b) => a.scene_number - b.scene_number);
  }, [detail, filter, query]);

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

  if (!detail) {
    return (
      <div className="min-h-screen">
        <TopNav />
        <div className="mx-auto max-w-md px-6 py-24 text-center">
          <p className="text-ink-600">Production not found.</p>
          <Link href="/" className="mt-3 inline-block text-amber-700 hover:underline">
            Back to home
          </Link>
        </div>
      </div>
    );
  }

  const { production, summary, readiness, scenes } = detail;

  return (
    <div className="min-h-screen">
      <TopNav productionTitle={production.title} productionId={id} />

      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
          <div>
            <p className="label-eyebrow">
              {productionTypeLabel(production)}
              {production.city ? ` · ${production.city}` : ""}
            </p>
            <h1 className="mt-1 font-display text-3xl font-extrabold text-ink-950">{production.title}</h1>
          </div>
          <Button onClick={() => router.push(`/productions/${id}/plan`)} variant="outline">
            View Final Plan <ArrowRight className="h-4 w-4" />
          </Button>
        </div>

        <div className="mt-6 grid gap-4 lg:grid-cols-3">
          <div className="surface p-5 lg:col-span-2">
            <ReadinessGauge readiness={readiness} />
          </div>
          <div className="surface p-5">
            <p className="label-eyebrow mb-3">Production check</p>
            <ProductionCheck summary={summary} />
          </div>
        </div>

        <div className="mt-6">
          <SummaryCards summary={summary} />
        </div>

        <div className="mt-10">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-display text-xl font-bold text-ink-950">Scenes</h2>
            <span className="text-sm text-ink-400">
              {filteredScenes.length} of {scenes.length}
            </span>
          </div>
          <SceneFilters active={filter} onChange={setFilter} query={query} onQueryChange={setQuery} />

          {filteredScenes.length === 0 ? (
            <div className="surface-dim mt-6 flex flex-col items-center gap-2 p-10 text-center">
              <FileSearch className="h-6 w-6 text-ink-300" />
              <p className="text-sm text-ink-500">No scenes match this filter.</p>
            </div>
          ) : (
            <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {filteredScenes.map((scene) => (
                <SceneCard key={scene.id} productionId={id} scene={scene} />
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

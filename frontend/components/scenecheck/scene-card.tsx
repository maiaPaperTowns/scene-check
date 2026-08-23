import Link from "next/link";
import { Users, Package, Gauge, ArrowUpRight } from "lucide-react";
import { RiskBadge } from "./risk-badge";
import { Chip } from "@/components/ui/badge";
import type { RiskLevel, Scene } from "@/lib/types";

const RISK_GRADIENT: Record<RiskLevel, string> = {
  LOW: "linear-gradient(135deg, #c3ecd6 0%, #c3e2f5 100%)",
  MEDIUM: "linear-gradient(135deg, #ffedad 0%, #ffc79a 100%)",
  HIGH: "linear-gradient(135deg, #ffc79a 0%, #ffb4c6 100%)",
  CRITICAL: "linear-gradient(135deg, #ffb4c6 0%, #d9c4f7 100%)",
};

export function SceneCard({ productionId, scene }: { productionId: string; scene: Scene }) {
  const propCount = scene.breakdown?.props.length ?? 0;
  const pendingCount = scene.recommendations.filter((r) => r.status === "PENDING").length;

  return (
    <Link
      href={`/productions/${productionId}/scenes/${scene.id}`}
      className="surface group flex flex-col overflow-hidden p-0 transition-transform duration-200 hover:-translate-y-0.5"
    >
      <div
        className="flex items-start justify-between p-4"
        style={{ backgroundImage: RISK_GRADIENT[scene.risk_level] }}
      >
        <div className="min-w-0">
          <p className="text-xs font-mono uppercase tracking-widest text-ink-700/70">
            Scene {scene.scene_number}
          </p>
          <h3 className="mt-0.5 truncate font-display text-base font-bold leading-snug text-ink-950">
            {scene.heading}
          </h3>
        </div>
        <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-white/80 text-ink-800 shadow-card">
          <ArrowUpRight className="h-3.5 w-3.5" />
        </span>
      </div>

      <div className="flex flex-1 flex-col gap-3 p-4">
        <div className="flex items-center justify-between gap-2">
          <RiskBadge level={scene.risk_level} />
        </div>

        <div className="flex flex-wrap gap-1.5">
          {scene.characters.slice(0, 4).map((c) => (
            <Chip key={c}>{c}</Chip>
          ))}
          {scene.characters.length > 4 && <Chip>+{scene.characters.length - 4} more</Chip>}
          {scene.characters.length === 0 && (
            <Chip className="text-ink-400">No named cast</Chip>
          )}
        </div>

        <div className="mt-auto flex items-center justify-between border-t border-ink-100 pt-3 text-xs text-ink-500">
          <div className="flex items-center gap-3">
            <span className="flex items-center gap-1">
              <Users className="h-3.5 w-3.5" /> {scene.characters.length}
            </span>
            <span className="flex items-center gap-1">
              <Package className="h-3.5 w-3.5" /> {propCount}
            </span>
            <span className="flex items-center gap-1">
              <Gauge className="h-3.5 w-3.5" /> {scene.complexity_score}/10
            </span>
          </div>
          {pendingCount > 0 ? (
            <span className="font-semibold text-amber-600">{pendingCount} to review</span>
          ) : (
            <span className="text-risk-low">Reviewed</span>
          )}
        </div>
      </div>
    </Link>
  );
}

import Link from "next/link";
import { Users, Package, Gauge } from "lucide-react";
import { RiskBadge } from "./risk-badge";
import { Chip } from "@/components/ui/badge";
import type { Scene } from "@/lib/types";

export function SceneCard({ productionId, scene }: { productionId: string; scene: Scene }) {
  const propCount = scene.breakdown?.props.length ?? 0;
  const pendingCount = scene.recommendations.filter((r) => r.status === "PENDING").length;

  return (
    <Link
      href={`/productions/${productionId}/scenes/${scene.id}`}
      className="surface group flex flex-col gap-3 p-4 transition-shadow hover:shadow-raised"
    >
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="label-eyebrow">Scene {scene.scene_number}</p>
          <h3 className="mt-0.5 font-display text-base leading-snug text-ink-950 group-hover:text-amber-700">
            {scene.heading}
          </h3>
        </div>
        <RiskBadge level={scene.risk_level} className="shrink-0" />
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
          <span className="font-medium text-amber-700">{pendingCount} to review</span>
        ) : (
          <span className="text-risk-low">Reviewed</span>
        )}
      </div>
    </Link>
  );
}

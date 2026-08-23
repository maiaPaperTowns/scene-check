import { Users, MapPin, Package, Film, AlertOctagon, ClipboardList } from "lucide-react";
import type { ProductionSummary } from "@/lib/types";

const ITEMS = (s: ProductionSummary) => [
  { label: "Cast", value: s.cast_count, icon: Users, tint: "bg-bloom-purple/40" },
  { label: "Locations", value: s.location_count, icon: MapPin, tint: "bg-bloom-sky/50" },
  { label: "Props", value: s.prop_count, icon: Package, tint: "bg-bloom-peach/50" },
  { label: "Scenes", value: s.scene_count, icon: Film, tint: "bg-bloom-mint/50" },
  { label: "High-risk scenes", value: s.high_risk_scene_count, icon: AlertOctagon, tint: "bg-bloom-rose/40" },
  { label: "Awaiting review", value: s.recommendations_pending, icon: ClipboardList, tint: "bg-bloom-yellow/50" },
];

export function SummaryCards({ summary }: { summary: ProductionSummary }) {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
      {ITEMS(summary).map(({ label, value, icon: Icon, tint }) => (
        <div key={label} className="surface flex flex-col gap-2.5 p-4">
          <span className={`flex h-8 w-8 items-center justify-center rounded-full ${tint}`}>
            <Icon className="h-4 w-4 text-ink-700" />
          </span>
          <span className="font-display text-2xl font-extrabold text-ink-950">{value}</span>
          <span className="text-xs text-ink-500">{label}</span>
        </div>
      ))}
    </div>
  );
}

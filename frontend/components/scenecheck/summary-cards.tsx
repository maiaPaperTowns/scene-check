import { Users, MapPin, Package, Film, AlertOctagon, ClipboardList } from "lucide-react";
import type { ProductionSummary } from "@/lib/types";

const ITEMS = (s: ProductionSummary) => [
  { label: "Cast", value: s.cast_count, icon: Users },
  { label: "Locations", value: s.location_count, icon: MapPin },
  { label: "Props", value: s.prop_count, icon: Package },
  { label: "Scenes", value: s.scene_count, icon: Film },
  { label: "High-risk scenes", value: s.high_risk_scene_count, icon: AlertOctagon },
  { label: "Awaiting review", value: s.recommendations_pending, icon: ClipboardList },
];

export function SummaryCards({ summary }: { summary: ProductionSummary }) {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
      {ITEMS(summary).map(({ label, value, icon: Icon }) => (
        <div key={label} className="surface flex flex-col gap-2 p-4">
          <Icon className="h-4 w-4 text-ink-400" />
          <span className="font-display text-2xl text-ink-950">{value}</span>
          <span className="text-xs text-ink-500">{label}</span>
        </div>
      ))}
    </div>
  );
}

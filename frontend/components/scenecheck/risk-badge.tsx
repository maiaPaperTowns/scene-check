import { AlertTriangle, ShieldCheck, AlertOctagon, Flame } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { RISK_COLORS, RISK_LABEL, cn } from "@/lib/utils";
import type { RiskLevel } from "@/lib/types";

const ICONS: Record<RiskLevel, React.ReactNode> = {
  LOW: <ShieldCheck className="h-3 w-3" />,
  MEDIUM: <AlertTriangle className="h-3 w-3" />,
  HIGH: <AlertOctagon className="h-3 w-3" />,
  CRITICAL: <Flame className="h-3 w-3" />,
};

export function RiskBadge({ level, className }: { level: RiskLevel; className?: string }) {
  return (
    <Badge className={cn(RISK_COLORS[level], className)}>
      {ICONS[level]}
      {RISK_LABEL[level]}
    </Badge>
  );
}

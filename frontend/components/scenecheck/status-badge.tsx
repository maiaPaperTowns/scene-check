import { CheckCircle2, PencilLine, XCircle, Clock } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { STATUS_COLORS, STATUS_LABEL, cn } from "@/lib/utils";
import type { RecommendationStatus } from "@/lib/types";

const ICONS: Record<RecommendationStatus, React.ReactNode> = {
  PENDING: <Clock className="h-3 w-3" />,
  APPROVED: <CheckCircle2 className="h-3 w-3" />,
  MODIFIED: <PencilLine className="h-3 w-3" />,
  REJECTED: <XCircle className="h-3 w-3" />,
};

export function StatusBadge({
  status,
  className,
}: {
  status: RecommendationStatus;
  className?: string;
}) {
  return (
    <Badge className={cn(STATUS_COLORS[status], className)}>
      {ICONS[status]}
      {STATUS_LABEL[status]}
    </Badge>
  );
}

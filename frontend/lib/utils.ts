import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import type { ProductionType } from "./types";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function productionTypeLabel(production: {
  production_type: ProductionType;
  production_type_other: string | null;
}): string {
  if (production.production_type === "Other" && production.production_type_other) {
    return production.production_type_other;
  }
  return production.production_type;
}

export function formatDateTime(iso: string): string {
  return new Date(iso).toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

export const RISK_LABEL: Record<string, string> = {
  LOW: "Low Risk",
  MEDIUM: "Medium Risk",
  HIGH: "High Risk",
  CRITICAL: "Critical Risk",
};

export const RISK_COLORS: Record<string, string> = {
  LOW: "bg-risk-low/10 text-risk-low border-risk-low/30",
  MEDIUM: "bg-risk-medium/10 text-risk-medium border-risk-medium/30",
  HIGH: "bg-risk-high/10 text-risk-high border-risk-high/30",
  CRITICAL: "bg-risk-critical/15 text-risk-critical border-risk-critical/40",
};

export const STATUS_LABEL: Record<string, string> = {
  PENDING: "Awaiting review",
  APPROVED: "Approved by you",
  MODIFIED: "Modified by you",
  REJECTED: "Rejected by you",
};

export const STATUS_COLORS: Record<string, string> = {
  PENDING: "bg-ink-100 text-ink-600 border-ink-200",
  APPROVED: "bg-risk-low/10 text-risk-low border-risk-low/30",
  MODIFIED: "bg-amber-100 text-amber-700 border-amber-300",
  REJECTED: "bg-ink-100 text-ink-400 border-ink-200 line-through-none",
};

"use client";

import { useState } from "react";
import { ChevronDown, ExternalLink } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Modal } from "@/components/ui/modal";
import { useToast } from "@/components/ui/toast";
import { RiskBadge } from "./risk-badge";
import { StatusBadge } from "./status-badge";
import { patchRecommendation } from "@/lib/api";
import { cn } from "@/lib/utils";
import type { Recommendation } from "@/lib/types";

export function RecommendationCard({
  productionId,
  recommendation,
  onChanged,
}: {
  productionId: string;
  recommendation: Recommendation;
  onChanged: (updated: Recommendation, readinessScore: number) => void;
}) {
  const [whyOpen, setWhyOpen] = useState(false);
  const [modifyOpen, setModifyOpen] = useState(false);
  const [rejectOpen, setRejectOpen] = useState(false);
  const [draft, setDraft] = useState(recommendation.suggested_action);
  const [rejectComment, setRejectComment] = useState("");
  const [busy, setBusy] = useState(false);
  const toast = useToast();
  const rec = recommendation;

  async function decide(
    status: "APPROVED" | "MODIFIED" | "REJECTED",
    extra?: { final_decision?: string; human_comment?: string }
  ) {
    setBusy(true);
    try {
      const result = await patchRecommendation(productionId, rec.id, {
        status,
        ...extra,
      });
      onChanged(result.recommendation, result.readiness.score);
      const messages: Record<string, string> = {
        APPROVED: "Recommendation approved.",
        MODIFIED: "Your modified decision was saved.",
        REJECTED: "Recommendation rejected.",
      };
      toast.push(messages[status], "success");
      setModifyOpen(false);
      setRejectOpen(false);
    } catch {
      toast.push("Couldn't save your decision. Please try again.", "error");
    } finally {
      setBusy(false);
    }
  }

  const isPending = rec.status === "PENDING";

  return (
    <div className="surface p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <RiskBadge level={rec.severity} />
            <span className="text-xs font-mono uppercase tracking-wide text-ink-400">
              {rec.category.replace(/_/g, " ")}
            </span>
          </div>
          <h4 className="mt-1.5 font-display text-base text-ink-950">{rec.title}</h4>
        </div>
        <StatusBadge status={rec.status} />
      </div>

      <p className="mt-2 text-sm text-ink-700">{rec.summary}</p>

      <div className="mt-3 rounded-2xl bg-bloom-yellow/25 px-3.5 py-2.5 text-sm">
        <p className="text-xs font-medium uppercase tracking-wide text-ink-400">
          Suggested action
        </p>
        <p className="mt-0.5 text-ink-800">
          {rec.status === "MODIFIED" ? rec.final_decision : rec.suggested_action}
        </p>
      </div>

      {rec.status === "MODIFIED" && rec.original_recommendation && (
        <p className="mt-2 text-xs text-ink-400">
          Original AI suggestion:{" "}
          <span className="italic">{rec.original_recommendation}</span>
        </p>
      )}
      {rec.status === "REJECTED" && rec.human_comment && (
        <p className="mt-2 text-xs text-ink-400">Your note: {rec.human_comment}</p>
      )}

      <button
        onClick={() => setWhyOpen((v) => !v)}
        aria-expanded={whyOpen}
        className="mt-3 flex items-center gap-1 text-sm font-medium text-amber-600 hover:text-amber-700"
      >
        <ChevronDown className={cn("h-4 w-4 transition-transform", whyOpen && "rotate-180")} />
        Why is this flagged?
      </button>

      {whyOpen && (
        <div className="mt-3 flex flex-col gap-3 rounded-2xl border border-white/60 bg-white/70 p-4 text-sm backdrop-blur animate-slideIn">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-ink-400">
              Script evidence
            </p>
            <p className="mt-1 font-mono text-xs text-ink-700 bg-paper-dim rounded-lg px-2 py-1.5">
              &ldquo;{rec.evidence}&rdquo;
            </p>
          </div>
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-ink-400">
              Reasoning
            </p>
            <p className="mt-1 text-ink-700">{rec.reason}</p>
          </div>
          {rec.sources.length > 0 && (
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-ink-400">
                External context (via Parallel)
              </p>
              <ul className="mt-1 flex flex-col gap-1.5">
                {rec.sources.map((s) => (
                  <li key={s.url}>
                    <a
                      href={s.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 text-amber-700 hover:underline"
                    >
                      <ExternalLink className="h-3 w-3 shrink-0" />
                      {s.title}
                      <span className="text-ink-400">({s.domain})</span>
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          )}
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-ink-400">
              AI confidence estimate
            </p>
            <p className="mt-1 text-ink-700">{rec.confidence}</p>
          </div>
        </div>
      )}

      {isPending && (
        <div className="mt-4 flex flex-wrap gap-2 border-t border-ink-100 pt-3">
          <Button size="sm" variant="secondary" disabled={busy} onClick={() => decide("APPROVED")}>
            Approve
          </Button>
          <Button size="sm" variant="outline" disabled={busy} onClick={() => setModifyOpen(true)}>
            Modify
          </Button>
          <Button size="sm" variant="danger" disabled={busy} onClick={() => setRejectOpen(true)}>
            Reject
          </Button>
        </div>
      )}
      {!isPending && (
        <div className="mt-4 flex gap-2 border-t border-ink-100 pt-3">
          <Button size="sm" variant="ghost" disabled={busy} onClick={() => decide("APPROVED")}>
            Change to Approved
          </Button>
          <Button size="sm" variant="ghost" disabled={busy} onClick={() => setModifyOpen(true)}>
            Change to Modified
          </Button>
        </div>
      )}

      <Modal open={modifyOpen} onClose={() => setModifyOpen(false)} title="Modify recommendation">
        <p className="text-sm text-ink-500">Original AI suggestion</p>
        <p className="mt-1 rounded-2xl bg-paper-dim px-3 py-2 text-sm text-ink-700 italic">
          {rec.suggested_action}
        </p>
        <label className="mt-4 block text-sm font-medium text-ink-800" htmlFor="modify-text">
          Your decision
        </label>
        <textarea
          id="modify-text"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          rows={4}
          className="mt-1.5 w-full rounded-2xl border border-ink-200 p-3 text-sm focus:border-amber-400"
        />
        <div className="mt-4 flex justify-end gap-2">
          <Button variant="ghost" onClick={() => setModifyOpen(false)}>
            Cancel
          </Button>
          <Button
            variant="primary"
            disabled={busy || !draft.trim()}
            onClick={() => decide("MODIFIED", { final_decision: draft.trim() })}
          >
            Save modified decision
          </Button>
        </div>
      </Modal>

      <Modal open={rejectOpen} onClose={() => setRejectOpen(false)} title="Reject recommendation">
        <label className="block text-sm font-medium text-ink-800" htmlFor="reject-text">
          Why are you rejecting this suggestion?{" "}
          <span className="font-normal text-ink-400">(optional)</span>
        </label>
        <textarea
          id="reject-text"
          value={rejectComment}
          onChange={(e) => setRejectComment(e.target.value)}
          rows={3}
          className="mt-1.5 w-full rounded-2xl border border-ink-200 p-3 text-sm focus:border-amber-400"
          placeholder="e.g. Not applicable for this shoot day"
        />
        <div className="mt-4 flex justify-end gap-2">
          <Button variant="ghost" onClick={() => setRejectOpen(false)}>
            Cancel
          </Button>
          <Button
            variant="danger"
            disabled={busy}
            onClick={() =>
              decide("REJECTED", rejectComment.trim() ? { human_comment: rejectComment.trim() } : {})
            }
          >
            Confirm rejection
          </Button>
        </div>
      </Modal>
    </div>
  );
}

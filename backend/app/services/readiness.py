"""SceneCheck readiness score -- a transparent, simple heuristic.

This is explicitly NOT a scientific or objective production-readiness
metric. It exists to give the filmmaker one visible number that moves as
they review AI output, per the human-centered-design "Feedback" principle.
The UI must label it "SceneCheck readiness estimate" and show this formula
in a tooltip, not present it as authoritative.

Formula
-------
Start at 100 and subtract:

  * Unresolved CRITICAL risk finding in a scene .... -15 each
  * Unresolved HIGH risk finding in a scene ........  -8 each
  * Unresolved MEDIUM risk finding in a scene ......  -3 each
    (LOW findings do not subtract -- they are informational)

    A finding counts as "resolved" once at least one recommendation
    attached to its scene has been APPROVED or MODIFIED by the human --
    i.e. the filmmaker has made and recorded a decision for that scene.
    REJECTED or PENDING recommendations do not resolve a finding.

  * Recommendation still PENDING (not yet reviewed at all) ..... -2 each
  * Scene missing key breakdown info (no cast AND no location
    resolved, i.e. heading could not be parsed with confidence) .. -2 each

The score is clamped to [0, 100]. Every user decision (approve / modify /
reject a recommendation) changes at least one of these inputs, so the score
updates immediately after each action -- see api/routes.py, which
recomputes it on every PATCH.
"""
from __future__ import annotations

from app.models.schemas import (
    ReadinessBreakdown,
    RecommendationStatus,
    RiskLevel,
    Scene,
)

_FINDING_PENALTY = {
    RiskLevel.CRITICAL: 15,
    RiskLevel.HIGH: 8,
    RiskLevel.MEDIUM: 3,
    RiskLevel.LOW: 0,
}
_PENDING_RECOMMENDATION_PENALTY = 2
_MISSING_INFO_PENALTY = 2


def compute_readiness(scenes: list[Scene]) -> ReadinessBreakdown:
    score = 100
    deductions: list[dict] = []

    for scene in scenes:
        scene_resolved = any(
            rec.status in (RecommendationStatus.APPROVED, RecommendationStatus.MODIFIED)
            for rec in scene.recommendations
        )
        for finding in scene.findings:
            penalty = _FINDING_PENALTY.get(finding.severity, 0)
            if penalty and not scene_resolved:
                score -= penalty
                deductions.append(
                    {
                        "reason": f"Unresolved {finding.severity.value} risk in "
                        f"Scene {scene.scene_number}: {finding.title}",
                        "points": -penalty,
                    }
                )

        for rec in scene.recommendations:
            if rec.status == RecommendationStatus.PENDING:
                score -= _PENDING_RECOMMENDATION_PENALTY
                deductions.append(
                    {
                        "reason": f"Recommendation awaiting review in Scene "
                        f"{scene.scene_number}: {rec.title}",
                        "points": -_PENDING_RECOMMENDATION_PENALTY,
                    }
                )

        if not scene.characters and scene.location.upper() == "UNKNOWN":
            score -= _MISSING_INFO_PENALTY
            deductions.append(
                {
                    "reason": f"Scene {scene.scene_number} is missing key "
                    "breakdown information (cast/location unclear)",
                    "points": -_MISSING_INFO_PENALTY,
                }
            )

    score = max(0, min(100, score))
    return ReadinessBreakdown(score=score, starting_score=100, deductions=deductions)

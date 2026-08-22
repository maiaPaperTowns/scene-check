"""Final production plan assembly.

Pure aggregation over already-analyzed + human-reviewed data -- no Gemini or
Parallel calls happen here. This is where AI analysis and human decisions
are explicitly separated into distinct sections, per the human-in-the-loop
requirement.
"""
from __future__ import annotations

from app.models.schemas import (
    FinalPlan,
    Production,
    RecommendationStatus,
    RiskCategory,
    RiskLevel,
    Scene,
)
from app.services.readiness import compute_readiness


def build_final_plan(*, production: Production, scenes: list[Scene]) -> FinalPlan:
    readiness = compute_readiness(scenes)

    cast = sorted({c for s in scenes for c in s.characters})
    locations = sorted({s.location for s in scenes if s.location})
    props = sorted(
        {p for s in scenes if s.breakdown for p in s.breakdown.props}
    )
    equipment = sorted(
        {e for s in scenes if s.breakdown for e in s.breakdown.equipment}
    )

    safety = [f for s in scenes for f in s.findings if f.category == RiskCategory.SAFETY]
    accessibility = [
        f for s in scenes for f in s.findings if f.category == RiskCategory.ACCESSIBILITY
    ]
    scheduling = [
        f for s in scenes for f in s.findings if f.category == RiskCategory.SCHEDULING
    ]

    external_context = [r for s in scenes for r in s.research]

    all_recs = [r for s in scenes for r in s.recommendations]
    approved = [r for r in all_recs if r.status == RecommendationStatus.APPROVED]
    modified = [r for r in all_recs if r.status == RecommendationStatus.MODIFIED]
    rejected = [r for r in all_recs if r.status == RecommendationStatus.REJECTED]

    resolved_scene_numbers = {
        s.scene_number
        for s in scenes
        if any(
            r.status in (RecommendationStatus.APPROVED, RecommendationStatus.MODIFIED)
            for r in s.recommendations
        )
    }
    unresolved_risks = [
        f
        for s in scenes
        for f in s.findings
        if f.severity in (RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL)
        and s.scene_number not in resolved_scene_numbers
    ]

    return FinalPlan(
        production=production,
        readiness=readiness,
        scene_breakdown=scenes,
        cast=cast,
        locations=locations,
        props=props,
        equipment=equipment,
        safety_considerations=safety,
        accessibility_considerations=accessibility,
        scheduling_considerations=scheduling,
        external_context=external_context,
        approved_recommendations=approved,
        modified_decisions=modified,
        unresolved_risks=unresolved_risks,
        rejected_suggestions=rejected,
    )

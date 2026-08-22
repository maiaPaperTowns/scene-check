"""Dashboard summary-card and production-check aggregation."""
from __future__ import annotations

from app.models.schemas import (
    ProductionSummary,
    RecommendationStatus,
    RiskCategory,
    RiskLevel,
    Scene,
)


def build_summary(scenes: list[Scene]) -> ProductionSummary:
    cast = {c for s in scenes for c in s.characters}
    locations = {s.location for s in scenes if s.location}
    props = {p for s in scenes if s.breakdown for p in s.breakdown.props}
    high_risk = sum(
        1 for s in scenes if s.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL)
    )
    pending_recs = sum(
        1
        for s in scenes
        for r in s.recommendations
        if r.status == RecommendationStatus.PENDING
    )
    scheduling = sum(
        1 for s in scenes for f in s.findings if f.category == RiskCategory.SCHEDULING
    )
    safety = sum(
        1 for s in scenes for f in s.findings if f.category == RiskCategory.SAFETY
    )
    accessibility = sum(
        1 for s in scenes for f in s.findings if f.category == RiskCategory.ACCESSIBILITY
    )

    return ProductionSummary(
        cast_count=len(cast),
        location_count=len(locations),
        prop_count=len(props),
        scene_count=len(scenes),
        high_risk_scene_count=high_risk,
        recommendations_pending=pending_recs,
        scheduling_concerns=scheduling,
        safety_concerns=safety,
        accessibility_concerns=accessibility,
    )

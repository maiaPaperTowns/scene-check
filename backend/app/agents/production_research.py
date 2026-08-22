"""Agent 4 -- ProductionResearchAgent.

Uses the Parallel Search API (integrations/parallel_search.py) at runtime,
but ONLY for scenes that trip a deterministic trigger -- SceneCheck must not
burn a search call on every trivial scene. `should_research_scene` is plain
Python, not a model decision, so the trigger logic is auditable and testable
in isolation (see tests/test_research_triggers.py).
"""
from __future__ import annotations

from app.integrations import parallel_search
from app.models.schemas import (
    ParsedScene,
    Production,
    ResearchResult,
    RiskLevel,
    SceneBreakdown,
    SceneRiskAssessment,
)

_LOCATION_TRIGGER_WORDS = {
    "street": "public street",
    "road": "public road",
    "highway": "highway",
    "park": "public park",
    "transit": "public transit",
    "subway": "subway/transit",
    "station": "transit station",
    "rooftop": "rooftop",
    "roof": "rooftop",
    "water": "water location",
    "ocean": "open water",
    "lake": "open water",
    "river": "open water",
    "pool": "pool",
    "beach": "beach",
    "airport": "airport",
    "school": "school property",
    "hospital": "hospital property",
    "government": "government property",
    "city hall": "government property",
    "courthouse": "government property",
}
_ELEMENT_TRIGGER_WORDS = {
    "fire": "fire/pyrotechnics",
    "pyrotechnic": "fire/pyrotechnics",
    "weapon": "weapon",
    "gun": "weapon",
    "drone": "drone",
    "crowd": "crowd/public gathering",
    "protest": "crowd/public gathering",
}


def should_research_scene(
    *,
    scene: ParsedScene,
    breakdown: SceneBreakdown,
    risk: SceneRiskAssessment,
    production: Production,
) -> list[str]:
    """Returns a list of human-readable trigger reasons; empty = no research."""
    reasons: list[str] = []

    if risk.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
        reasons.append(f"{risk.risk_level.value} risk scene")

    if production.city:
        reasons.append(f"production city specified ({production.city})")

    haystack = " ".join(
        [
            scene.location,
            scene.raw_text,
            " ".join(breakdown.vehicles),
            " ".join(breakdown.animals),
            " ".join(breakdown.props),
            " ".join(breakdown.equipment),
            breakdown.crowd_requirements or "",
        ]
    ).lower()

    for word, label in {**_LOCATION_TRIGGER_WORDS, **_ELEMENT_TRIGGER_WORDS}.items():
        if word in haystack:
            reasons.append(label)

    if breakdown.vehicles:
        reasons.append("vehicles present")
    if breakdown.animals:
        reasons.append("animals present")

    # De-duplicate while preserving order.
    seen: set[str] = set()
    deduped = []
    for r in reasons:
        if r not in seen:
            seen.add(r)
            deduped.append(r)
    return deduped


def research_scene(
    *,
    scene: ParsedScene,
    breakdown: SceneBreakdown,
    risk: SceneRiskAssessment,
    production: Production,
    reasons: list[str],
) -> list[ResearchResult]:
    """Calls the real Parallel Search API for one scene and returns
    ResearchResult objects. Raises on failure -- callers decide how to
    degrade (see orchestrator.py)."""
    city = production.city or ""
    location = scene.location
    objective = (
        f"Find real-world production/filming information relevant to a scene "
        f"set at '{location}'"
        + (f" in {city}" if city else "")
        + f". Trigger reasons: {', '.join(reasons)}. The filmmaker needs "
        "practical guidance: permit requirements, safety guidance, or "
        "location-specific restrictions."
    )
    queries = _build_queries(city=city, location=location, reasons=reasons)

    raw_results = parallel_search.search(
        scene_number=scene.scene_number,
        objective=objective,
        queries=queries,
    )

    results = []
    for r in raw_results:
        results.append(
            ResearchResult(
                scene_number=scene.scene_number,
                query=queries[0] if queries else "",
                title=r["title"],
                url=r["url"],
                domain=r["domain"],
                summary=r["summary"],
                provider=r["provider"],
            )
        )
    return results


def _build_queries(*, city: str, location: str, reasons: list[str]) -> list[str]:
    queries: list[str] = []
    loc_short = location.split(",")[0][:40] if location else "filming location"

    if city:
        queries.append(f"{city} filming permit requirements")
    if any("street" in r or "traffic" in r for r in reasons):
        queries.append(f"{city or loc_short} street filming traffic control")
    if any("park" in r for r in reasons):
        queries.append(f"{city or loc_short} park filming permit")
    if any("water" in r or "beach" in r for r in reasons):
        queries.append(f"{city or loc_short} water filming safety permit")
    if any("fire" in r or "pyro" in r for r in reasons):
        queries.append("film set fire pyrotechnics safety permit")
    if any("animal" in r for r in reasons):
        queries.append("animal on film set safety guidelines")
    if any("crowd" in r for r in reasons):
        queries.append(f"{city or loc_short} filming public gathering permit")

    if not queries:
        queries.append(f"{loc_short} filming location requirements")

    return queries[:5]

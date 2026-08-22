"""Agent 5 -- RecommendationAgent.

Synthesizes screenplay evidence + production breakdown + risk findings +
Parallel research into actionable recommendations. Only scenes with at
least one MEDIUM+ finding are sent to this agent -- routine scenes get no
recommendations (see the "No recommendations require review" empty state),
which keeps the human's review queue focused on things that matter.

Gemini is only allowed to cite source URLs from the candidate list SceneCheck
already fetched via Parallel for that scene (passed explicitly in the
prompt) -- results are filtered against that allow-list after parsing so the
model cannot hallucinate a citation.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from app.integrations.gemini import generate_structured
from app.models.schemas import (
    ConfidenceLevel,
    ParsedScene,
    Recommendation,
    RecommendationCategory,
    RecommendationSource,
    ResearchResult,
    RiskFinding,
    RiskLevel,
    SceneBreakdown,
)

SYSTEM_INSTRUCTION = """You are RecommendationAgent, the final step of \
SceneCheck's deterministic screenplay-analysis pipeline. You receive, per \
scene: the scene text, its production breakdown, its risk findings, and any \
external research SceneCheck already gathered. Produce concrete, actionable \
recommendations a producer or AD could act on immediately -- not generic \
advice. Every recommendation must cite: a short evidence quote (a substring \
of the scene text), a plain-language reason grounded in the findings/breakdown, \
a suggested_action that is a specific next step, and a severity/confidence. \
If external research sources were provided for a scene, you may reference up \
to 3 of their exact URLs in source_urls -- ONLY use URLs that were given to \
you verbatim; never invent a URL. If a finding does not need a distinct \
recommendation (e.g. it's purely informational), you may skip it. Do not \
produce more than 3 recommendations for a single scene. Do not recommend \
anything that silently changes the screenplay's creative content -- \
recommendations are operational/logistical, for the human to approve, \
modify, or reject."""


class _RecDraft(BaseModel):
    scene_number: int
    title: str
    summary: str
    reason: str
    evidence: str
    category: RecommendationCategory
    severity: RiskLevel
    confidence: ConfidenceLevel
    suggested_action: str
    source_urls: list[str] = Field(default_factory=list)


class _RecommendationBatch(BaseModel):
    recommendations: list[_RecDraft]


def generate_recommendations(
    *,
    scenes: list[ParsedScene],
    breakdowns: dict[int, SceneBreakdown],
    findings_by_scene: dict[int, list[RiskFinding]],
    research_by_scene: dict[int, list[ResearchResult]],
) -> tuple[list[Recommendation], dict]:
    candidate_scenes = [
        s
        for s in scenes
        if any(
            f.severity in (RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL)
            for f in findings_by_scene.get(s.scene_number, [])
        )
    ]
    if not candidate_scenes:
        return [], {"model": None, "skipped": True, "reason": "no scenes needed review"}

    url_lookup: dict[str, RecommendationSource] = {}
    payload_blocks = []
    for s in candidate_scenes:
        findings = findings_by_scene.get(s.scene_number, [])
        research = research_by_scene.get(s.scene_number, [])
        b = breakdowns.get(s.scene_number)

        findings_text = "\n".join(
            f"  - [{f.severity.value}/{f.category.value}] {f.title}: "
            f"{f.description} (evidence: \"{f.evidence}\")"
            for f in findings
        ) or "  (none)"

        research_text = "\n".join(
            f"  - {r.title} ({r.url}): {r.summary[:220]}" for r in research
        ) or "  (no external research gathered for this scene)"
        for r in research:
            url_lookup[r.url] = RecommendationSource(
                title=r.title, url=r.url, domain=r.domain
            )

        payload_blocks.append(
            f"SCENE {s.scene_number} -- {s.heading}\n"
            f"Text: {s.raw_text}\n"
            f"Breakdown notes: {b.production_notes if b else ''}\n"
            f"Findings:\n{findings_text}\n"
            f"External research:\n{research_text}"
        )

    prompt = (
        "Generate recommendations for the following flagged scenes. Return "
        "JSON matching the required schema.\n\n" + "\n\n".join(payload_blocks)
    )

    batch, meta = generate_structured(
        system_instruction=SYSTEM_INSTRUCTION,
        prompt=prompt,
        response_schema=_RecommendationBatch,
        temperature=0.3,
    )

    recommendations = []
    for draft in batch.recommendations:
        sources = [url_lookup[u] for u in draft.source_urls if u in url_lookup]
        recommendations.append(
            Recommendation(
                scene_number=draft.scene_number,
                title=draft.title,
                summary=draft.summary,
                reason=draft.reason,
                evidence=draft.evidence,
                category=draft.category,
                severity=draft.severity,
                confidence=draft.confidence,
                suggested_action=draft.suggested_action,
                sources=sources,
            )
        )
    return recommendations, meta

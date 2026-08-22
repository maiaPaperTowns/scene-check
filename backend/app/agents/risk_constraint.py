"""Agent 3 -- RiskAndConstraintAgent.

Two deliberately separate passes, surfaced as two distinct progress steps in
the UI (checking_complexity, identifying_safety) because they are, in fact,
two different kinds of work:

1. `assess_risks` -- a Gemini structured-output call that reads each scene
   and its breakdown and produces a risk_level, a 1-10 complexity_score, and
   an initial set of findings with evidence/severity/confidence.

2. `apply_error_prevention` -- a deterministic, keyword/rule-based scanner
   (NOT an LLM call) implementing SceneCheck's explicit "Error Prevention"
   checklist. It runs after step 1 and adds any findings the checklist
   catches that Gemini's pass didn't already flag, so safety-critical
   categories can never be silently missed just because a model call
   under-generated. This is intentionally boring and predictable code.
"""
from __future__ import annotations

import re

from pydantic import BaseModel

from app.integrations.gemini import generate_structured
from app.models.schemas import (
    ConfidenceLevel,
    InteriorExterior,
    ParsedScene,
    RiskCategory,
    RiskFinding,
    RiskLevel,
    SceneBreakdown,
    SceneRiskAssessment,
    TimeOfDay,
)

SYSTEM_INSTRUCTION = """You are RiskAndConstraintAgent, part of SceneCheck's \
deterministic screenplay-analysis pipeline. For each scene, assess \
production risk based ONLY on what the scene text and breakdown show. \
Consider: safety (stunts, weapons, water, fire, heights, vehicles, animals, \
weather), logistics (equipment, crew size implied), scheduling complexity \
(day/night mix, location changes, cast availability implied), location \
complexity (public property, permits likely needed), accessibility concerns \
(anything that could affect cast/crew/audience accessibility), and \
uncertainty (missing or ambiguous information that would block scheduling). \
Assign risk_level (LOW, MEDIUM, HIGH, or CRITICAL) and complexity_score \
(1-10, where 10 is extremely complex) per scene. Every finding needs a \
short title, a category, a plain-language description of WHY it matters for \
production, a short verbatim evidence quote from the scene text, a severity \
(LOW/MEDIUM/HIGH/CRITICAL), and a confidence (Low/Medium/High) reflecting \
how certain you are given the available text. Do not fabricate evidence \
quotes -- they must be substrings of the scene text. If a scene is routine \
with no notable risk, return risk_level LOW, a low complexity_score, and an \
empty findings list rather than inventing a finding."""


class _RiskBatch(BaseModel):
    assessments: list[SceneRiskAssessment]


def assess_risks(
    *, scenes: list[ParsedScene], breakdowns: dict[int, SceneBreakdown]
) -> tuple[list[SceneRiskAssessment], dict]:
    payload = []
    for s in scenes:
        b = breakdowns.get(s.scene_number)
        b_text = _breakdown_summary(b) if b else "(no breakdown)"
        payload.append(
            f"SCENE {s.scene_number} -- {s.heading}\n"
            f"{s.interior_exterior.value} / {s.time_of_day.value}\n"
            f"Breakdown: {b_text}\n"
            f"Text: {s.raw_text}"
        )
    prompt = (
        "Assess production risk for every scene below. Return JSON matching "
        "the required schema with one assessment per scene_number.\n\n"
        + "\n\n".join(payload)
    )
    batch, meta = generate_structured(
        system_instruction=SYSTEM_INSTRUCTION,
        prompt=prompt,
        response_schema=_RiskBatch,
        temperature=0.2,
    )
    by_scene = {a.scene_number: a for a in batch.assessments}
    ordered = [
        by_scene.get(s.scene_number)
        or SceneRiskAssessment(
            scene_number=s.scene_number, risk_level=RiskLevel.LOW, complexity_score=1
        )
        for s in scenes
    ]
    for a in ordered:
        for f in a.findings:
            f.scene_number = a.scene_number
    return ordered, meta


def _breakdown_summary(b: SceneBreakdown) -> str:
    parts = []
    for label, val in [
        ("props", b.props),
        ("vehicles", b.vehicles),
        ("animals", b.animals),
        ("stunts", b.stunts_actions),
        ("weather", b.weather_environment),
        ("wardrobe", b.wardrobe),
        ("equipment", b.equipment),
    ]:
        if val:
            parts.append(f"{label}={val}")
    if b.crowd_requirements:
        parts.append(f"crowd={b.crowd_requirements}")
    return "; ".join(parts) or "(none)"


# ---------------------------------------------------------------------------
# Deterministic error-prevention checklist
# ---------------------------------------------------------------------------

_WEAPON_WORDS = ["gun", "pistol", "rifle", "knife", "blade", "weapon", "sword"]
_FIRE_WORDS = ["fire", "flame", "burn", "explosion", "pyrotechnic"]
_WATER_WORDS = ["water", "rain", "flood", "ocean", "lake", "river", "pool", "swim"]
_CROWD_WORDS = ["crowd", "protest", "parade", "festival", "rally", "large group"]
_CHILD_WORDS = ["child", "kid", "toddler", "infant", "baby", "minor"]
_ROOFTOP_WORDS = ["rooftop", "roof", "ledge", "high-rise", "skyscraper"]
_VEHICLE_TRAFFIC_WORDS = ["traffic", "highway", "street", "road", "car chase"]
_ACCESSIBILITY_WORDS = [
    "wheelchair",
    "accessible",
    "disability",
    "disabled",
    "sign language",
    "blind",
    "deaf",
]


def _contains_any(haystack: str, words: list[str]) -> bool:
    lowered = haystack.lower()
    return any(w in lowered for w in words)


def _already_flagged(findings: list[RiskFinding], keyword: str) -> bool:
    keyword = keyword.lower()
    return any(
        keyword in f.title.lower() or keyword in f.description.lower()
        for f in findings
    )


def apply_error_prevention(
    *,
    scene: ParsedScene,
    breakdown: SceneBreakdown,
    existing_findings: list[RiskFinding],
) -> list[RiskFinding]:
    """Deterministic rule-based safety/accessibility scan.

    Returns only NEW findings not already covered by `existing_findings`
    (from the Gemini risk pass); callers append these to the scene.
    """
    text = scene.raw_text
    new: list[RiskFinding] = []

    def add(keyword: str, category: RiskCategory, title: str, description: str,
             severity: RiskLevel, evidence: str) -> None:
        if _already_flagged(existing_findings, keyword) or _already_flagged(new, keyword):
            return
        new.append(
            RiskFinding(
                scene_number=scene.scene_number,
                category=category,
                title=title,
                description=description,
                evidence=evidence[:280],
                severity=severity,
                confidence=ConfidenceLevel.MEDIUM,
            )
        )

    if breakdown.stunts_actions and not _contains_any(
        text, ["safety", "stunt coordinator", "rigged", "controlled"]
    ):
        add(
            "stunt",
            RiskCategory.SAFETY,
            "Stunt/physical action with no stated safety plan",
            "The scene involves physical action or a stunt "
            f"({', '.join(breakdown.stunts_actions)}) but the text does not "
            "mention a safety plan, stunt coordinator, or controlled setup. "
            "This should be reviewed by a stunt professional before scheduling.",
            RiskLevel.HIGH,
            breakdown.stunts_actions[0],
        )

    if breakdown.vehicles and _contains_any(text, _VEHICLE_TRAFFIC_WORDS):
        add(
            "traffic",
            RiskCategory.SAFETY,
            "Vehicle scene may require traffic control",
            "Vehicles appear alongside street/traffic context, which "
            "typically requires a traffic control plan, permits, and "
            "possibly off-duty police or a locations coordinator.",
            RiskLevel.HIGH,
            text[:200],
        )

    if (
        scene.interior_exterior in (InteriorExterior.EXT, InteriorExterior.INT_EXT)
        and scene.time_of_day == TimeOfDay.NIGHT
    ):
        add(
            "night",
            RiskCategory.LOGISTICS,
            "Exterior night scene increases coordination complexity",
            "Night exteriors typically require additional lighting "
            "equipment, permits for after-hours filming, and crew safety "
            "planning for low-visibility conditions.",
            RiskLevel.MEDIUM,
            scene.heading,
        )

    if breakdown.weather_environment:
        add(
            "weather",
            RiskCategory.SCHEDULING,
            "Weather-dependent scene",
            f"This scene depends on weather/environment conditions "
            f"({', '.join(breakdown.weather_environment)}), which introduces "
            "scheduling risk and may require a backup date or controlled "
            "alternative (rain towers, VFX, etc.).",
            RiskLevel.MEDIUM,
            breakdown.weather_environment[0],
        )

    if _contains_any(text, _CHILD_WORDS):
        add(
            "child",
            RiskCategory.SAFETY,
            "Possible child performer",
            "The scene appears to involve a child performer, which "
            "typically requires a guardian/tutor on set, work-hour limits, "
            "and jurisdiction-specific child-performer permits.",
            RiskLevel.HIGH,
            text[:200],
        )

    if breakdown.animals:
        add(
            "animal",
            RiskCategory.SAFETY,
            "Animal on set",
            f"Animal(s) present ({', '.join(breakdown.animals)}) typically "
            "require an animal handler, humane-treatment compliance, and "
            "advance coordination.",
            RiskLevel.MEDIUM,
            breakdown.animals[0],
        )

    if _contains_any(text, _WEAPON_WORDS) or _contains_any(
        " ".join(breakdown.props), _WEAPON_WORDS
    ):
        add(
            "weapon",
            RiskCategory.SAFETY,
            "Weapon present",
            "A weapon (real, prop, or implied) appears in this scene. "
            "Prop weapons require an armorer or safety-briefed handler and "
            "advance notice to location owners/permitting bodies.",
            RiskLevel.HIGH,
            text[:200],
        )

    if _contains_any(text, _WATER_WORDS):
        add(
            "water",
            RiskCategory.SAFETY,
            "Water-related scene",
            "This scene involves water, which raises equipment-safety, "
            "cast-safety, and possibly lifeguard/rescue-swimmer "
            "requirements depending on depth and conditions.",
            RiskLevel.MEDIUM,
            text[:200],
        )

    if _contains_any(text, _ROOFTOP_WORDS):
        add(
            "rooftop",
            RiskCategory.SAFETY,
            "Rooftop/height scene",
            "Rooftop or elevated locations require fall-protection "
            "planning, guardrails/harnesses as appropriate, and building "
            "owner sign-off.",
            RiskLevel.HIGH,
            text[:200],
        )

    if _contains_any(text, _FIRE_WORDS):
        add(
            "fire",
            RiskCategory.SAFETY,
            "Fire or pyrotechnics",
            "Fire/pyrotechnic elements require a licensed pyrotechnician, "
            "fire marshal notification, and an on-set fire safety officer "
            "in most jurisdictions.",
            RiskLevel.CRITICAL,
            text[:200],
        )

    if _contains_any(text, _CROWD_WORDS) or (
        breakdown.crowd_requirements and len(breakdown.crowd_requirements) > 0
    ):
        add(
            "crowd",
            RiskCategory.LOGISTICS,
            "Crowd/background-heavy scene",
            "This scene implies a crowd or large group of background "
            "performers, which affects casting logistics, permits for "
            "public gathering, and crowd-safety planning.",
            RiskLevel.MEDIUM,
            breakdown.crowd_requirements or text[:200],
        )

    if not _contains_any(text, _ACCESSIBILITY_WORDS) and scene.interior_exterior in (
        InteriorExterior.EXT,
        InteriorExterior.INT_EXT,
    ):
        # Informational, not alarmist: flag that accessibility was not
        # addressed for a public-facing exterior scene, so the human can
        # confirm rather than have it silently unconsidered.
        add(
            "accessibility",
            RiskCategory.ACCESSIBILITY,
            "Accessibility considerations not specified",
            "This exterior scene does not mention accessibility "
            "considerations (e.g. cast/crew/audience mobility, sensory "
            "needs). Confirm the location and shoot plan account for "
            "accessibility, or note that it has been reviewed.",
            RiskLevel.LOW,
            scene.heading,
        )

    return new

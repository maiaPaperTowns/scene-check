from __future__ import annotations

from app.agents.production_research import should_research_scene
from app.models.schemas import (
    InteriorExterior,
    ParsedScene,
    Production,
    RiskLevel,
    SceneBreakdown,
    SceneRiskAssessment,
    TimeOfDay,
)


def _scene(**overrides) -> ParsedScene:
    defaults = dict(
        scene_number=1,
        heading="INT. ROOM - DAY",
        interior_exterior=InteriorExterior.INT,
        location="Room",
        time_of_day=TimeOfDay.DAY,
        raw_text="Two people talk quietly at a table.",
        characters=["Alice", "Bob"],
    )
    defaults.update(overrides)
    return ParsedScene(**defaults)


def _risk(level: RiskLevel) -> SceneRiskAssessment:
    return SceneRiskAssessment(scene_number=1, risk_level=level, complexity_score=3)


def _production(city: str | None = None) -> Production:
    return Production(title="T", city=city)


def test_low_risk_no_city_no_keywords_does_not_trigger():
    reasons = should_research_scene(
        scene=_scene(),
        breakdown=SceneBreakdown(scene_number=1),
        risk=_risk(RiskLevel.LOW),
        production=_production(),
    )
    assert reasons == []


def test_high_risk_triggers():
    reasons = should_research_scene(
        scene=_scene(),
        breakdown=SceneBreakdown(scene_number=1),
        risk=_risk(RiskLevel.HIGH),
        production=_production(),
    )
    assert any("HIGH" in r for r in reasons)


def test_city_specified_triggers():
    reasons = should_research_scene(
        scene=_scene(),
        breakdown=SceneBreakdown(scene_number=1),
        risk=_risk(RiskLevel.LOW),
        production=_production(city="Chicago"),
    )
    assert any("city" in r for r in reasons)


def test_street_keyword_triggers():
    scene = _scene(
        location="Chicago Street",
        raw_text="Sarah runs through traffic on the street carrying a suitcase.",
    )
    reasons = should_research_scene(
        scene=scene,
        breakdown=SceneBreakdown(scene_number=1),
        risk=_risk(RiskLevel.LOW),
        production=_production(),
    )
    assert reasons  # street keyword should trigger


def test_animals_in_breakdown_trigger():
    reasons = should_research_scene(
        scene=_scene(),
        breakdown=SceneBreakdown(scene_number=1, animals=["Dog"]),
        risk=_risk(RiskLevel.LOW),
        production=_production(),
    )
    assert any("animal" in r for r in reasons)

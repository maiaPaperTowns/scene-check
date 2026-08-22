from app.agents.risk_constraint import apply_error_prevention
from app.models.schemas import InteriorExterior, ParsedScene, SceneBreakdown, TimeOfDay


def _scene(**overrides) -> ParsedScene:
    defaults = dict(
        scene_number=1,
        heading="EXT. STREET - NIGHT",
        interior_exterior=InteriorExterior.EXT,
        location="Street",
        time_of_day=TimeOfDay.NIGHT,
        raw_text="Sarah runs through traffic carrying a suitcase.",
        characters=["Sarah"],
    )
    defaults.update(overrides)
    return ParsedScene(**defaults)


def test_stunt_without_safety_mention_is_flagged():
    scene = _scene()
    breakdown = SceneBreakdown(scene_number=1, stunts_actions=["Sarah sprints through traffic"])
    findings = apply_error_prevention(scene=scene, breakdown=breakdown, existing_findings=[])
    titles = [f.title for f in findings]
    assert any("safety plan" in t.lower() for t in titles)


def test_stunt_with_safety_mention_not_flagged_twice():
    scene = _scene(raw_text="Sarah sprints through traffic in a controlled, safety-briefed stunt.")
    breakdown = SceneBreakdown(scene_number=1, stunts_actions=["sprint"])
    findings = apply_error_prevention(scene=scene, breakdown=breakdown, existing_findings=[])
    assert not any("safety plan" in f.title.lower() for f in findings)


def test_exterior_night_flagged():
    scene = _scene()
    breakdown = SceneBreakdown(scene_number=1)
    findings = apply_error_prevention(scene=scene, breakdown=breakdown, existing_findings=[])
    assert any("night" in f.title.lower() for f in findings)


def test_fire_keyword_flagged_critical():
    scene = _scene(raw_text="A fire erupts in the alley behind them.")
    breakdown = SceneBreakdown(scene_number=1)
    findings = apply_error_prevention(scene=scene, breakdown=breakdown, existing_findings=[])
    fire_findings = [f for f in findings if "fire" in f.title.lower()]
    assert fire_findings
    assert fire_findings[0].severity.value == "CRITICAL"


def test_does_not_duplicate_existing_finding():
    from app.models.schemas import ConfidenceLevel, RiskCategory, RiskFinding, RiskLevel

    existing = [
        RiskFinding(
            scene_number=1,
            category=RiskCategory.SAFETY,
            title="Fire hazard already noted",
            description="fire risk already covered",
            evidence="ev",
            severity=RiskLevel.HIGH,
            confidence=ConfidenceLevel.HIGH,
        )
    ]
    scene = _scene(raw_text="A fire erupts in the alley.")
    breakdown = SceneBreakdown(scene_number=1)
    findings = apply_error_prevention(
        scene=scene, breakdown=breakdown, existing_findings=existing
    )
    assert not any("fire" in f.title.lower() for f in findings)


def test_interior_day_scene_with_no_triggers_stays_clean():
    scene = ParsedScene(
        scene_number=2,
        heading="INT. KITCHEN - DAY",
        interior_exterior=InteriorExterior.INT,
        location="Kitchen",
        time_of_day=TimeOfDay.DAY,
        raw_text="Maya reads a letter at the counter.",
        characters=["Maya"],
    )
    breakdown = SceneBreakdown(scene_number=2)
    findings = apply_error_prevention(scene=scene, breakdown=breakdown, existing_findings=[])
    assert findings == []

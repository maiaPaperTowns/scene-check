from app.models.schemas import (
    ConfidenceLevel,
    InteriorExterior,
    Recommendation,
    RecommendationCategory,
    RecommendationStatus,
    RiskCategory,
    RiskFinding,
    RiskLevel,
    Scene,
    TimeOfDay,
)
from app.services.readiness import compute_readiness


def _scene(**overrides) -> Scene:
    defaults = dict(
        id="s1",
        production_id="p1",
        scene_number=1,
        heading="INT. ROOM - DAY",
        interior_exterior=InteriorExterior.INT,
        location="Room",
        time_of_day=TimeOfDay.DAY,
        raw_text="Some scene text.",
        characters=["Alice"],
    )
    defaults.update(overrides)
    return Scene(**defaults)


def test_empty_scenes_score_100():
    result = compute_readiness([])
    assert result.score == 100
    assert result.deductions == []


def test_no_findings_no_deduction():
    scene = _scene()
    result = compute_readiness([scene])
    assert result.score == 100


def test_unresolved_critical_finding_deducts_15():
    finding = RiskFinding(
        scene_number=1,
        category=RiskCategory.SAFETY,
        title="Fire",
        description="desc",
        evidence="ev",
        severity=RiskLevel.CRITICAL,
        confidence=ConfidenceLevel.HIGH,
    )
    scene = _scene(findings=[finding])
    result = compute_readiness([scene])
    assert result.score == 85
    assert len(result.deductions) == 1


def test_resolved_finding_does_not_deduct():
    finding = RiskFinding(
        scene_number=1,
        category=RiskCategory.SAFETY,
        title="Fire",
        description="desc",
        evidence="ev",
        severity=RiskLevel.CRITICAL,
        confidence=ConfidenceLevel.HIGH,
    )
    rec = Recommendation(
        scene_number=1,
        title="Use controlled pyrotechnics",
        summary="s",
        reason="r",
        evidence="e",
        category=RecommendationCategory.SAFETY,
        severity=RiskLevel.CRITICAL,
        confidence=ConfidenceLevel.HIGH,
        suggested_action="Hire licensed pyrotechnician",
        status=RecommendationStatus.APPROVED,
    )
    scene = _scene(findings=[finding], recommendations=[rec])
    result = compute_readiness([scene])
    assert result.score == 100


def test_pending_recommendation_deducts_2():
    rec = Recommendation(
        scene_number=1,
        title="Check permit",
        summary="s",
        reason="r",
        evidence="e",
        category=RecommendationCategory.LEGAL_OR_PERMIT,
        severity=RiskLevel.LOW,
        confidence=ConfidenceLevel.MEDIUM,
        suggested_action="File permit",
        status=RecommendationStatus.PENDING,
    )
    scene = _scene(recommendations=[rec])
    result = compute_readiness([scene])
    assert result.score == 98


def test_score_never_below_zero():
    findings = [
        RiskFinding(
            scene_number=1,
            category=RiskCategory.SAFETY,
            title=f"Critical {i}",
            description="desc",
            evidence="ev",
            severity=RiskLevel.CRITICAL,
            confidence=ConfidenceLevel.HIGH,
        )
        for i in range(20)
    ]
    scene = _scene(findings=findings)
    result = compute_readiness([scene])
    assert result.score == 0

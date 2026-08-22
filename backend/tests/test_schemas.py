import pytest
from pydantic import ValidationError

from app.models.schemas import (
    InteriorExterior,
    ParsedScene,
    ParsedScreenplay,
    RiskLevel,
    SceneRiskAssessment,
    TimeOfDay,
)


def test_parsed_scene_requires_fields():
    with pytest.raises(ValidationError):
        ParsedScene(scene_number=1)  # missing heading/location/etc.


def test_parsed_scene_valid():
    scene = ParsedScene(
        scene_number=1,
        heading="INT. ROOM - DAY",
        interior_exterior=InteriorExterior.INT,
        location="Room",
        time_of_day=TimeOfDay.DAY,
        raw_text="text",
        characters=["Alice"],
    )
    assert scene.interior_exterior == InteriorExterior.INT


def test_invalid_interior_exterior_rejected():
    with pytest.raises(ValidationError):
        ParsedScene(
            scene_number=1,
            heading="INT. ROOM - DAY",
            interior_exterior="SIDEWAYS",  # not a valid enum value
            location="Room",
            time_of_day=TimeOfDay.DAY,
            raw_text="text",
        )


def test_complexity_score_bounds_enforced():
    with pytest.raises(ValidationError):
        SceneRiskAssessment(scene_number=1, risk_level=RiskLevel.LOW, complexity_score=11)
    with pytest.raises(ValidationError):
        SceneRiskAssessment(scene_number=1, risk_level=RiskLevel.LOW, complexity_score=0)

    ok = SceneRiskAssessment(scene_number=1, risk_level=RiskLevel.LOW, complexity_score=5)
    assert ok.complexity_score == 5


def test_parsed_screenplay_rejects_malformed_scene_dict():
    with pytest.raises(ValidationError):
        ParsedScreenplay(scenes=[{"scene_number": "not-a-number"}])

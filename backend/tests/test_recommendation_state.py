import pytest

from app.models.schemas import (
    ConfidenceLevel,
    InteriorExterior,
    Production,
    Recommendation,
    RecommendationCategory,
    RecommendationPatch,
    RecommendationStatus,
    RiskLevel,
    Scene,
    TimeOfDay,
)
from app.services.store import InMemoryStore, RecommendationNotFoundError


def _store_with_recommendation() -> tuple[InMemoryStore, str, str]:
    store = InMemoryStore()
    production = Production(title="Test")
    store.create_production(production)

    rec = Recommendation(
        scene_number=1,
        title="Move to backlot",
        summary="s",
        reason="r",
        evidence="e",
        category=RecommendationCategory.LOCATION,
        severity=RiskLevel.HIGH,
        confidence=ConfidenceLevel.MEDIUM,
        suggested_action="Move the scene to a controlled backlot.",
    )
    scene = Scene(
        id="scene1",
        production_id=production.id,
        scene_number=1,
        heading="EXT. STREET - NIGHT",
        interior_exterior=InteriorExterior.EXT,
        location="Street",
        time_of_day=TimeOfDay.NIGHT,
        raw_text="text",
        characters=[],
        recommendations=[rec],
    )
    store.save_scenes(production.id, [scene])
    return store, production.id, rec.id


def test_approve_sets_status_and_final_decision():
    store, pid, rec_id = _store_with_recommendation()
    patch = RecommendationPatch(status=RecommendationStatus.APPROVED)
    rec = store.update_recommendation(pid, rec_id, patch)
    assert rec.status == RecommendationStatus.APPROVED
    assert rec.final_decision == "Move the scene to a controlled backlot."
    assert rec.original_recommendation is None
    assert rec.decided_at is not None


def test_modify_snapshots_original_once():
    store, pid, rec_id = _store_with_recommendation()
    patch = RecommendationPatch(
        status=RecommendationStatus.MODIFIED,
        final_decision="Keep location, add traffic control.",
    )
    rec = store.update_recommendation(pid, rec_id, patch)
    assert rec.status == RecommendationStatus.MODIFIED
    assert rec.original_recommendation == "Move the scene to a controlled backlot."
    assert rec.final_decision == "Keep location, add traffic control."

    # Modifying again should not overwrite the original snapshot.
    patch2 = RecommendationPatch(
        status=RecommendationStatus.MODIFIED, final_decision="Third version."
    )
    rec2 = store.update_recommendation(pid, rec_id, patch2)
    assert rec2.original_recommendation == "Move the scene to a controlled backlot."
    assert rec2.final_decision == "Third version."


def test_reject_with_optional_comment():
    store, pid, rec_id = _store_with_recommendation()
    patch = RecommendationPatch(
        status=RecommendationStatus.REJECTED, human_comment="Not needed for this shoot."
    )
    rec = store.update_recommendation(pid, rec_id, patch)
    assert rec.status == RecommendationStatus.REJECTED
    assert rec.human_comment == "Not needed for this shoot."


def test_reject_without_comment_is_allowed():
    store, pid, rec_id = _store_with_recommendation()
    patch = RecommendationPatch(status=RecommendationStatus.REJECTED)
    rec = store.update_recommendation(pid, rec_id, patch)
    assert rec.status == RecommendationStatus.REJECTED
    assert rec.human_comment is None


def test_unknown_recommendation_raises():
    store, pid, _ = _store_with_recommendation()
    with pytest.raises(RecommendationNotFoundError):
        store.update_recommendation(pid, "does-not-exist", RecommendationPatch(
            status=RecommendationStatus.APPROVED
        ))

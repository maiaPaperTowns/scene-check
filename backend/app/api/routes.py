"""REST + SSE API routes.

Route shapes follow the spec closely, with recommendation PATCH nested under
its production (`/api/productions/{id}/recommendations/{rec_id}`) since the
persistence layer is keyed by production_id -- a flat `/api/recommendations/
{id}` route would need a second global index for no real benefit at this
scale.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.config import get_settings
from app.models.schemas import (
    AnalysisStatus,
    Production,
    ProductionCreate,
    ProductionDetail,
    ProductionType,
    RecommendationPatch,
)
from app.services import events
from app.services.plan import build_final_plan
from app.services.readiness import compute_readiness
from app.services.screenplay_extract import (
    EmptyExtractionError,
    UnsupportedFileTypeError,
    extract_text,
)
from app.services.store import (
    ProductionNotFoundError,
    RecommendationNotFoundError,
    get_store,
)
from app.services.summary import build_summary
from app.integrations.storage import save_screenplay_file
from app.agents.orchestrator import run_analysis

router = APIRouter(prefix="/api")


def _resolve_sample_path() -> Path:
    """Locates samples/demo_screenplay.fountain across both the local repo
    layout (backend/ and samples/ as siblings) and the Docker image layout
    (see Dockerfile, which copies samples/ next to app/)."""
    import os

    candidates = [
        Path(__file__).resolve().parent.parent.parent.parent
        / "samples"
        / "demo_screenplay.fountain",
        Path(__file__).resolve().parent.parent / "samples" / "demo_screenplay.fountain",
        Path("/app/samples/demo_screenplay.fountain"),
    ]
    env_override = os.getenv("SCENECHECK_SAMPLE_PATH")
    if env_override:
        candidates.insert(0, Path(env_override))
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


_SAMPLE_PATH = _resolve_sample_path()


def _get_production_or_404(production_id: str) -> Production:
    store = get_store()
    production = store.get_production(production_id)
    if production is None:
        raise HTTPException(404, f"Production {production_id} not found")
    return production


@router.get("/health")
def health() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "gemini_configured": settings.gemini_configured,
        "parallel_configured": settings.parallel_configured,
        "firestore_configured": settings.firestore_configured,
        "dev_use_fixtures": settings.dev_use_fixtures,
    }


@router.post("/productions", response_model=Production)
def create_production(payload: ProductionCreate) -> Production:
    store = get_store()
    production = Production(
        title=payload.title,
        city=payload.city,
        production_type=payload.production_type,
        production_type_other=(
            payload.production_type_other.strip()
            if payload.production_type == ProductionType.OTHER and payload.production_type_other
            else None
        ),
    )
    return store.create_production(production)


@router.post("/productions/{production_id}/screenplay", response_model=Production)
async def upload_screenplay(production_id: str, file: UploadFile = File(...)) -> Production:
    production = _get_production_or_404(production_id)
    settings = get_settings()

    content = await file.read()
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(
            413, f"File exceeds the {settings.max_upload_bytes // 1024 // 1024}MB limit"
        )
    try:
        text = extract_text(filename=file.filename or "screenplay.txt", content=content)
    except UnsupportedFileTypeError as exc:
        raise HTTPException(415, str(exc)) from exc
    except EmptyExtractionError as exc:
        raise HTTPException(422, str(exc)) from exc

    save_screenplay_file(
        production_id=production_id, filename=file.filename or "screenplay.txt",
        content=content,
    )
    store = get_store()
    production.screenplay_filename = file.filename
    production.screenplay_text = text
    production.status = "SCREENPLAY_UPLOADED"
    store.update_production(production)
    return production


@router.post("/productions/{production_id}/screenplay/demo", response_model=Production)
def use_demo_screenplay(production_id: str) -> Production:
    production = _get_production_or_404(production_id)
    if not _SAMPLE_PATH.exists():
        raise HTTPException(500, "Demo screenplay is missing from the deployment")

    text = _SAMPLE_PATH.read_text(encoding="utf-8")
    store = get_store()
    production.screenplay_filename = _SAMPLE_PATH.name
    production.screenplay_text = text
    production.status = "SCREENPLAY_UPLOADED"
    production.is_demo = True
    store.update_production(production)
    return production


@router.post("/productions/{production_id}/analyze")
async def analyze_production(production_id: str, background_tasks: BackgroundTasks) -> dict:
    production = _get_production_or_404(production_id)
    if not production.screenplay_text:
        raise HTTPException(400, "Upload a screenplay before analyzing")
    if production.analysis_status == AnalysisStatus.RUNNING:
        return {"status": "already_running"}

    background_tasks.add_task(_run_analysis_task, production_id)
    return {"status": "started"}


async def _run_analysis_task(production_id: str) -> None:
    try:
        await run_analysis(production_id)
    except Exception as exc:  # noqa: BLE001
        from app.logging_config import log_event

        log_event("analysis_task_crashed", production_id=production_id, error=str(exc))


@router.get("/productions/{production_id}", response_model=ProductionDetail)
def get_production(production_id: str) -> ProductionDetail:
    production = _get_production_or_404(production_id)
    store = get_store()
    scenes = store.get_scenes(production_id)
    return ProductionDetail(
        production=production,
        summary=build_summary(scenes),
        readiness=compute_readiness(scenes),
        scenes=scenes,
    )


@router.get("/productions/{production_id}/analysis-status")
def analysis_status(production_id: str) -> dict:
    production = _get_production_or_404(production_id)
    store = get_store()
    run = store.get_agent_run(production_id)
    return {
        "analysis_status": production.analysis_status,
        "run": run.model_dump(mode="json") if run else None,
    }


@router.get("/productions/{production_id}/events")
async def stream_events(production_id: str):
    _get_production_or_404(production_id)
    store = get_store()

    async def event_stream():
        queue = await events.subscribe(production_id)
        try:
            existing_run = store.get_agent_run(production_id)
            if existing_run:
                yield f"data: {json.dumps(existing_run.model_dump(mode='json'))}\n\n"
            while True:
                try:
                    run = await asyncio.wait_for(queue.get(), timeout=15)
                    yield f"data: {json.dumps(run.model_dump(mode='json'))}\n\n"
                    if run.status in (AnalysisStatus.COMPLETED, AnalysisStatus.FAILED):
                        break
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
        finally:
            await events.unsubscribe(production_id, queue)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )


@router.get("/productions/{production_id}/scenes")
def list_scenes(production_id: str) -> list:
    _get_production_or_404(production_id)
    store = get_store()
    return store.get_scenes(production_id)


@router.get("/productions/{production_id}/scenes/{scene_id}")
def get_scene(production_id: str, scene_id: str):
    _get_production_or_404(production_id)
    store = get_store()
    scene = store.get_scene(production_id, scene_id)
    if scene is None:
        raise HTTPException(404, f"Scene {scene_id} not found")
    return scene


@router.get("/productions/{production_id}/recommendations")
def list_recommendations(production_id: str) -> list:
    _get_production_or_404(production_id)
    store = get_store()
    scenes = store.get_scenes(production_id)
    return [rec for s in scenes for rec in s.recommendations]


@router.patch("/productions/{production_id}/recommendations/{recommendation_id}")
def patch_recommendation(production_id: str, recommendation_id: str, patch: RecommendationPatch):
    _get_production_or_404(production_id)
    store = get_store()
    try:
        rec = store.update_recommendation(production_id, recommendation_id, patch)
    except RecommendationNotFoundError as exc:
        raise HTTPException(404, f"Recommendation {recommendation_id} not found") from exc

    # Recompute + persist readiness immediately so the UI's score updates
    # right after this decision, per the "Feedback" design principle.
    production = _get_production_or_404(production_id)
    scenes = store.get_scenes(production_id)
    readiness = compute_readiness(scenes)
    production.readiness_score = readiness.score
    store.update_production(production)

    return {"recommendation": rec, "readiness": readiness}


@router.get("/productions/{production_id}/plan")
def get_plan(production_id: str):
    production = _get_production_or_404(production_id)
    if production.analysis_status != AnalysisStatus.COMPLETED:
        raise HTTPException(
            409, "Analysis has not completed yet -- the final plan is not available"
        )
    store = get_store()
    scenes = store.get_scenes(production_id)
    return build_final_plan(production=production, scenes=scenes)


@router.get("/production-types")
def production_types() -> list[str]:
    return [t.value for t in ProductionType]

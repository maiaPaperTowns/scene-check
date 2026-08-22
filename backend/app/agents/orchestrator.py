"""Deterministic multi-step orchestration.

    upload -> parse -> extract -> classify risks -> determine whether
    research is required -> Parallel Search -> synthesize recommendations
    -> save results

This is intentionally NOT "one giant Gemini prompt." Each stage below is a
separate, typed function call into a specific agent module, and the state
machine (AgentRun / AgentStep) is plain Python control flow -- there is no
step where an LLM decides what step runs next. The step sequence always
matches the live-progress UI:

    1. reading_screenplay
    2. segmenting_scenes        -> ScriptParserAgent (Gemini)
    3. extracting_elements      -> ProductionBreakdownAgent (Gemini)
    4. checking_complexity      -> RiskAndConstraintAgent (Gemini)
    5. researching_constraints  -> ProductionResearchAgent (Parallel, triggered)
    6. identifying_safety       -> deterministic error-prevention scan
    7. generating_recommendations -> RecommendationAgent (Gemini)
    8. building_dashboard       -> assemble + persist + score
"""
from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timezone

from app.agents import (
    production_breakdown,
    production_research,
    recommendation,
    risk_constraint,
    script_parser,
)
from app.integrations.gemini import GeminiNotConfiguredError
from app.integrations.parallel_search import ParallelNotConfiguredError
from app.logging_config import log_event
from app.models.schemas import (
    AgentRun,
    AgentStep,
    AgentStepName,
    AgentStepStatus,
    AnalysisStatus,
    RiskLevel,
    Scene,
)
from app.services import events
from app.services.readiness import compute_readiness
from app.services.store import get_store

_STEP_LABELS: dict[AgentStepName, str] = {
    AgentStepName.READING_SCREENPLAY: "Reading screenplay",
    AgentStepName.SEGMENTING_SCENES: "Segmenting scenes",
    AgentStepName.EXTRACTING_ELEMENTS: "Extracting production elements",
    AgentStepName.CHECKING_COMPLEXITY: "Checking scene complexity",
    AgentStepName.RESEARCHING_CONSTRAINTS: "Researching production constraints",
    AgentStepName.IDENTIFYING_SAFETY: "Identifying safety/accessibility issues",
    AgentStepName.GENERATING_RECOMMENDATIONS: "Generating recommendations",
    AgentStepName.BUILDING_DASHBOARD: "Building production dashboard",
}


def _new_run(production_id: str) -> AgentRun:
    return AgentRun(
        production_id=production_id,
        steps=[
            AgentStep(step=name, label=label)
            for name, label in _STEP_LABELS.items()
        ],
    )


async def _mark(run: AgentRun, step_name: AgentStepName, status: AgentStepStatus,
                 *, detail: str | None = None, error: str | None = None) -> None:
    store = get_store()
    now = datetime.now(timezone.utc)
    for step in run.steps:
        if step.step != step_name:
            continue
        if status == AgentStepStatus.RUNNING:
            step.started_at = now
        elif status in (AgentStepStatus.COMPLETED, AgentStepStatus.ERROR):
            step.completed_at = now
            if step.started_at:
                step.duration_ms = int(
                    (now - step.started_at).total_seconds() * 1000
                )
        step.status = status
        step.detail = detail
        step.error = error
        break
    await asyncio.to_thread(store.save_agent_run, run)
    await events.publish(run)


async def run_analysis(production_id: str) -> None:
    store = get_store()
    production = await asyncio.to_thread(store.get_production, production_id)
    if production is None:
        raise ValueError(f"Unknown production_id {production_id}")

    run = _new_run(production_id)
    run.status = AnalysisStatus.RUNNING
    run.started_at = datetime.now(timezone.utc)
    production.analysis_status = AnalysisStatus.RUNNING
    await asyncio.to_thread(store.update_production, production)
    await asyncio.to_thread(store.save_agent_run, run)
    await events.publish(run)

    async def fail(step_name: AgentStepName, exc: Exception) -> None:
        log_event(
            "analysis_failed",
            production_id=production_id,
            step=step_name.value,
            error=str(exc),
        )
        await _mark(run, step_name, AgentStepStatus.ERROR, error=str(exc))
        run.status = AnalysisStatus.FAILED
        run.error = f"{step_name.value}: {exc}"
        run.completed_at = datetime.now(timezone.utc)
        production.analysis_status = AnalysisStatus.FAILED
        await asyncio.to_thread(store.update_production, production)
        await asyncio.to_thread(store.save_agent_run, run)
        await events.publish(run)

    # --- Step 1: reading_screenplay ----------------------------------
    await _mark(run, AgentStepName.READING_SCREENPLAY, AgentStepStatus.RUNNING)
    text = production.screenplay_text or ""
    if len(text) < 50:
        await fail(
            AgentStepName.READING_SCREENPLAY,
            ValueError("Screenplay text is empty or too short to analyze."),
        )
        return
    await _mark(
        run,
        AgentStepName.READING_SCREENPLAY,
        AgentStepStatus.COMPLETED,
        detail=f"{len(text):,} characters loaded",
    )

    # --- Step 2: segmenting_scenes (ScriptParserAgent) ----------------
    await _mark(run, AgentStepName.SEGMENTING_SCENES, AgentStepStatus.RUNNING)
    try:
        parsed, meta = await asyncio.to_thread(
            script_parser.parse_screenplay,
            title=production.title,
            screenplay_text=text,
        )
    except GeminiNotConfiguredError as exc:
        await fail(AgentStepName.SEGMENTING_SCENES, exc)
        return
    except Exception as exc:  # noqa: BLE001
        await fail(AgentStepName.SEGMENTING_SCENES, exc)
        return
    scenes = parsed.scenes
    await _mark(
        run,
        AgentStepName.SEGMENTING_SCENES,
        AgentStepStatus.COMPLETED,
        detail=f"{len(scenes)} scenes identified",
    )

    # --- Step 3: extracting_elements (ProductionBreakdownAgent) -------
    await _mark(run, AgentStepName.EXTRACTING_ELEMENTS, AgentStepStatus.RUNNING)
    try:
        breakdown_list, _ = await asyncio.to_thread(
            production_breakdown.build_breakdowns, scenes=scenes
        )
    except Exception as exc:  # noqa: BLE001
        await fail(AgentStepName.EXTRACTING_ELEMENTS, exc)
        return
    breakdowns_by_scene = {b.scene_number: b for b in breakdown_list}
    total_cast = len({c for b in breakdown_list for c in b.cast})
    await _mark(
        run,
        AgentStepName.EXTRACTING_ELEMENTS,
        AgentStepStatus.COMPLETED,
        detail=f"{total_cast} unique cast members identified",
    )

    # --- Step 4: checking_complexity (RiskAndConstraintAgent) ---------
    await _mark(run, AgentStepName.CHECKING_COMPLEXITY, AgentStepStatus.RUNNING)
    try:
        risk_list, _ = await asyncio.to_thread(
            risk_constraint.assess_risks,
            scenes=scenes,
            breakdowns=breakdowns_by_scene,
        )
    except Exception as exc:  # noqa: BLE001
        await fail(AgentStepName.CHECKING_COMPLEXITY, exc)
        return
    risk_by_scene = {r.scene_number: r for r in risk_list}
    high_risk_count = sum(
        1 for r in risk_list if r.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL)
    )
    await _mark(
        run,
        AgentStepName.CHECKING_COMPLEXITY,
        AgentStepStatus.COMPLETED,
        detail=f"{high_risk_count} high/critical-risk scenes found",
    )

    # --- Step 5: researching_constraints (ProductionResearchAgent) ----
    await _mark(run, AgentStepName.RESEARCHING_CONSTRAINTS, AgentStepStatus.RUNNING)
    research_by_scene: dict[int, list] = {}
    researched, skipped, failed = 0, 0, 0
    for scene in scenes:
        risk = risk_by_scene[scene.scene_number]
        breakdown = breakdowns_by_scene[scene.scene_number]
        reasons = production_research.should_research_scene(
            scene=scene, breakdown=breakdown, risk=risk, production=production
        )
        if not reasons:
            skipped += 1
            continue
        try:
            results = await asyncio.to_thread(
                production_research.research_scene,
                scene=scene,
                breakdown=breakdown,
                risk=risk,
                production=production,
                reasons=reasons,
            )
            research_by_scene[scene.scene_number] = results
            researched += 1
        except ParallelNotConfiguredError as exc:
            log_event(
                "parallel_unavailable",
                production_id=production_id,
                scene_number=scene.scene_number,
                error=str(exc),
            )
            failed += 1
        except Exception as exc:  # noqa: BLE001
            log_event(
                "parallel_search_failed",
                production_id=production_id,
                scene_number=scene.scene_number,
                error=str(exc),
            )
            failed += 1
    if failed and researched == 0:
        detail = (
            f"External research unavailable for {failed} triggered scene(s) "
            "-- scene analysis continues without it. Configure PARALLEL_API_KEY "
            "to enable Parallel research."
        )
    else:
        detail = (
            f"{researched} scene(s) researched via Parallel, {skipped} did not "
            "need research"
            + (f", {failed} failed" if failed else "")
        )
    await _mark(
        run, AgentStepName.RESEARCHING_CONSTRAINTS, AgentStepStatus.COMPLETED,
        detail=detail,
    )

    # --- Step 6: identifying_safety (deterministic checklist) --------
    await _mark(run, AgentStepName.IDENTIFYING_SAFETY, AgentStepStatus.RUNNING)
    findings_by_scene: dict[int, list] = {}
    new_finding_count = 0
    for scene in scenes:
        risk = risk_by_scene[scene.scene_number]
        breakdown = breakdowns_by_scene[scene.scene_number]
        extra = risk_constraint.apply_error_prevention(
            scene=scene, breakdown=breakdown, existing_findings=risk.findings
        )
        new_finding_count += len(extra)
        findings_by_scene[scene.scene_number] = [*risk.findings, *extra]
    await _mark(
        run,
        AgentStepName.IDENTIFYING_SAFETY,
        AgentStepStatus.COMPLETED,
        detail=f"{new_finding_count} additional safety/accessibility finding(s) "
        "from deterministic checklist",
    )

    # --- Step 7: generating_recommendations (RecommendationAgent) ----
    await _mark(run, AgentStepName.GENERATING_RECOMMENDATIONS, AgentStepStatus.RUNNING)
    try:
        recs, _ = await asyncio.to_thread(
            recommendation.generate_recommendations,
            scenes=scenes,
            breakdowns=breakdowns_by_scene,
            findings_by_scene=findings_by_scene,
            research_by_scene=research_by_scene,
        )
    except Exception as exc:  # noqa: BLE001
        await fail(AgentStepName.GENERATING_RECOMMENDATIONS, exc)
        return
    recs_by_scene: dict[int, list] = {}
    for rec in recs:
        recs_by_scene.setdefault(rec.scene_number, []).append(rec)
    await _mark(
        run,
        AgentStepName.GENERATING_RECOMMENDATIONS,
        AgentStepStatus.COMPLETED,
        detail=f"{len(recs)} recommendation(s) generated",
    )

    # --- Step 8: building_dashboard (assemble + persist + score) -----
    await _mark(run, AgentStepName.BUILDING_DASHBOARD, AgentStepStatus.RUNNING)
    final_scenes: list[Scene] = []
    for s in scenes:
        risk = risk_by_scene[s.scene_number]
        final_scenes.append(
            Scene(
                id=uuid.uuid4().hex[:12],
                production_id=production_id,
                scene_number=s.scene_number,
                heading=s.heading,
                interior_exterior=s.interior_exterior,
                location=s.location,
                time_of_day=s.time_of_day,
                raw_text=s.raw_text,
                characters=s.characters,
                breakdown=breakdowns_by_scene.get(s.scene_number),
                risk_level=risk.risk_level,
                complexity_score=risk.complexity_score,
                findings=findings_by_scene.get(s.scene_number, []),
                research=research_by_scene.get(s.scene_number, []),
                recommendations=recs_by_scene.get(s.scene_number, []),
            )
        )
    await asyncio.to_thread(store.save_scenes, production_id, final_scenes)
    readiness = compute_readiness(final_scenes)
    production.readiness_score = readiness.score
    production.analysis_status = AnalysisStatus.COMPLETED
    await asyncio.to_thread(store.update_production, production)
    await _mark(
        run,
        AgentStepName.BUILDING_DASHBOARD,
        AgentStepStatus.COMPLETED,
        detail=f"Readiness estimate: {readiness.score}%",
    )

    run.status = AnalysisStatus.COMPLETED
    run.completed_at = datetime.now(timezone.utc)
    await asyncio.to_thread(store.save_agent_run, run)
    await events.publish(run)
    log_event("analysis_completed", production_id=production_id, scenes=len(final_scenes))

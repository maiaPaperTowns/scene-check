"""Agent 2 -- ProductionBreakdownAgent.

Extracts the concrete production elements (cast, props, wardrobe, vehicles,
animals, makeup/SFX, VFX, equipment clues, weather/environment,
stunts/actions, crowd, sound, lighting) for every parsed scene, in a single
batched Gemini structured-output call.
"""
from __future__ import annotations

from pydantic import BaseModel

from app.integrations.gemini import generate_structured
from app.models.schemas import ParsedScene, SceneBreakdown

SYSTEM_INSTRUCTION = """You are ProductionBreakdownAgent, part of \
SceneCheck's deterministic screenplay-analysis pipeline. For each scene \
provided, extract concrete production elements a below-the-line crew would \
need: cast (named characters), background_actors (described but unnamed, \
e.g. "commuters", "wedding guests"), props, wardrobe, vehicles, animals, \
makeup_sfx (special makeup/prosthetics/blood), vfx (anything implying visual \
effects), equipment (camera/rigging/lighting equipment implied by the \
action, e.g. "drone", "underwater housing"), weather_environment (rain, \
wind, snow, extreme heat, etc.), stunts_actions (physical stunts, fights, \
falls, chases), crowd_requirements (a short free-text description or null), \
sound_considerations, lighting_considerations, and a short \
production_notes free-text field for anything else operationally relevant. \
Base every field ONLY on evidence in the scene text -- if nothing applies, \
return an empty list, not a guess. Return one breakdown per scene_number, \
covering every scene given."""


class _BreakdownBatch(BaseModel):
    breakdowns: list[SceneBreakdown]


def build_breakdowns(*, scenes: list[ParsedScene]) -> tuple[list[SceneBreakdown], dict]:
    scenes_payload = "\n\n".join(
        f"SCENE {s.scene_number} -- {s.heading}\n"
        f"Characters present: {', '.join(s.characters) or '(none listed)'}\n"
        f"{s.raw_text}"
        for s in scenes
    )
    prompt = (
        "Produce a production breakdown for every scene below. Return JSON "
        "matching the required schema with one entry per scene_number.\n\n"
        f"{scenes_payload}"
    )
    batch, meta = generate_structured(
        system_instruction=SYSTEM_INSTRUCTION,
        prompt=prompt,
        response_schema=_BreakdownBatch,
        temperature=0.2,
    )

    by_scene = {b.scene_number: b for b in batch.breakdowns}
    ordered = [
        by_scene.get(s.scene_number)
        or SceneBreakdown(scene_number=s.scene_number)
        for s in scenes
    ]
    return ordered, meta

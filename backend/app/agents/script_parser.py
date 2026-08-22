"""Agent 1 -- ScriptParserAgent.

Understands screenplay structure: turns raw text into a validated list of
scenes (number, heading, INT/EXT, location, time of day, characters, raw
text). Every downstream agent operates on this structured output, never on
the raw screenplay string directly.
"""
from __future__ import annotations

from app.integrations.gemini import generate_structured
from app.models.schemas import ParsedScreenplay

_MAX_INPUT_CHARS = 60_000

SYSTEM_INSTRUCTION = """You are ScriptParserAgent, part of SceneCheck's \
deterministic screenplay-analysis pipeline. Your ONLY job is to segment a \
screenplay into its scenes and extract structural facts. Do not invent \
scenes that are not in the text. Do not add commentary. Follow standard \
screenplay slugline conventions (e.g. "INT. KITCHEN - DAY", "EXT. CITY \
STREET - NIGHT"). If a slugline's time-of-day is ambiguous or absent, use \
UNKNOWN. List every named or clearly identifiable speaking/present \
character for each scene. Preserve each scene's original text in raw_text \
(trimmed of the slugline itself is fine). Number scenes sequentially \
starting at 1 in the order they appear."""


def parse_screenplay(*, title: str | None, screenplay_text: str) -> tuple[
    ParsedScreenplay, dict
]:
    text = screenplay_text[:_MAX_INPUT_CHARS]
    prompt = (
        f"Production title (may be empty): {title or ''}\n\n"
        "Segment the following screenplay into structured scenes and return "
        "JSON matching the required schema.\n\n"
        f"SCREENPLAY:\n{text}"
    )
    parsed, meta = generate_structured(
        system_instruction=SYSTEM_INSTRUCTION,
        prompt=prompt,
        response_schema=ParsedScreenplay,
        temperature=0.1,
    )
    if not parsed.scenes:
        raise ValueError("ScriptParserAgent returned zero scenes.")
    return parsed, meta

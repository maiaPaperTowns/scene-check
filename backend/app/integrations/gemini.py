"""Gemini integration via the Google Gen AI SDK (`google-genai`).

Runtime path: Vertex AI (`GOOGLE_GENAI_USE_VERTEXAI=true` + `GOOGLE_CLOUD_PROJECT`)
-- this is the "real" Google Cloud path used in production/deployment.

A `GEMINI_API_KEY`-based Gemini Developer API path is also supported purely
because it removes the need for a full GCP service account during local
frontend/UI iteration; it is NOT a mock -- it still calls the real Gemini
model, just through a different auth mechanism. Vertex AI is the default.

All calls request structured JSON output constrained to a Pydantic schema and
then re-validate that JSON with Pydantic before it is trusted anywhere else
in the app (agents must never pass raw model text downstream).
"""
from __future__ import annotations

import json
from typing import TypeVar

from google import genai
from google.genai import types as genai_types
from pydantic import BaseModel, ValidationError

from app.config import get_settings

T = TypeVar("T", bound=BaseModel)


class GeminiNotConfiguredError(RuntimeError):
    """Raised when neither Vertex AI project nor a Gemini API key is set."""


class GeminiStructuredOutputError(RuntimeError):
    """Raised when Gemini's response could not be validated against the schema."""


_client: genai.Client | None = None


def get_client() -> genai.Client:
    global _client
    if _client is not None:
        return _client

    settings = get_settings()
    if not settings.gemini_configured:
        raise GeminiNotConfiguredError(
            "Gemini is not configured. Set GOOGLE_CLOUD_PROJECT (+ "
            "GOOGLE_GENAI_USE_VERTEXAI=true, and authenticate via "
            "`gcloud auth application-default login` or "
            "GOOGLE_APPLICATION_CREDENTIALS) for the Vertex AI runtime path, "
            "or set GEMINI_API_KEY for local development."
        )

    if settings.use_vertex_ai:
        _client = genai.Client(
            vertexai=True,
            project=settings.google_cloud_project,
            location=settings.google_cloud_location,
        )
    else:
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


def generate_structured(
    *,
    system_instruction: str,
    prompt: str,
    response_schema: type[T],
    temperature: float = 0.2,
) -> tuple[T, dict]:
    """Calls Gemini and validates the JSON response against `response_schema`.

    Returns (validated_model, meta) where meta carries the model name and
    token usage for structured logging. Raises GeminiStructuredOutputError if
    the model's output does not validate, after one retry with a stricter
    reminder appended to the prompt.
    """
    settings = get_settings()
    client = get_client()
    model = settings.gemini_model

    config = genai_types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=temperature,
        response_mime_type="application/json",
        response_schema=response_schema,
    )

    last_error: Exception | None = None
    attempt_prompt = prompt
    for attempt in range(2):
        response = client.models.generate_content(
            model=model, contents=attempt_prompt, config=config
        )
        raw_text = response.text or ""
        try:
            data = json.loads(raw_text)
            validated = response_schema.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = exc
            attempt_prompt = (
                f"{prompt}\n\nIMPORTANT: Your previous response failed schema "
                f"validation with error: {exc}. Return ONLY valid JSON matching "
                "the required schema exactly, with no markdown fences."
            )
            continue

        usage = getattr(response, "usage_metadata", None)
        meta = {
            "model": model,
            "prompt_tokens": getattr(usage, "prompt_token_count", None),
            "output_tokens": getattr(usage, "candidates_token_count", None),
            "attempt": attempt + 1,
        }
        return validated, meta

    raise GeminiStructuredOutputError(
        f"Gemini response did not validate against {response_schema.__name__} "
        f"after retry: {last_error}"
    )

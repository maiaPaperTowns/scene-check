"""Parallel Search API integration -- SceneCheck's required partner track.

This module is the ONLY place in the codebase that calls Parallel. It is
invoked at runtime by agents/production_research.py whenever the
deterministic trigger logic in that agent decides a scene needs external
production context (see `should_research_scene`).

Uses the official `parallel-web` Python SDK (`from parallel import Parallel`)
against the real Search API (`client.search(...)`). If `PARALLEL_API_KEY` is
missing, `search()` raises `ParallelNotConfiguredError` -- callers decide
whether to degrade gracefully (see orchestrator.py, which turns a missing key
into a visible "external research unavailable" state rather than crashing the
whole analysis).

A mock mode exists ONLY for local frontend development
(`ALLOW_RESEARCH_MOCK=true` AND no `PARALLEL_API_KEY` set) and every result it
returns is tagged `provider=parallel_mock_dev_only` so the UI can visibly
label it. It is never selected when a real key is present, and
`ALLOW_RESEARCH_MOCK` defaults to false.
"""
from __future__ import annotations

from urllib.parse import urlparse

from parallel import Parallel

from app.config import get_settings
from app.logging_config import log_event
from app.models.schemas import ResearchProvider

_client: Parallel | None = None


class ParallelNotConfiguredError(RuntimeError):
    pass


def get_client() -> Parallel:
    global _client
    if _client is not None:
        return _client
    settings = get_settings()
    if not settings.parallel_configured:
        raise ParallelNotConfiguredError(
            "PARALLEL_API_KEY is not set. Get a key at https://platform.parallel.ai "
            "and set it in your environment (see .env.example)."
        )
    _client = Parallel(api_key=settings.parallel_api_key)
    return _client


def _domain(url: str) -> str:
    try:
        return urlparse(url).netloc.replace("www.", "")
    except Exception:  # noqa: BLE001
        return url


def search(
    *,
    scene_number: int,
    objective: str,
    queries: list[str],
    max_results: int = 4,
) -> list[dict]:
    """Runs a real Parallel Search call and returns normalized result dicts.

    Each dict matches the ResearchResult fields the caller still needs to
    fill in (scene_number, query) -- this function focuses on the
    provider-specific shape (title/url/domain/summary).
    """
    settings = get_settings()

    if not settings.parallel_configured:
        if settings.allow_research_mock:
            log_event(
                "parallel_search_mock",
                scene_number=scene_number,
                reason="PARALLEL_API_KEY unset, ALLOW_RESEARCH_MOCK=true",
            )
            return _mock_results(queries)
        raise ParallelNotConfiguredError(
            "PARALLEL_API_KEY is not set and ALLOW_RESEARCH_MOCK is not enabled."
        )

    client = get_client()
    result = client.search(
        objective=objective,
        search_queries=queries[:5],
        max_chars_total=2000,
        mode="fast",
    )

    log_event(
        "parallel_search",
        research_provider="parallel",
        scene_number=scene_number,
        search_id=result.search_id,
        queries=queries,
        result_count=len(result.results),
    )

    normalized = []
    for item in result.results[:max_results]:
        summary = " ".join(item.excerpts)[:600] if item.excerpts else (item.title or "")
        normalized.append(
            {
                "title": item.title or _domain(item.url),
                "url": item.url,
                "domain": _domain(item.url),
                "summary": summary,
                "provider": ResearchProvider.PARALLEL,
            }
        )
    return normalized


def _mock_results(queries: list[str]) -> list[dict]:
    """Dev-only fixture data, explicitly labeled -- never used when a real
    PARALLEL_API_KEY is configured."""
    query = queries[0] if queries else "filming permit requirements"
    return [
        {
            "title": f"[DEV MOCK] Local film office guidance for: {query}",
            "url": "https://example.com/mock-film-office-guidance",
            "domain": "example.com (mock)",
            "summary": (
                "This is placeholder research data shown because "
                "ALLOW_RESEARCH_MOCK=true and no PARALLEL_API_KEY is configured. "
                "Set PARALLEL_API_KEY for real Parallel Search results."
            ),
            "provider": ResearchProvider.PARALLEL_MOCK,
        }
    ]

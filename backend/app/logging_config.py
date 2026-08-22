"""Structured JSON logging for agent runs.

Every agent step emits one structured record (production_id, agent_step,
duration, success/failure, model/provider used). Screenplay text and API
keys are never logged.
"""
from __future__ import annotations

import json
import logging
import sys
import time
from contextlib import contextmanager
from typing import Any, Iterator

_LOGGER_NAME = "scenecheck"


def configure_logging() -> None:
    logger = logging.getLogger(_LOGGER_NAME)
    if logger.handlers:
        return
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.propagate = False


def get_logger() -> logging.Logger:
    return logging.getLogger(_LOGGER_NAME)


def log_event(event: str, **fields: Any) -> None:
    record = {"event": event, **fields}
    get_logger().info(json.dumps(record, default=str))


@contextmanager
def timed_step(
    *, production_id: str, agent_step: str, provider: str | None = None
) -> Iterator[dict]:
    """Times a block and logs one structured success/failure record.

    Usage:
        with timed_step(production_id=pid, agent_step="script_parser") as ctx:
            ... do work ...
            ctx["model"] = "gemini-2.5-flash"
    """
    start = time.monotonic()
    ctx: dict[str, Any] = {}
    try:
        yield ctx
    except Exception as exc:  # noqa: BLE001 - re-raised after logging
        duration_ms = int((time.monotonic() - start) * 1000)
        log_event(
            "agent_step",
            production_id=production_id,
            agent_step=agent_step,
            provider=provider,
            duration_ms=duration_ms,
            success=False,
            error=str(exc),
            **{k: v for k, v in ctx.items() if k not in {"model"}},
            model=ctx.get("model"),
        )
        raise
    else:
        duration_ms = int((time.monotonic() - start) * 1000)
        log_event(
            "agent_step",
            production_id=production_id,
            agent_step=agent_step,
            provider=provider,
            duration_ms=duration_ms,
            success=True,
            model=ctx.get("model"),
            **{k: v for k, v in ctx.items() if k != "model"},
        )

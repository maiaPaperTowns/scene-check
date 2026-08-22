"""In-process pub/sub used to stream live agent progress over SSE.

Each production gets an asyncio.Queue per active subscriber. The orchestrator
publishes the full AgentRun snapshot after every step transition; the SSE
route (api/routes.py) fans that out to connected clients. This is
process-local, which is fine for a single Cloud Run instance / hackathon
deployment; a multi-instance deployment would swap this for Firestore
listeners or Pub/Sub without changing the orchestrator's public interface.
"""
from __future__ import annotations

import asyncio
from collections import defaultdict

from app.models.schemas import AgentRun

_subscribers: dict[str, list[asyncio.Queue]] = defaultdict(list)
_lock = asyncio.Lock()


async def subscribe(production_id: str) -> asyncio.Queue:
    queue: asyncio.Queue = asyncio.Queue()
    async with _lock:
        _subscribers[production_id].append(queue)
    return queue


async def unsubscribe(production_id: str, queue: asyncio.Queue) -> None:
    async with _lock:
        if queue in _subscribers.get(production_id, []):
            _subscribers[production_id].remove(queue)


async def publish(run: AgentRun) -> None:
    async with _lock:
        queues = list(_subscribers.get(run.production_id, []))
    for queue in queues:
        await queue.put(run)

"""Persistence abstraction.

`get_store()` returns a `FirestoreStore` when `USE_FIRESTORE=true` and a
Google Cloud project is configured -- the production data path. Otherwise it
falls back to an in-process `InMemoryStore` so the full app is runnable
locally without GCP credentials (data does not survive a process restart in
that mode, which is acceptable for a hackathon dev loop and is called out in
the README).
"""
from __future__ import annotations

import threading
from abc import ABC, abstractmethod
from functools import lru_cache
from typing import Optional

from app.config import get_settings
from app.models.schemas import (
    AgentRun,
    Production,
    Recommendation,
    RecommendationPatch,
    Scene,
)


class ProductionNotFoundError(Exception):
    pass


class SceneNotFoundError(Exception):
    pass


class RecommendationNotFoundError(Exception):
    pass


class Store(ABC):
    @abstractmethod
    def create_production(self, production: Production) -> Production: ...

    @abstractmethod
    def get_production(self, production_id: str) -> Optional[Production]: ...

    @abstractmethod
    def update_production(self, production: Production) -> None: ...

    @abstractmethod
    def save_scenes(self, production_id: str, scenes: list[Scene]) -> None: ...

    @abstractmethod
    def get_scenes(self, production_id: str) -> list[Scene]: ...

    @abstractmethod
    def get_scene(self, production_id: str, scene_id: str) -> Optional[Scene]: ...

    @abstractmethod
    def update_recommendation(
        self, production_id: str, recommendation_id: str, patch: RecommendationPatch
    ) -> Recommendation: ...

    @abstractmethod
    def save_agent_run(self, run: AgentRun) -> None: ...

    @abstractmethod
    def get_agent_run(self, production_id: str) -> Optional[AgentRun]: ...


class InMemoryStore(Store):
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._productions: dict[str, Production] = {}
        self._scenes: dict[str, list[Scene]] = {}
        self._runs: dict[str, AgentRun] = {}

    def create_production(self, production: Production) -> Production:
        with self._lock:
            self._productions[production.id] = production
        return production

    def get_production(self, production_id: str) -> Optional[Production]:
        return self._productions.get(production_id)

    def update_production(self, production: Production) -> None:
        with self._lock:
            self._productions[production.id] = production

    def save_scenes(self, production_id: str, scenes: list[Scene]) -> None:
        with self._lock:
            self._scenes[production_id] = scenes

    def get_scenes(self, production_id: str) -> list[Scene]:
        return list(self._scenes.get(production_id, []))

    def get_scene(self, production_id: str, scene_id: str) -> Optional[Scene]:
        for scene in self._scenes.get(production_id, []):
            if scene.id == scene_id:
                return scene
        return None

    def update_recommendation(
        self, production_id: str, recommendation_id: str, patch: RecommendationPatch
    ) -> Recommendation:
        with self._lock:
            for scene in self._scenes.get(production_id, []):
                for rec in scene.recommendations:
                    if rec.id == recommendation_id:
                        if (
                            patch.status.value == "MODIFIED"
                            and rec.original_recommendation is None
                        ):
                            rec.original_recommendation = rec.suggested_action
                        rec.status = patch.status
                        rec.human_comment = patch.human_comment
                        rec.final_decision = patch.final_decision or rec.suggested_action
                        from app.models.schemas import _now

                        rec.decided_at = _now()
                        return rec
        raise RecommendationNotFoundError(recommendation_id)

    def save_agent_run(self, run: AgentRun) -> None:
        with self._lock:
            self._runs[run.production_id] = run

    def get_agent_run(self, production_id: str) -> Optional[AgentRun]:
        return self._runs.get(production_id)


class FirestoreStore(Store):
    """Production data store backed by Firestore.

    Collection layout:
        productions/{production_id}
        productions/{production_id}/scenes/{scene_id}
        productions/{production_id}/agent_runs/current
    """

    def __init__(self) -> None:
        from app.integrations.firestore import get_firestore_client

        self._db = get_firestore_client()

    def create_production(self, production: Production) -> Production:
        self._db.collection("productions").document(production.id).set(
            production.model_dump(mode="json")
        )
        return production

    def get_production(self, production_id: str) -> Optional[Production]:
        doc = self._db.collection("productions").document(production_id).get()
        if not doc.exists:
            return None
        return Production.model_validate(doc.to_dict())

    def update_production(self, production: Production) -> None:
        self._db.collection("productions").document(production.id).set(
            production.model_dump(mode="json")
        )

    def save_scenes(self, production_id: str, scenes: list[Scene]) -> None:
        batch = self._db.batch()
        col = self._db.collection("productions").document(production_id).collection(
            "scenes"
        )
        for scene in scenes:
            batch.set(col.document(scene.id), scene.model_dump(mode="json"))
        batch.commit()

    def get_scenes(self, production_id: str) -> list[Scene]:
        col = self._db.collection("productions").document(production_id).collection(
            "scenes"
        )
        docs = col.order_by("scene_number").stream()
        return [Scene.model_validate(d.to_dict()) for d in docs]

    def get_scene(self, production_id: str, scene_id: str) -> Optional[Scene]:
        doc = (
            self._db.collection("productions")
            .document(production_id)
            .collection("scenes")
            .document(scene_id)
            .get()
        )
        if not doc.exists:
            return None
        return Scene.model_validate(doc.to_dict())

    def update_recommendation(
        self, production_id: str, recommendation_id: str, patch: RecommendationPatch
    ) -> Recommendation:
        scenes = self.get_scenes(production_id)
        for scene in scenes:
            for rec in scene.recommendations:
                if rec.id == recommendation_id:
                    if (
                        patch.status.value == "MODIFIED"
                        and rec.original_recommendation is None
                    ):
                        rec.original_recommendation = rec.suggested_action
                    rec.status = patch.status
                    rec.human_comment = patch.human_comment
                    rec.final_decision = patch.final_decision or rec.suggested_action
                    from app.models.schemas import _now

                    rec.decided_at = _now()
                    self.save_scenes(production_id, scenes)
                    return rec
        raise RecommendationNotFoundError(recommendation_id)

    def save_agent_run(self, run: AgentRun) -> None:
        self._db.collection("productions").document(run.production_id).collection(
            "agent_runs"
        ).document("current").set(run.model_dump(mode="json"))

    def get_agent_run(self, production_id: str) -> Optional[AgentRun]:
        doc = (
            self._db.collection("productions")
            .document(production_id)
            .collection("agent_runs")
            .document("current")
            .get()
        )
        if not doc.exists:
            return None
        return AgentRun.model_validate(doc.to_dict())


@lru_cache
def get_store() -> Store:
    settings = get_settings()
    if settings.firestore_configured:
        return FirestoreStore()
    return InMemoryStore()

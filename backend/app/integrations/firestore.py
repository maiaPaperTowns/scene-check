"""Firestore client wrapper -- the production data store.

Only constructed when `USE_FIRESTORE=true` and `GOOGLE_CLOUD_PROJECT` is set
(see services/store.py, which falls back to an in-memory store otherwise so
the app remains runnable for local UI development without GCP credentials).
"""
from __future__ import annotations

from google.cloud import firestore

from app.config import get_settings

_client: firestore.Client | None = None


def get_firestore_client() -> firestore.Client:
    global _client
    if _client is not None:
        return _client
    settings = get_settings()
    _client = firestore.Client(
        project=settings.google_cloud_project,
        database=settings.firestore_database,
    )
    return _client

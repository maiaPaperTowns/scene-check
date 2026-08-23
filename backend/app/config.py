"""Central environment-based configuration.

Nothing here hardcodes a secret or a project ID. Every value is read from the
environment so the same code path runs locally (with a .env file) and on
Cloud Run (with env vars / Secret Manager references injected by the
deployment). See ../../.env.example for the full list with explanations.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

# Loads backend/.env into the process environment for local development.
# On Cloud Run (or any real deployment) there is no .env file, so this is a
# no-op and env vars come from the platform instead.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def _bool_env(name: str, default: bool = False) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


class Settings(BaseModel):
    # --- App ---
    app_env: str = os.getenv("APP_ENV", "development")
    cors_origins: list[str] = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
        if o.strip()
    ]
    max_upload_bytes: int = int(os.getenv("MAX_UPLOAD_BYTES", str(8 * 1024 * 1024)))

    # --- Google Cloud / Gemini ---
    google_cloud_project: str | None = os.getenv("GOOGLE_CLOUD_PROJECT")
    google_cloud_location: str = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
    google_application_credentials: str | None = os.getenv(
        "GOOGLE_APPLICATION_CREDENTIALS"
    )
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
    # Gen AI SDK can target Vertex AI (project/location, ADC/service-account
    # creds -- the "real" Google Cloud path) or the Gemini Developer API
    # (a single GEMINI_API_KEY -- convenient for local development). Vertex
    # is preferred/default per the hackathon's Google Cloud requirement.
    use_vertex_ai: bool = _bool_env("GOOGLE_GENAI_USE_VERTEXAI", default=True)
    gemini_api_key: str | None = os.getenv("GEMINI_API_KEY")

    # --- Google Cloud Storage / Firestore ---
    gcs_bucket: str | None = os.getenv("GCS_BUCKET")
    firestore_database: str = os.getenv("FIRESTORE_DATABASE", "(default)")
    use_firestore: bool = _bool_env("USE_FIRESTORE", default=False)

    # --- Parallel Search API ---
    parallel_api_key: str | None = os.getenv("PARALLEL_API_KEY")
    parallel_base_url: str = os.getenv("PARALLEL_BASE_URL", "https://api.parallel.ai")

    # --- Dev-only fixture mode (never the production default) ---
    dev_use_fixtures: bool = _bool_env("DEV_USE_FIXTURES", default=False)
    allow_research_mock: bool = _bool_env("ALLOW_RESEARCH_MOCK", default=False)

    @property
    def gemini_configured(self) -> bool:
        if self.use_vertex_ai:
            return bool(self.google_cloud_project)
        return bool(self.gemini_api_key)

    @property
    def parallel_configured(self) -> bool:
        return bool(self.parallel_api_key)

    @property
    def firestore_configured(self) -> bool:
        return self.use_firestore and bool(self.google_cloud_project)


@lru_cache
def get_settings() -> Settings:
    return Settings()

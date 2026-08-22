"""Google Cloud Storage integration for uploaded screenplay files.

Production path: uploads stream to `GCS_BUCKET`. If no bucket is configured
(local dev), files are written to a local `./uploads` directory instead --
this only affects where the raw file bytes live; screenplay *text* is always
extracted synchronously and stored in the production record either way, so
analysis works identically in both modes.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from app.config import get_settings

_LOCAL_UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"


def _safe_filename(filename: str) -> str:
    name = os.path.basename(filename)
    name = re.sub(r"[^A-Za-z0-9_.-]", "_", name)
    return name or "screenplay"


def save_screenplay_file(*, production_id: str, filename: str, content: bytes) -> str:
    """Persists the raw uploaded file and returns a storage reference (URI or path)."""
    safe_name = _safe_filename(filename)
    settings = get_settings()

    if settings.gcs_bucket:
        from google.cloud import storage

        client = storage.Client(project=settings.google_cloud_project)
        bucket = client.bucket(settings.gcs_bucket)
        blob_path = f"screenplays/{production_id}/{safe_name}"
        blob = bucket.blob(blob_path)
        blob.upload_from_string(content)
        return f"gs://{settings.gcs_bucket}/{blob_path}"

    _LOCAL_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest_dir = _LOCAL_UPLOAD_DIR / production_id
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / safe_name
    dest_path.write_bytes(content)
    return str(dest_path)

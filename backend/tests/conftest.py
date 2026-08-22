import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "test-project")
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "true")
os.environ.setdefault("PARALLEL_API_KEY", "test-key")

import pytest


@pytest.fixture(autouse=True)
def _reset_store():
    """Each test gets a fresh in-memory store (module-level lru_cache)."""
    from app.services.store import get_store

    get_store.cache_clear()
    yield
    get_store.cache_clear()

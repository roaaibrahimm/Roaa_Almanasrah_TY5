"""Shared test fixtures. Tests must run WITHOUT Ollama, Qdrant server or Docker:
use a temporary folder, Qdrant local mode or ":memory:", and fake the LLM where needed."""
import os
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))
os.environ.setdefault("QDRANT_URL", ":memory:")
os.environ.setdefault("STATE_DIR", str(PROJECT / ".pytest_state"))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    from dataclasses import replace
    from fastapi.testclient import TestClient
    from app import main
    monkeypatch.setattr(main, "settings", replace(main.settings, state_dir=tmp_path, qdrant_url=":memory:"))
    with TestClient(main.app) as c:
        yield c

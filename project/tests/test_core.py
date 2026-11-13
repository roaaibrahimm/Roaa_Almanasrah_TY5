from dataclasses import replace

import pytest
import requests

from app.config import Settings
from app.core import ClientConfig, ServiceError
from app.infrastructure.metrics import Metrics
from app.infrastructure.ollama import Ollama


def test_config_denies_unknown_role():
    cfg = ClientConfig.load(Settings())
    assert cfg.categories_for("administrator") == []
    assert "commercial_confidential" not in cfg.categories_for("claims_officer")


def test_settings_reject_unsafe_values():
    with pytest.raises(ValueError):
        replace(Settings(), llm_backend="openai")
    with pytest.raises(ValueError):
        replace(Settings(), chunk_overlap=5000)


def test_ollama_failure_is_safe(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.ConnectionError("private payload")
    monkeypatch.setattr(requests.Session, "post", fail)
    with pytest.raises(ServiceError, match="unavailable") as err:
        Ollama(Settings()).embed(["customer data"])
    assert "private payload" not in str(err.value)


def test_health_does_not_call_dependencies(client, monkeypatch):
    monkeypatch.setattr(Ollama, "request", lambda *a, **kw: pytest.fail("model called"))
    assert client.get("/health").json() == {"status": "ok"}


def test_validation_does_not_echo_personal_data(client):
    r = client.post("/ask", json={"question": {"name": "PRIVATE_NAME"}, "role": "call_agent"})
    assert r.status_code == 422 and "PRIVATE_NAME" not in r.text


def test_metrics_count_errors_and_latency():
    m = Metrics()
    m.record("/ask", 200, .1)
    m.record("/ask", 503, .2)
    assert m.snapshot()["/ask"]["requests"] == 2
    assert m.snapshot()["/ask"]["errors"] == 1

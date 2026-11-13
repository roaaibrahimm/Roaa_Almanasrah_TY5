from app.core import ServiceError


def test_all_status_routes_and_negative_actions(client):
    assert client.get("/ingest/status").json() == {"done": True, "files": []}
    assert client.get("/actions").json() == []
    r = client.post("/agent", json={"message": "payout 100", "role": "unknown"})
    assert r.status_code == 200 and r.json()["pending_action"] is None
    r = client.post("/actions/unknown/decision", json={"approve": True})
    assert r.status_code == 404 and "error" in r.json()
    r = client.post("/ingest", json={"path": "nonexistent-directory"})
    assert r.status_code == 422 and "error" in r.json()


def test_dependency_failure_returns_503(client, monkeypatch):
    from app.main import app
    def fail(*args):
        raise ServiceError("Ollama unavailable")
    monkeypatch.setattr(app.state.answerer, "ask", fail)
    r = client.post("/ask", json={"question": "Question", "role": "claims_officer"})
    assert r.status_code == 503 and r.json() == {"error": "Ollama unavailable"}


def test_approval_requires_a_json_boolean(client):
    for value in ("true", "yes", 1):
        r = client.post("/actions/unknown/decision",json={"approve":value})
        assert r.status_code == 422 and "error" in r.json()

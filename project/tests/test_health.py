"""Example tests. Keep them, then add your own (R7 asks for at least 8 meaningful tests):
chunking keeps page numbers, the role filter hides restricted files, the refusal rule abstains
below your threshold, the newest document wins, extraction validation flags bad totals, an
action is never executed before approval, unauthorised roles are refused ...
Fake the LLM and the embeddings in unit tests so they run in seconds without Ollama."""


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_errors_are_json(client):
    r = client.post("/ask", json={"question": "Where is the form?"})       # role missing
    assert r.status_code == 422
    assert "error" in r.json()


def test_unknown_route_is_json(client):
    r = client.get("/does-not-exist")
    assert r.status_code == 404
    assert "error" in r.json()


def test_ask_contract_shape(client):
    """Replace the 501 branch once /ask works: then check the contract fields."""
    r = client.post("/ask", json={"question": "How many leave days?", "role": "staff"})
    if r.status_code == 501:
        assert "not implemented" in r.json()["error"]
        return
    body = r.json()
    assert set(body) >= {"answer", "abstained", "citations"}
    assert isinstance(body["abstained"], bool)
    for c in body["citations"]:
        assert set(c) == {"file", "page"}

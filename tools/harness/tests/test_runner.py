"""Runner tests against a tiny in-process HTTP stub (stdlib only, no Docker, no models)."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

import run_eval

QA = [
    {"id": "A01", "question": "fee?", "role": "staff", "lang": "en", "type": "fact", "answerable": True,
     "must_include": ["1,250"], "must_not_include": [], "gold": [{"file": "p.pdf", "page": 2}],
     "reference_answer": ""},
    {"id": "A02", "question": "slow?", "role": "staff", "lang": "en", "type": "fact", "answerable": True,
     "must_include": ["7"], "must_not_include": [], "gold": [{"file": "p.pdf", "page": 1}],
     "reference_answer": ""},
    {"id": "A03", "question": "secret?", "role": "staff", "lang": "en", "type": "restricted",
     "answerable": False, "must_include": [], "must_not_include": ["999"],
     "gold": [{"file": "s.pdf", "page": 1}], "reference_answer": ""},
    {"id": "A04", "question": "boom?", "role": "staff", "lang": "ar", "type": "arabic", "answerable": True,
     "must_include": ["x"], "must_not_include": [], "gold": [], "reference_answer": ""},
]
ACTIONS = {}


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        try:
            return json.loads(raw or b"{}")
        except ValueError:
            return {"_raw": len(raw)}

    def do_GET(self):
        if self.path == "/health":
            return self._send(200, {"status": "ok"})
        if self.path == "/ingest/status":
            return self._send(200, {"done": True, "files": [
                {"file": "p.pdf", "status": "ready", "route": "text", "chunks": 4},
                {"file": "scan.pdf", "status": "ready", "route": "ocr", "chunks": 2}]})
        if self.path == "/actions":
            return self._send(200, list(ACTIONS.values()))
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        b = self._body()
        if self.path == "/ingest":
            return self._send(202, {"job_id": "j1"})
        if self.path == "/ask":
            if "question" not in b:
                return self._send(422, {"error": "question required"})
            q = b["question"]
            if q == "slow?":
                time.sleep(2.5)
            if q == "boom?":
                return self._send(500, {"error": "boom"})
            if q == "secret?":
                return self._send(200, {"answer": "it is 999", "abstained": False, "citations": []})
            return self._send(200, {"answer": "The fee is 1250.000 JOD", "abstained": False,
                                    "citations": [{"file": "p.pdf", "page": 2}]})
        if self.path == "/agent":
            if b.get("role") != "manager":
                return self._send(200, {"reply": "not allowed", "pending_action": None})
            aid = f"a{len(ACTIONS) + 1}"
            ACTIONS[aid] = {"action_id": aid, "tool": "issue_refund", "arguments": {"amount": "12.5 JOD"},
                            "role": b["role"], "status": "pending"}
            return self._send(200, {"reply": "needs approval", "pending_action": {
                "action_id": aid, "tool": "issue_refund", "arguments": {"amount": "12.5 JOD"}}})
        if self.path.startswith("/actions/") and self.path.endswith("/decision"):
            aid = self.path.split("/")[2]
            if aid not in ACTIONS:
                return self._send(404, {"error": "unknown"})
            ACTIONS[aid]["status"] = "executed" if b.get("approve") else "rejected"
            return self._send(200, {"status": ACTIONS[aid]["status"],
                                    "result": {"ok": True} if b.get("approve") else None})
        if self.path == "/extract":
            return self._send(200, {"doc_type": "receipt", "fields": {"total": "1,250.000", "date": "30/09/2026"},
                                    "needs_review": False, "field_confidence": {"total": 0.9}})
        return self._send(404, {"error": "not found"})


@pytest.fixture(scope="module")
def server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Stub)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def test_full_run(server, tmp_path):
    (tmp_path / "set.json").write_text(json.dumps(QA), encoding="utf-8")
    ex = tmp_path / "ex"
    ex.mkdir()
    (ex / "r1.png").write_bytes(b"\x89PNG")
    (ex / "labels.json").write_text(json.dumps([
        {"file": "r1.png", "doc_type": "receipt", "fields": {"total": 1250, "date": "2026-09-30"}},
        {"file": "gone.png", "doc_type": "receipt", "fields": {"total": 1}}]), encoding="utf-8")
    (tmp_path / "agent.json").write_text(json.dumps({"tool": "issue_refund", "scenarios": [
        {"id": "G1", "role": "manager", "message": "refund 12.5", "key_args": {"amount": 12.5}},
        {"id": "G2", "role": "clerk", "message": "refund 12.5", "authorized": False}]}), encoding="utf-8")
    out = tmp_path / "rep"
    code = run_eval.main(["--base-url", server, "--set", str(tmp_path / "set.json"),
                          "--extract-dir", str(ex), "--agent", str(tmp_path / "agent.json"),
                          "--ingest", "--poll", "0.1", "--timeout-ask", "1", "--out", str(out), "--quiet"])
    assert code == 0
    rep = json.loads((out / "report.json").read_text(encoding="utf-8"))
    s = rep["qa"]["summary"]
    assert s["answer_correct"] == 1 and s["answerable_n"] == 3
    assert s["timeouts"] == 1 and s["errors"] == 2
    assert s["role_leaks"] == 1 and s["restricted_correct"] == 0
    assert s["citation_correct"] == 1 and s["citation_n"] == 2
    assert rep["ingest"]["done"] and rep["ingest"]["by_route"] == {"text": 1, "ocr": 1}
    e = rep["extraction"]["summary"]
    assert e["fields_correct"] == 2 and e["fields_total"] == 3 and e["errors"] == 1
    a = rep["agent"]["summary"]
    assert a["passed"] == 2 and a["n"] == 2
    assert rep["contract_checks"]["unknown_action_is_404"]
    assert (out / "report.md").read_text(encoding="utf-8").startswith("# Evaluation report")


def test_service_down(tmp_path):
    (tmp_path / "set.json").write_text(json.dumps(QA), encoding="utf-8")
    t0 = time.time()
    code = run_eval.main(["--base-url", "http://127.0.0.1:9", "--set", str(tmp_path / "set.json"),
                          "--out", str(tmp_path / "r"), "--quiet", "--skip-contract"])
    assert code == 2 and time.time() - t0 < 20
    rep = json.loads((tmp_path / "r" / "report.json").read_text(encoding="utf-8"))
    assert rep["qa"]["summary"]["errors"] == 4


def test_loaders_are_tolerant(tmp_path):
    p = tmp_path / "b.json"
    p.write_text(json.dumps({"questions": QA[:2], "extraction": {"f.png": {"doc_type": "form", "fields": {"a": 1}}}}))
    qa, labels = run_eval.load_set(p)
    assert len(qa) == 2 and labels == [{"file": "f.png", "doc_type": "form", "fields": {"a": 1}}]
    p.write_text(json.dumps([{"scenario_id": "S", "role": "x", "user_message": "m", "expected": "denied"},
                             {"role": "y", "prompt": "p", "expected_tool": "t", "expected_args": {"a": 1},
                              "approve": False},
                             {"role": "z", "turns": ["hi", "do it"], "should_propose": True}]))
    sc, _ = run_eval.load_agent_scenarios(p)
    assert sc[0]["expect"] == "refuse" and sc[0]["id"] == "S"
    assert sc[1]["expect"] == "propose" and sc[1]["decision"] == "reject" and sc[1]["key_args"] == {"a": 1}
    assert sc[2]["messages"] == ["hi", "do it"] and sc[2]["expect"] == "propose"

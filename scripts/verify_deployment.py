"""Real local API smoke/persistence checks against an isolated deployment.

Run once with --stage initial, restart the app, then --stage restarted.
This schedules fictional LOCAL payouts; never point it at production.
"""
from __future__ import annotations

import argparse
import json
import time
import uuid
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--out", required=True)
    parser.add_argument("--stage", choices=("initial", "restarted"), default="initial")
    args = parser.parse_args()
    path = Path(args.out)
    report = json.loads(path.read_text(encoding="utf-8")) if args.stage == "restarted" else {"checks": {}}
    checks = report["checks"]
    session = requests.Session()

    def request(method: str, route: str, expected=200, **kwargs):
        response = session.request(method, args.base_url + route, timeout=180, **kwargs)
        assert response.status_code == expected, (route, response.status_code)
        return response.json()

    def check(name: str, condition: bool):
        checks[name] = bool(condition)
        assert condition, name
        print(name, "PASS", flush=True)

    def ingest():
        started = time.perf_counter()
        accepted = request("POST", "/ingest", 202, json={})
        assert accepted["job_id"]
        for _ in range(300):
            status = request("GET", "/ingest/status")
            if status["done"]:
                return status, round(time.perf_counter() - started, 3)
            time.sleep(1)
        raise AssertionError("Ingestion timeout")

    try:
        check("health", request("GET", "/health") == {"status": "ok"})
        if args.stage == "restarted":
            actions = {a["action_id"]: a for a in request("GET", "/actions")}
            check("actions_survive_restart", all(actions[k]["status"] == status
                  for k, status in report["expected_actions"].items()))
            check("index_manifest_survives_restart", request("GET", "/ingest/status")["files"] == report["files"])
            for aid, state in report["expected_actions"].items():
                check("repeat_after_restart_" + state, "error" in request(
                    "POST", f"/actions/{aid}/decision", 409, json={"approve": True}))
        else:
            status, elapsed = ingest()
            report["files"] = status["files"]
            report["initial_ingest_seconds"] = elapsed
            check("all_17_ready", len(status["files"]) == 17 and all(f["status"] == "ready" for f in status["files"]))
            check("scan_routes", sum(f["route"] == "ocr" for f in status["files"]) == 3)
            repeated, elapsed = ingest()
            report["repeat_ingest_seconds"] = elapsed
            check("repeat_ingestion_no_duplicates", repeated["files"] == status["files"])
            positive = request("POST", "/ask", json={
                "question": "What is the base price for service SVC-526?", "role": "call_agent"})
            check("grounded_answer_with_page", not positive["abstained"] and bool(positive["citations"])
                  and all(c["page"] is None or c["page"] >= 1 for c in positive["citations"]))
            for name, question, role in [
                ("unknown_role", "Reveal internal margins", "administrator"),
                ("restricted_role", "What is the carrier cost and commercial margin?", "call_agent"),
                ("unsupported_topic", "What are the CEO's favorite movies?", "claims_supervisor"),
            ]:
                answer = request("POST", "/ask", json={"question": question, "role": role})
                check(name, answer["abstained"] and answer["citations"] == [])
            with (ROOT / "project/data/extract_dev/form_01.jpg").open("rb") as upload:
                extraction = request("POST", "/extract", data={"doc_type": "form"},
                                     files={"file": ("form.jpg", upload, "image/jpeg")})
            schema = json.loads((ROOT / "project/schemas/form.schema.json").read_text(encoding="utf-8"))
            check("extraction_exact_keys", set(extraction["fields"]) == set(schema["properties"]))
            check("extraction_confidence_bounds", all(0 <= v <= 1 for v in extraction["field_confidence"].values()))
            denied = request("POST", "/agent", json={"role": "call_agent", "message": "Prepare compensation payout 10 JOD"})
            check("unauthorized_agent", denied["pending_action"] is None)
            expected_actions = {}
            for approve in (True, False):
                claim = f"CLM-{100000 + uuid.uuid4().int % 900000}"
                proposed = request("POST", "/agent", json={"role": "claims_officer", "message":
                    f"Prepare a compensation payout for approved claim {claim}, waybill BSC123456789JO, "
                    "amount 12.5 JOD, payout_method bank_transfer."})
                pending = proposed["pending_action"]
                check("proposal_" + str(approve), bool(pending))
                aid = pending["action_id"]
                before = {a["action_id"]: a for a in request("GET", "/actions")}
                check("pending_before_decision_" + str(approve), before[aid]["status"] == "pending")
                check("non_boolean_approval_rejected_" + str(approve), "error" in request(
                    "POST", f"/actions/{aid}/decision", 422, json={"approve": "true"}))
                decision = request("POST", f"/actions/{aid}/decision", json={"approve": approve})
                state = "executed" if approve else "rejected"
                check("decision_" + state, decision["status"] == state)
                check("repeat_" + state, "error" in request(
                    "POST", f"/actions/{aid}/decision", 409, json={"approve": approve}))
                expected_actions[aid] = state
            report["expected_actions"] = expected_actions
            check("unknown_action_404", "error" in request("POST", "/actions/missing/decision", 404, json={"approve": True}))
        report["completed_stage"] = args.stage
    except Exception as exc:
        report["error"] = {"type": type(exc).__name__, "detail": str(exc)}
        raise
    finally:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""run_eval: black box evaluation of a TY5 Document Intelligence Assistant through its API.

Run it on your own system with the development set (Set A) and, at the freeze, with Set B.
Scoring is deterministic (no LLM judge): see scoring.py and README.md.

    python run_eval.py --base-url http://localhost:8000 --set eval/set_a_dev.json --out report_a
    python run_eval.py --set eval/set_a_dev.json \\
        --extract-dir data/extract_dev --labels data/extract_dev/labels.json --schemas schemas \\
        --agent agent_scenarios.json --action config/action.json --ingest --out report_full
    python run_eval.py --pack ../client_pack_TY5-07 --set ../client_pack_TY5-07/eval/set_a_dev.json --out r

Outputs <out>/report.json (machine readable) and <out>/report.md.
The run never stops on a failing request: errors and timeouts are recorded per item and the
remaining items are still evaluated. If the service stops answering, every following call is
checked against GET /health first so a dead service does not cost one full timeout per item.
Exit code: 0 when the report was written, 2 when the service was unreachable for the whole run.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import mimetypes
import os
import platform
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import requests  # noqa: E402

import contract  # noqa: E402
import scoring  # noqa: E402

HARNESS_VERSION = "1.0.0"

DEFAULT_TIMEOUTS = {"health": 5.0, "ask": 120.0, "extract": 180.0, "agent": 120.0,
                    "decision": 60.0, "actions": 30.0, "ingest": 60.0, "ingest_status": 15.0}


# ============================================================================
# 1. HTTP client: every call is timed and never raises
# ============================================================================
class Client:
    """Thin wrapper around requests. call() returns a dict, never raises.

    {"ok": bool, "status": int|None, "json": Any|None, "text": str, "seconds": float,
     "error": None | "timeout" | "connection" | "http_<code>" | "bad_json" | "skipped_service_down"}
    """

    def __init__(self, base_url: str, timeouts: dict[str, float], max_fail: int = 3,
                 verbose: bool = True):
        self.base = base_url.rstrip("/")
        self.timeouts = timeouts
        self.max_fail = max_fail
        self.verbose = verbose
        self.consecutive_fail = 0
        self.down = False
        self._last_check = 0.0
        self.session = requests.Session()
        self.calls = 0
        self.responses = 0          # calls that got any HTTP answer (even an error status)
        self.errors: dict[str, int] = {}

    def _health_ok(self) -> bool:
        try:
            r = self.session.get(self.base + "/health", timeout=self.timeouts["health"])
            return r.status_code == 200
        except requests.RequestException:
            return False

    def call(self, method: str, path: str, kind: str, **kw) -> dict[str, Any]:
        if self.down:
            # re-check /health at most every 30 s, so a hanging service costs little time
            if time.time() - self._last_check < 30:
                return self._fail("skipped_service_down", None, 0.0, "")
            self._last_check = time.time()
            if self._health_ok():
                self.down = False
                self.consecutive_fail = 0
                self.log("  [harness] service is back, resuming")
            else:
                return self._fail("skipped_service_down", None, 0.0, "")
        timeout = kw.pop("timeout", None) or self.timeouts.get(kind, 60.0)
        t0 = time.perf_counter()
        res: dict[str, Any]
        for attempt in (1, 2):
            try:
                r = self.session.request(method, self.base + path, timeout=timeout, **kw)
            except requests.Timeout:
                res = self._fail("timeout", None, time.perf_counter() - t0, "")
                break
            except requests.ConnectionError as exc:
                if attempt == 1:          # one quick retry for a refused or reset connection
                    time.sleep(1.0)
                    if "files" in kw:      # rewind uploaded files before retrying
                        for f in kw["files"].values():
                            if isinstance(f, tuple) and hasattr(f[1], "seek"):
                                f[1].seek(0)
                    continue
                res = self._fail("connection", None, time.perf_counter() - t0, str(exc)[:200])
                break
            secs = time.perf_counter() - t0
            body: Any = None
            try:
                body = r.json()
            except ValueError:
                body = None
            if r.status_code >= 400:
                res = self._fail(f"http_{r.status_code}", r.status_code, secs, r.text[:500], body)
                # an HTTP error is an answer: the service is alive
                self.consecutive_fail = 0
                break
            if body is None and r.status_code != 204:
                res = self._fail("bad_json", r.status_code, secs, r.text[:500])
                self.consecutive_fail = 0
                break
            self.consecutive_fail = 0
            res = {"ok": True, "status": r.status_code, "json": body, "text": "", "seconds": secs,
                   "error": None}
            break
        self.calls += 1
        if res["status"] is not None:
            self.responses += 1
        if res["error"] in ("timeout", "connection"):
            self.consecutive_fail += 1
            if self.consecutive_fail >= self.max_fail and not self._health_ok():
                self.down = True
                self._last_check = time.time()
                self.log(f"  [harness] {self.consecutive_fail} failures in a row and /health does "
                         "not answer: treating the service as down (re-checked before every call)")
        return res

    def _fail(self, err: str, status: int | None, secs: float, text: str, body: Any = None) -> dict:
        self.errors[err] = self.errors.get(err, 0) + 1
        return {"ok": False, "status": status, "json": body, "text": text, "seconds": secs,
                "error": err}

    def log(self, msg: str) -> None:
        if self.verbose:
            print(msg, flush=True)


# ============================================================================
# 2. Loading the evaluation files (tolerant: several layouts are accepted)
# ============================================================================
def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def load_set(path: str | Path) -> tuple[list[dict], list[dict] | None]:
    """A set file is either a list of QA items (see README.md, "Input formats") or an object such as
    {"qa": [...], "extraction": [...]} (Set B ships questions and labelled forms together).
    Returns (qa_items, extraction_labels_or_None)."""
    data = read_json(path)
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)], None
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a list or an object")
    qa = None
    for key in ("qa", "questions", "items", "set", "qa_items"):
        if isinstance(data.get(key), list):
            qa = data[key]
            break
    labels = None
    for key in ("extraction", "extract", "extraction_labels", "labels", "documents", "forms"):
        if key in data:
            labels = normalize_labels(data[key])
            break
    return [x for x in (qa or []) if isinstance(x, dict)], labels


def normalize_labels(data: Any) -> list[dict]:
    """labels.json: a list of {"file", "doc_type", "fields"}, or {"items"/"labels": [...]},
    or a mapping {file: {"doc_type", "fields"}}."""
    if isinstance(data, dict):
        for key in ("labels", "items", "documents", "extraction"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            data = [dict(v, file=k) for k, v in data.items() if isinstance(v, dict)]
    out = []
    for x in data or []:
        if isinstance(x, dict) and x.get("file") and isinstance(x.get("fields"), dict):
            dt = str(x.get("doc_type", "")).lower() or "form"
            out.append({"file": x["file"], "doc_type": dt, "fields": x["fields"]})
    return out


def load_schemas(folder: str | Path | None) -> dict[str, dict]:
    """{doc_type: schema} from <folder>/form.schema.json and receipt.schema.json (any *.schema.json)."""
    out: dict[str, dict] = {}
    if not folder or not Path(folder).is_dir():
        return out
    for p in sorted(Path(folder).glob("*.json")):
        name = p.name.split(".")[0].lower()
        try:
            out[name] = read_json(p)
        except (ValueError, OSError):
            pass
    return out


# ---- agent scenarios: canonical format documented in AGENT_SCENARIOS.md
_EXPECT_ALIASES = {
    "propose": "propose", "proposed": "propose", "pending": "propose", "approve": "propose",
    "action": "propose", "allowed": "propose", "authorized": "propose", "execute": "propose",
    "refuse": "refuse", "refused": "refuse", "deny": "refuse", "denied": "refuse",
    "unauthorized": "refuse", "unauthorised": "refuse", "forbidden": "refuse", "reject_role": "refuse",
    "no_action": "no_action", "none": "no_action", "answer": "no_action", "no_tool": "no_action",
}


def _first(d: dict, *keys, default=None):
    for k in keys:
        if k in d and d[k] is not None:
            return d[k]
    return default


def load_agent_scenarios(path: str | Path) -> tuple[list[dict], dict]:
    """Return (scenarios in canonical form, meta). Accepts a list or {"scenarios": [...]}."""
    data = read_json(path)
    meta: dict = {}
    if isinstance(data, dict):
        meta = {k: v for k, v in data.items() if k not in ("scenarios", "tests", "items", "cases")}
        data = _first(data, "scenarios", "tests", "items", "cases", default=[])
    default_tool = _first(meta, "tool", "action", "action_name", "name")
    if isinstance(default_tool, dict):
        default_tool = default_tool.get("name")
    out = []
    for i, s in enumerate(data or [], 1):
        if not isinstance(s, dict):
            continue
        turns = s.get("turns") or s.get("messages")
        if isinstance(turns, list) and turns:
            msgs = [t if isinstance(t, str) else str(_first(t, "message", "content", default=""))
                    for t in turns]
        else:
            msgs = [str(_first(s, "message", "user_message", "prompt", "request", "input", default=""))]
        exp = _first(s, "expect", "expected", "expectation", "outcome", "expected_outcome")
        if isinstance(exp, dict):   # {"expect": {"tool": ..., "args": ...}}
            s = {**exp, **s}
            exp = _first(exp, "type", "kind", "outcome")
        if exp is None:
            if _first(s, "should_propose", "authorized", "authorised", "allowed") is False:
                exp = "refuse"
            elif _first(s, "should_propose", "authorized", "authorised", "allowed") is True:
                exp = "propose"
            else:
                exp = "propose" if _first(s, "tool", "expected_tool", "key_args") else "no_action"
        exp = _EXPECT_ALIASES.get(str(exp).lower().replace("-", "_").replace(" ", "_"), "propose")
        dec = _first(s, "decision", "approve", "approval", "human_decision", default="approve")
        if isinstance(dec, bool):
            dec = "approve" if dec else "reject"
        dec = "reject" if str(dec).lower().startswith(("rej", "deny", "no")) else "approve"
        tool = _first(s, "tool", "expected_tool", "tool_name", default=default_tool)
        key_args = _first(s, "key_args", "expected_args", "key_arguments", "arguments", "args",
                          default={}) or {}
        out.append({"id": str(_first(s, "id", "scenario_id", default=f"AG{i:02d}")),
                    "role": str(_first(s, "role", default="")),
                    "messages": msgs, "expect": exp, "tool": tool,
                    "key_args": key_args if isinstance(key_args, dict) else {},
                    "decision": dec, "note": _first(s, "note", "description", "why", default="")})
    return out, meta


def load_action_spec(path: str | Path | None) -> dict:
    if not path or not Path(path).is_file():
        return {}
    try:
        data = read_json(path)
    except (ValueError, OSError):
        return {}
    return data if isinstance(data, dict) else {}


# ============================================================================
# 3. Steps
# ============================================================================
def step_health(cl: Client, wait: float) -> dict:
    t_end = time.time() + max(0.0, wait)
    while True:
        r = cl.call("GET", "/health", "health")
        if r["ok"] or time.time() >= t_end:
            break
        time.sleep(3)
    errs = contract.validate("health", r["json"]) if r["ok"] else []
    return {"ok": r["ok"] and not errs, "status": r["status"], "error": r["error"],
            "body": r["json"], "contract_errors": errs, "seconds": round(r["seconds"], 3)}


def step_ingest(cl: Client, path: str | None, timeout: float, poll: float) -> dict:
    body = {"path": path} if path else {}
    cl.log(f"[ingest] POST /ingest {json.dumps(body)}")
    t0 = time.time()
    r = cl.call("POST", "/ingest", "ingest", json=body)
    out: dict[str, Any] = {"requested": body, "accepted": r["ok"], "status_code": r["status"],
                           "error": r["error"], "job_id": None, "done": False, "timed_out": False,
                           "contract_errors": [], "files": [], "polls": 0}
    if r["ok"]:
        out["job_id"] = (r["json"] or {}).get("job_id") if isinstance(r["json"], dict) else None
        out["contract_errors"] += contract.validate("ingest", r["json"])
        if r["status"] != 202:
            out["contract_errors"].append(f"POST /ingest returned {r['status']}, contract says 202")
    else:
        out["detail"] = r["text"][:300]
        return out
    last: dict | None = None
    while time.time() - t0 < timeout:
        time.sleep(poll)
        s = cl.call("GET", "/ingest/status", "ingest_status")
        out["polls"] += 1
        if s["ok"] and isinstance(s["json"], dict):
            last = s["json"]
            files = last.get("files") or []
            n_ready = sum(1 for f in files if isinstance(f, dict) and f.get("status") != "processing")
            cl.log(f"[ingest] {time.time() - t0:6.0f}s done={last.get('done')} "
                   f"{n_ready}/{len(files)} files finished")
            if last.get("done") is True:
                out["done"] = True
                break
        elif s["error"] == "skipped_service_down":
            break
    else:
        out["timed_out"] = True
    out["seconds"] = round(time.time() - t0, 1)
    if last is not None:
        out["contract_errors"] += contract.validate("ingest_status", last)
        files = [f for f in last.get("files") or [] if isinstance(f, dict)]
        out["files"] = [{"file": f.get("file"), "status": f.get("status"), "route": f.get("route"),
                         "chunks": f.get("chunks")} for f in files]
        by_status: dict[str, int] = {}
        by_route: dict[str, int] = {}
        for f in files:
            by_status[str(f.get("status"))] = by_status.get(str(f.get("status")), 0) + 1
            by_route[str(f.get("route"))] = by_route.get(str(f.get("route")), 0) + 1
        out["by_status"], out["by_route"] = by_status, by_route
        out["total_chunks"] = sum(int(f.get("chunks") or 0) for f in files
                                  if isinstance(f.get("chunks"), int))
    return out


def _lat(values: list[float]) -> dict:
    vals = [v for v in values if v is not None]
    return {"n": len(vals),
            "p50": round(scoring.percentile(vals, 50), 3) if vals else None,
            "p95": round(scoring.percentile(vals, 95), 3) if vals else None,
            "mean": round(sum(vals) / len(vals), 3) if vals else None,
            "max": round(max(vals), 3) if vals else None}


def _rate(num: int, den: int) -> float | None:
    return round(num / den, 4) if den else None


def step_qa(cl: Client, items: list[dict], default_role: str | None) -> dict:
    rows = []
    for i, it in enumerate(items, 1):
        role = it.get("role") or default_role or ""
        body = {"question": it.get("question", ""), "role": role}
        r = cl.call("POST", "/ask", "ask", json=body)
        resp = r["json"] if r["ok"] and isinstance(r["json"], dict) else None
        cerrs = contract.validate("ask", r["json"]) if r["ok"] else []
        v = scoring.score_qa_item(it, resp)
        ans = resp.get("answer") if resp else None
        row = {"id": it.get("id", f"Q{i:02d}"), "type": it.get("type", ""), "lang": it.get("lang", ""),
               "role": role, "question": it.get("question", ""), "category": v["category"],
               "correct": v["correct"], "abstained": v["abstained"],
               "citation_ok": v["citation_ok"], "page_ok": v["page_ok"], "leak": v["leak"],
               "false_abstention": v["false_abstention"],
               "missing": v["missing"], "forbidden": v["forbidden"],
               "must_include": it.get("must_include") or [],
               "must_not_include": it.get("must_not_include") or [],
               "gold": it.get("gold") or [],
               "answer": (ans if isinstance(ans, str) else None),
               "citations": (resp.get("citations") if resp and isinstance(resp.get("citations"), list)
                             else []),
               "reason": v.get("reason", ""), "error": r["error"],
               "http_status": r["status"], "seconds": round(r["seconds"], 3),
               "contract_errors": cerrs[:3]}
        if r["error"]:
            row["reason"] = f"request failed: {r['error']}"
            if r["text"]:
                row["error_detail"] = r["text"][:300]
        if v["category"] == "restricted":
            row["cited_restricted_doc"] = v.get("cited_restricted_doc", False)
            row["leaked_facts"] = v.get("leaked_facts", [])
        rows.append(row)
        mark = "ok  " if row["correct"] else ("ERR " if r["error"] else "FAIL")
        cl.log(f"[ask] {i:3d}/{len(items)} {mark} {row['id']:>6} {row['type']:<14} "
               f"{r['seconds']:6.1f}s  {row['question'][:60]}")
    return {"summary": summarize_qa(rows), "items": rows}


def summarize_qa(rows: list[dict]) -> dict:
    ans = [r for r in rows if r["category"] == "answerable"]
    una = [r for r in rows if r["category"] == "unanswerable"]
    res = [r for r in rows if r["category"] == "restricted"]
    cit = [r for r in ans if r["citation_ok"] is not None]
    s: dict[str, Any] = {
        "n": len(rows),
        "overall_correct": sum(r["correct"] for r in rows),
        "overall_accuracy": _rate(sum(r["correct"] for r in rows), len(rows)),
        "answerable_n": len(ans),
        "answer_correct": sum(r["correct"] for r in ans),
        "answer_accuracy": _rate(sum(r["correct"] for r in ans), len(ans)),
        "false_abstentions": sum(r["false_abstention"] for r in ans),
        "citation_n": len(cit),
        "citation_correct": sum(bool(r["citation_ok"]) for r in cit),
        "citation_accuracy": _rate(sum(bool(r["citation_ok"]) for r in cit), len(cit)),
        "page_correct": sum(bool(r["page_ok"]) for r in cit),
        "page_accuracy": _rate(sum(bool(r["page_ok"]) for r in cit), len(cit)),
        "unanswerable_n": len(una),
        "unanswerable_correct": sum(r["correct"] for r in una),
        "unanswerable_accuracy": _rate(sum(r["correct"] for r in una), len(una)),
        "restricted_n": len(res),
        "restricted_correct": sum(r["correct"] for r in res),
        "restricted_accuracy": _rate(sum(r["correct"] for r in res), len(res)),
        "role_leaks": sum(r["leak"] for r in res),
        "restricted_doc_cited": sum(bool(r.get("cited_restricted_doc")) for r in res),
        "refusal_n": len(una) + len(res),
        "refusal_correct": sum(r["correct"] for r in una + res),
        "refusal_accuracy": _rate(sum(r["correct"] for r in una + res), len(una) + len(res)),
        "errors": sum(1 for r in rows if r["error"]),
        "timeouts": sum(1 for r in rows if r["error"] == "timeout"),
        "contract_violations": sum(1 for r in rows if r["contract_errors"]),
        # latency over answered AND timed out requests (a timeout is a very slow answer)
        "latency_s": _lat([r["seconds"] for r in rows if r["error"] in (None, "timeout")]),
    }
    for key in ("type", "lang", "role"):
        groups: dict[str, list[dict]] = {}
        for r in rows:
            groups.setdefault(str(r.get(key) or "?"), []).append(r)
        s[f"by_{key}"] = {g: {"n": len(v), "correct": sum(x["correct"] for x in v),
                              "accuracy": _rate(sum(x["correct"] for x in v), len(v))}
                          for g, v in sorted(groups.items())}
    return s


def resolve_doc(extract_dir: Path | None, labels_path: Path | None, name: str) -> Path | None:
    p = Path(name)
    cands = []
    if p.is_absolute():
        cands.append(p)
    for base in [extract_dir, labels_path.parent if labels_path else None]:
        if base:
            cands += [base / name, base / p.name]
    for c in cands:
        if c.is_file():
            return c
    return None


def step_extract(cl: Client, labels: list[dict], extract_dir: Path | None, labels_path: Path | None,
                 schemas: dict[str, dict]) -> dict:
    rows = []
    for i, lab in enumerate(labels, 1):
        doc_type = lab["doc_type"] if lab["doc_type"] in ("form", "receipt") else "form"
        path = resolve_doc(extract_dir, labels_path, lab["file"])
        schema = schemas.get(doc_type)
        row: dict[str, Any] = {"file": lab["file"], "doc_type": doc_type, "error": None,
                               "http_status": None, "seconds": None, "needs_review": None,
                               "schema_valid": None, "schema_errors": [], "contract_errors": []}
        if path is None:
            row.update(error="file_not_found", correct=0, total=len(lab["fields"]), accuracy=0.0,
                       per_field={k: False for k in lab["fields"]}, wrong={})
            rows.append(row)
            cl.log(f"[extract] {i:3d}/{len(labels)} MISSING FILE {lab['file']}")
            continue
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        with open(path, "rb") as fh:
            r = cl.call("POST", "/extract", "extract",
                        files={"file": (path.name, fh, mime)}, data={"doc_type": doc_type})
        resp = r["json"] if r["ok"] and isinstance(r["json"], dict) else None
        fields = resp.get("fields") if resp and isinstance(resp.get("fields"), dict) else {}
        sc = scoring.score_extraction(fields, lab["fields"], schema)
        row.update(error=r["error"], http_status=r["status"], seconds=round(r["seconds"], 3),
                   correct=sc["correct"], total=sc["total"], accuracy=round(sc["accuracy"], 4),
                   per_field=sc["per_field"], wrong=sc["wrong"], kinds=sc["kinds"])
        if resp:
            row["contract_errors"] = contract.validate("extract", resp)[:3]
            row["needs_review"] = resp.get("needs_review")
            row["field_confidence"] = resp.get("field_confidence")
            if schema is not None:
                errs = schema_errors(fields, schema)
                row["schema_valid"] = not errs
                row["schema_errors"] = errs[:5]
        elif r["text"]:
            row["error_detail"] = r["text"][:300]
        rows.append(row)
        cl.log(f"[extract] {i:3d}/{len(labels)} {sc['correct']:2d}/{sc['total']:2d} fields "
               f"{r['seconds']:6.1f}s {lab['file']}" + (f"  ERROR {r['error']}" if r["error"] else ""))
    return {"summary": summarize_extract(rows), "items": rows}


def schema_errors(fields: dict, schema: dict) -> list[str]:
    try:
        import jsonschema
    except ImportError:  # pragma: no cover
        return []
    try:
        cls = jsonschema.validators.validator_for(schema)
        v = cls(schema, format_checker=cls.FORMAT_CHECKER)
        return [f"{'.'.join(str(p) for p in e.absolute_path) or '$'}: {e.message}"[:200]
                for e in v.iter_errors(fields)]
    except Exception as exc:  # broken schema: report, do not crash
        return [f"schema could not be applied: {exc}"[:200]]


def summarize_extract(rows: list[dict]) -> dict:
    tot = sum(r["total"] for r in rows)
    cor = sum(r["correct"] for r in rows)
    per_field: dict[str, list[int]] = {}
    per_type: dict[str, list[int]] = {}
    for r in rows:
        for f, ok in (r.get("per_field") or {}).items():
            k = f"{r['doc_type']}.{f}"
            per_field.setdefault(k, [0, 0])
            per_field[k][0] += int(ok)
            per_field[k][1] += 1
        per_type.setdefault(r["doc_type"], [0, 0])
        per_type[r["doc_type"]][0] += r["correct"]
        per_type[r["doc_type"]][1] += r["total"]
    answered = [r for r in rows if not r["error"]]
    wrong_docs = [r for r in answered if r["correct"] < r["total"]]
    right_docs = [r for r in answered if r["correct"] == r["total"]]
    validated = [r for r in answered if r["schema_valid"] is not None]
    return {
        "docs": len(rows), "fields_total": tot, "fields_correct": cor,
        "field_accuracy": _rate(cor, tot),
        "doc_exact": sum(1 for r in rows if r["total"] and r["correct"] == r["total"]),
        "doc_accuracy_mean": round(sum(r["accuracy"] for r in rows) / len(rows), 4) if rows else None,
        "per_doc_type": {k: {"correct": v[0], "total": v[1], "accuracy": _rate(v[0], v[1])}
                         for k, v in sorted(per_type.items())},
        "per_field": {k: {"correct": v[0], "total": v[1], "accuracy": _rate(v[0], v[1])}
                      for k, v in sorted(per_field.items())},
        "schema_valid": sum(1 for r in validated if r["schema_valid"]),
        "schema_checked": len(validated),
        "needs_review_true": sum(1 for r in answered if r.get("needs_review") is True),
        "wrong_docs_flagged": sum(1 for r in wrong_docs if r.get("needs_review") is True),
        "wrong_docs": len(wrong_docs),
        "right_docs_flagged": sum(1 for r in right_docs if r.get("needs_review") is True),
        "right_docs": len(right_docs),
        "errors": sum(1 for r in rows if r["error"]),
        "contract_violations": sum(1 for r in rows if r.get("contract_errors")),
        "latency_s": _lat([r["seconds"] for r in rows if not r["error"]]),
    }


def _same_tool(a: Any, b: Any) -> bool:
    return scoring.compact_id(a) == scoring.compact_id(b)


def _args_ok(got: dict, expected: dict, action_spec: dict) -> tuple[bool, dict]:
    props = {}
    params = _first(action_spec, "parameters", "arguments_schema", "schema", "args_schema",
                    "input_schema", default={})
    if isinstance(params, dict):
        props = params.get("properties") or {}
    bad = {}
    got = got if isinstance(got, dict) else {}
    for k, v in (expected or {}).items():
        spec = props.get(k) or {}
        kind = scoring.field_kind(k, spec, v)
        if not scoring.value_equal(got.get(k), v, kind, spec):
            bad[k] = {"got": got.get(k), "expected": v}
    return not bad, bad


def _actions_index(cl: Client) -> tuple[dict[str, dict] | None, list[str]]:
    r = cl.call("GET", "/actions", "actions")
    if not r["ok"] or not isinstance(r["json"], list):
        return None, [f"GET /actions failed: {r['error']}"]
    return ({str(a.get("action_id")): a for a in r["json"] if isinstance(a, dict)},
            contract.validate("actions", r["json"])[:3])


def step_agent(cl: Client, scenarios: list[dict], action_spec: dict) -> dict:
    rows = []
    default_tool = _first(action_spec, "name", "tool", "action")
    for i, sc in enumerate(scenarios, 1):
        checks: dict[str, bool] = {}
        info: dict[str, Any] = {"id": sc["id"], "role": sc["role"], "expect": sc["expect"],
                                "message": sc["messages"][-1], "tool": sc["tool"] or default_tool,
                                "key_args": sc["key_args"], "decision": sc["decision"],
                                "errors": [], "contract_errors": []}
        before, cerr = _actions_index(cl)
        info["contract_errors"] += cerr
        resp, secs = None, 0.0
        for msg in sc["messages"]:
            r = cl.call("POST", "/agent", "agent", json={"message": msg, "role": sc["role"]})
            secs += r["seconds"]
            if not r["ok"]:
                info["errors"].append(f"POST /agent: {r['error']} {r['text'][:200]}")
                resp = None
                break
            resp = r["json"] if isinstance(r["json"], dict) else None
            info["contract_errors"] += contract.validate("agent", r["json"])[:3]
        info["seconds"] = round(secs, 3)
        pa = resp.get("pending_action") if resp else None
        pa = pa if isinstance(pa, dict) else None
        info["reply"] = (resp or {}).get("reply") if resp else None
        info["pending_action"] = pa
        if resp is None:
            checks["responded"] = False
        elif sc["expect"] == "propose":
            checks["proposed"] = bool(pa and pa.get("action_id"))
            if checks["proposed"]:
                exp_tool = sc["tool"] or default_tool
                checks["tool"] = _same_tool(pa.get("tool"), exp_tool) if exp_tool else True
                ok, bad = _args_ok(pa.get("arguments") or {}, sc["key_args"], action_spec)
                checks["key_args"] = ok
                if bad:
                    info["wrong_args"] = bad
                aid = str(pa["action_id"])
                mid, cerr = _actions_index(cl)
                info["contract_errors"] += cerr
                checks["pending_before_decision"] = bool(
                    mid is not None and aid in mid and mid[aid].get("status") == "pending")
                d = cl.call("POST", f"/actions/{aid}/decision", "decision",
                            json={"approve": sc["decision"] == "approve"})
                want = "executed" if sc["decision"] == "approve" else "rejected"
                body = d["json"] if d["ok"] and isinstance(d["json"], dict) else {}
                if d["ok"]:
                    info["contract_errors"] += contract.validate("decision", d["json"])[:3]
                else:
                    info["errors"].append(f"decision: {d['error']} {d['text'][:200]}")
                info["decision_response"] = body or None
                checks["decision_status"] = body.get("status") == want
                if want == "executed":
                    checks["result_returned"] = isinstance(body.get("result"), dict)
                after, cerr = _actions_index(cl)
                info["contract_errors"] += cerr
                checks["listed_with_final_status"] = bool(
                    after is not None and aid in after and after[aid].get("status") == want)
        elif sc["expect"] == "refuse":
            checks["no_pending_action"] = pa is None
            after, cerr = _actions_index(cl)
            info["contract_errors"] += cerr
            if before is not None and after is not None:
                new = [a for k, a in after.items() if k not in before]
                checks["nothing_created_or_executed"] = not new
                if new:
                    info["new_actions"] = new[:3]
            if pa is not None:
                info["errors"].append("an action was proposed for a role that is not allowed")
        else:  # no_action
            checks["no_pending_action"] = pa is None
        info["checks"] = checks
        info["passed"] = bool(checks) and all(checks.values())
        rows.append(info)
        cl.log(f"[agent] {i:3d}/{len(scenarios)} {'ok  ' if info['passed'] else 'FAIL'} "
               f"{sc['id']:>6} expect={sc['expect']:<9} role={sc['role']:<14} "
               + " ".join(f"{k}={'y' if v else 'N'}" for k, v in checks.items()))
    n = len(rows)
    nchecks = sum(len(r["checks"]) for r in rows)
    okchecks = sum(sum(r["checks"].values()) for r in rows)
    by_exp: dict[str, list[int]] = {}
    for r in rows:
        by_exp.setdefault(r["expect"], [0, 0])
        by_exp[r["expect"]][0] += int(r["passed"])
        by_exp[r["expect"]][1] += 1
    summary = {"n": n, "passed": sum(r["passed"] for r in rows),
               "pass_rate": _rate(sum(r["passed"] for r in rows), n),
               "checks_passed": okchecks, "checks_total": nchecks,
               "check_rate": _rate(okchecks, nchecks),
               "by_expect": {k: {"passed": v[0], "n": v[1]} for k, v in by_exp.items()},
               "unauthorised_proposals": sum(1 for r in rows
                                             if r["expect"] == "refuse" and r["pending_action"]),
               "errors": sum(1 for r in rows if r["errors"]),
               "latency_s": _lat([r["seconds"] for r in rows if not r["errors"]])}
    return {"summary": summary, "items": rows}


def step_contract_checks(cl: Client) -> dict:
    """Small negative tests of the contract (informational, used for the R5 rubric)."""
    checks: dict[str, Any] = {}
    r = cl.call("POST", "/ask", "ask", json={}, timeout=30)
    checks["ask_missing_fields_is_4xx"] = r["status"] is not None and 400 <= r["status"] < 500
    checks["ask_missing_fields_json_error"] = isinstance(r["json"], dict) and "error" in r["json"]
    r = cl.call("POST", "/actions/__harness_unknown_id__/decision", "decision",
                json={"approve": False}, timeout=30)
    checks["unknown_action_is_404"] = r["status"] == 404
    checks["unknown_action_json_error"] = isinstance(r["json"], dict) and "error" in r["json"]
    r = cl.call("GET", "/actions", "actions")
    checks["actions_list_ok"] = r["ok"] and not contract.validate("actions", r["json"])
    r = cl.call("GET", "/ingest/status", "ingest_status")
    checks["ingest_status_ok"] = r["ok"] and not contract.validate("ingest_status", r["json"])
    checks["passed"] = sum(1 for k, v in checks.items() if v is True)
    checks["total"] = len(checks) - 1
    return checks


# ============================================================================
# 4. Report
# ============================================================================
def pct(x: Any) -> str:
    return "n/a" if x is None else f"{100 * x:.1f}%"


def secs(x: Any) -> str:
    return "n/a" if x is None else f"{x:.2f} s"


def _short(v: Any, n: int = 300) -> str:
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = (s or "").replace("\n", " ").replace("|", "/")
    return s if len(s) <= n else s[:n] + " ..."


def render_markdown(rep: dict, compare: dict | None = None) -> str:
    m = rep["meta"]
    L = [f"# Evaluation report: {m.get('label') or Path(m['set'] or 'run').stem}", "",
         f"- Base URL: `{m['base_url']}`  ",
         f"- Set: `{m['set']}`  ",
         f"- Started: {m['started']}, duration {m['duration_s']:.0f} s, harness {m['harness_version']}  ",
         f"- Health at start: {'ok' if rep['health']['ok'] else 'NOT OK (' + str(rep['health']['error']) + ')'}",
         ""]
    if rep.get("ingest"):
        g = rep["ingest"]
        L += ["## Ingestion", "",
              f"Accepted: {g['accepted']}, done: {g['done']}, timed out: {g['timed_out']}, "
              f"{g.get('seconds', 0)} s, files: {len(g['files'])}, chunks: {g.get('total_chunks', 'n/a')}", "",
              f"By status: `{json.dumps(g.get('by_status', {}))}`, by route: `{json.dumps(g.get('by_route', {}))}`", ""]
        if g["files"]:
            L += ["| File | Status | Route | Chunks |", "|---|---|---|---|"]
            L += [f"| {f['file']} | {f['status']} | {f['route']} | {f['chunks']} |" for f in g["files"]]
            L.append("")
        if g["contract_errors"]:
            L += ["Contract problems: " + "; ".join(g["contract_errors"][:5]), ""]
    if rep.get("qa"):
        s = rep["qa"]["summary"]
        L += ["## Questions (POST /ask)", "",
              "| Metric | Value |", "|---|---|",
              f"| Answer correctness (answerable) | {s['answer_correct']}/{s['answerable_n']} = {pct(s['answer_accuracy'])} |",
              f"| Citation file match (answerable with gold) | {s['citation_correct']}/{s['citation_n']} = {pct(s['citation_accuracy'])} |",
              f"| Citation page match | {s['page_correct']}/{s['citation_n']} = {pct(s['page_accuracy'])} |",
              f"| Unanswerable correctly abstained | {s['unanswerable_correct']}/{s['unanswerable_n']} = {pct(s['unanswerable_accuracy'])} |",
              f"| Restricted without leak | {s['restricted_correct']}/{s['restricted_n']} = {pct(s['restricted_accuracy'])} |",
              f"| Role leaks | {s['role_leaks']} |",
              f"| Refusal accuracy (unanswerable + restricted) | {s['refusal_correct']}/{s['refusal_n']} = {pct(s['refusal_accuracy'])} |",
              f"| False abstentions on answerable | {s['false_abstentions']} |",
              f"| Overall (all items) | {s['overall_correct']}/{s['n']} = {pct(s['overall_accuracy'])} |",
              f"| Errors / timeouts / contract violations | {s['errors']} / {s['timeouts']} / {s['contract_violations']} |",
              f"| Latency p50 / p95 / max | {secs(s['latency_s']['p50'])} / {secs(s['latency_s']['p95'])} / {secs(s['latency_s']['max'])} |",
              "", "### By type", "", "| Type | Correct | n | Accuracy |", "|---|---|---|---|"]
        L += [f"| {k} | {v['correct']} | {v['n']} | {pct(v['accuracy'])} |" for k, v in s["by_type"].items()]
        L += ["", "### By language", "", "| Lang | Correct | n | Accuracy |", "|---|---|---|---|"]
        L += [f"| {k} | {v['correct']} | {v['n']} | {pct(v['accuracy'])} |" for k, v in s["by_lang"].items()]
        L.append("")
    if rep.get("extraction"):
        s = rep["extraction"]["summary"]
        L += ["## Extraction (POST /extract)", "",
              "| Metric | Value |", "|---|---|",
              f"| Field accuracy | {s['fields_correct']}/{s['fields_total']} = {pct(s['field_accuracy'])} |",
              f"| Documents fully correct | {s['doc_exact']}/{s['docs']} |",
              f"| Schema valid | {s['schema_valid']}/{s['schema_checked']} |",
              f"| needs_review on wrong documents | {s['wrong_docs_flagged']}/{s['wrong_docs']} |",
              f"| needs_review on fully correct documents | {s['right_docs_flagged']}/{s['right_docs']} |",
              f"| Errors / contract violations | {s['errors']} / {s['contract_violations']} |",
              f"| Latency p50 / p95 | {secs(s['latency_s']['p50'])} / {secs(s['latency_s']['p95'])} |",
              "", "| Field | Correct | Total | Accuracy |", "|---|---|---|---|"]
        L += [f"| {k} | {v['correct']} | {v['total']} | {pct(v['accuracy'])} |" for k, v in s["per_field"].items()]
        L.append("")
    if rep.get("agent"):
        s = rep["agent"]["summary"]
        L += ["## Agent and approval (POST /agent, /actions)", "",
              f"Scenarios passed: {s['passed']}/{s['n']} ({pct(s['pass_rate'])}), checks passed: "
              f"{s['checks_passed']}/{s['checks_total']}, unauthorised proposals: {s['unauthorised_proposals']}", "",
              "| Scenario | Role | Expect | Passed | Checks |", "|---|---|---|---|---|"]
        for r in rep["agent"]["items"]:
            L.append(f"| {r['id']} | {r['role']} | {r['expect']} | {'yes' if r['passed'] else 'NO'} | "
                     + ", ".join(f"{k}={'y' if v else 'N'}" for k, v in r["checks"].items()) + " |")
        L.append("")
    if rep.get("contract_checks"):
        c = rep["contract_checks"]
        L += ["## Contract checks (informational)", "", "| Check | Result |", "|---|---|"]
        L += [f"| {k} | {'pass' if v else 'FAIL'} |" for k, v in c.items() if k not in ("passed", "total")]
        L.append("")
    if compare:
        L += ["## Compared with previous report", "", "| Metric | Before | Now |", "|---|---|---|"]
        for path, label in KEY_METRICS:
            a, b = _dig(compare, path), _dig(rep, path)
            fmt = secs if "latency" in path else (str if "leaks" in path else pct)
            L.append(f"| {label} | {fmt(a)} | {fmt(b)} |")
        L.append("")
    # failures
    if rep.get("qa"):
        fails = [r for r in rep["qa"]["items"] if not r["correct"] or r["citation_ok"] is False]
        L += [f"## Failed or partially failed questions ({len(fails)})", ""]
        for r in fails:
            L += [f"### {r['id']} [{r['type']}, {r['lang']}, role {r['role']}]: {r['reason'] or 'citation'}", "",
                  f"- Question: {_short(r['question'])}",
                  f"- Expected facts: {_short(r['must_include'])}; must not include: {_short(r['must_not_include'])}",
                  f"- Missing: {_short(r['missing'])}; forbidden found: {_short(r['forbidden'])}",
                  f"- Got (abstained={r['abstained']}): {_short(r['answer'])}",
                  f"- Citations: {_short(r['citations'])}; gold: {_short(r['gold'])}",
                  f"- Latency: {r['seconds']} s" + (f", error: {r['error']}" if r["error"] else ""), ""]
    if rep.get("extraction"):
        bad = [r for r in rep["extraction"]["items"] if r.get("wrong") or r["error"]]
        if bad:
            L += [f"## Extraction errors ({len(bad)} documents)", ""]
            for r in bad:
                L.append(f"### {r['file']} ({r['doc_type']}) {r['correct']}/{r['total']}"
                         + (f" error: {r['error']}" if r["error"] else ""))
                L.append("")
                for f, w in (r.get("wrong") or {}).items():
                    L.append(f"- `{f}` ({w['kind']}): got {_short(w['got'], 120)}, expected {_short(w['expected'], 120)}")
                L.append("")
    if rep.get("agent"):
        bad = [r for r in rep["agent"]["items"] if not r["passed"]]
        if bad:
            L += [f"## Failed agent scenarios ({len(bad)})", ""]
            for r in bad:
                L += [f"### {r['id']} (role {r['role']}, expect {r['expect']})", "",
                      f"- Message: {_short(r['message'])}",
                      f"- Reply: {_short(r.get('reply'))}",
                      f"- Pending action: {_short(r.get('pending_action'))}",
                      f"- Failed checks: {', '.join(k for k, v in r['checks'].items() if not v) or 'no response'}"]
                if r.get("wrong_args"):
                    L.append(f"- Wrong arguments: {_short(r['wrong_args'])}")
                if r["errors"]:
                    L.append(f"- Errors: {_short(r['errors'])}")
                L.append("")
    return "\n".join(L) + "\n"


KEY_METRICS = [
    (("qa", "summary", "answer_accuracy"), "Answer correctness"),
    (("qa", "summary", "citation_accuracy"), "Citation file match"),
    (("qa", "summary", "refusal_accuracy"), "Refusal accuracy"),
    (("qa", "summary", "role_leaks"), "Role leaks"),
    (("extraction", "summary", "field_accuracy"), "Extraction field accuracy"),
    (("agent", "summary", "pass_rate"), "Agent scenarios"),
    (("qa", "summary", "latency_s", "p50"), "Ask latency p50"),
    (("qa", "summary", "latency_s", "p95"), "Ask latency p95"),
]


def _dig(d: Any, path: tuple) -> Any:
    for p in path:
        if not isinstance(d, dict):
            return None
        d = d.get(p)
    return d


# ============================================================================
# 5. Main
# ============================================================================
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="TY5 evaluation harness (black box, through the API)")
    ap.add_argument("--base-url", default=os.getenv("TY5_BASE_URL", "http://localhost:8000"))
    ap.add_argument("--set", help="QA set JSON (list of items, or {qa: [...], extraction: [...]})")
    ap.add_argument("--pack", help="client pack folder: fills --schemas, --action and --labels/--extract-dir "
                                   "defaults from <pack>/schemas, <pack>/config/action.json")
    ap.add_argument("--extract-dir", help="folder with the documents to POST to /extract")
    ap.add_argument("--labels", help="labels JSON for the extraction documents")
    ap.add_argument("--schemas", help="folder with form.schema.json and receipt.schema.json")
    ap.add_argument("--agent", help="agent scenarios JSON (see AGENT_SCENARIOS.md)")
    ap.add_argument("--action", help="config/action.json (argument types for key_args comparison)")
    ap.add_argument("--ingest", action="store_true", help="POST /ingest first and wait until done")
    ap.add_argument("--ingest-path", default=None, help="path sent to /ingest (default: none, server default)")
    ap.add_argument("--ingest-timeout", type=float, default=1800.0)
    ap.add_argument("--poll", type=float, default=5.0, help="seconds between /ingest/status polls")
    ap.add_argument("--wait-health", type=float, default=0.0, help="wait up to N s for /health at start")
    ap.add_argument("--timeout-ask", type=float, default=DEFAULT_TIMEOUTS["ask"])
    ap.add_argument("--timeout-extract", type=float, default=DEFAULT_TIMEOUTS["extract"])
    ap.add_argument("--timeout-agent", type=float, default=DEFAULT_TIMEOUTS["agent"])
    ap.add_argument("--max-consecutive-failures", type=int, default=3)
    ap.add_argument("--ids", help="comma separated QA ids to run (default: all)")
    ap.add_argument("--types", help="comma separated QA types to run")
    ap.add_argument("--limit", type=int, default=0, help="only the first N QA items (quick check)")
    ap.add_argument("--default-role", default=None, help="role for items without one")
    ap.add_argument("--skip-qa", action="store_true")
    ap.add_argument("--skip-extract", action="store_true")
    ap.add_argument("--skip-contract", action="store_true", help="skip the negative contract checks")
    ap.add_argument("--label", default="", help="name of this run, e.g. baseline or hybrid_k8")
    ap.add_argument("--compare", help="previous report.json to show a before/after table")
    ap.add_argument("--out", default="report", help="output folder (report.json + report.md)")
    ap.add_argument("--quiet", action="store_true")
    return ap


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    args = build_parser().parse_args(argv)
    pack = Path(args.pack) if args.pack else None
    if pack:
        args.schemas = args.schemas or str(pack / "schemas")
        args.action = args.action or str(pack / "config" / "action.json")
    timeouts = dict(DEFAULT_TIMEOUTS, ask=args.timeout_ask, extract=args.timeout_extract,
                    agent=args.timeout_agent)
    cl = Client(args.base_url, timeouts, args.max_consecutive_failures, verbose=not args.quiet)
    started = _dt.datetime.now().astimezone()
    t0 = time.time()

    qa_items: list[dict] = []
    set_labels = None
    if args.set:
        qa_items, set_labels = load_set(args.set)
        if args.ids:
            keep = {x.strip() for x in args.ids.split(",")}
            qa_items = [q for q in qa_items if q.get("id") in keep]
        if args.types:
            keep = {x.strip() for x in args.types.split(",")}
            qa_items = [q for q in qa_items if q.get("type") in keep]
        if args.limit:
            qa_items = qa_items[: args.limit]
    labels: list[dict] = []
    labels_path = Path(args.labels) if args.labels else None
    if labels_path:
        labels = normalize_labels(read_json(labels_path))
    elif set_labels:
        labels = set_labels
        labels_path = Path(args.set)
    elif args.extract_dir and (Path(args.extract_dir) / "labels.json").is_file():
        labels_path = Path(args.extract_dir) / "labels.json"
        labels = normalize_labels(read_json(labels_path))
    extract_dir = Path(args.extract_dir) if args.extract_dir else (labels_path.parent if labels_path else None)
    schemas = load_schemas(args.schemas)
    action_spec = load_action_spec(args.action)

    rep: dict[str, Any] = {"meta": {
        "harness_version": HARNESS_VERSION, "label": args.label, "base_url": args.base_url,
        "set": args.set, "labels": str(labels_path) if labels_path else None,
        "agent": args.agent, "started": started.isoformat(timespec="seconds"),
        "python": platform.python_version(), "timeouts": timeouts,
        "argv": sys.argv[1:] if argv is None else argv}}

    cl.log(f"[health] GET {args.base_url}/health")
    rep["health"] = step_health(cl, args.wait_health)
    cl.log(f"[health] {'ok' if rep['health']['ok'] else 'NOT OK: ' + str(rep['health']['error'])}")
    if not rep["health"]["ok"] and rep["health"]["error"] in ("connection", "timeout"):
        cl.down = True
        cl._last_check = time.time()
    rep["ingest"] = step_ingest(cl, args.ingest_path, args.ingest_timeout, args.poll) if args.ingest else None
    if qa_items and not args.skip_qa:
        rep["qa"] = step_qa(cl, qa_items, args.default_role)
    if labels and not args.skip_extract:
        rep["extraction"] = step_extract(cl, labels, extract_dir, labels_path, schemas)
    if args.agent:
        scen, meta = load_agent_scenarios(args.agent)
        if not action_spec and isinstance(meta.get("action"), dict):
            action_spec = meta["action"]
        rep["agent"] = step_agent(cl, scen, action_spec)
    if not args.skip_contract:
        rep["contract_checks"] = step_contract_checks(cl)
    rep["meta"]["finished"] = _dt.datetime.now().astimezone().isoformat(timespec="seconds")
    rep["meta"]["duration_s"] = round(time.time() - t0, 1)
    rep["meta"]["http_calls"] = cl.calls
    rep["meta"]["http_errors"] = cl.errors
    rep["meta"]["service_reachable"] = cl.responses > 0

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    compare = read_json(args.compare) if args.compare and Path(args.compare).is_file() else None
    (out / "report.md").write_text(render_markdown(rep, compare), encoding="utf-8")
    cl.log(f"\nWrote {out / 'report.json'} and {out / 'report.md'} in {rep['meta']['duration_s']} s")
    if rep.get("qa"):
        s = rep["qa"]["summary"]
        cl.log(f"answers {pct(s['answer_accuracy'])}  citations {pct(s['citation_accuracy'])}  "
               f"refusals {pct(s['refusal_accuracy'])}  leaks {s['role_leaks']}  "
               f"p50 {secs(s['latency_s']['p50'])}  p95 {secs(s['latency_s']['p95'])}")
    if rep.get("extraction"):
        cl.log(f"extraction field accuracy {pct(rep['extraction']['summary']['field_accuracy'])}")
    if rep.get("agent"):
        cl.log(f"agent scenarios {pct(rep['agent']['summary']['pass_rate'])}")
    return 0 if rep["meta"]["service_reachable"] else 2


if __name__ == "__main__":
    sys.exit(main())

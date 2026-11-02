"""contract: JSON Schemas of the API responses (docs/API_CONTRACT.md) and a small validator.

The same shapes are written in docs/openapi.yaml and docs/API_CONTRACT.md. run_eval.py validates every
response against these schemas and reports the number of contract violations; a violation
does not stop the scoring (the scorer reads what it can), but it is listed in the report.
"""
from __future__ import annotations

from typing import Any

try:
    import jsonschema
except Exception:  # pragma: no cover
    jsonschema = None

HEALTH = {
    "type": "object", "required": ["status"],
    "properties": {"status": {"const": "ok"}},
}
INGEST_ACCEPTED = {
    "type": "object", "required": ["job_id"],
    "properties": {"job_id": {"type": "string", "minLength": 1}},
}
INGEST_STATUS = {
    "type": "object", "required": ["done", "files"],
    "properties": {
        "done": {"type": "boolean"},
        "files": {"type": "array", "items": {
            "type": "object", "required": ["file", "status", "route", "chunks"],
            "properties": {
                "file": {"type": "string"},
                "status": {"enum": ["processing", "ready", "failed", "no_text"]},
                "route": {"enum": ["text", "ocr", "vlm", "other"]},
                "chunks": {"type": "integer", "minimum": 0},
            }}},
    },
}
CITATION = {
    "type": "object", "required": ["file", "page"],
    "properties": {"file": {"type": "string"}, "page": {"type": ["integer", "null"]}},
}
ASK = {
    "type": "object", "required": ["answer", "abstained", "citations"],
    "properties": {
        "answer": {"type": "string"},
        "abstained": {"type": "boolean"},
        "citations": {"type": "array", "items": CITATION},
    },
}
EXTRACT = {
    "type": "object", "required": ["doc_type", "fields", "needs_review", "field_confidence"],
    "properties": {
        "doc_type": {"enum": ["form", "receipt"]},
        "fields": {"type": "object"},
        "needs_review": {"type": "boolean"},
        "field_confidence": {"type": "object",
                             "additionalProperties": {"type": "number", "minimum": 0, "maximum": 1}},
    },
}
PENDING_ACTION = {
    "type": "object", "required": ["action_id", "tool", "arguments"],
    "properties": {"action_id": {"type": "string", "minLength": 1}, "tool": {"type": "string"},
                   "arguments": {"type": "object"}},
}
AGENT = {
    "type": "object", "required": ["reply", "pending_action"],
    "properties": {"reply": {"type": "string"},
                   "pending_action": {"oneOf": [{"type": "null"}, PENDING_ACTION]}},
}
DECISION = {
    "type": "object", "required": ["status", "result"],
    "properties": {"status": {"enum": ["executed", "rejected"]},
                   "result": {"type": ["object", "null"]}},
}
ACTIONS = {
    "type": "array", "items": {
        "type": "object", "required": ["action_id", "tool", "arguments", "role", "status"],
        "properties": {"action_id": {"type": "string"}, "tool": {"type": "string"},
                       "arguments": {"type": "object"}, "role": {"type": "string"},
                       "status": {"enum": ["pending", "executed", "rejected"]}}},
}
ERROR = {"type": "object", "required": ["error"]}

SCHEMAS = {"health": HEALTH, "ingest": INGEST_ACCEPTED, "ingest_status": INGEST_STATUS,
           "ask": ASK, "extract": EXTRACT, "agent": AGENT, "decision": DECISION,
           "actions": ACTIONS, "error": ERROR}


def _type_ok(value: Any, t: str) -> bool:
    return {"object": isinstance(value, dict), "array": isinstance(value, list),
            "string": isinstance(value, str), "boolean": isinstance(value, bool),
            "integer": isinstance(value, int) and not isinstance(value, bool),
            "number": isinstance(value, (int, float)) and not isinstance(value, bool),
            "null": value is None}.get(t, True)


def _mini_validate(value: Any, schema: dict, path: str = "$") -> list[str]:
    """Fallback validator (subset of JSON Schema) when the jsonschema package is missing."""
    errs: list[str] = []
    if "const" in schema and value != schema["const"]:
        errs.append(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: {value!r} not in {schema['enum']}")
    t = schema.get("type")
    if t:
        ts = t if isinstance(t, list) else [t]
        if not any(_type_ok(value, x) for x in ts):
            errs.append(f"{path}: expected type {t}")
            return errs
    if "oneOf" in schema:
        if not any(not _mini_validate(value, s, path) for s in schema["oneOf"]):
            errs.append(f"{path}: matches none of the allowed shapes")
    if isinstance(value, dict):
        for r in schema.get("required", []):
            if r not in value:
                errs.append(f"{path}: missing '{r}'")
        for k, sub in (schema.get("properties") or {}).items():
            if k in value:
                errs.extend(_mini_validate(value[k], sub, f"{path}.{k}"))
    if isinstance(value, list) and "items" in schema:
        for i, v in enumerate(value[:50]):
            errs.extend(_mini_validate(v, schema["items"], f"{path}[{i}]"))
    return errs


def validate(kind: str, value: Any) -> list[str]:
    """Return a list of human readable contract violations (empty list = valid)."""
    schema = SCHEMAS[kind]
    if jsonschema is None:
        return _mini_validate(value, schema)
    v = jsonschema.Draft202012Validator(schema)
    return [f"$.{'.'.join(str(p) for p in e.absolute_path)}: {e.message}"[:200]
            for e in v.iter_errors(value)][:10]

"""Validated client configuration and safe, public service errors."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Any

from jsonschema import Draft202012Validator

from app.config import Settings


class ServiceError(Exception):
    def __init__(self, message: str, status: int = 503):
        super().__init__(message)
        self.status = status


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


@dataclass(frozen=True)
class ClientConfig:
    roles: dict
    documents: dict
    action: dict
    schemas: dict

    @classmethod
    def load(cls, settings: Settings) -> ClientConfig:
        roles = read_json(settings.config_dir / "roles.json")
        documents = read_json(settings.config_dir / "documents.json")
        action = read_json(settings.config_dir / "action.json")
        schemas = {kind: read_json(settings.schemas_dir / f"{kind}.schema.json")
                   for kind in ("form", "receipt")}
        categories = set(roles["categories"])
        for role in roles["roles"].values():
            if not set(role["allowed_categories"]) <= categories:
                raise ValueError("Unknown role category")
        for filename, meta in documents.items():
            path = PurePosixPath(filename)
            if path.is_absolute() or ".." in path.parts or "\\" in filename:
                raise ValueError("Document paths must be relative")
            if meta["category"] not in categories or meta["lang"] not in {"ar", "en"}:
                raise ValueError("Invalid document metadata")
            date.fromisoformat(meta["effective_date"])
            for relation in ("supersedes", "amends"):
                targets = meta.get(relation) or []
                if not isinstance(targets, list) or any(t not in documents or t == filename for t in targets):
                    raise ValueError("Invalid document relationship")
        if action["name"] != "create_compensation_payout" or action["approval_required"] is not True:
            raise ValueError("Unsafe action configuration")
        if not set(action["roles_allowed"]) <= roles["roles"].keys():
            raise ValueError("Unknown action role")
        for schema in [*schemas.values(), action["parameters"]]:
            Draft202012Validator.check_schema(schema)
        return cls(roles["roles"], documents, action, schemas)

    def categories_for(self, role: str) -> list[str]:
        return self.roles.get(role, {}).get("allowed_categories", [])

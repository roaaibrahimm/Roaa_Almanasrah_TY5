"""Request and response models of the API contract (docs/API_CONTRACT.md).

These shapes are FIXED: the evaluation harness depends on them. Do not rename fields.
FastAPI validates requests with these models and documents them at http://localhost:8000/docs.
"""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class IngestRequest(BaseModel):
    path: str | None = Field(default=None, description="directory to ingest; default DATA_DIR")


class IngestAccepted(BaseModel):
    job_id: str


class IngestFile(BaseModel):
    file: str = Field(description="path relative to the data directory, forward slashes")
    status: Literal["processing", "ready", "failed", "no_text"]
    route: Literal["text", "ocr", "vlm", "other"]
    chunks: int = 0


class IngestStatus(BaseModel):
    done: bool
    files: list[IngestFile]


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    role: str = Field(min_length=1, description="a key of config/roles.json")


class Citation(BaseModel):
    file: str
    page: int | None = Field(description="1 based page; null for DOCX, MD, HTML, TXT and images")
    quote: str = Field(default="", max_length=300, description="Literal passage from the matching stored source chunk")


class AskResponse(BaseModel):
    answer: str
    abstained: bool
    citations: list[Citation]


class ExtractResponse(BaseModel):
    doc_type: Literal["form", "receipt"]
    fields: dict[str, Any]
    needs_review: bool
    field_confidence: dict[str, float]


class AgentRequest(BaseModel):
    message: str = Field(min_length=1)
    role: str = Field(min_length=1)


class PendingAction(BaseModel):
    action_id: str
    tool: str
    arguments: dict[str, Any]


class AgentResponse(BaseModel):
    reply: str
    pending_action: PendingAction | None


class DecisionRequest(BaseModel):
    approve: bool = Field(strict=True)


class DecisionResponse(BaseModel):
    status: Literal["executed", "rejected"]
    result: dict[str, Any] | None


class ActionRecord(BaseModel):
    action_id: str
    tool: str
    arguments: dict[str, Any]
    role: str
    status: Literal["pending", "executed", "rejected"]

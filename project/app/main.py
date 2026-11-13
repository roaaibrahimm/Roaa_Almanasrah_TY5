"""TY5 API: the web service around your assistant. Every endpoint of the contract is here.

Run locally (from project/):   uvicorn app.main:app --port 8000          (docs: /docs)
Run in Docker (from project/): docker compose up --build -d

The endpoints below return 501 Not Implemented until you replace each TODO with your code.
Keep this file thin: put the real work in your own modules (ingestion, retrieval, generation,
extraction, agent, storage) and call them from here. The response models in app/models.py are
the fixed contract; the error handlers below already turn every error into {"error": ...}.
"""
from __future__ import annotations

import time
import uuid
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException   # also catches fastapi.HTTPException (a subclass)

from app.config import settings, summary
from app.logging_setup import get_logger, setup_logging
from app.core import ClientConfig, ServiceError
from app.infrastructure.metrics import Metrics
from app.infrastructure.ollama import Ollama
from app.infrastructure.store import Store
from app.ingestion.pipeline import Ingestion
from app.rag.retrieval import Retriever
from app.rag.answering import Answerer
from app.agent.actions import Agent, ActionStore
from app.extraction.pipeline import Extractor
from starlette.concurrency import run_in_threadpool
from app.models import (ActionRecord, AgentRequest, AgentResponse, AskRequest, AskResponse,
                        DecisionRequest, DecisionResponse, ExtractResponse, Health, IngestAccepted,
                        IngestRequest, IngestStatus)

setup_logging(settings.log_level)
log = get_logger("app")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    log.info("starting: %s", summary())
    settings.state_dir.mkdir(parents=True, exist_ok=True)
    _app.state.config = ClientConfig.load(settings)
    _app.state.ollama = Ollama(settings)
    _app.state.metrics = Metrics()
    _app.state.store = Store(settings)
    _app.state.ingestion = Ingestion(settings, _app.state.config, _app.state.store, _app.state.ollama)
    _app.state.answerer = Answerer(Retriever(settings, _app.state.config, _app.state.store, _app.state.ollama))
    _app.state.agent = Agent(_app.state.config, _app.state.ollama, ActionStore(settings.state_dir))
    _app.state.extractor = Extractor(settings, _app.state.config, _app.state.ollama)
    yield
    _app.state.ingestion.close()
    _app.state.store.close()
    log.info("stopping")


app = FastAPI(title="TY5 Document Intelligence Assistant", version="0.1.0",
              description="Contract: docs/API_CONTRACT.md", lifespan=lifespan)


class NotImplementedYet(Exception):
    """Raised by endpoints you have not built yet (answered as 501)."""

    def __init__(self, what: str):
        super().__init__(what)
        self.what = what


# ---------------------------------------------------------------- errors: always JSON
@app.exception_handler(NotImplementedYet)
async def _not_implemented(_req: Request, exc: NotImplementedYet) -> JSONResponse:
    return JSONResponse({"error": f"not implemented yet: {exc.what}"}, status_code=501)


@app.exception_handler(HTTPException)
async def _http_error(_req: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse({"error": str(exc.detail)}, status_code=exc.status_code)


@app.exception_handler(ServiceError)
async def _service_error(_req: Request, exc: ServiceError) -> JSONResponse:
    return JSONResponse({"error": str(exc)}, status_code=exc.status)


@app.exception_handler(RequestValidationError)
async def _validation_error(_req: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse({"error": "invalid request"}, status_code=422)


@app.exception_handler(Exception)
async def _unexpected(req: Request, exc: Exception) -> JSONResponse:
    log.error("unhandled error: %s", type(exc).__name__)
    return JSONResponse({"error": f"internal error: {type(exc).__name__}"}, status_code=500)


# ---------------------------------------------------------------- request log
@app.middleware("http")
async def _access_log(request: Request, call_next):
    rid = uuid.uuid4().hex[:8]
    t0 = time.perf_counter()
    response = await call_next(request)
    endpoint = request.scope.get("route")
    path = getattr(endpoint, "path", "unmatched")
    if hasattr(request.app.state, "metrics"):
        request.app.state.metrics.record(path, response.status_code, time.perf_counter() - t0)
    log.info("%s %s %s -> %d in %.0f ms", rid, request.method, path,
             response.status_code, (time.perf_counter() - t0) * 1000)
    return response


# ---------------------------------------------------------------- endpoints
@app.get("/health", response_model=Health)
def health() -> Health:
    """Liveness only. Do not call the models here."""
    return Health()


@app.post("/ingest", status_code=202, response_model=IngestAccepted)
def ingest(body: IngestRequest | None = None) -> IngestAccepted:
    # TODO R1: start ingestion of (body.path or settings.data_dir) in a BACKGROUND thread or task
    #          and return a job id at once. Route every file (text layer vs scan), extract,
    #          chunk, embed, index with metadata (file, page, category, lang, effective date ...).
    #          Re-ingesting must not duplicate chunks.
    directory = Path(body.path) if body and body.path else settings.data_dir
    return IngestAccepted(job_id=app.state.ingestion.start(directory))


@app.get("/ingest/status", response_model=IngestStatus)
def ingest_status() -> IngestStatus:
    # TODO R1: one entry per file: status processing|ready|failed|no_text,
    #          route text|ocr|vlm|other, number of chunks. done=true when nothing is processing.
    return IngestStatus(**app.state.ingestion.status())


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    # TODO R2: answer req.question for req.role with citations (file + page).
    #          Only documents this role may see; prefer the newest valid document;
    #          abstain (abstained=true) when the documents do not contain the answer.
    return app.state.answerer.ask(req.question, req.role)


@app.post("/extract", response_model=ExtractResponse)
async def extract(file: UploadFile = File(...), doc_type: str = Form(...)) -> ExtractResponse:
    # TODO R3: read the uploaded form or receipt (png, jpg, pdf), extract the fields of
    #          schemas/<doc_type>.schema.json, validate them, set needs_review and
    #          field_confidence. Reject an unknown doc_type with 422.
    try:
        content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
        return await run_in_threadpool(app.state.extractor.extract, content, file.filename or "", doc_type)
    finally:
        await file.close()


@app.post("/agent", response_model=AgentResponse)
def agent(req: AgentRequest) -> AgentResponse:
    # TODO R4: let the LLM decide (tool calling) whether the message needs the action in
    #          config/action.json. If the role may request it, store a PENDING action and return
    #          it; never execute here. Roles without permission get pending_action=null.
    return app.state.agent.propose(req.message, req.role)


@app.post("/actions/{action_id}/decision", response_model=DecisionResponse)
def decide(action_id: str, req: DecisionRequest) -> DecisionResponse:
    # TODO R4: 404 for an unknown id, 409 if it is not pending; execute only when approve=true.
    return app.state.agent.decide(action_id, req.approve)


@app.get("/actions", response_model=list[ActionRecord])
def list_actions() -> list[ActionRecord]:
    # TODO R4: every proposed action with its role and status.
    return app.state.agent.store.list()


if __name__ == "__main__":
    import os

    import uvicorn
    uvicorn.run(app, host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "8000")))

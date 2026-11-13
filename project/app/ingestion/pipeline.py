"""One background writer, explicit per-file outcomes, safe repeat ingestion."""
from __future__ import annotations

import hashlib
import json
import logging
import time
import uuid
from collections import Counter
from pathlib import Path
from threading import Lock, Thread

from app.config import Settings
from app.core import ClientConfig, ServiceError
from app.infrastructure.ollama import Ollama
from app.infrastructure.store import Store
from app.ingestion.chunking import chunk_pages
from app.ingestion.loaders import load
from app.ingestion.ocr import OCR

log = logging.getLogger(__name__)


class Ingestion:
    def __init__(self, settings: Settings, config: ClientConfig, store: Store, ollama: Ollama):
        self.settings, self.config, self.store, self.ollama = settings, config, store, ollama
        self.ocr = OCR(settings)
        self._lock = Lock()
        self._thread: Thread | None = None
        # Interrupted jobs fail explicitly; their fingerprints were invalidated by Store.
        for row in store.files():
            if row["status"] == "processing":
                self.store.file_state(row["file"], {**row, "status": "failed"})

    def start(self, directory: Path) -> str:
        directory = directory.resolve()
        if not directory.is_dir():
            raise ServiceError("Ingestion directory does not exist", 422)
        if not self._lock.acquire(blocking=False):
            raise ServiceError("An ingestion job is already running", 409)
        job_id = uuid.uuid4().hex
        self._thread = Thread(target=self._run, args=(directory,), name="ingestion", daemon=True)
        self._thread.start()
        return job_id

    def _run(self, directory: Path) -> None:
        try:
            paths = sorted(p for p in directory.rglob("*") if p.is_file() and not p.name.startswith("."))
            present = {p.relative_to(directory).as_posix() for p in paths}
            for row in self.store.files():
                if row["file"] not in present:
                    self.store.replace(row["file"], [], [])
                    with self.store.db() as db:
                        db.execute("DELETE FROM files WHERE namespace=? AND file=?", (self.store.namespace, row["file"]))
            for path in paths:
                self.process(path, path.relative_to(directory).as_posix())
        finally:
            self._lock.release()

    def process(self, path: Path, file: str) -> None:
        started = time.perf_counter()
        state = {"file": file, "status": "processing", "route": "other", "chunks": 0}
        try:
            meta = self.config.documents.get(file)
            if meta is None:
                raise ValueError("Document has no permission metadata")
            fingerprint = hashlib.sha256(path.read_bytes() + json.dumps(meta, sort_keys=True).encode() +
                f"{self.settings.ocr_langs}:{self.settings.ocr_dpi}:{self.settings.ocr_psm}:{self.settings.ocr_preprocess}:v3-tables".encode()).hexdigest()
            if self.store.fingerprint(file) == fingerprint:
                return
            self.store.file_state(file, state)
            pages = load(path, self.settings, self.ocr)
            state["route"] = Counter(p.route for p in pages).most_common(1)[0][0] if pages else "other"
            chunks = chunk_pages(file, pages, meta, self.settings)
            vectors = []
            for start in range(0, len(chunks), 8):
                batch = chunks[start:start + 8]
                vectors.extend(self.ollama.embed([c["text"] for c in batch]))
            self.store.replace(file, chunks, vectors)
            state.update(status="ready" if chunks else "no_text", chunks=len(chunks))
            self.store.file_state(file, state, fingerprint)
        except Exception as exc:
            # Clear previously indexed text on any failure: stale data must not answer questions.
            try:
                self.store.replace(file, [], [])
            except ServiceError:
                pass
            state.update(status="failed", chunks=0)
            self.store.file_state(file, state)
            log.error("ingestion failed type=%s", type(exc).__name__)
        finally:
            log.info("ingestion outcome=%s route=%s chunks=%d seconds=%.3f",
                     state["status"], state["route"], state["chunks"], time.perf_counter() - started)

    def status(self) -> dict:
        rows = self.store.files()
        return {"done": not self._lock.locked(), "files": rows}

    def close(self) -> None:
        if self._thread:
            self._thread.join()

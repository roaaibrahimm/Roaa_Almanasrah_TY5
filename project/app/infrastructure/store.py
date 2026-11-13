"""SQLite manifest plus Qdrant vectors, with role filters on both stores."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from threading import RLock

from qdrant_client import QdrantClient, models

from app.config import Settings
from app.core import ServiceError


class Store:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.path = settings.state_dir / "index.sqlite"
        self.lock = RLock()
        self._vector: QdrantClient | None = None
        signature = f"{settings.embed_model}:{settings.chunk_strategy}:{settings.chunk_size}:{settings.chunk_overlap}"
        self.namespace = hashlib.sha256(signature.encode()).hexdigest()[:12]
        self.collection = settings.collection + "_" + self.namespace
        with self.db() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS chunks(
                    namespace TEXT, id TEXT, file TEXT, category TEXT, payload TEXT,
                    PRIMARY KEY(namespace,id));
                CREATE TABLE IF NOT EXISTS files(
                    namespace TEXT, file TEXT, fingerprint TEXT, payload TEXT,
                    PRIMARY KEY(namespace,file));
            """)
            db.execute("UPDATE files SET fingerprint='' WHERE namespace=? AND json_extract(payload,'$.status')='processing'",
                       (self.namespace,))

    @contextmanager
    def db(self):
        with self.lock:
            db = sqlite3.connect(self.path, timeout=20)
            try:
                db.execute("PRAGMA journal_mode=WAL")
                with db:
                    yield db
            finally:
                db.close()

    @property
    def vector(self) -> QdrantClient:
        if self._vector is None:
            target = self.settings.qdrant_url
            if target.startswith(("http://", "https://")):
                self._vector = QdrantClient(url=target, timeout=10)
            elif target == ":memory:":
                self._vector = QdrantClient(location=target)
            else:
                path = Path(target)
                if not path.is_absolute():
                    path = self.settings.state_dir / path
                self._vector = QdrantClient(path=str(path))
        return self._vector

    def file_state(self, file: str, payload: dict, fingerprint: str = "") -> None:
        with self.db() as db:
            db.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?)",
                       (self.namespace, file, fingerprint, json.dumps(payload)))

    def files(self) -> list[dict]:
        with self.db() as db:
            return [json.loads(row[0]) for row in db.execute(
                "SELECT payload FROM files WHERE namespace=? ORDER BY file", (self.namespace,))]

    def fingerprint(self, file: str) -> str | None:
        with self.db() as db:
            row = db.execute("SELECT fingerprint FROM files WHERE namespace=? AND file=?",
                             (self.namespace, file)).fetchone()
            return row[0] if row else None

    def chunks(self, categories: list[str]) -> list[dict]:
        if not categories:
            return []
        with self.db() as db:
            placeholders = ",".join("?" for _ in categories)
            return [json.loads(row[0]) for row in db.execute(
                f"SELECT payload FROM chunks WHERE namespace=? AND category IN ({placeholders})",
                (self.namespace, *categories))]

    def replace(self, file: str, chunks: list[dict], vectors: list[list[float]]) -> None:
        try:
            if chunks:
                if not self.vector.collection_exists(self.collection):
                    self.vector.create_collection(self.collection, vectors_config=models.VectorParams(
                        size=len(vectors[0]), distance=models.Distance.COSINE))
                self.vector.upsert(self.collection, points=[models.PointStruct(id=c["id"], vector=v, payload=c)
                                                           for c, v in zip(chunks, vectors)], wait=True)
            # Remove obsolete vectors only after new vectors have been acknowledged.
            with self.db() as db:
                previous = {row[0] for row in db.execute("SELECT id FROM chunks WHERE namespace=? AND file=?",
                                                        (self.namespace, file))}
                stale = previous - {c["id"] for c in chunks}
                if stale and self.vector.collection_exists(self.collection):
                    self.vector.delete(self.collection, models.PointIdsList(points=list(stale)), wait=True)
                db.execute("DELETE FROM chunks WHERE namespace=? AND file=?", (self.namespace, file))
                db.executemany("INSERT INTO chunks VALUES(?,?,?,?,?)", [
                    (self.namespace, c["id"], file, c["category"], json.dumps(c, ensure_ascii=False)) for c in chunks])
        except Exception as exc:
            raise ServiceError("Vector index unavailable") from exc

    def search(self, vector: list[float], categories: list[str], limit: int) -> list[tuple[dict, float]]:
        if not categories:
            return []
        try:
            if not self.vector.collection_exists(self.collection):
                return []
            result = self.vector.query_points(self.collection, query=vector, limit=limit,
                query_filter=models.Filter(must=[models.FieldCondition(key="category",
                    match=models.MatchAny(any=categories))]), with_payload=True)
            return [(p.payload, p.score) for p in result.points if p.payload and p.payload["category"] in categories]
        except Exception as exc:
            raise ServiceError("Vector index unavailable") from exc

    def close(self) -> None:
        if self._vector is not None:
            self._vector.close()

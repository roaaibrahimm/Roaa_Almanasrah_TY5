"""Run inside the app image with project/eval/set_a_dev.json supplied as --set.

This development tool reads gold citations; production app modules never read labels.
Measures retrieval only, not answer correctness. Vectors/queries cached within each trial.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "project"))
if Path("/app/app").is_dir():
    sys.path.insert(0, "/app")
from app.config import Settings
from app.core import ClientConfig
from app.infrastructure.ollama import Ollama
from app.infrastructure.store import Store
from app.ingestion.chunking import chunk_pages
from app.ingestion.loaders import load
from app.ingestion.ocr import OCR
from app.rag.retrieval import Retriever


class CachedEmbeddings:
    def __init__(self, model):
        self.model, self.cache = model, {}

    def embed(self, texts, *, query=False):
        key = (query, tuple(texts))
        if key not in self.cache:
            self.cache[key] = self.model.embed(texts, query=query)
        return self.cache[key]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    settings = Settings()
    config = ClientConfig.load(settings)
    questions = json.loads(Path(args.set).read_text(encoding="utf-8-sig"))
    answerable = [q for q in questions if q.get("answerable") and q.get("gold")]
    report = {"kind": "retrieval_only", "n": len(answerable), "settings": asdict(settings), "trials": []}
    pages = {}
    report["loading"] = []
    for file in config.documents:
        started = time.perf_counter()
        pages[file] = load(settings.data_dir / file, settings, OCR(settings))
        report["loading"].append({"file": file, "seconds": time.perf_counter() - started,
            "pages": [{"page": p.number, "route": p.route, "characters": len(p.text), "quality": p.quality}
                      for p in pages[file]]})
    for model, strategy in [("qwen3-embedding:0.6b", "structure"),
                             ("qwen3-embedding:0.6b", "fixed"), ("bge-m3:latest", "structure")]:
        trial_dir = settings.state_dir / f"benchmark-{model.replace(':','_')}-{strategy}"
        trial_dir.mkdir(exist_ok=True)
        trial = replace(settings, embed_model=model, chunk_strategy=strategy,
                        state_dir=trial_dir, qdrant_url=":memory:")
        store = Store(trial)
        embeddings = CachedEmbeddings(Ollama(trial))
        started = time.perf_counter()
        for file, doc_pages in pages.items():
            chunks = chunk_pages(file, doc_pages, config.documents[file], trial)
            vectors = []
            for start in range(0, len(chunks), 8):
                vectors.extend(embeddings.embed([c["text"] for c in chunks[start:start+8]]))
            store.replace(file, chunks, vectors)
            store.file_state(file, {"file": file, "status": "ready", "route": doc_pages[0].route, "chunks": len(chunks)})
        index_seconds = time.perf_counter() - started
        for mode in ("dense", "bm25", "hybrid"):
            for k in (3, 5, 8):
                retriever = Retriever(replace(trial, retrieval=mode, top_k=k), config, store, embeddings)
                items = []
                for q in answerable:
                    started = time.perf_counter()
                    hits = retriever.retrieve(q["question"], q["role"])
                    seconds = time.perf_counter() - started
                    gold = {g["file"] for g in q["gold"]}
                    rank = next((i for i, c in enumerate(hits, 1) if c["file"] in gold), 0)
                    items.append({"id": q["id"], "type": q["type"], "lang": q["lang"],
                        "first_gold_rank": rank, "seconds": seconds,
                        "retrieved": [{"file": c["file"], "page": c["page"]} for c in hits]})
                row = {"model": model, "chunk_strategy": strategy, "mode": mode, "k": k,
                    "index_seconds": index_seconds, "items": items,
                    "hit_at_k": sum(bool(r["first_gold_rank"]) for r in items) / len(items),
                    "mrr": sum(1/r["first_gold_rank"] if r["first_gold_rank"] else 0 for r in items) / len(items),
                    "median_query_seconds": statistics.median(r["seconds"] for r in items),
                    "query_cache": "cold first dense k3; subsequent dense/hybrid reuse query vectors"}
                report["trials"].append(row)
                print(model, strategy, mode, k, round(row["hit_at_k"], 3), flush=True)
                Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        store.close()


if __name__ == "__main__":
    main()

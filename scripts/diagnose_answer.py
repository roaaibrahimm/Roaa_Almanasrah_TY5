"""Private development trace, explicitly invoked; never an API/debug endpoint."""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0,"/app")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"project"))
from app.config import Settings
from app.core import ClientConfig
from app.infrastructure.ollama import Ollama
from app.infrastructure.store import Store
from app.rag.answering import Answerer
from app.rag.retrieval import Retriever
from app.rag.context import focus_tables, table_lookup
from app.rag.extractive import extractive_lookup


class TraceModel(Ollama):
    def __init__(self, settings):
        super().__init__(settings)
        self.calls = []

    def request(self, endpoint, payload=None):
        started = time.perf_counter()
        result = super().request(endpoint,payload)
        # This opt-in PRIVATE trace contains source text; never log it in the API.
        self.calls.append({"endpoint": endpoint, "payload": payload,
                           "response": result if endpoint == "/api/chat" else {
                               "embedding_count": len(result.get("embeddings", []))},
                           "seconds": time.perf_counter() - started})
        return result


class TraceStore(Store):
    def __init__(self, settings):
        super().__init__(settings)
        self.searches = []

    def search(self, vector, categories, limit):
        found = super().search(vector, categories, limit)
        self.searches.append({"categories": categories, "limit": limit,
            "ranked": [{"file": c["file"], "page": c["page"], "id": c["id"],
                        "score": score, "text": c["text"]} for c, score in found]})
        return found


class TraceRetriever(Retriever):
    def retrieve(self, question, role):
        chunks = super().retrieve(question, role)
        self.selected = chunks
        self.focused = focus_tables(question, chunks)
        self.table = table_lookup(question, self.focused)
        self.extractive = extractive_lookup(question, self.focused)
        return chunks

    def ground(self, question, role):
        result = super().ground(question, role)
        self.grounding = result.model_dump() if result else None
        return result


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--question",required=True)
    ap.add_argument("--role",required=True)
    ap.add_argument("--out",required=True)
    args=ap.parse_args()
    settings=Settings()
    output = Path(args.out)
    if output.exists():
        ap.error("Refusing to overwrite an existing diagnostic trace")
    store=TraceStore(settings)
    model=TraceModel(settings)
    retriever = TraceRetriever(settings,ClientConfig.load(settings),store,model)
    try:
        result=Answerer(retriever).ask(args.question,args.role)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps({"question": args.question, "role": args.role,
            "result":result.model_dump(), "model_calls":model.calls, "searches":store.searches,
            "selected":getattr(retriever, "selected", []),
            "focused":getattr(retriever, "focused", []),
            "grounding":getattr(retriever, "grounding", None),
            "table_lookup": retriever.table.model_dump() if getattr(retriever,"table",None) else None,
            "extractive_lookup": retriever.extractive.model_dump() if getattr(retriever,"extractive",None) else None},
                                            indent=2,ensure_ascii=False),encoding="utf-8")
        print("Private trace saved")
    finally:
        store.close()


if __name__ == "__main__":
    main()

"""Private development trace, explicitly invoked; never an API/debug endpoint."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0,"/app")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"project"))
from app.config import Settings
from app.core import ClientConfig
from app.infrastructure.ollama import Ollama
from app.infrastructure.store import Store
from app.rag.answering import Answerer
from app.rag.retrieval import Retriever


class TraceModel(Ollama):
    def request(self, endpoint, payload=None):
        result = super().request(endpoint,payload)
        if endpoint == "/api/chat":
            self.trace = {"payload":payload,"response":result}
        return result


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--question",required=True)
    ap.add_argument("--role",required=True)
    ap.add_argument("--out",required=True)
    args=ap.parse_args()
    settings=Settings()
    store=Store(settings)
    model=TraceModel(settings)
    try:
        result=Answerer(Retriever(settings,ClientConfig.load(settings),store,model)).ask(args.question,args.role)
        Path(args.out).write_text(json.dumps({"result":result.model_dump(),"trace":model.trace},
                                            indent=2,ensure_ascii=False),encoding="utf-8")
        print("Private trace saved")
    finally:
        store.close()


if __name__ == "__main__":
    main()

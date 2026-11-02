"""Ask the document assistant one question.

    python ask.py "How many days of annual leave do I get?" --role employee
    python ask.py "..." --role finance --no-llm      # no generation: shows the prompt instead
"""
import argparse
import sys
import time

from docassist import config
from docassist.answer import ask
from docassist.retriever import Index


def show(ans, show_prompt: bool) -> None:
    print(f"role={ans.role}  best_similarity={ans.best_similarity:.3f}  "
          f"decision={'ABSTAIN' if ans.abstained else 'ANSWER'}")
    print("retrieved:")
    for rank, h in enumerate(ans.hits, start=1):
        print(f"  {rank}. {h.chunk.chunk_id:<62} sim={h.similarity:.3f} rrf={h.fused:.4f}")
    if show_prompt:
        print("\n----- prompt sent to the LLM (user message) -----")
        print(ans.messages[-1]["content"])
        print("----- end of prompt -----\n")
    print("answer:", ans.text)
    print("cited files:", ", ".join(ans.citations) or "(none)")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description="Ask the Nabaa Water Services document assistant.")
    ap.add_argument("question")
    ap.add_argument("--role", default="employee", help="employee | hr | finance | management")
    ap.add_argument("--no-llm", action="store_true", help="retrieval only, print the prompt")
    ap.add_argument("--show-prompt", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    index = Index.build()
    print(f"[index] {len(index.chunks)} chunks, embed={config.EMBED_MODEL}, chat={config.CHAT_MODEL} "
          f"({time.time() - t0:.1f}s)")
    ans = ask(index, args.question, args.role, use_llm=not args.no_llm)
    show(ans, args.show_prompt or args.no_llm)
    print(f"[done] {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()

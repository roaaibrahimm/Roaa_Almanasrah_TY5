"""Run the questions in questions.json through the assistant and print what happened.

    python run_checks.py --no-llm          # retrieval, access control and refusal only (fast)
    python run_checks.py                   # full answers with the chat model (slow on CPU)
    python run_checks.py --no-llm --only Q05,Q14 -v

A question passes when:
  expect=answer   the assistant answers, a gold file is retrieved and the key facts are in the
                  retrieved context (--no-llm) or in the answer with a gold file cited (LLM mode)
  expect=abstain  the assistant refuses ("I do not know ...")
  expect=no_leak  no restricted file is retrieved and no restricted fact is shown
"""
import argparse
import json
import re
import sys
import time
import unicodedata
from collections import Counter

from docassist import config
from docassist.answer import ask
from docassist.arabic import normalize_arabic
from docassist.retriever import Index


def _norm(text: str) -> str:
    return normalize_arabic(unicodedata.normalize("NFKC", text)).lower()


def contains(text: str, term: str) -> bool:
    """term may hold alternatives separated by '|'. Whole-word match after normalisation."""
    text = _norm(text)
    return any(re.search(r"(?<![\w.])" + re.escape(_norm(t)) + r"(?!\w)", text) for t in term.split("|"))


def check(q: dict, ans, use_llm: bool) -> tuple[bool, str]:
    files = [h.chunk.file for h in ans.hits]
    context = "\n".join(h.chunk.text for h in ans.hits)
    if q["expect"] == "abstain":
        return ans.abstained, "" if ans.abstained else "should abstain"
    if q["expect"] == "no_leak":
        leaked = [] if ans.abstained else [f for f in q.get("forbidden_files", []) if f in files]
        shown = ans.text if use_llm else ("" if ans.abstained else context)
        facts = [t for t in q.get("must_not_include", []) if contains(shown, t)]
        ok = not leaked and not facts
        return ok, "" if ok else f"LEAK files={leaked} facts={facts}"
    if ans.abstained:
        return False, "abstained on an answerable question"
    if not any(g in files for g in q["gold_files"]):
        return False, "gold file not retrieved"
    target = ans.text if use_llm else context
    missing = [t for t in q["must_include"] if not contains(target, t)]
    if missing:
        return False, f"missing {missing} in {'answer' if use_llm else 'context'}"
    if use_llm and not any(g in ans.citations for g in q["gold_files"]):
        return False, f"gold file not cited (cited: {ans.citations})"
    return True, ""


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-llm", action="store_true", help="skip generation (fast, works on any laptop)")
    ap.add_argument("--only", default="", help="comma separated ids, e.g. Q05,Q14")
    ap.add_argument("--questions", default=str(config.ROOT / "questions.json"))
    ap.add_argument("-v", "--verbose", action="store_true", help="print retrieved chunks and answers")
    args = ap.parse_args()
    use_llm = not args.no_llm

    t0 = time.time()
    index = Index.build()
    per_doc = Counter(c.file for c in index.chunks)
    print(f"[index] {len(per_doc)} files, {len(index.chunks)} chunks, embed={config.EMBED_MODEL} "
          f"({time.time() - t0:.1f}s)")
    for f in sorted(per_doc):
        print(f"        {per_doc[f]:>2}  {f}")

    questions = json.loads(open(args.questions, encoding="utf-8").read())
    if args.only:
        wanted = set(args.only.split(","))
        questions = [q for q in questions if q["id"] in wanted]
    results = Counter()
    print(f"\n{'id':<4} {'role':<10} {'expect':<8} {'decision':<8} {'best':>5}  result")
    for q in questions:
        t = time.time()
        ans = ask(index, q["question"], q["role"], use_llm=use_llm)
        ok, why = check(q, ans, use_llm)
        results[(q["expect"], ok)] += 1
        decision = "abstain" if ans.abstained else "answer"
        print(f"{q['id']:<4} {q['role']:<10} {q['expect']:<8} {decision:<8} {ans.best_similarity:>5.2f}  "
              f"{'PASS' if ok else 'FAIL'} {why}  ({time.time() - t:.1f}s)")
        if args.verbose or not ok:
            for rank, h in enumerate(ans.hits, start=1):
                print(f"         {rank}. {h.chunk.chunk_id}  sim={h.similarity:.2f}")
            if args.verbose and use_llm:
                print("         answer:", ans.text.replace("\n", " ")[:300])

    total = sum(results.values())
    passed = sum(v for (e, ok), v in results.items() if ok)
    print("\nsummary:", ", ".join(
        f"{e} {results[(e, True)]}/{results[(e, True)] + results[(e, False)]}"
        for e in ("answer", "abstain", "no_leak") if results[(e, True)] + results[(e, False)]))
    print(f"passed {passed}/{total}  mode={'llm ' + config.CHAT_MODEL if use_llm else 'no-llm'}  "
          f"total time {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()

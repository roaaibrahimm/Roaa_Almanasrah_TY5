"""Post-hoc quote validity/fact coverage; never imported by production.

Uses the unchanged official fact comparer, not an LLM judge. A source snapshot
must be exported from the evaluated index after authorization/effective filtering.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.harness.scoring import fact_present


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    parser.add_argument("--sources", required=True)
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    output = Path(args.out)
    if output.exists():
        parser.error("Refusing to overwrite quote coverage evidence")
    report = json.loads(Path(args.report).read_text(encoding="utf-8"))
    snapshot = json.loads(Path(args.sources).read_text(encoding="utf-8"))
    baseline = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
    items = report["qa"]["items"]
    details = []
    total = valid = fact_citations = fact_citation_n = fact_units = fact_hits = 0
    answered = answer_all = cases_with_facts = 0
    for row in items:
        cits = row["citations"]
        facts = row.get("must_include", [])
        allowed = snapshot["by_role"].get(row["role"], [])
        checks = []
        for cit in cits:
            total += 1
            quote = cit.get("quote")
            matching = [c for c in allowed if c["file"] == cit["file"] and c["page"] == cit["page"]]
            raw = [c for c in matching if isinstance(quote, str) and quote and
                   len(quote) <= 300 and quote in c["_stored_text"] and quote in c["_effective_text"]]
            okay = bool(raw)
            valid += okay
            contains = okay and any(fact_present(quote, f) for f in facts)
            if row["category"] == "answerable" and facts:
                fact_citation_n += 1
                fact_citations += contains
            checks.append({"file":cit["file"],"page":cit["page"],"quote":quote,
                "valid_authorized_stored_substring":okay,"contains_any_expected_fact":contains,
                "matching_chunk_ids":[c["id"] for c in raw],
                "matching_chunk_sha256":[hashlib.sha256(c["_stored_text"].encode()).hexdigest() for c in raw]})
        if row["category"] == "answerable" and not row["abstained"]:
            answered += 1
            if facts:
                cases_with_facts += 1
                hits = [any(ch["valid_authorized_stored_substring"] and fact_present(ch["quote"], f)
                            for ch in checks) for f in facts]
                fact_units += len(facts);fact_hits += sum(hits);answer_all += all(hits)
        details.append({"id":row["id"],"role":row["role"],"category":row["category"],
            "answer_correct":row["correct"],"abstained":row["abstained"],"expected_facts":facts,"citations":checks})
    before, after = baseline["qa"]["summary"], report["qa"]["summary"]
    out = {"method":"Literal raw/effective authorized chunk membership; official normalized fact_present; no LLM judge",
        "fact_comparer_limit":"Lexical normalization is not cross-language semantic entailment; validity is not answer correctness",
        "qa_cases":len(items),"successful_nonabstained_answerable":answered,
        "emitted_citations":total,"valid_quotes":valid,"quote_validity_percent":100*valid/total if total else None,
        "fact_citation_denominator":fact_citation_n,"quotes_containing_any_expected_fact":fact_citations,
        "citation_fact_coverage_percent":100*fact_citations/fact_citation_n if fact_citation_n else None,
        "answered_fact_cases":cases_with_facts,"answers_all_expected_facts_in_quotes":answer_all,
        "answer_fact_coverage_percent":100*answer_all/cases_with_facts if cases_with_facts else None,
        "expected_fact_units":fact_units,"covered_fact_units":fact_hits,
        "invalid_quote_cases":[r["id"] for r in details if any(not c["valid_authorized_stored_substring"] for c in r["citations"])],
        "answerable_abstentions":[r["id"] for r in items if r["category"]=="answerable" and r["abstained"]],
        "incomplete_quote_fact_cases":[r["id"] for r in details if r["category"]=="answerable" and not r["abstained"] and
             not all(any(c["valid_authorized_stored_substring"] and fact_present(c["quote"],f) for c in r["citations"]) for f in r["expected_facts"])],
        "before":{"answer_correct":before["answer_correct"],"citation_correct":before["citation_correct"],"latency_s":before["latency_s"]},
        "after":{"answer_correct":after["answer_correct"],"citation_correct":after["citation_correct"],"latency_s":after["latency_s"]},
        "latency_warning":"Single runs at different times, not an isolated causal overhead benchmark",
        "items":details}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({k:v for k,v in out.items() if k!="items"},indent=2))
    if valid != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

"""Measure literal labelled-value recovery in saved private OCR, not field accuracy.

No checkbox, enum or item selection is scored. Source OCR files stay in ignored state/.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "harness"))
from scoring import fact_present


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ocr", nargs="+", required=True)
    ap.add_argument("--labels", default="project/data/extract_dev/labels.json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    labels = json.loads(Path(args.labels).read_text(encoding="utf-8-sig"))
    result = {"metric": "literal labelled-value recovery anywhere in OCR text; not field accuracy", "trials": []}
    for file in args.ocr:
        data = json.loads(Path(file).read_text(encoding="utf-8-sig"))
        rows = []
        for label in labels:
            text = "\n".join(page["text"] for page in data[label["file"]])
            fields = {k: fact_present(text, v) for k, v in label["fields"].items()
                      if v is not None and k not in {"claim_type", "currency", "payment_method", "items"}}
            rows.append({"file": label["file"], "recovered": sum(fields.values()), "total": len(fields), "fields": fields})
        result["trials"].append({"input": file, "recovered": sum(r["recovered"] for r in rows),
                                  "total": sum(r["total"] for r in rows), "items": rows})
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({r["input"]: [r["recovered"], r["total"]] for r in result["trials"]}))


if __name__ == "__main__":
    main()

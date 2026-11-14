"""Opt-in PRIVATE extraction trace; never an API endpoint or ordinary log.

Contains source OCR and customer field values. Keep output under ignored state/.
Observers return the original readings unchanged; labels are never loaded here.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

sys.path[:0] = ["/app", str(Path(__file__).resolve().parents[1] / "project")]
from app.config import Settings
from app.core import ClientConfig
from app.infrastructure.ollama import Ollama
from app.extraction.pipeline import Extractor
from app.extraction.validation import validate_fields
import app.extraction.pipeline as pipeline
import app.extraction.receipt_layout as receipts
from app.ingestion.ocr import OCR


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--doc-type", choices=("form", "receipt"), required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    output = Path(args.out)
    if output.exists():
        parser.error("Refusing to overwrite an existing private trace")
    settings = Settings()
    config = ClientConfig.load(settings)
    trace = {"ocr": [], "model": [], "layout": {}, "receipt_rows": []}
    original_ocr = OCR.read
    original_form = pipeline.read_form
    original_receipt = receipts.receipt_rows

    def read_ocr(reader, image, **kwargs):
        result = original_ocr(reader, image, **kwargs)
        trace["ocr"].append({"language": reader.settings.ocr_langs,
            "psm": kwargs.get("psm", reader.settings.ocr_psm), **asdict(result)})
        return result

    def read_form(*args, **kwargs):
        result = original_form(*args, **kwargs)
        trace["layout"] = {key: asdict(reading) for key, reading in result.items()}
        return result

    def receipt_rows(*args, **kwargs):
        result = original_receipt(*args, **kwargs)
        trace["receipt_rows"] = [asdict(row) for row in result]
        return result

    class Model(Ollama):
        def json(self, messages, schema, **kwargs):
            result = super().json(messages, schema, **kwargs)
            trace["model"].append(result)
            return result

    source = Path(args.file)
    started = time.perf_counter()
    with patch.object(OCR, "read", read_ocr), patch.object(pipeline, "read_form", read_form), \
            patch.object(receipts, "receipt_rows", receipt_rows):
        result = Extractor(settings, config, Model(settings)).extract(source.read_bytes(), source.name, args.doc_type)
    trace["result"] = result.model_dump()
    trace["seconds"] = time.perf_counter() - started
    invalid = validate_fields(result.fields, config.schemas[args.doc_type])
    trace["review_reasons"] = {
        "invalid_or_inconsistent": sorted(invalid),
        "missing_required": [key for key, value in result.fields.items() if value is None and key in invalid],
        "weak_evidence": [key for key, score in result.field_confidence.items() if score < .65
            and not (key == "email" and result.fields[key] is None and key not in invalid)],
        "currency_policy": result.fields.get("currency") == "USD",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Private extraction trace saved", flush=True)


if __name__ == "__main__":
    main()

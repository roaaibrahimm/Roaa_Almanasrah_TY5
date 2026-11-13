"""Private regional OCR measurements; outputs contain fictional customer fields."""
import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "project"))
from app.config import Settings
from app.extraction.form_layout import read_form
from app.ingestion.loaders import pdf_image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ocr-text", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    settings = Settings()
    texts = json.loads(Path(args.ocr_text).read_text(encoding="utf-8"))
    result = {}
    for p in sorted((settings.data_dir.parent / "extract_dev").glob("form_*")):
        image = pdf_image(p,0,settings.ocr_dpi) if p.suffix == ".pdf" else Image.open(p)
        try:
            result[p.name] = {k: asdict(v) for k,v in read_form(image,settings,texts[p.name][0]["text"]).items()}
        finally:
            image.close()
    Path(args.out).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Private regional readings saved:", {k:len(v) for k,v in result.items()})


if __name__ == "__main__":
    main()

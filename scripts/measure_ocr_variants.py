"""Private full-pack OCR profile comparison, with no model or label access."""
import argparse
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

sys.path[:0]=["/app",str(Path(__file__).resolve().parents[1]/"project")]
from app.config import Settings
from app.ingestion.loaders import load
from app.ingestion.ocr import OCR


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out-dir",required=True)
    args=ap.parse_args()
    base=Settings()
    output=Path(args.out_dir);output.mkdir(parents=True,exist_ok=True)
    for psm in (3,11):
        for langs in ("ara+eng","eng","ara"):
            settings=replace(base,ocr_psm=psm,ocr_langs=langs)
            result={}
            started=time.perf_counter()
            for file in sorted((base.data_dir.parent/"extract_dev").iterdir()):
                if file.suffix.lower() not in {".jpg",".pdf"}:
                    continue
                pages=load(file,settings,OCR(settings))
                result[file.name]=[{"text":p.text,"quality":p.quality} for p in pages]
            name=f"psm{psm}_{langs.replace('+','_')}.json"
            (output/name).write_text(json.dumps(result,ensure_ascii=False),encoding="utf-8")
            print(name,"files",len(result),"seconds",round(time.perf_counter()-started,2),flush=True)


if __name__=="__main__":
    main()

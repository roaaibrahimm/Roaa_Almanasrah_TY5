"""Local VLM component experiment; NOT a replacement for official API evaluation."""
from __future__ import annotations

import argparse
import base64
import io
import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageOps
import requests

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"project"),str(ROOT/"tools"/"harness")]
from app.extraction.pipeline import nullable_schema
from app.extraction.validation import normalize_value, validate_fields
from app.ingestion.loaders import pdf_image
from scoring import score_extraction


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--model",default="qwen3-vl:2b-instruct")
    ap.add_argument("--out",required=True)
    ap.add_argument("--files",default="")
    args=ap.parse_args()
    labels=json.loads((ROOT/"project/data/extract_dev/labels.json").read_text(encoding="utf-8"))
    keep=set(args.files.split(",")) if args.files else set()
    report={"kind":"local vision component, not API", "model":args.model,"items":[],
            "options":{"temperature":0,"seed":17,"num_gpu":0,"num_thread":8,"num_ctx":4096,"num_predict":1000}}
    out=Path(args.out);out.parent.mkdir(parents=True,exist_ok=True)
    for label in labels:
        if keep and label["file"] not in keep:
            continue
        schema=json.loads((ROOT/f"project/schemas/{label['doc_type']}.schema.json").read_text(encoding="utf-8"))
        path=ROOT/"project/data/extract_dev"/label["file"]
        started=time.perf_counter()
        try:
            source=pdf_image(path,0,180) if path.suffix==".pdf" else Image.open(path)
            try:
                image=ImageOps.exif_transpose(source).convert("RGB")
                image.thumbnail((1600,1600))
                buffer=io.BytesIO();image.save(buffer,format="PNG");image.close()
            finally:
                source.close()
            response=requests.post("http://localhost:11434/api/chat",json={
                "model":args.model,"stream":False,"keep_alive":0,"options":report["options"],
                "format":nullable_schema(schema),"messages":[{"role":"user",
                    "content":"Read this "+label["doc_type"]+" image into the exact JSON schema. "
                    "Copy only visible filled/printed values, never guess. Missing is null. "
                    "Read only checked boxes. Preserve original Arabic/English names and descriptions. "
                    "Amounts are numbers with the printed decimal point; keep JOD/USD without conversion. "
                    "Dates YYYY-MM-DD. Receipt items exclude subtotal/tax/total. Keep the PRINTED total even if wrong. "
                    "Map تلف=damage, فقدان=loss, تأخير=delay, نقص محتويات=missing_items; دينار=JOD, دولار=USD; "
                    "نقدا=cash, بطاقة=card, حساب=account.",
                    "images":[base64.b64encode(buffer.getvalue()).decode()]}]},timeout=(5,180))
            response.raise_for_status();data=response.json()
            raw=json.loads(data["message"]["content"])
            fields={k:normalize_value(raw.get(k),s) for k,s in schema["properties"].items()}
            row={"file":label["file"],"seconds":time.perf_counter()-started,"fields":fields,
                 "invalid_fields":sorted(validate_fields(fields,schema)),
                 "score":score_extraction(fields,label["fields"],schema),
                 "model_stats":{k:data.get(k) for k in ("prompt_eval_count","eval_count","load_duration","total_duration")}}
        except Exception as exc:
            row={"file":label["file"],"seconds":time.perf_counter()-started,"error_type":type(exc).__name__}
        report["items"].append(row)
        out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print(label["file"],row.get("score",{}).get("correct"),round(row["seconds"],2),row.get("error_type",""),flush=True)


if __name__=="__main__":
    main()

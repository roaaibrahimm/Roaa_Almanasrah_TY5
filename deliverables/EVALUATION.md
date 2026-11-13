# Set A development evaluation

Original 31 questions: 27 answerable, 2 restricted, 2 unanswerable; 10 labelled extraction documents/90 fields; six own development action scenarios. Source questions, labels, schemas and harness are unchanged. CPU-only i7-12700H, 32 GB RAM, Windows Ollama 0.40.13; app Python 3.11 in Docker, Qdrant 1.19.2. Host deterministic tests use Python 3.13. Target Tier B 8 GB has not been benchmarked.

## Recorded full runs

| Run / implementation | Answerable | Citations | Refusal | Leaks | Extraction | Agent | Ask p50 / p95 |
|---|---|---|---|---|---|---|---|
| [baseline](../reports/set_a_baseline/report.md), `88e123b` | 0/27 | 0/27 | 3/4 | 0 | 0/90 | 6/6 | 23.87 / 32.98 s |

OCR-only repair run [ocr_fix](../reports/set_a_ocr_fix/report.md), runtime `b2beb40`: QA and agent deliberately not rerun. All 17 files ready, 50 chunks, routes 14 text/3 OCR; incremental ingestion 10.1 s (14 unchanged text files cached, not a cold full-index time). Extraction **51/90 (56.7%)**, forms 26/54, receipts 25/36, 7/10 schema-valid, all 10 wrong documents flagged, no errors/contract violations, extraction p50/p95 **5.957/16.493 s**. Retain the crash fix; field accuracy remains below the 85% client target. Report duration 81.0 s. No fully correct document existed, so unnecessary review rate is not estimable.

Baseline: qwen2.5:1.5b, qwen3-embedding:0.6b, temperature 0/seed 17, num_ctx 4096, output 320, num_thread 8, num_gpu 0; structure 1400/160; hybrid RRF40 top-k5 cosine floor0.35; Tesseract ara+eng PSM6 220 DPI. Total official run 814.8 s. Ingestion 51.2 s, 47 chunks, **14 ready / 3 failed**. Health live, no API contract violations, 7 QA errors and 10 extraction errors. Overall questions 3/31; do not confuse this with answerable accuracy.

Diagnosis: OpenCV 5 returns Hough lines as N×4, while the first implementation assumed N×1×4. This broke the three scanned company documents and all ten extraction inputs before OCR. Fix `b2beb40` accepts both and has a regression test. Strict rejection of any invalid auxiliary quote also discarded correct supported answers; unbounded quote arrays exhausted generation tokens and produced truncated JSON. Keep the failed baseline intact and measure repairs separately.

Command from repository root (replace the interpreter with your project venv):

```powershell
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8000 --set project/eval/set_a_dev.json --extract-dir project/data/extract_dev --labels project/data/extract_dev/labels.json --schemas project/schemas --action project/config/action.json --agent project/eval/agent_scenarios.json --ingest --label baseline --out reports/set_a_baseline
```

Reports are raw official harness outputs. Labels/output directories must be unique. Approving the same claim twice is intentionally blocked; use isolated state or fresh scenario claim IDs in later action runs. Never erase production action history to improve a score. Retrieval-only experiments are separate from complete API runs. Set B is unavailable.

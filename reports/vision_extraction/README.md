# Complete local vision component comparison

This is a standalone component trial, **not the official API**. All ten unchanged
development uploads and all90 labelled fields were scored with the official
read-only score_extraction function. Raw per-file predictions/scores/model timings
are in benchmark.json; aggregate results in summary.json.

```powershell
.\.venv-1\Scripts\python.exe scripts/benchmark_vision_extraction.py --out reports/vision_extraction/benchmark.json
```

Model qwen3-vl:2b-instruct,1930568531 bytes, Q4_K_M. CPU only,8 threads, context4096,
temperature0, seed17, max output1000, keep_alive0. Input images are aspect-preserving
PNG thumbnails up to1600×1600; PDFs render at180 DPI. Exact nullable client schema,
normalization and schema/receipt-consistency checks; no OCR hints, labels, filenames
or ground-truth answers enter the model prompt. Report filenames are used only for
loading/scoring. No cloud model is called.

| Metric | Vision component | Delivered OCR/API (set_a_final) |
|---|---:|---:|
| Fields | 63/90 (70.0%) | 65/90 (72.2%) |
| Forms | 35/54 | 42/54 |
| Receipts | 28/36 | 23/36 |
| Schema + consistency checks valid | 8/10 | 5/10 |
| Latency p50 | 42.529 s | 7.397 s |
| Latency p95 | 107.408 s | 17.106 s |

Total component time579.936 s; zero request errors. Percentiles use the official
nearest-rank function with50 and95 (not fractions). The API includes OCR/layout
and review logic while the component does not emit confidence/review flags, so these
are different pipelines, not an isolated backend substitution. Better receipt and
schema scores do not outweigh worse total field accuracy and CPU latency. Reject as
a runtime dependency; required downloads remain1.625 GB. No partial result is used
to claim an85% extraction success. Future crop/resolution/engine experiments need
new complete measurements; their improvements are not assumed.

The first weight-download attempt failed on public blob-server timeouts. A retry
completed, the local tag/digest/size were verified, and all ten real requests ran.
Exact metadata: reports/environment/final_models.json. Weights remain in Ollama's
external cache and are not committed to this repository.

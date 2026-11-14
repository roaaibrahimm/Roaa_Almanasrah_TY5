# Official TY5-17 Set B — frozen assessment

Frozen application: `freeze` -> `8701c27f55b76cdc3dcee729c69f9f61aaac492c`.
Unmodified official TY5-17 package, 20 QA and four extraction files. Package
and six file SHA256 values are in input_hashes.json. Labels were read only by
the official evaluator, never by application code. No Set B tuning performed.

New detached local clone of freeze and isolated Compose `ty5-official-setb`,
port8010, fresh action/index volumes, same17 company documents/config/schemas.
Native host Ollama0.40.13, qwen2.5:1.5b + qwen3-embedding:0.6b, CPU8 threads,
num_gpu0, context4096, dense k5/1400/160, ara+eng PSM6/220DPI. Downloaded models
and Docker build cache already existed. This is not a physical8GB test.

Full run230.2s: 11/16 answerable answers/citations/pages (68.75%),13/20 overall;
2/4 refusals (both restricted pass;both unanswerable fail),0 role leaks,
cross-language0/2, updated-policy0/2,25/36 extraction fields (69.44%),
1/4 schema-valid,3/4 reviewed (all3 erroneous flagged;the1 correct not flagged).
Ask p50/p95/max0.315/16.773/22.053s;extract8.772/11.342/11.342s.
17 ready/50 chunks. No API errors,timeouts or contract violations.

Raw report.json/report.md are the original scored run, not overwritten.
diagnosis_summary.json is a separately labelled retrieval-only replay plus
OCR/layout diagnostic repeats after evaluation. It is not an original prompt
trace. No new QA answer generation was used in retrieval replay; extraction
diagnostic repeats do not replace benchmark values. Images/PDFs inspected.
Original private detailed traces remain under ignored project/state/.

From root after extracting the official ZIP unchanged under
project/state/official_assessment_20261114/:

```powershell
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8010 --wait-health 60 --set project/state/official_assessment_20261114/TY5-17_set_b/set_b.json --extract-dir project/state/official_assessment_20261114/TY5-17_set_b --labels project/state/official_assessment_20261114/TY5-17_set_b/labels.json --schemas project/schemas --action project/config/action.json --ingest --label official_set_b_frozen_20261114 --out project/state/official_assessment_20261114/set_b_raw
```

Use a new output directory for repetition. No agent scenarios were requested
in this assessment; do not infer an agent score from it. Main post-freeze is
Markdown-only, so raw evidence is published on the actual change-request
branch, initially before its feature implementation; frozen app remains intact.
See main deliverables/FAILURE_ANALYSIS.md for every actual failure and costed
proposals. Those proposals are not implemented on freeze or tuned to Set B.

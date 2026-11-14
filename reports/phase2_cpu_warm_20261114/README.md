# Measured Phase 2 protocol


Complete31-question QA-only warm repeat immediately after phase2_cpu_20261114;
same indexed corpus,code,models,roles and server,no ingestion/config change.
27/27 answers/gold file+page citations,3/3 cross-language,4/4 refusals,zero
leaks/errors/timeouts/contracts.40.0s total;ask p50/p95/max0.445/10.372/11.054s.
No extraction/action rerun in this report. Their81/90 and6/6 results belong
to the first full CPU report,whose26/27 QA is also retained. A21 generation
changed from false abstention to correct answer;not an observed corpus defect.
Do not infer cold-only causation or promise this score on every run.


Environment: Windows i7-12700H,20 logical CPUs,34,071,896,064 bytes RAM;
Python3.13 harness,Python3.11 Docker API,Qdrant1.19.2. Models already downloaded:
qwen2.5:1.5b Q4_K_M + qwen3-embedding:0.6b Q8_0 (1.625 GB),CPU8 threads,
num_gpu0,context4096,temperature0,seed17; dense k5,structure1400/160;
Tesseract ara+eng PSM6,PDF220 DPI. No cloud inference/new required dependency.
Official harness/scorers/labels unchanged. Development results are not SetB.

Tested clean-source HEAD e281042; behavior commits d25cf22/48b106c/f91c9f3.
Local clone project/state/phase2-final-clean was first8ffb6eb with fresh volumes,
then fast-forwarded locally and rebuilt, retaining index/action state. No.env or
user state copied.33 tracked app files match;89 protected inputs unchanged.
Presentation5151c2e does not change app behavior. See deliverables/EVALUATION.md
and SETUP.md for comparison and safe reproduction with new report paths/state.

## Exact recorded harness invocation

Run from repository root. Evidence only: use a new --out/--label and isolated state to repeat; do not overwrite this run.

```powershell
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8006 --wait-health 60 --set project\eval\set_a_dev.json --skip-extract --label phase2_cpu_warm_20261114 --out C:\Users\JCC\Desktop\TY5_starter_repo\reports\phase2_cpu_warm_20261114
```

Raw argv and times are also preserved in report.json meta. Expected negative-contract probes return404/422.

# Measured Phase 2 protocol


Full first CPU acceptance:31 QA,10 uploads,6 scenarios;26/27 QA/cites,3/3
cross-language,4/4 refusals,81/90 fields,6/10 exact,8/10 schema-valid,all10
reviewed,6/6 actions/19 checks,zero leaks/errors/timeouts/contracts.
Ask p50/p95/max0.497/13.400/19.946s;extract8.339/10.293/10.293s.
265.5s total includes fresh-volume ingestion85.4s,17 ready/50 chunks.

New isolated Compose project ty5-p2-cpu,port8006; first process cold with no
loaded models,but downloaded weights and OS/Docker disk caches already existed.
Linux Ollama0.40.16 pinned to
ollama/ollama@sha256:910d0d8107b538fb0894e63163eb195de0cc7aefcbc666dc62d3b18f71124592.
Same model digests;OMP_THREAD_LIMIT2. Host native Ollama0.40.13/backend/OMP
differ,so no RAM-only quality claim. Read-only host weight mount;no GPU.

A21 first falsely abstained despite available evidence. Immediate full31-QA
warm repeat on unchanged index reaches27/27;phase2_cpu_warm_20261114 retained.
Do not replace first score with the warm score or claim deterministic inference.

metrics.json: enforced1GiB app+0.5GiB Qdrant+4GiB Ollama,5.5GiB total;
kernel peak sum4,228,534,272bytes=3.938129425GiB,individual lifetime peaks,
not simultaneous. All7 checks true,no swap/OOM/unexpected restarts/GPU.
cpu_during.ndjson:point sample Ollama778.59% (one-core baseline,8-core cap),
API42.62%,Qdrant6.38%;not full-run peak CPU. CPU samples are from docker stats.
Kernel metrics were captured before deliberate restarts reset lifetime counters.
Host32GB,OS/VM and other services excluded;physical8GB remains unverified.

before_restart.json and after_restart.json verify index/actions hashes identical,
both embedding/chat available and both models reloaded with size_vram0.
restart_readiness.json retains a probe attempted before API readiness;waited
for /health then retried successfully. Not a persistence/data-loss failure.
Startup version/tags/settings are in ../phase2_cpu_startup_20261114.json.
Owned test stack stopped afterward;volumes/models retained.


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
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8006 --wait-health 60 --set project\eval\set_a_dev.json --extract-dir project\data\extract_dev --labels project\data\extract_dev\labels.json --schemas project\schemas --action project\config\action.json --agent project\eval\agent_scenarios.json --ingest --label phase2_cpu_20261114 --out C:\Users\JCC\Desktop\TY5_starter_repo\reports\phase2_cpu_20261114
```

Raw argv and times are also preserved in report.json meta. Expected negative-contract probes return404/422.

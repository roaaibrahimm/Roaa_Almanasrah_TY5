# Measured Phase 2 protocol


Full final default acceptance:31 QA,10 extraction uploads,6 action scenarios.
27/27 answers/gold file+page citations,3/3 cross-language,4/4 refusals,81/90
fields,6/10 exact,8/10 schema-valid,all10 reviewed;6/6 actions/19 checks.
Zero leaks/API errors/timeouts/contract violations/unauthorized proposals.
Ask p50/p95/max0.266/12.187/16.680s;extract8.909/11.248/11.248s.
169.9s total includes cached ingestion5.1s;17 ready,50 chunks,14 text/3 OCR.
Native host Ollama0.40.13. This run is not cold-volume ingestion.

The agent scenario COPY changes only fictional claim IDs to avoid previously
executed claims on durable state. It does not change roles,tools,arguments other
than claim IDs or expectations. Original project/eval/agent_scenarios.json stays
unchanged; the copy is retained here. No payout history was deleted.

Earlier native full run at old48b106c has a host-standby client418.996s delay;
its report is retained in phase2_release_20261114. Native server log10070ms and
host sleep events are in phase2_verification_20261114. Awake confirmation and
this final-source full run are separate reports. Temporary power assertion
expired/released and no persistent power setting changed.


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
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8005 --wait-health 60 --set project\eval\set_a_dev.json --extract-dir project\data\extract_dev --labels project\data\extract_dev\labels.json --schemas project\schemas --action project\config\action.json --agent C:\Users\JCC\Desktop\TY5_starter_repo\reports\phase2_release_final_20261114\agent_scenarios.json --ingest --label phase2_release_final_20261114 --out C:\Users\JCC\Desktop\TY5_starter_repo\reports\phase2_release_final_20261114
```

Raw argv and times are also preserved in report.json meta. Expected negative-contract probes return404/422.

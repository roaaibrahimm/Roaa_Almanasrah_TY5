# Detailed deployment and verification procedures

The one-page starting point is [SETUP.md](SETUP.md). The detailed procedures
below retain the measured Phase 2 commands and add the final submission run.
Use new report paths and isolated action state; never clear payout history.

Final submission verification used clean committed source at `3b7462b`, Compose
project `ty5-submission-final`, port8007 and fresh named volumes. All31 QA,
10 uploads and6 scenarios passed their recorded targets:27/27 QA/citations,
81/90 fields,6/6 actions/19 checks;26/26 API/restart checks. Raw reports and
recorded argv: [submission evidence](../reports/submission_release_20261114/README.md).
The full run took208.8s, initial ingestion66.3s, all17 ready/50 chunks.
Build reused pre-existing Docker layers and downloaded model weights; not a
fresh OS or disk-cache-cold claim. No `.env` or user state copied into the clone.

The test stack was stopped without deleting volumes/models. To reproduce, use
a new Compose name and report path following the isolated commands below.
Publication was authorized specifically for this final release; never force
push, recreate historical tags or change access to external accounts.

## Detailed setup and experiments

After shutdown, continue from [RESUME.md](RESUME.md). Sources, reports, commits,
models and named data volumes persist. Full stack also passed a5.5 GiB capped CPU
test without swap/OOM; see [resource evidence](../reports/phase2_cpu_20261114/README.md).
This excludes host OS/VM overhead and is not a physical8 GB laptop test.

Use a clean checkout of this private repository. Docker Desktop/Engine with Compose v2.24+ and host Ollama are required. Development used an i7-12700H/32 GB, CPU inference; the 8 GB client target is not yet runtime-verified. Exact model sizes and measurements: [MODELS.md](MODELS.md), [EVALUATION.md](EVALUATION.md).

```bash
ollama pull qwen2.5:1.5b
ollama pull qwen3-embedding:0.6b
cd project
docker compose up --build -d
curl http://localhost:8000/health
curl -X POST http://localhost:8000/ingest -H "Content-Type: application/json" -d '{}'
curl http://localhost:8000/ingest/status
```

Wait for `done=true` and all17 files ready (50 chunks;14 text/3 OCR).
Final clean local checkout at `e281042` matches all33 application sources; no
local `.env` or user state copied. Fresh-volume deployment was initially tested
at `8ffb6eb`, then locally fast-forwarded/rebuilt for `f91c9f3` without erasing
its index. Final full report:27/27 QA,81/90 fields,6/6 agent;146 tests and26/26
API/restart checks. See reports/phase2_release_final_20261114 and
phase2_verification_20261114. Final native cached ingestion5.1s; CPU fresh
ingestion85.4s. Host model files/Docker caches already existed; not a fresh OS.
Health is liveness, not dependency readiness. On Linux expose host Ollama using
OLLAMA_HOST=0.0.0.0. Docker includes Tesseract ara+eng. No cloud AI backend.

From repository root, install host test/harness dependencies and verify:

```bash
bash scripts/setup_venv.sh
.venv/bin/python scripts/run_tests.py
.venv/bin/python tools/harness/run_eval.py --wait-health 60 --set project/eval/set_a_dev.json --extract-dir project/data/extract_dev --labels project/data/extract_dev/labels.json --schemas project/schemas --action project/config/action.json --agent project/eval/agent_scenarios.json --ingest --label verify --out reports/verify
```

Windows: use scripts/setup_venv.ps1 and .venv/Scripts/python.exe. This development session uses the existing .venv-1/Scripts/python.exe. Use curl.exe in PowerShell. Native fallback: scripts/run_local.ps1 or run_local.sh; install Tesseract ara+eng and set TESSERACT_CMD if outside PATH.

Windows tests with this checkout's complete environment, from repository root:
`.\.venv-1\Scripts\python.exe scripts\run_tests.py`.
From inside `project/`, use:

```powershell
..\.venv-1\Scripts\python.exe ..\scripts\run_tests.py
```

The runner gives each invocation separate temporary files and cache. This avoids
WinError5 when a sandbox and the user share TEMP/USERNAME but old pytest folders
belong to the sandbox account. Existing temp folders/ACLs are not changed. Use the
Python environment containing the dependencies; the currently activated `.venv`
in this development checkout is incomplete. Pytest arguments and exit status are
preserved. No Docker or model service is needed for these tests.

Copy project/.env.example to project/.env only to override defaults (never commit .env). Paths are relative to project/. State persists in app_state and qdrant_data volumes; native state in project/state. Ingest again after source/config/model changes. Unregistered files fail closed until configured with a category. Repeat action evaluation needs fresh claim IDs or isolated state: an already paid claim intentionally cannot execute again.

Troubleshooting: inspect docker compose logs app; missing/down Ollama or Qdrant produces JSON 503 where used. Check Ollama tags and host reachability; PDF/OCR failures appear per file. API is a local training interface without authenticated identities; decisions create local payout records. Development targets are met in the release report; handwriting, unseen wording and all development extraction inputs still need review. Use measured report values, not just passing tests.

The optional measured3b chat uses the same Qwen3 embedding: run
`scripts/pull_models.ps1 -Tier A` (or `bash scripts/pull_models.sh A`) and set
CHAT_MODEL=qwen2.5:3b in project/.env. BGE is an experiment, not a required runtime
download. Windows setup/download scripts fail on native-command errors; evaluation
returns the official harness exit code. Optional VLM downloads are for the separate
component experiment until a complete measured result justifies runtime integration.


## Reproduce in isolated state (PowerShell, repository root)

Use a new Compose name and output path on each independent run. These commands
create fictional local action records; never run action smoke tests on real
customer state. Keep the laptop awake during measurements. Existing host weights
must be present; no user data/model/volume deletion is required.

```powershell
$env:API_PORT = '8005'
docker compose -p ty5-review -f project/docker-compose.yml up --build -d
.\.venv-1\Scripts\python.exe scripts/run_tests.py -q
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8005 --wait-health 60 --set project/eval/set_a_dev.json --extract-dir project/data/extract_dev --labels project/data/extract_dev/labels.json --schemas project/schemas --action project/config/action.json --agent project/eval/agent_scenarios.json --ingest --label review --out reports/review_new
.\.venv-1\Scripts\python.exe scripts/verify_deployment.py --base-url http://localhost:8005 --out reports/review_api_new.json --stage initial
docker compose -p ty5-review -f project/docker-compose.yml restart app
# Wait until /health returns status=ok before the restarted stage.
.\.venv-1\Scripts\python.exe scripts/verify_deployment.py --base-url http://localhost:8005 --out reports/review_api_new.json --stage restarted
docker compose -p ty5-review -f project/docker-compose.yml stop
Remove-Item Env:API_PORT
```

On a reused isolated action database, use a scenario COPY with new fictional
claim IDs, as retained in reports/phase2_release_final_20261114/agent_scenarios.json.
Do not change the official scenarios, clear payouts or overwrite saved reports.
The API smoke verifier requires unique output paths; its restarted stage updates
the report created by its initial stage.

## Isolated CPU envelope

The tested profile uses a separate Linux Ollama service and read-only existing
weights. Native host Ollama may remain running; its memory is outside this test.
Use a new name/report path for a new independent measurement.

```powershell
$env:API_PORT = '8006'
$env:OLLAMA_MODELS_HOST = Join-Path $env:USERPROFILE '.ollama/models'
$env:CPU_OLLAMA_IMAGE = 'ollama/ollama@sha256:910d0d8107b538fb0894e63163eb195de0cc7aefcbc666dc62d3b18f71124592'
docker compose -p ty5-review-cpu -f project/docker-compose.yml -f project/docker-compose.cpu-test.yml up --build -d
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8006 --wait-health 60 --set project/eval/set_a_dev.json --extract-dir project/data/extract_dev --labels project/data/extract_dev/labels.json --schemas project/schemas --action project/config/action.json --agent project/eval/agent_scenarios.json --ingest --label review_cpu --out reports/review_cpu_new
.\.venv-1\Scripts\python.exe scripts/capture_cpu_envelope.py --project ty5-review-cpu --out reports/review_cpu_new/metrics.json
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8006 --wait-health 60 --set project/eval/set_a_dev.json --schemas project/schemas --action project/config/action.json --skip-extract --label review_cpu_warm --out reports/review_cpu_warm_new
docker compose -p ty5-review-cpu -f project/docker-compose.yml -f project/docker-compose.cpu-test.yml stop
Remove-Item Env:API_PORT,Env:OLLAMA_MODELS_HOST,Env:CPU_OLLAMA_IMAGE
```

Record cgroup peaks before any restart (restart resets lifetime counters).
The 5.5 GiB limit excludes Windows/Linux VM/OS overhead; an actual8 GB host has
not been tested. Compare both first and warm QA, not just the best score.
After any restart, wait for API and Ollama readiness before probing model calls.

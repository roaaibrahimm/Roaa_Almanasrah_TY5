# Run and verify TY5-17

After shutdown, continue from [RESUME.md](RESUME.md). Sources, reports, commits,
models and named data volumes persist. Full stack also passed a5.5 GiB capped CPU
test without swap/OOM; see [resource evidence](../reports/cpu_envelope/README.md).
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

Wait for done=true and all17 files ready. Verified clean application checkout24b073a:17 ready,50 chunks,14 text/3 OCR, initial ingestion59.385 s; repeat1.067 s without duplicates. Build/start, all API paths and persistent actions/index after app restart passed. See [clean-checkout evidence](../reports/clean_clone/README.md). Verification used port8001 and an isolated Compose project to preserve existing services; no local.env was needed. Host model downloads/Docker caches already existed. Health is liveness and does not check dependencies. On Linux start host Ollama with OLLAMA_HOST=0.0.0.0; Docker reaches host.docker.internal:11434. Tesseract ara+eng is included in the image. No cloud AI service is used.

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

Troubleshooting: inspect docker compose logs app; missing/down Ollama or Qdrant produces JSON 503 where used. Check Ollama tags and host reachability; PDF/OCR failures appear per file. API is a local training interface without authenticated identities; decisions create local payout records. Development targets are met in the release report; handwriting and some cross-language questions still need review. Use measured report values, not just passing tests.

The optional measured3b chat uses the same Qwen3 embedding: run
`scripts/pull_models.ps1 -Tier A` (or `bash scripts/pull_models.sh A`) and set
CHAT_MODEL=qwen2.5:3b in project/.env. BGE is an experiment, not a required runtime
download. Windows setup/download scripts fail on native-command errors; evaluation
returns the official harness exit code. Optional VLM downloads are for the separate
component experiment until a complete measured result justifies runtime integration.

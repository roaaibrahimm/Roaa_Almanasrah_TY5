# Start and verify TY5-17

**Prerequisites:** Git, Docker/Compose v2.24+, host Ollama, and Python 3.11+
for host tests. Docker includes Python and Tesseract Arabic/English. Download
dependencies/models once before offline use. Required weights total 1.625 GB;
no cloud inference. Tested host: i7-12700H/32 GB, CPU only. Physical 8 GB is unverified.

## Start (from a clean clone)

Start Docker Desktop/Engine and host Ollama (`ollama serve` if needed), then:

```bash
ollama pull qwen2.5:1.5b
ollama pull qwen3-embedding:0.6b
cd project
docker compose up --build -d
curl http://localhost:8000/health
curl -X POST http://localhost:8000/ingest -H 'Content-Type: application/json' -d '{}'
curl http://localhost:8000/ingest/status
```

PowerShell: use `curl.exe`. Wait for `done=true`, 17 files ready, 50 chunks
(14 text/3 OCR). `/health` is liveness, not model readiness. Linux host Ollama
must listen with `OLLAMA_HOST=0.0.0.0`; Docker reaches `host.docker.internal`.
No `.env` is required. Optional overrides use `project/.env.example`; never
commit `.env`. Source/config/schema mounts are read-only; action/index state
persists in named volumes. `docker compose stop` preserves them.

## Tests (PowerShell, repository root)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r project/requirements.txt -r project/requirements-dev.txt -r tools/harness/requirements.txt
.\.venv\Scripts\python.exe scripts/run_tests.py -q
```

In the existing development workspace use its complete `.venv-1` interpreter
instead of the older incomplete `.venv`; do not recreate environments merely
to rerun tests. Linux: use `bash scripts/setup_venv.sh`, then
`.venv/bin/python scripts/run_tests.py -q`. No model service needed for unit tests.

Fresh release: 146 tests (85 app + 61 harness), 27/27 Set A answers/citations,
81/90 fields, 6/6 agent and 26/26 API/restart checks. All 10 extraction documents
still reviewed. Set B/live change request unavailable; confidence is not calibrated.

Full Set A/action/restart and CPU commands: [VERIFICATION.md](VERIFICATION.md).
Use an isolated Compose name, unique output directory and fresh fictional
claim IDs; action evaluation creates local records and rejects repeat payouts.
Models/settings: [MODELS.md](MODELS.md). Results: [EVALUATION.md](EVALUATION.md).

Troubleshooting: `docker compose logs app`; check host Ollama tags/reachability
and per-file ingest status. Dependency failures return JSON 503. Native fallback:
`scripts/run_local.ps1`/`.sh` requires local Tesseract ara+eng. The API is a
training interface without authenticated approvers or external money transfers.

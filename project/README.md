# project/: your Document Intelligence Assistant

Any internal structure is allowed as long as the API contract
(`../docs/API_CONTRACT.md`) is respected and `docker compose up --build -d` from this
folder starts it on port 8000.

```
project/
  app/
    main.py            FastAPI endpoints of the contract (501 until you build them)
    models.py          fixed request/response models (do not rename fields)
    config.py          settings from environment variables / .env
    logging_setup.py   one log format, level from LOG_LEVEL
    ...                your modules: ingestion, ocr, chunking, retrieval, answer, extraction, agent, store
  tests/               pytest (at least 8 meaningful tests, no Ollama or Docker needed)
  data/docs/           client documents      (copied from your client pack)
  data/extract_dev/    forms, receipts + labels.json (copied from your client pack)
  config/              roles.json, documents.json, action.json (copied from your client pack)
  schemas/             form.schema.json, receipt.schema.json (copied from your client pack)
  eval/                set_a_dev.json (copied from your client pack)
  Dockerfile, docker-compose.yml, .env.example, requirements.txt, requirements-dev.txt
```

Copy your pack in with `scripts/install_pack.sh <pack folder>` (or `scripts\install_pack.ps1`).

## Run

| How | Command (from the repo root unless stated) |
|---|---|
| Without Docker (Tier B, Qdrant local mode) | `scripts/run_local.sh` or `scripts\run_local.ps1` |
| With Docker (the delivered way to run it) | `cd project && docker compose up --build -d` |
| Tests | `cd project && python -m pytest` |
| Harness on Set A | `scripts/run_eval_set_a.sh` or `scripts\run_eval_set_a.ps1` |

Ollama always runs on the host. In Docker the app reaches it at
`http://host.docker.internal:11434` (set `OLLAMA_URL_DOCKER` in `.env` to change it). On Linux
start Ollama with `OLLAMA_HOST=0.0.0.0` so containers can reach it.

## Where to start

1. `config.py`: add your settings (chunk size, top k, thresholds) with defaults and document them in `.env.example`.
2. Ingestion (R1): one module that lists files, routes text vs scan, extracts per page, chunks, embeds and indexes with metadata.
3. `/ask` (R2): retrieval with the role filter, recency, the refusal rule, the prompt and the citations.
4. `/extract` (R3), `/agent` + actions (R4).
5. Measure every change with the harness on Set A and write it down in `deliverables/`.

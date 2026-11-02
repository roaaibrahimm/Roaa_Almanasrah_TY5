# Setup (one page maximum)

*Someone who has never seen your project must be able to start it and verify it in 10 minutes
from a clean clone, on a CPU machine with Docker and Ollama on the host (target: 8 cores,
32 GB RAM, no GPU).*

## Prerequisites
- Docker with compose plugin; Ollama on the host listening on `0.0.0.0` (Linux)
- Models (exact tags, see `MODELS.md`): `ollama pull TODO` ...
- Hardware tier I developed on: TODO (A / B / C)

## Start
```bash
git clone TODO && cd TODO
cd project
cp .env.example .env          # only if you need to change a default
docker compose up --build -d
curl http://localhost:8000/health        # {"status": "ok"}
curl -X POST http://localhost:8000/ingest -H "Content-Type: application/json" -d "{}"
curl http://localhost:8000/ingest/status # wait until "done": true (TODO: about N minutes)
```

## Verify
```bash
curl -X POST http://localhost:8000/ask -H "Content-Type: application/json" \
  -d '{"question": "TODO a Set A question", "role": "TODO"}'
python tools/harness/run_eval.py --set project/eval/set_a_dev.json --out reports/verify --limit 5
```
Expected: TODO (for example 5/5 answered, p50 about N s on my machine).

## Configuration
| Variable | Default | Meaning |
|---|---|---|
| CHAT_MODEL | TODO | |
| EMBED_MODEL | TODO | |
| TODO | | |

## Without Docker (if Docker fails)
TODO: `scripts/run_local.sh` ...

## Known limitations
- TODO

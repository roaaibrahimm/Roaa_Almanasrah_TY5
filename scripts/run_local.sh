#!/usr/bin/env bash
# Run the service WITHOUT Docker (Tier B friendly): Qdrant local mode in project/qdrant_data,
# Ollama on this machine. Run from the repo root: bash scripts/run_local.sh [port] [--reload]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/project"
[ -f .env ] || cp .env.example .env
export QDRANT_URL="${QDRANT_URL:-qdrant_data}"      # local mode, no server
PORT="${1:-8000}"
PY="$ROOT/.venv/bin/python"
[ -x "$PY" ] || { echo "Run bash scripts/setup_venv.sh first"; exit 1; }
curl -s -m 3 http://localhost:11434/api/tags >/dev/null || echo "WARNING: Ollama does not answer on http://localhost:11434 (ollama serve)"
echo "API on http://127.0.0.1:$PORT  (docs: /docs). Ctrl+C to stop."
exec "$PY" -m uvicorn app.main:app --host 127.0.0.1 --port "$PORT" ${2:-}

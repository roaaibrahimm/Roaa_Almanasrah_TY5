#!/usr/bin/env bash
# Run the harness on Set A against the running service. From the repo root:
#   bash scripts/run_eval_set_a.sh baseline [--ingest] [--compare reports/set_a_baseline/report.json] [--agent my_agent.json]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
LABEL="${1:-run}"; shift || true
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python
EXTRA=()
[ -f project/data/extract_dev/labels.json ] && EXTRA+=(--labels project/data/extract_dev/labels.json)
exec "$PY" tools/harness/run_eval.py --wait-health 60 --base-url "${TY5_BASE_URL:-http://localhost:8000}" \
  --set project/eval/set_a_dev.json --extract-dir project/data/extract_dev \
  --schemas project/schemas --action project/config/action.json \
  --label "$LABEL" --out "reports/set_a_$LABEL" ${EXTRA[@]+"${EXTRA[@]}"} "$@"

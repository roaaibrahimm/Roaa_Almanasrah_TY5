#!/usr/bin/env bash
# Copy your client pack into project/ (data, config, schemas, eval).
#   bash scripts/install_pack.sh /path/to/TY5-07
set -euo pipefail
PACK="${1:?usage: install_pack.sh <client pack folder>}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
[ -f "$PACK/config/roles.json" ] || { echo "$PACK does not look like a client pack (config/roles.json missing)"; exit 1; }
for sub in data config schemas eval; do
  if [ -d "$PACK/$sub" ]; then mkdir -p "$ROOT/project/$sub"; cp -R "$PACK/$sub/." "$ROOT/project/$sub/"; echo "copied $sub"; fi
done
echo "Pack installed in project/."

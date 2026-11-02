#!/usr/bin/env bash
# Runs once when the codespace is created: Tesseract (ara+eng), Ollama, Tier B models, venv.
# Takes 5 to 10 minutes. Log: /tmp/postCreate.log
set -euo pipefail
exec > >(tee -a /tmp/postCreate.log) 2>&1
cd "$(dirname "$0")/.."

echo "== Tesseract with Arabic and English"
sudo apt-get update
sudo apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-ara tesseract-ocr-eng
tesseract --list-langs

echo "== Ollama"
if ! command -v ollama >/dev/null; then
  curl -fsSL https://ollama.com/install.sh | sh
fi
bash .devcontainer/post_start.sh
for i in $(seq 1 30); do curl -s http://localhost:11434/api/tags >/dev/null && break; sleep 2; done

echo "== Models for tier ${TIER:-B}"
bash scripts/pull_models.sh "${TIER:-B}"

echo "== Python venv"
bash scripts/setup_venv.sh
sed -i 's/^CHAT_MODEL=.*/CHAT_MODEL=qwen2.5:1.5b/; s/^EMBED_MODEL=.*/EMBED_MODEL=qwen3-embedding:0.6b/' project/.env

echo "== Done. Next: bash scripts/install_pack.sh <your pack folder>, then bash scripts/run_local.sh"

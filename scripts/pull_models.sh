#!/usr/bin/env bash
# Pull the Ollama models of a hardware tier (README section 4).  bash scripts/pull_models.sh B [vlm]
#   Tier A (16 GB+ RAM): qwen2.5:3b + qwen3-embedding:0.6b       (about 2.57 GB)
#   Tier B (8 GB RAM):   qwen2.5:1.5b + qwen3-embedding:0.6b       (about 1.6 GB)
#   vlm (Tier A only):   qwen3-vl:2b-instruct (the default tag is a thinking model: too slow on CPU)
set -euo pipefail
TIER=${1:-B}
command -v ollama >/dev/null || { echo "Ollama is not installed: https://ollama.com/download"; exit 1; }
if [ "$TIER" = "A" ]; then MODELS="qwen2.5:3b qwen3-embedding:0.6b"; else MODELS="qwen2.5:1.5b qwen3-embedding:0.6b"; fi
[ "${2:-}" = "vlm" ] && MODELS="$MODELS qwen3-vl:2b-instruct"
for m in $MODELS; do echo "ollama pull $m"; ollama pull "$m"; done
ollama list
echo "Write the exact tags and sizes above into deliverables/MODELS.md and set CHAT_MODEL / EMBED_MODEL in project/.env"

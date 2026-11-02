#!/usr/bin/env bash
# Runs every time the codespace starts: start Ollama in the background (listening on 0.0.0.0
# so that containers started with Docker in Docker reach it through host.docker.internal).
if command -v ollama >/dev/null && ! curl -s -m 2 http://localhost:11434/api/tags >/dev/null; then
  OLLAMA_HOST=0.0.0.0 nohup ollama serve > /tmp/ollama.log 2>&1 &
  echo "ollama serve started (log: /tmp/ollama.log)"
fi

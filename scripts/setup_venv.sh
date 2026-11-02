#!/usr/bin/env bash
# Create .venv at the repo root and install the project, test and harness dependencies.
# Run from the repo root:   bash scripts/setup_venv.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
[ -d .venv ] || { echo "Creating .venv with $($PY --version)"; $PY -m venv .venv; }
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r project/requirements.txt -r project/requirements-dev.txt -r tools/harness/requirements.txt
[ -f project/.env ] || { cp project/.env.example project/.env; echo "Created project/.env"; }
if command -v tesseract >/dev/null; then
  echo "Tesseract languages:"; tesseract --list-langs
else
  echo "WARNING: tesseract not found. Ubuntu/Debian: sudo apt install tesseract-ocr tesseract-ocr-ara tesseract-ocr-eng ; macOS: brew install tesseract tesseract-lang"
fi
echo "Done. Activate with: source .venv/bin/activate"

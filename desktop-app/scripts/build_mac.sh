#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON_BIN="${PYTHON_BIN:-python3}"
"$PYTHON_BIN" -m PyInstaller --noconfirm --clean --windowed \
  --name "DeLaBuenaCatalogos" \
  --add-data "assets:assets" \
  run_app.py

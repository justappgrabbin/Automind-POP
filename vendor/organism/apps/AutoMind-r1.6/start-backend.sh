#!/usr/bin/env bash
set -euo pipefail
bundle_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export RESONANCE_DATA_ROOT="${RESONANCE_DATA_ROOT:-$bundle_dir/data}"
mkdir -p -- "$RESONANCE_DATA_ROOT"
RESONANCE_DATA_ROOT="$(cd -- "$RESONANCE_DATA_ROOT" && pwd)"
export RESONANCE_DB="${RESONANCE_DB:-$RESONANCE_DATA_ROOT/resonance.db}"
export RESONANCE_MODEL_ROOT="${RESONANCE_MODEL_ROOT:-$RESONANCE_DATA_ROOT/models}"
export RESONANCE_SEARCH_ROOT="${RESONANCE_SEARCH_ROOT:-$RESONANCE_DATA_ROOT/searches}"
export HF_HOME="${HF_HOME:-$RESONANCE_DATA_ROOT/huggingface}"
export RESONANCE_MODEL_AUTO_DOWNLOAD="${RESONANCE_MODEL_AUTO_DOWNLOAD:-0}"
cd -- "$bundle_dir/app"
exec "${AUTOMIND_PYTHON:-python3}" -m uvicorn automind.resonance.api:app \
  --host 127.0.0.1 --port "${PORT:-8000}"

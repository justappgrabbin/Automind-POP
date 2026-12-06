#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m pip install -r resonance-requirements.txt
export RESONANCE_DB="${RESONANCE_DB:-/tmp/automind-resonance.db}"
exec python3 -m uvicorn automind.resonance.api:app --host 0.0.0.0 --port "${PORT:-8000}"

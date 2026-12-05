#!/usr/bin/env bash
# Prepare every part of AutoMind on Linux (Node 22+, Python 3.11+, git; Docker optional but
# required for Synthia's isolated code execution). Safe to run again; it only fills in what is missing.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
py="${PYTHON:-python3}"

echo "== Donor sources (git submodules, pinned)"
git submodule update --init --recursive || echo "Some submodules could not be fetched; see above."

echo "== Resonance Network r1.6 (Python env .venv-resonance)"
[ -x .venv-resonance/bin/python ] || "$py" -m venv .venv-resonance
.venv-resonance/bin/pip install -q -r vendor/resonance/resonance-requirements.txt \
  'jsonschema==4.19.2' 'pandas>=2.2.2,<3' requests reportlab
(cd vendor/resonance/sources/here-evidence-memory && npm ci --no-audit --no-fund && npm run build)
(cd vendor/resonance/sources/bazi-profile/engine/bazi-engineering && npm ci --no-audit --no-fund)

echo "== Computer Bridge r1.1 (Python env .venv-computer, dashboard build)"
[ -x .venv-computer/bin/python ] || "$py" -m venv .venv-computer
.venv-computer/bin/pip install -q -r vendor/computer-bridge/computer/requirements.txt
(cd vendor/computer-bridge && npm ci --no-audit --no-fund && npm run build)

echo "== Synthia organism (Node, desktop shell build)"
npm --prefix vendor/organism/computer ci --no-audit --no-fund
npm --prefix vendor/organism/computer/shell/kimi-linux ci --no-audit --no-fund
npm --prefix vendor/organism/computer/shell/kimi-linux run build

echo "== Autoassembler (built as an AutoMind room)"
(cd vendor/autoassembler && npm install --legacy-peer-deps --no-audit --no-fund && npx vite build --base=/rooms/autoassembler/)

echo "== Synthia isolated execution worker (Docker)"
image="$(grep -o "NODE_IMAGE = '[^']*'" vendor/organism/computer/services/construction-worker.mjs | cut -d"'" -f2)"
if docker info >/dev/null 2>&1; then docker pull "$image"; else echo "Docker is not running: Synthia will refuse to execute code until '$image' is pulled."; fi

echo
echo "Ready. Start AutoMind with:  npm start   then open http://127.0.0.1:8787"

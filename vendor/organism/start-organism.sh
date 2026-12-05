#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
data="${ORGANISM_DATA_ROOT:-$root/local-data/organism}"
port="${SYNTHIA_AUTOMIND_PORT:-8000}"
computer_port="${SYNTHIA_PORT:-8765}"
automind="$root/apps/AutoMind-r1.6"
python="${AUTOMIND_PYTHON:-$automind/.venv/bin/python}"
if [[ ! -x "$python" ]]; then
    printf 'AutoMind Python environment is missing: %s\nSee apps/AutoMind-r1.6/BACKEND.md.\n' "$python" >&2
    exit 1
fi
if [[ ! "$port" =~ ^[1-9][0-9]{0,4}$ || ! "$computer_port" =~ ^[1-9][0-9]{0,4}$ ]] || (( port > 65535 || computer_port > 65535 || port == computer_port )); then
    printf 'Choose a valid, distinct SYNTHIA_AUTOMIND_PORT.\n' >&2
    exit 1
fi
python="$(cd -- "$(dirname -- "$python")" && pwd)/$(basename -- "$python")"
mkdir -p -- "$data"
data="$(cd -- "$data" && pwd)"
RESONANCE_DATA_ROOT="${RESONANCE_DATA_ROOT:-$data/automind}" \
    AUTOMIND_PYTHON="$python" PORT="$port" bash "$automind/start-backend.sh" &
automind_pid=$!
SYNTHIA_DATA_DIR="${SYNTHIA_DATA_DIR:-$data/computer}" \
    SYNTHIA_AUTOMIND_PORT="$port" sh "$root/start-synthia.sh" &
computer_pid=$!
cleanup() {
    kill "$automind_pid" "$computer_pid" 2>/dev/null || true
    wait "$automind_pid" "$computer_pid" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
wait -n "$automind_pid" "$computer_pid"

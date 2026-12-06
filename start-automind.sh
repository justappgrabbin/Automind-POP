#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
export AUTOMIND_HOME="${AUTOMIND_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/automind}"
export RESONANCE_DATA_ROOT="${RESONANCE_DATA_ROOT:-$AUTOMIND_HOME/resonance}"
export RESONANCE_DB="${RESONANCE_DB:-$RESONANCE_DATA_ROOT/resonance.db}"
export RESONANCE_MODEL_AUTO_DOWNLOAD="${RESONANCE_MODEL_AUTO_DOWNLOAD:-0}"
export COMPUTER_DATA_DIR="${COMPUTER_DATA_DIR:-$AUTOMIND_HOME/computer}"
export AUTOMIND_DATA_DIR="${AUTOMIND_DATA_DIR:-$AUTOMIND_HOME/operator}"
mkdir -p "$RESONANCE_DATA_ROOT" "$COMPUTER_DATA_DIR" "$AUTOMIND_DATA_DIR"
# Operator tokens persist across restarts (the phone companion pairs with the agent token).
for t in owner agent; do f="$AUTOMIND_DATA_DIR/.$t-token"; [ -s "$f" ] || (umask 077; head -c 32 /dev/urandom | base64 | tr -d '/+=\n' > "$f"); done
export AUTOMIND_OWNER_TOKEN="${AUTOMIND_OWNER_TOKEN:-$(cat "$AUTOMIND_DATA_DIR/.owner-token")}"
export AUTOMIND_AGENT_TOKEN="${AUTOMIND_AGENT_TOKEN:-$(cat "$AUTOMIND_DATA_DIR/.agent-token")}"
export DASHBOARD_URL="${DASHBOARD_URL:-http://127.0.0.1:${PORT:-6969}/computer}"
export COMPUTER_PUBLIC_URL="${COMPUTER_PUBLIC_URL:-$DASHBOARD_URL}"
export RESONANCE_SEARCH_ROOT="${RESONANCE_SEARCH_ROOT:-$RESONANCE_DATA_ROOT/searches}"
exec "${PYTHON:-python3}" -m uvicorn unified.app:app --host "${AUTOMIND_HOST:-127.0.0.1}" --port "${PORT:-6969}"

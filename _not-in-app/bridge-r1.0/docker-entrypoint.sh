#!/bin/sh
set -eu

if [ -z "${COMPUTER_TOKEN:-}" ] || [ -z "${AGENT_TOKEN:-}" ]; then
  echo "COMPUTER_TOKEN and AGENT_TOKEN must be configured in .env" >&2
  exit 1
fi
if [ "$COMPUTER_TOKEN" = "$AGENT_TOKEN" ]; then
  echo "Owner and agent tokens must be different" >&2
  exit 1
fi

python -m computer.mcp_server &
MCP_PID=$!
python -m uvicorn computer.api:app --host 0.0.0.0 --port 8787 &
API_PID=$!

stop() {
  kill -TERM "$API_PID" "$MCP_PID" 2>/dev/null || true
  wait "$API_PID" "$MCP_PID" 2>/dev/null || true
}
trap stop TERM INT

wait "$API_PID"

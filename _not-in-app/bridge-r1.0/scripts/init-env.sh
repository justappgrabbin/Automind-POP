#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ -e .env ]; then
  echo ".env already exists; refusing to replace it" >&2
  exit 1
fi
umask 077
python3 - <<'PY'
import secrets
from pathlib import Path
owner = secrets.token_urlsafe(36)
agent = secrets.token_urlsafe(36)
content = Path('.env.example').read_text()
content = content.replace('replace-with-a-long-random-owner-token', owner)
content = content.replace('replace-with-a-different-long-random-agent-token', agent)
Path('.env').write_text(content)
print('Created .env with separate random owner and agent tokens.')
print('Keep the owner token in the dashboard; give only the agent token to MCP clients.')
PY

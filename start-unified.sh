#!/usr/bin/env bash
# Start all of AutoMind as one app on one port: the phone OS home, the POP workspace,
# and the Resonance, Computer Bridge, Synthia, Autoassembler and r65 rooms.
#
# build-automind-apk.sh packs this file into the phone's Linux runtime and the app's
# launcher runs it with AUTOMIND_DATA_ROOT=/data/pop. It works the same on a computer:
#   bash start-unified.sh
# It adds nothing of its own: it settles the environment, then hands over to
# scripts/start-automind.mjs, the same start that `npm start` uses.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd -- "$root"

command -v node >/dev/null || { echo 'AutoMind needs Node 22 or newer on PATH.' >&2; exit 1; }
node_major="$(node -p 'process.versions.node.split(".")[0]')"
(( node_major >= 22 )) || { echo "AutoMind needs Node 22 or newer; found $(node --version)." >&2; exit 1; }

# One front door. The phone app waits on 127.0.0.1:8787/api/status, so an outside PORT
# (for example a part's own port) must not move it. AUTOMIND_FRONT_PORT changes it on purpose.
export PORT="${AUTOMIND_FRONT_PORT:-8787}"
export AUTOMIND_HOST="${AUTOMIND_HOST:-127.0.0.1}"

# Every part keeps its data under one root; automind-server gives each part its own folder.
export AUTOMIND_DATA_ROOT="${AUTOMIND_DATA_ROOT:-$root/local-data/automind}"
mkdir -p -- "$AUTOMIND_DATA_ROOT"
AUTOMIND_DATA_ROOT="$(cd -- "$AUTOMIND_DATA_ROOT" && pwd)"
export AUTOMIND_DATA_ROOT
# An outer Resonance data path would split Resonance's records from the rest of AutoMind.
unset RESONANCE_DATA_ROOT RESONANCE_DB

# The phone image keeps AutoMind r1.6 flat (its app tree is the bundle folder itself), while
# its original launcher looks for an app/ child. build-automind-apk.sh leaves that child to
# startup, so add it here only when that flat layout is found and the child is missing.
r16="$root/vendor/organism/apps/AutoMind-r1.6"
if [[ -d "$r16/automind" && ! -e "$r16/app" ]]; then
    ln -s . "$r16/app" 2>/dev/null || echo "AutoMind r1.6 app link could not be added; its own launcher may not start." >&2
fi

echo "AutoMind data: $AUTOMIND_DATA_ROOT"
exec node "$root/scripts/start-automind.mjs"

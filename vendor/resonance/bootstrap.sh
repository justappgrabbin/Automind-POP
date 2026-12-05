#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
WORK="$ROOT/.bootstrap-tmp"
mkdir -p "$WORK"

AUTOMIND_COMMIT="1a1ba234ee2bd1e831c6757cd2ec01c2e4ccf52e"
if [ ! -f "$ROOT/automind/agent.py" ]; then
  rm -rf "$WORK/automind"
  git clone --filter=blob:none https://github.com/zjunlp/AutoMind.git "$WORK/automind"
  git -C "$WORK/automind" checkout "$AUTOMIND_COMMIT"
  cp -Rn "$WORK/automind/." "$ROOT/"
  cp "$WORK/automind/README.md" "$ROOT/README-AutoMind-original.md"
fi

clone_source() {
  local repository="$1" commit="$2" destination="$3"
  if [ ! -d "$destination" ]; then
    git clone --filter=blob:none "$repository" "$destination"
    git -C "$destination" checkout "$commit"
    rm -rf "$destination/.git"
  fi
}

clone_source "https://github.com/joyozhang333-lgtm/sage-coach" "7b60a7d11360a910fe4647d2b661aa853639dfc3" "$ROOT/sources/sage-coach"
clone_source "https://github.com/joyozhang333-lgtm/here-evidence-memory.git" "651b39f93cd248c2c603765239cb9bfd5c67aee8" "$ROOT/sources/here-evidence-memory"
clone_source "https://github.com/joyozhang333-lgtm/decision-cabinet" "c2b1451ac7a7fd2498fb50413fd35d92d752126b" "$ROOT/sources/decision-cabinet"
clone_source "https://github.com/joyozhang333-lgtm/bazi-profile" "0681c16c92488a7da6b5cab9d6dcc5714658a94d" "$ROOT/sources/bazi-profile"
clone_source "https://github.com/yys5584/mylife-vault.git" "39dad64cc42695a3de75ec93253527cd4cb0f2d1" "$ROOT/sources/mylife-vault"

if [ ! -f "$ROOT/sources/here-evidence-memory/dist/index.js" ]; then
  npm ci --prefix "$ROOT/sources/here-evidence-memory"
  npm run build --prefix "$ROOT/sources/here-evidence-memory"
fi
if [ ! -d "$ROOT/sources/bazi-profile/engine/bazi-engineering/node_modules" ]; then
  npm ci --omit=dev --prefix "$ROOT/sources/bazi-profile/engine/bazi-engineering"
fi
python3 "$ROOT/scripts/restore_knowledge.py" "$ROOT"
rm -rf "$WORK"
printf '\nr1.3 source bootstrap complete. Run: bash start-resonance.sh\n'

from __future__ import annotations

import os
import secrets
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("AUTOMIND_DATA_DIR", ROOT / "data")).resolve()
WORKSPACES = DATA_DIR / "workspaces"
ARTIFACTS = DATA_DIR / "artifacts"
OBSERVATIONS = DATA_DIR / "observations"
UPDATES = DATA_DIR / "updates"
RELEASES = DATA_DIR / "releases"
DATABASE = DATA_DIR / "operator.db"
AUDIT_LOG = DATA_DIR / "audit.jsonl"
DIST_DIR = ROOT / "dist"

for directory in (DATA_DIR, WORKSPACES, ARTIFACTS, OBSERVATIONS, UPDATES, RELEASES):
    directory.mkdir(parents=True, exist_ok=True)

OWNER_TOKEN = os.getenv("AUTOMIND_OWNER_TOKEN") or secrets.token_urlsafe(32)
AGENT_TOKEN = os.getenv("AUTOMIND_AGENT_TOKEN") or secrets.token_urlsafe(32)
EPHEMERAL_TOKENS = not os.getenv("AUTOMIND_OWNER_TOKEN")
MAX_UPLOAD_BYTES = int(os.getenv("AUTOMIND_MAX_UPLOAD_BYTES", str(100 * 1024 * 1024)))
COMMAND_TIMEOUT = int(os.getenv("AUTOMIND_COMMAND_TIMEOUT", "600"))
AUTOMIND_BASE_URL = os.getenv("AUTOMIND_BASE_URL", "").rstrip("/")
EXCLUDED_PACKAGES = {
    item.strip()
    for item in os.getenv("AUTOMIND_EXCLUDED_PACKAGES", "").split(",")
    if item.strip()
}

PROVIDER_DEFAULTS = {
    "kimi": {
        "label": "Kimi / Moonshot",
        "kind": "openai",
        "base_url": "https://api.moonshot.ai/v1",
        "model": "kimi-k2.5",
        "key_env": "MOONSHOT_API_KEY",
        "strengths": ["code", "plan", "research", "vision"],
    },
    "openai": {
        "label": "OpenAI",
        "kind": "openai",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-5.2",
        "key_env": "OPENAI_API_KEY",
        "strengths": ["code", "plan", "vision"],
    },
    "anthropic": {
        "label": "Anthropic",
        "kind": "anthropic",
        "base_url": "https://api.anthropic.com/v1",
        "model": "claude-sonnet-4-5",
        "key_env": "ANTHROPIC_API_KEY",
        "strengths": ["code", "review", "plan"],
    },
    "xai": {
        "label": "xAI",
        "kind": "openai",
        "base_url": "https://api.x.ai/v1",
        "model": "grok-4",
        "key_env": "XAI_API_KEY",
        "strengths": ["research", "review", "plan"],
    },
    "local": {
        "label": "Local OpenAI-compatible",
        "kind": "openai",
        "base_url": os.getenv("LOCAL_PROVIDER_URL", "http://127.0.0.1:11434/v1"),
        "model": os.getenv("LOCAL_PROVIDER_MODEL", "qwen2.5-coder"),
        "key_env": "LOCAL_PROVIDER_API_KEY",
        "strengths": ["code", "private", "offline"],
    },
}

from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
from pathlib import Path
from typing import Any

from fastapi import Header, HTTPException

from .config import AGENT_TOKEN, OWNER_TOKEN


def new_id(prefix: str) -> str:
    return f"{prefix}_{secrets.token_hex(8)}"


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def constant_time_equals(left: str, right: str) -> bool:
    return hmac.compare_digest(left.encode(), right.encode())


def require_owner(x_automind_token: str = Header(default="")) -> str:
    if not constant_time_equals(x_automind_token, OWNER_TOKEN):
        raise HTTPException(status_code=401, detail="Owner authorization required")
    return "owner"


def require_agent(x_automind_token: str = Header(default="")) -> str:
    if not constant_time_equals(x_automind_token, AGENT_TOKEN) and not constant_time_equals(
        x_automind_token, OWNER_TOKEN
    ):
        raise HTTPException(status_code=401, detail="Agent or owner authorization required")
    return "agent"


def safe_child(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    if candidate != root and root not in candidate.parents:
        raise HTTPException(status_code=400, detail="Path leaves the assigned workspace")
    return candidate


_SECRET_PATTERNS = [
    re.compile(r"(?i)(bearer\s+)[a-z0-9._~+/=-]+"),
    re.compile(r"(?i)((?:api[_-]?key|token|password|secret)\s*[:=]\s*)([^\s,;]+)"),
]


def redact(text: str) -> str:
    result = text
    for pattern in _SECRET_PATTERNS:
        result = pattern.sub(lambda match: f"{match.group(1)}<redacted>", result)
    return result

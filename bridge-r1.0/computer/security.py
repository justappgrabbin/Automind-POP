from __future__ import annotations

import re
import secrets
from pathlib import Path

from fastapi import Header, HTTPException, status

from .config import get_settings


RISKY_COMMAND = re.compile(
    r"(?:\bsudo\b|\bgit\s+push\b|\bnpm\s+publish\b|\byarn\s+publish\b|"
    r"\bdocker\s+(?:rm|rmi|system|volume|network)|\bshutdown\b|\breboot\b|"
    r"\bmkfs(?:\.|\b)|\bdd\s+if=|\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+/(?:\s|$))",
    re.IGNORECASE,
)


def command_requires_approval(command: str) -> bool:
    return bool(RISKY_COMMAND.search(command))


def require_admin(authorization: str = Header(default="")) -> str:
    expected = get_settings().admin_token
    supplied = authorization.removeprefix("Bearer ").strip()
    if not supplied or not secrets.compare_digest(supplied, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid computer access token is required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return "owner"


def safe_path(root: Path, requested: str = "", *, allow_root: bool = False) -> Path:
    if "\x00" in requested:
        raise HTTPException(status_code=400, detail="Invalid path")
    candidate = (root / requested).resolve() if requested else root.resolve()
    root_resolved = root.resolve()
    try:
        candidate.relative_to(root_resolved)
    except ValueError as exc:
        raise HTTPException(status_code=403, detail="Path escapes the assigned workspace") from exc
    if candidate == root_resolved and not allow_root:
        raise HTTPException(status_code=400, detail="A file or directory path is required")
    return candidate


def assert_agent_token(authorization: str | None) -> None:
    supplied = (authorization or "").removeprefix("Bearer ").strip()
    if not supplied or not secrets.compare_digest(supplied, get_settings().agent_token):
        raise PermissionError("Valid agent credentials required")

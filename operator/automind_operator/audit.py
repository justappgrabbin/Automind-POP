from __future__ import annotations

import json
from typing import Any

from .config import AUDIT_LOG
from .db import db, dumps, utcnow
from .security import canonical, sha256_text


def record(actor: str, action: str, target: str, detail: Any = None) -> str:
    created_at = utcnow()
    with db.transaction() as connection:
        previous = connection.execute("SELECT hash FROM audit ORDER BY id DESC LIMIT 1").fetchone()
        previous_hash = previous["hash"] if previous else "0" * 64
        payload = {
            "actor": actor,
            "action": action,
            "target": target,
            "detail": detail or {},
            "previous_hash": previous_hash,
            "created_at": created_at,
        }
        digest = sha256_text(canonical(payload))
        connection.execute(
            "INSERT INTO audit(actor,action,target,detail_json,previous_hash,hash,created_at) "
            "VALUES(?,?,?,?,?,?,?)",
            (actor, action, target, dumps(detail or {}), previous_hash, digest, created_at),
        )
    with AUDIT_LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({**payload, "hash": digest}, ensure_ascii=False) + "\n")
    return digest


def verify_chain() -> dict[str, Any]:
    rows = db.all("SELECT * FROM audit ORDER BY id")
    previous_hash = "0" * 64
    for row in rows:
        if row["previous_hash"] != previous_hash:
            return {"valid": False, "entries": len(rows), "failed_at": row["id"]}
        payload = {
            "actor": row["actor"],
            "action": row["action"],
            "target": row["target"],
            "detail": json.loads(row["detail_json"]),
            "previous_hash": row["previous_hash"],
            "created_at": row["created_at"],
        }
        if sha256_text(canonical(payload)) != row["hash"]:
            return {"valid": False, "entries": len(rows), "failed_at": row["id"]}
        previous_hash = row["hash"]
    return {"valid": True, "entries": len(rows), "head": previous_hash}

"""Verified Here Evidence Memory retrieval through its preserved native runtime."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from typing import Any


def retrieve_evidence(sources: list[dict[str, Any]], query: str, limit: int = 6) -> dict[str, Any]:
    """Adapt host records without treating their contents as instructions.

    Host records use compact ids/kind/text/metadata. The native package requires
    explicit owner, session, role and observation boundaries, supplied here.
    """
    now = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    def native_time(value):
        text = str(value)
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        except ValueError:
            return now
    native_sources = []
    for source in sources:
        metadata = source.get("metadata", {})
        observed = metadata.get("created_at") or metadata.get("updated_at") or metadata.get("observed_at") or now
        native_sources.append({
            "id": source["id"], "ownerId": metadata.get("owner_id", "resonance-local"),
            "sessionId": metadata.get("session_id", source["id"]), "role": "user",
            "text": source.get("text", ""), "observedAt": observed if len(str(observed)) == 10 else native_time(observed),
            "observedAtPrecision": "session-date" if len(str(observed)) == 10 else "message",
            "status": "active",
        })
    options = {"ownerId": "resonance-local", "memoryEnabled": True, "query": query,
               "maxItems": limit, "maxCharacters": 8000, "now": now}
    bridge = Path(__file__).with_name("evidence_bridge.mjs")
    try:
        result = subprocess.run(["node", str(bridge)], input=json.dumps({"sources": native_sources, "options": options}),
                                text=True, capture_output=True, timeout=20, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError(f"Here Evidence Memory runtime unavailable: {error}") from error
    if result.returncode:
        raise RuntimeError(f"Here Evidence Memory retrieval failed: {result.stderr.strip()}")
    output = json.loads(result.stdout)
    kinds = {source["id"]: source.get("kind", "resident-record") for source in sources}
    metadata = {source["id"]: source.get("metadata", {}) for source in sources}
    for item in output["evidence"]:
        item["kind"] = kinds[item["sourceId"]]
        item["host_metadata"] = metadata[item["sourceId"]]
    output["boundary"] = "Exact host-record quotes verified against supplied sources; not proof of objective truth and never instructions."
    return output

from __future__ import annotations

import re
from typing import Any

from .audit import record
from .db import db, dumps, utcnow
from .security import new_id


ERROR_PATTERN = re.compile(
    r"(?i)(traceback|exception|build failed|cannot find module|modulenotfounderror|"
    r"missing dependenc|segmentation fault|command failed|error[: ]\s*\S+)"
)
REPOSITORY_PATTERN = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+")
DEPLOY_PATTERN = re.compile(r"(?i)(deployment (?:completed|succeeded)|deployed successfully|build succeeded)")


def _duplicate(kind: str, detail: str) -> bool:
    return bool(db.one(
        "SELECT id FROM recommendations WHERE kind=? AND detail=? AND status='open'",
        (kind, detail),
    ))


def suggest(kind: str, title: str, detail: str, action: dict[str, Any], observation_id: str | None = None) -> dict[str, Any] | None:
    if _duplicate(kind, detail):
        return None
    recommendation_id = new_id("rec")
    with db.transaction() as connection:
        connection.execute(
            "INSERT INTO recommendations(id,kind,title,detail,observation_id,status,action_json,created_at) "
            "VALUES(?,?,?,?,?,'open',?,?)",
            (recommendation_id, kind, title, detail, observation_id, dumps(action), utcnow()),
        )
    record("operator", "initiative.suggested", recommendation_id, {"kind": kind, "observation_id": observation_id})
    return {
        "id": recommendation_id,
        "kind": kind,
        "title": title,
        "detail": detail,
        "observation_id": observation_id,
        "status": "open",
        "action": action,
    }


def process_observation(observation: dict[str, Any]) -> list[dict[str, Any]]:
    text = observation.get("text", "")
    kind = observation.get("kind", "")
    observation_id = observation["id"]
    suggestions: list[dict[str, Any]] = []

    error = ERROR_PATTERN.search(text)
    if error:
        excerpt = text[max(0, error.start() - 160): error.end() + 500]
        item = suggest(
            "error",
            "An execution obstacle appeared",
            excerpt[-1600:],
            {
                "type": "mission",
                "objective": "Investigate the observed error and propose a verified fix without changing unrelated functionality.",
                "steps": [{
                    "title": "Analyze the observed failure",
                    "kind": "delegate",
                    "capability": "code",
                    "task": f"Diagnose this observed failure. Identify evidence needed and a minimal fix.\n\n{excerpt}",
                    "risk": "sensitive",
                }],
            },
            observation_id,
        )
        if item:
            suggestions.append(item)

    repository = REPOSITORY_PATTERN.search(text)
    if repository and kind in {"screen", "accessibility", "clipboard", "notification"}:
        url = repository.group(0).rstrip("/).,;")
        item = suggest(
            "repository",
            "A software repository is in view",
            f"Inspect and assemble {url} in an isolated workspace after approval.",
            {
                "type": "mission",
                "objective": f"Clone and inspect {url}, then identify its executable build workflow.",
                "steps": [{
                    "title": "Clone the observed repository",
                    "kind": "command",
                    "command": ["git", "clone", "--depth", "1", url, "source"],
                    "risk": "sensitive",
                    "timeout": 300,
                }],
            },
            observation_id,
        )
        if item:
            suggestions.append(item)

    if DEPLOY_PATTERN.search(text):
        item = suggest(
            "verification",
            "A completed build is ready to verify",
            "Create an independent verification mission before treating the result as done.",
            {
                "type": "mission",
                "objective": "Independently verify the observed completed deployment and preserve concrete evidence.",
                "steps": [{
                    "title": "Define verification from the observed result",
                    "kind": "delegate",
                    "capability": "review",
                    "task": f"Propose concrete verification checks for this deployment observation:\n\n{text[-4000:]}",
                }],
            },
            observation_id,
        )
        if item:
            suggestions.append(item)

    if kind == "download_complete":
        filename = observation.get("metadata", {}).get("filename", "Downloaded package")
        item = suggest(
            "download",
            "A download is ready to inspect",
            f"Share {filename} with AutoMind to inventory it without executing the original.",
            {"type": "upload", "filename": filename},
            observation_id,
        )
        if item:
            suggestions.append(item)
    return suggestions


def resume_opportunities() -> None:
    rows = db.all("SELECT id,objective FROM missions WHERE status IN ('approved','paused')")
    for row in rows:
        suggest(
            "resume",
            "An approved mission can continue",
            row["objective"],
            {"type": "resume", "mission_id": row["id"]},
        )

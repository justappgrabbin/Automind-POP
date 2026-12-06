from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from .audit import record
from .config import WORKSPACES
from .db import db, dumps, loads, utcnow
from .schemas import MissionInput
from .security import canonical, new_id, sha256_text


def plan_hash(objective: str, steps: list[dict[str, Any]]) -> str:
    return sha256_text(canonical({"objective": objective, "steps": steps}))


def normalize_steps(mission: MissionInput) -> list[dict[str, Any]]:
    source = mission.steps
    if not source:
        source = [
            MissionInput(
                objective=mission.objective,
                steps=[],
            ).steps
        ]
        return [
            {
                "id": new_id("step"),
                "title": "Delegate objective to the selected provider",
                "kind": "delegate",
                "command": [],
                "cwd": ".",
                "task": mission.objective,
                "provider": "auto",
                "capability": "code",
                "timeout": 600,
                "risk": "sensitive",
                "config": {},
            }
        ]
    return [
        {
            "id": new_id("step"),
            **step.model_dump(),
        }
        for step in source
    ]


def create_mission(mission: MissionInput, actor: str = "owner") -> dict[str, Any]:
    mission_id = new_id("mission")
    steps = normalize_steps(mission)
    digest = plan_hash(mission.objective, steps)
    now = utcnow()
    workspace = WORKSPACES / mission_id
    workspace.mkdir(parents=True, exist_ok=False)
    with db.transaction() as connection:
        connection.execute(
            "INSERT INTO missions(id,objective,plan_json,plan_sha256,status,created_at,updated_at) "
            "VALUES(?,?,?,?,?,?,?)",
            (mission_id, mission.objective, dumps(steps), digest, "draft", now, now),
        )
    record(actor, "mission.draft", mission_id, {"plan_sha256": digest, "steps": len(steps)})
    return get_mission(mission_id)


def get_mission(mission_id: str) -> dict[str, Any]:
    row = db.one("SELECT * FROM missions WHERE id=?", (mission_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Mission not found")
    result = dict(row)
    result["steps"] = loads(row["plan_json"], [])
    result.pop("plan_json", None)
    result["jobs"] = [dict(job) for job in db.all(
        "SELECT * FROM jobs WHERE mission_id=? ORDER BY started_at", (mission_id,)
    )]
    for job in result["jobs"]:
        job["evidence"] = loads(job.pop("evidence_json"), {})
        job["command"] = loads(job.pop("command_json"), None)
    return result


def list_missions() -> list[dict[str, Any]]:
    rows = db.all("SELECT * FROM missions ORDER BY created_at DESC LIMIT 100")
    result = []
    for row in rows:
        item = dict(row)
        item["steps"] = loads(row["plan_json"], [])
        item.pop("plan_json", None)
        result.append(item)
    return result


def replace_plan(mission_id: str, mission: MissionInput, actor: str) -> dict[str, Any]:
    current = get_mission(mission_id)
    if current["status"] in {"running", "awaiting_device"}:
        raise HTTPException(status_code=409, detail="Stop the mission before revising its plan")
    steps = normalize_steps(mission)
    digest = plan_hash(mission.objective, steps)
    with db.transaction() as connection:
        connection.execute(
            "UPDATE missions SET objective=?,plan_json=?,plan_sha256=?,version=version+1,"
            "status='draft',approved_by=NULL,approved_at=NULL,updated_at=? WHERE id=?",
            (mission.objective, dumps(steps), digest, utcnow(), mission_id),
        )
        connection.execute("DELETE FROM jobs WHERE mission_id=?", (mission_id,))
    record(actor, "mission.revised", mission_id, {"plan_sha256": digest, "approval_invalidated": True})
    return get_mission(mission_id)


def approve_mission(mission_id: str, expected_hash: str) -> dict[str, Any]:
    current = get_mission(mission_id)
    if current["plan_sha256"] != expected_hash:
        raise HTTPException(status_code=409, detail="Plan changed; review the new version before approval")
    if current["status"] not in {"draft", "approved", "paused", "failed", "completed"}:
        raise HTTPException(status_code=409, detail=f"Cannot approve a mission in {current['status']} state")
    now = utcnow()
    with db.transaction() as connection:
        if current["status"] in {"failed", "completed"}:
            # A fresh approval is a new run, not a resume. Completed jobs from the
            # previous run must never cause its steps to be skipped.
            connection.execute("DELETE FROM jobs WHERE mission_id=?", (mission_id,))
            connection.execute("DELETE FROM device_actions WHERE mission_id=?", (mission_id,))
        connection.execute(
            "UPDATE missions SET status='approved',approved_by='owner',approved_at=?,updated_at=? WHERE id=?",
            (now, now, mission_id),
        )
    record("owner", "mission.approved", mission_id, {"plan_sha256": expected_hash, "version": current["version"]})
    return get_mission(mission_id)

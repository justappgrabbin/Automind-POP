from __future__ import annotations

import json
import mimetypes
import os
import signal
import subprocess
import threading
import time
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from .audit import record
from .config import ARTIFACTS, WORKSPACES
from .db import db, dumps, loads, utcnow
from .github import publish
from .planner import get_mission
from .providers import providers
from .security import new_id, safe_child, sha256_file


_THREADS: dict[str, threading.Thread] = {}
_CANCEL: dict[str, threading.Event] = {}
_LOCK = threading.RLock()


def register_artifact(path: Path, mission_id: str | None, name: str | None = None) -> dict[str, Any]:
    artifact_id = new_id("artifact")
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    values = (
        artifact_id,
        mission_id,
        name or path.name,
        str(path),
        mime,
        sha256_file(path),
        path.stat().st_size,
        utcnow(),
    )
    with db.transaction() as connection:
        connection.execute(
            "INSERT INTO artifacts(id,mission_id,name,path,mime,sha256,size,created_at) VALUES(?,?,?,?,?,?,?,?)",
            values,
        )
    return dict(zip(("id", "mission_id", "name", "path", "mime", "sha256", "size", "created_at"), values))


def _set_mission(mission_id: str, status: str) -> None:
    with db.transaction() as connection:
        connection.execute("UPDATE missions SET status=?,updated_at=? WHERE id=?", (status, utcnow(), mission_id))


def _job_start(mission_id: str, step: dict[str, Any]) -> str:
    job_id = new_id("job")
    with db.transaction() as connection:
        connection.execute(
            "INSERT INTO jobs(id,mission_id,step_id,status,command_json,started_at) VALUES(?,?,?,?,?,?)",
            (job_id, mission_id, step["id"], "running", dumps(step.get("command") or None), utcnow()),
        )
    return job_id


def _job_finish(job_id: str, status: str, stdout: str = "", stderr: str = "", returncode: int | None = None, evidence: Any = None) -> None:
    with db.transaction() as connection:
        connection.execute(
            "UPDATE jobs SET status=?,stdout=?,stderr=?,returncode=?,evidence_json=?,finished_at=? WHERE id=?",
            (status, stdout[-2000000:], stderr[-2000000:], returncode, dumps(evidence or {}), utcnow(), job_id),
        )


def _completed_step(mission_id: str, step_id: str) -> bool:
    return bool(db.one(
        "SELECT id FROM jobs WHERE mission_id=? AND step_id=? AND status='completed'",
        (mission_id, step_id),
    ))


def _run_command(mission_id: str, step: dict[str, Any], cancel: threading.Event) -> dict[str, Any]:
    command = step.get("command") or []
    if not command:
        raise RuntimeError("Command step has no executable command")
    workspace = WORKSPACES / mission_id
    cwd = safe_child(workspace, step.get("cwd", "."))
    if not cwd.exists():
        raise RuntimeError(f"Working directory does not exist: {step.get('cwd', '.')}")
    environment = {
        "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "HOME": str(workspace),
        "LANG": "C.UTF-8",
        "CI": "1",
        "npm_config_yes": "true",
    }
    process = subprocess.Popen(
        command,
        cwd=cwd,
        env=environment,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    while process.poll() is None:
        if cancel.wait(0.2):
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
            raise RuntimeError("Execution stopped by owner")
    stdout, stderr = process.communicate()
    if process.returncode:
        raise RuntimeError(f"Command exited {process.returncode}: {(stderr or stdout)[-4000:]}")
    return {"returncode": process.returncode, "stdout": stdout, "stderr": stderr}


def _package(mission_id: str) -> dict[str, Any]:
    workspace = WORKSPACES / mission_id
    destination = ARTIFACTS / f"{mission_id}-{int(time.time())}.zip"
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in workspace.rglob("*"):
            if path.is_file() and ".git" not in path.relative_to(workspace).parts:
                archive.write(path, path.relative_to(workspace))
    artifact = register_artifact(destination, mission_id)
    return {"artifact_id": artifact["id"], "path": str(destination)}


def _device_action(mission_id: str, step: dict[str, Any], job_id: str) -> None:
    mission = get_mission(mission_id)
    action_id = new_id("device")
    config = step.get("config") or {}
    device_id = config.get("device_id")
    if not device_id:
        raise RuntimeError("Device action requires a device_id")
    expires = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
    with db.transaction() as connection:
        connection.execute(
            "INSERT INTO device_actions(id,device_id,mission_id,step_id,action_json,plan_sha256,status,expires_at,created_at) "
            "VALUES(?,?,?,?,?,?,'pending',?,?)",
            (action_id, device_id, mission_id, step["id"], dumps(config), mission["plan_sha256"], expires, utcnow()),
        )
        connection.execute("UPDATE jobs SET status='waiting',evidence_json=? WHERE id=?", (dumps({"action_id": action_id}), job_id))
    _set_mission(mission_id, "awaiting_device")
    record("operator", "device.action_requested", action_id, {"mission_id": mission_id, "step_id": step["id"]})


def _execute(mission_id: str, cancel: threading.Event) -> None:
    try:
        mission = get_mission(mission_id)
        if mission["status"] not in {"approved", "running", "awaiting_device", "paused"}:
            raise RuntimeError("Mission is not owner-approved")
        _set_mission(mission_id, "running")
        for step in mission["steps"]:
            if cancel.is_set():
                _set_mission(mission_id, "paused")
                return
            if _completed_step(mission_id, step["id"]):
                continue
            job_id = _job_start(mission_id, step)
            record("operator", "step.started", job_id, {"mission_id": mission_id, "kind": step["kind"], "title": step["title"]})
            try:
                if step["kind"] == "device_action":
                    _device_action(mission_id, step, job_id)
                    return
                if step["kind"] == "command":
                    result = _run_command(mission_id, step, cancel)
                    evidence = {"returncode": result["returncode"]}
                    stdout, stderr, returncode = result["stdout"], result["stderr"], result["returncode"]
                elif step["kind"] == "delegate":
                    output = providers.delegate(step.get("provider", "auto"), step.get("capability", "code"), step.get("task") or mission["objective"], step.get("timeout", 600))
                    output_path = WORKSPACES / mission_id / f"{step['id']}-provider-output.md"
                    output_path.write_text(output["text"], encoding="utf-8")
                    evidence = {"provider": output["provider"], "model": output["model"], "output": output_path.name, "usage": output["usage"]}
                    stdout, stderr, returncode = output["text"], "", 0
                elif step["kind"] == "package":
                    evidence = _package(mission_id)
                    stdout, stderr, returncode = json.dumps(evidence), "", 0
                elif step["kind"] == "github":
                    evidence = publish(WORKSPACES / mission_id, step.get("config") or {})
                    stdout, stderr, returncode = json.dumps(evidence), "", 0
                else:
                    raise RuntimeError(f"Unsupported step kind: {step['kind']}")
                _job_finish(job_id, "completed", stdout, stderr, returncode, evidence)
                record("operator", "step.completed", job_id, evidence)
            except Exception as error:
                if cancel.is_set():
                    _job_finish(job_id, "stopped", "", str(error), -1, {"stopped_by": "owner"})
                    _set_mission(mission_id, "paused")
                    record("operator", "step.stopped", job_id, {"mission_id": mission_id})
                else:
                    _job_finish(job_id, "failed", "", str(error), -1, {"error": str(error)})
                    _set_mission(mission_id, "failed")
                    record("operator", "step.failed", job_id, {"error": str(error)})
                return
        _set_mission(mission_id, "completed")
        record("operator", "mission.completed", mission_id)
    except Exception as error:
        _set_mission(mission_id, "failed")
        record("operator", "mission.failed", mission_id, {"error": str(error)})
    finally:
        with _LOCK:
            _THREADS.pop(mission_id, None)
            _CANCEL.pop(mission_id, None)


def start_mission(mission_id: str, actor: str = "owner") -> dict[str, Any]:
    mission = get_mission(mission_id)
    if mission["status"] not in {"approved", "paused", "awaiting_device"}:
        raise HTTPException(status_code=409, detail="Approve the exact plan before execution")
    with _LOCK:
        existing = _THREADS.get(mission_id)
        if existing and existing.is_alive():
            return {"started": False, "status": "running"}
        cancel = threading.Event()
        thread = threading.Thread(target=_execute, args=(mission_id, cancel), daemon=True, name=f"automind-{mission_id}")
        _CANCEL[mission_id] = cancel
        _THREADS[mission_id] = thread
        thread.start()
    record(actor, "mission.started", mission_id, {"plan_sha256": mission["plan_sha256"]})
    return {"started": True, "status": "running"}


def stop_mission(mission_id: str) -> dict[str, Any]:
    with _LOCK:
        cancel = _CANCEL.get(mission_id)
        if cancel:
            cancel.set()
    with db.transaction() as connection:
        connection.execute(
            "UPDATE device_actions SET status='cancelled' WHERE mission_id=? AND status='pending'",
            (mission_id,),
        )
        connection.execute(
            "UPDATE jobs SET status='stopped',finished_at=? WHERE mission_id=? AND status='waiting'",
            (utcnow(), mission_id),
        )
    _set_mission(mission_id, "paused")
    record("owner", "mission.stop_requested", mission_id)
    return {"stopped": True}


def complete_device_action(action_id: str, status: str, result: dict[str, Any]) -> dict[str, Any]:
    row = db.one("SELECT * FROM device_actions WHERE id=?", (action_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Device action not found")
    if row["status"] != "pending":
        raise HTTPException(status_code=409, detail="Device action was already resolved")
    if row["expires_at"] < utcnow():
        raise HTTPException(status_code=410, detail="Device action authorization expired")
    mission = get_mission(row["mission_id"])
    if mission["plan_sha256"] != row["plan_sha256"] or not mission["approved_by"]:
        raise HTTPException(status_code=409, detail="Plan approval is no longer valid")
    if mission["status"] != "awaiting_device":
        raise HTTPException(status_code=409, detail="Device action is no longer active")
    job = db.one(
        "SELECT id FROM jobs WHERE mission_id=? AND step_id=? AND status='waiting' ORDER BY started_at DESC",
        (row["mission_id"], row["step_id"]),
    )
    with db.transaction() as connection:
        connection.execute("UPDATE device_actions SET status=?,result_json=? WHERE id=?", (status, dumps(result), action_id))
        if job:
            connection.execute(
                "UPDATE jobs SET status=?,evidence_json=?,finished_at=? WHERE id=?",
                ("completed" if status == "completed" else "failed", dumps(result), utcnow(), job["id"]),
            )
    record("device", f"device.action_{status}", action_id, result)
    if status == "completed":
        _set_mission(row["mission_id"], "approved")
        start_mission(row["mission_id"], "device")
    else:
        _set_mission(row["mission_id"], "failed")
    return {"recorded": True, "status": status}

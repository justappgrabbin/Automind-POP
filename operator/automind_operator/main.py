from __future__ import annotations

import base64
import binascii
import json
import os
import stat
import sys
import zipfile
from pathlib import Path
from typing import Any

from fastapi import Body, Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import __version__
from .audit import record, verify_chain
from .config import (
    AGENT_TOKEN,
    ARTIFACTS,
    AUTOMIND_BASE_URL,
    DIST_DIR,
    EPHEMERAL_TOKENS,
    EXCLUDED_PACKAGES,
    MAX_UPLOAD_BYTES,
    OBSERVATIONS,
    OWNER_TOKEN,
    WORKSPACES,
)
from .db import db, dumps, loads, utcnow
from .executor import (
    complete_device_action,
    register_artifact,
    start_mission,
    stop_mission,
)
from .initiative import process_observation, resume_opportunities
from .planner import (
    approve_mission,
    create_mission,
    get_mission,
    list_missions,
    replace_plan,
)
from .providers import providers
from .schemas import (
    ApprovalInput,
    DeviceResultInput,
    MissionInput,
    ObservationInput,
    ProviderTestInput,
    UpdateInput,
)
from .security import new_id, redact, require_agent, require_owner, safe_child
from .updates import apply_update, approve_update, get_update, stage_update


app = FastAPI(title="AutoMind Operator", version=__version__, docs_url=None, redoc_url=None)


@app.on_event("startup")
def startup() -> None:
    resume_opportunities()
    if EPHEMERAL_TOKENS:
        print(f"AutoMind ephemeral owner token: {OWNER_TOKEN}", file=sys.stderr, flush=True)
        print(f"AutoMind ephemeral agent token: {AGENT_TOKEN}", file=sys.stderr, flush=True)


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "service": "AutoMind Operator",
        "version": __version__,
        "status": "ready",
        "automind_adapter": "configured" if AUTOMIND_BASE_URL else "not_configured",
    }


@app.get("/api/session")
def session(actor: str = Depends(require_owner)) -> dict[str, str]:
    return {"role": actor, "version": __version__}


def _recommendation(row: Any) -> dict[str, Any]:
    item = dict(row)
    item["action"] = loads(item.pop("action_json"), {})
    return item


def _observation(row: Any) -> dict[str, Any]:
    item = dict(row)
    item["metadata"] = loads(item.pop("metadata_json"), {})
    item["has_screenshot"] = bool(item.get("screenshot_path"))
    item.pop("screenshot_path", None)
    return item


def _update(row: Any) -> dict[str, Any]:
    item = dict(row)
    item["files"] = loads(item.pop("files_json"), [])
    item.pop("archive_path", None)
    return item


@app.get("/api/state")
def state(actor: str = Depends(require_agent)) -> dict[str, Any]:
    missions = list_missions()
    recommendations = [_recommendation(row) for row in db.all(
        "SELECT * FROM recommendations ORDER BY created_at DESC LIMIT 60"
    )]
    observations = [_observation(row) for row in db.all(
        "SELECT * FROM observations ORDER BY created_at DESC LIMIT 30"
    )]
    updates = [_update(row) for row in db.all("SELECT * FROM updates ORDER BY created_at DESC LIMIT 20")]
    artifacts = [dict(row) for row in db.all("SELECT id,mission_id,name,mime,sha256,size,created_at FROM artifacts ORDER BY created_at DESC LIMIT 60")]
    for artifact in artifacts:
        artifact.pop("path", None)
    return {
        "version": __version__,
        "missions": missions,
        "recommendations": recommendations,
        "observations": observations,
        "providers": providers.list(),
        "updates": updates,
        "artifacts": artifacts,
        "observation_paused": db.setting("observation_paused", "false") == "true",
        "excluded_packages": sorted(EXCLUDED_PACKAGES),
        "automind_adapter": "configured" if AUTOMIND_BASE_URL else "not_configured",
        "audit": verify_chain(),
    }


@app.post("/api/missions", status_code=201)
def post_mission(mission: MissionInput, actor: str = Depends(require_agent)) -> dict[str, Any]:
    return create_mission(mission, actor)


@app.get("/api/missions/{mission_id}")
def read_mission(mission_id: str, actor: str = Depends(require_agent)) -> dict[str, Any]:
    return get_mission(mission_id)


@app.patch("/api/missions/{mission_id}")
def patch_mission(mission_id: str, mission: MissionInput, actor: str = Depends(require_agent)) -> dict[str, Any]:
    return replace_plan(mission_id, mission, actor)


@app.post("/api/missions/{mission_id}/approve")
def approve(mission_id: str, approval: ApprovalInput, actor: str = Depends(require_owner)) -> dict[str, Any]:
    return approve_mission(mission_id, approval.plan_sha256)


@app.post("/api/missions/{mission_id}/start")
def start(mission_id: str, actor: str = Depends(require_agent)) -> dict[str, Any]:
    return start_mission(mission_id, actor)


@app.post("/api/missions/{mission_id}/stop")
def stop(mission_id: str, actor: str = Depends(require_owner)) -> dict[str, Any]:
    return stop_mission(mission_id)


@app.get("/api/missions/{mission_id}/files")
def files(mission_id: str, actor: str = Depends(require_agent)) -> dict[str, Any]:
    get_mission(mission_id)
    root = WORKSPACES / mission_id
    entries = [
        {"path": str(path.relative_to(root)), "size": path.stat().st_size}
        for path in root.rglob("*") if path.is_file() and ".git" not in path.relative_to(root).parts
    ]
    return {"files": sorted(entries, key=lambda item: item["path"])[:2000]}


@app.get("/api/missions/{mission_id}/file")
def read_file(mission_id: str, path: str, actor: str = Depends(require_agent)) -> dict[str, str]:
    get_mission(mission_id)
    target = safe_child(WORKSPACES / mission_id, path)
    if not target.is_file() or target.stat().st_size > 2_000_000:
        raise HTTPException(status_code=404, detail="Readable text file not found")
    return {"path": path, "text": target.read_text(encoding="utf-8", errors="replace")}


def _before_workspace_change(mission_id: str, actor: str) -> None:
    mission = get_mission(mission_id)
    if mission["status"] in {"running", "awaiting_device"}:
        raise HTTPException(status_code=409, detail="Stop the mission before changing its workspace")
    if mission["status"] != "draft":
        # Workspace bytes are execution inputs. Changing them after approval is a
        # material plan change and therefore requires a fresh owner review.
        with db.transaction() as connection:
            connection.execute(
                "UPDATE missions SET status='draft',approved_by=NULL,approved_at=NULL,updated_at=? WHERE id=?",
                (utcnow(), mission_id),
            )
            connection.execute("DELETE FROM jobs WHERE mission_id=?", (mission_id,))
            connection.execute("DELETE FROM device_actions WHERE mission_id=?", (mission_id,))
        record(actor, "workspace.approval_invalidated", mission_id)


@app.put("/api/missions/{mission_id}/file")
def write_file(mission_id: str, path: str, payload: dict[str, str] = Body(...), actor: str = Depends(require_agent)) -> dict[str, Any]:
    _before_workspace_change(mission_id, actor)
    target = safe_child(WORKSPACES / mission_id, path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(payload.get("text", ""), encoding="utf-8")
    record(actor, "workspace.file_written", mission_id, {"path": path, "size": target.stat().st_size})
    return {"written": True, "path": path, "size": target.stat().st_size}


async def _save_upload(mission_id: str, upload: UploadFile, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    size = 0
    with destination.open("wb") as handle:
        while block := await upload.read(1024 * 1024):
            size += len(block)
            if size > MAX_UPLOAD_BYTES:
                destination.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail="Upload exceeds the configured size limit")
            handle.write(block)


@app.post("/api/missions/{mission_id}/upload", status_code=201)
async def upload(mission_id: str, file: UploadFile = File(...), actor: str = Depends(require_agent)) -> dict[str, Any]:
    _before_workspace_change(mission_id, actor)
    filename = Path(file.filename or "upload.bin").name
    destination = safe_child(WORKSPACES / mission_id, filename)
    await _save_upload(mission_id, file, destination)
    record(actor, "workspace.uploaded", mission_id, {"filename": filename, "size": destination.stat().st_size})
    return {"uploaded": True, "path": filename, "size": destination.stat().st_size}


@app.post("/api/missions/{mission_id}/upload-zip", status_code=201)
async def upload_zip(mission_id: str, file: UploadFile = File(...), actor: str = Depends(require_agent)) -> dict[str, Any]:
    _before_workspace_change(mission_id, actor)
    filename = Path(file.filename or "source.zip").name
    source_dir = ARTIFACTS / "originals" / mission_id
    original = source_dir / f"{utcnow().replace(':', '-')}-{filename}"
    await _save_upload(mission_id, file, original)
    workspace = WORKSPACES / mission_id
    count = 0
    try:
        with zipfile.ZipFile(original) as archive:
            for info in archive.infolist():
                target_path = Path(info.filename)
                mode = info.external_attr >> 16
                if target_path.is_absolute() or ".." in target_path.parts:
                    raise HTTPException(status_code=400, detail="ZIP contains an unsafe path")
                if stat.S_ISLNK(mode):
                    raise HTTPException(status_code=400, detail="Application archives may not contain symbolic links")
                if not info.is_dir() and stat.S_IFMT(mode) not in {0, stat.S_IFREG}:
                    raise HTTPException(status_code=400, detail="Application archives may contain only files and directories")
                if not info.is_dir():
                    count += 1
            archive.extractall(workspace)
    except zipfile.BadZipFile as error:
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid ZIP") from error
    record(actor, "source.zip_intaken", mission_id, {"original": str(original), "files": count})
    return {"uploaded": True, "original_preserved": True, "files": count}


@app.post("/api/missions/{mission_id}/assemble")
def assemble(mission_id: str, actor: str = Depends(require_agent)) -> dict[str, Any]:
    mission = get_mission(mission_id)
    if mission["status"] not in {"draft", "failed", "completed"}:
        raise HTTPException(status_code=409, detail="Assembly planning requires a draft or stopped mission")
    root = WORKSPACES / mission_id
    app_root = root
    # ZIP exports commonly wrap the actual application in one or more folders.
    # Follow only unambiguous single-directory wrappers; never scan dependencies.
    for _ in range(4):
        if any((app_root / entry).is_file() for entry in ("package.json", "requirements.txt", "index.html")):
            break
        entries = [entry for entry in app_root.iterdir() if entry.name != "__MACOSX"]
        if len(entries) != 1 or not entries[0].is_dir():
            break
        app_root = entries[0]
    cwd = str(app_root.relative_to(root))
    package = app_root / "package.json"
    steps: list[dict[str, Any]] = []
    if package.is_file():
        try:
            manifest = json.loads(package.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise HTTPException(status_code=422, detail="package.json is not valid UTF-8 JSON") from error
        scripts = manifest.get("scripts", {})
        install = ["npm", "ci"] if (app_root / "package-lock.json").is_file() else ["npm", "install"]
        steps.append({"title": "Install the detected Node dependencies", "kind": "command", "command": install, "cwd": cwd, "risk": "sensitive", "timeout": 1200})
        if "build" in scripts:
            steps.append({"title": "Build the application", "kind": "command", "command": ["npm", "run", "build"], "cwd": cwd, "risk": "normal", "timeout": 1200})
        if "test" in scripts and "no test specified" not in scripts.get("test", ""):
            steps.append({"title": "Run the declared test suite", "kind": "command", "command": ["npm", "test", "--", "--watch=false"], "cwd": cwd, "risk": "normal", "timeout": 1200})
    elif (app_root / "requirements.txt").is_file():
        steps.append({"title": "Install Python dependencies into the workspace", "kind": "command", "command": ["python3", "-m", "pip", "install", "-r", "requirements.txt", "--target", ".automind-deps"], "cwd": cwd, "risk": "sensitive", "timeout": 1200})
        steps.append({"title": "Compile-check the Python application", "kind": "command", "command": ["python3", "-m", "compileall", "."], "cwd": cwd, "risk": "normal", "timeout": 300})
    elif not (app_root / "index.html").is_file():
        raise HTTPException(status_code=422, detail="No supported Node, Python, or static application entry was detected")
    steps.append({"title": "Package the assembled application", "kind": "package", "command": [], "risk": "normal"})
    revised = MissionInput(objective=mission["objective"], steps=steps)
    result = replace_plan(mission_id, revised, actor)
    record(actor, "application.recipe_detected", mission_id, {"steps": len(steps)})
    return result


@app.post("/api/observations", status_code=201)
def observe(observation: ObservationInput, actor: str = Depends(require_agent)) -> dict[str, Any]:
    if db.setting("observation_paused", "false") == "true":
        return {"accepted": False, "reason": "observation_paused", "suggestions": []}
    if observation.package_name in EXCLUDED_PACKAGES:
        return {"accepted": False, "reason": "excluded_package", "suggestions": []}
    observation_id = new_id("obs")
    screenshot_path = None
    if observation.screenshot_base64:
        try:
            content = base64.b64decode(observation.screenshot_base64, validate=True)
        except binascii.Error as error:
            raise HTTPException(status_code=400, detail="Invalid screenshot encoding") from error
        if len(content) > 12 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Screenshot exceeds 12 MB")
        screenshot_path = OBSERVATIONS / f"{observation_id}.png"
        screenshot_path.write_bytes(content)
    text = redact(observation.text)
    metadata = observation.metadata
    with db.transaction() as connection:
        connection.execute(
            "INSERT INTO observations(id,device_id,kind,package_name,text,screenshot_path,metadata_json,created_at) "
            "VALUES(?,?,?,?,?,?,?,?)",
            (observation_id, observation.device_id, observation.kind, observation.package_name, text, str(screenshot_path) if screenshot_path else None, dumps(metadata), utcnow()),
        )
    stored = {"id": observation_id, "kind": observation.kind, "text": text, "metadata": metadata}
    suggestions = process_observation(stored)
    record("device", "observation.received", observation_id, {"kind": observation.kind, "package": observation.package_name, "text_length": len(text), "screenshot": bool(screenshot_path)})
    return {"accepted": True, "id": observation_id, "suggestions": suggestions}


@app.get("/api/observations/{observation_id}/screenshot")
def screenshot(observation_id: str, actor: str = Depends(require_agent)) -> FileResponse:
    row = db.one("SELECT screenshot_path FROM observations WHERE id=?", (observation_id,))
    if not row or not row["screenshot_path"] or not Path(row["screenshot_path"]).is_file():
        raise HTTPException(status_code=404, detail="Screenshot not found")
    return FileResponse(row["screenshot_path"], media_type="image/png")


@app.post("/api/observation-mode")
def observation_mode(payload: dict[str, bool] = Body(...), actor: str = Depends(require_owner)) -> dict[str, bool]:
    paused = bool(payload.get("paused"))
    db.set_setting("observation_paused", "true" if paused else "false")
    record("owner", "observation.paused" if paused else "observation.resumed", "global")
    return {"paused": paused}


@app.get("/api/observation-mode")
def observation_config(actor: str = Depends(require_agent)) -> dict[str, Any]:
    return {"paused": db.setting("observation_paused", "false") == "true", "excluded_packages": sorted(EXCLUDED_PACKAGES)}


@app.post("/api/recommendations/{recommendation_id}/accept")
def accept_recommendation(recommendation_id: str, actor: str = Depends(require_owner)) -> dict[str, Any]:
    row = db.one("SELECT * FROM recommendations WHERE id=?", (recommendation_id,))
    if not row or row["status"] != "open":
        raise HTTPException(status_code=404, detail="Open recommendation not found")
    action = loads(row["action_json"], {})
    result: dict[str, Any] = {}
    if action.get("type") == "mission":
        mission = create_mission(MissionInput(objective=action["objective"], steps=action.get("steps", [])), "owner")
        result = {"mission": mission}
    elif action.get("type") == "resume":
        result = {"mission_id": action["mission_id"], "execution": start_mission(action["mission_id"], "owner")}
    elif action.get("type") == "upload":
        result = {"upload_required": True, "filename": action.get("filename")}
    else:
        raise HTTPException(status_code=422, detail="Recommendation action is not supported")
    with db.transaction() as connection:
        connection.execute("UPDATE recommendations SET status='accepted',mission_id=COALESCE(?,mission_id) WHERE id=?", (result.get("mission", {}).get("id"), recommendation_id))
    record("owner", "initiative.accepted", recommendation_id, result)
    return result


@app.post("/api/recommendations/{recommendation_id}/dismiss")
def dismiss_recommendation(recommendation_id: str, actor: str = Depends(require_owner)) -> dict[str, bool]:
    with db.transaction() as connection:
        connection.execute("UPDATE recommendations SET status='dismissed' WHERE id=?", (recommendation_id,))
    record("owner", "initiative.dismissed", recommendation_id)
    return {"dismissed": True}


@app.get("/api/providers")
def provider_list(actor: str = Depends(require_agent)) -> dict[str, Any]:
    return {"providers": providers.list()}


@app.post("/api/providers/test")
def provider_test(payload: ProviderTestInput, actor: str = Depends(require_owner)) -> dict[str, Any]:
    result = providers.test(payload.provider)
    record("owner", "provider.tested", payload.provider, {"ok": result["ok"], "model": result["model"]})
    return result


@app.get("/api/artifacts/{artifact_id}/download")
def download_artifact(artifact_id: str, actor: str = Depends(require_agent)) -> FileResponse:
    row = db.one("SELECT * FROM artifacts WHERE id=?", (artifact_id,))
    if not row or not Path(row["path"]).is_file():
        raise HTTPException(status_code=404, detail="Artifact not found")
    return FileResponse(row["path"], filename=row["name"], media_type=row["mime"])


@app.get("/api/audit")
def audit(actor: str = Depends(require_owner)) -> dict[str, Any]:
    return {"chain": verify_chain(), "entries": [dict(row) for row in db.all("SELECT * FROM audit ORDER BY id DESC LIMIT 200")]}


@app.post("/api/updates/stage", status_code=201)
def stage(payload: UpdateInput, actor: str = Depends(require_owner)) -> dict[str, Any]:
    return stage_update(payload.version, payload.source_url, payload.sha256)


@app.post("/api/updates/{update_id}/approve")
def approve_update_route(update_id: str, actor: str = Depends(require_owner)) -> dict[str, Any]:
    return approve_update(update_id)


@app.post("/api/updates/{update_id}/apply")
def apply_update_route(update_id: str, actor: str = Depends(require_owner)) -> dict[str, Any]:
    return apply_update(update_id)


@app.get("/api/device-actions/pending")
def pending_device_actions(device_id: str, actor: str = Depends(require_agent)) -> dict[str, Any]:
    rows = db.all("SELECT * FROM device_actions WHERE device_id=? AND status='pending' AND expires_at>? ORDER BY created_at", (device_id, utcnow()))
    return {"actions": [{**dict(row), "action": loads(row["action_json"], {})} for row in rows]}


@app.post("/api/device-actions/{action_id}/result")
def device_action_result(action_id: str, payload: DeviceResultInput, actor: str = Depends(require_agent)) -> dict[str, Any]:
    return complete_device_action(action_id, payload.status, payload.result)


if DIST_DIR.is_dir():
    app.mount("/", StaticFiles(directory=DIST_DIR, html=True), name="interface")

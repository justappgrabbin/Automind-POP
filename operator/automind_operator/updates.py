from __future__ import annotations

import json
import stat
import zipfile
from pathlib import Path
from typing import Any

import httpx
from fastapi import HTTPException

from .audit import record
from .config import RELEASES, UPDATES
from .db import db, dumps, loads, utcnow
from .security import new_id, sha256_file


MAX_UPDATE_BYTES = 500 * 1024 * 1024


def _validate_archive(path: Path) -> list[str]:
    files: list[str] = []
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            target = Path(info.filename)
            mode = info.external_attr >> 16
            if target.is_absolute() or ".." in target.parts:
                raise HTTPException(status_code=400, detail="Update archive contains an unsafe path")
            if stat.S_ISLNK(mode):
                raise HTTPException(status_code=400, detail="Update archives may not contain symbolic links")
            if not info.is_dir() and stat.S_IFMT(mode) not in {0, stat.S_IFREG}:
                raise HTTPException(status_code=400, detail="Update archives may contain only files and directories")
            if not info.is_dir():
                files.append(info.filename)
        if sum(info.file_size for info in archive.infolist()) > MAX_UPDATE_BYTES:
            raise HTTPException(status_code=413, detail="Uncompressed update is too large")
    if not files:
        raise HTTPException(status_code=400, detail="Update archive is empty")
    return sorted(files)


def stage_update(version: str, source_url: str, expected_hash: str) -> dict[str, Any]:
    if not source_url.startswith(("https://", "http://")):
        raise HTTPException(status_code=400, detail="Update source must use HTTP or HTTPS")
    update_id = new_id("update")
    destination = UPDATES / f"{update_id}-{version}.zip"
    digest = __import__("hashlib").sha256()
    try:
        with httpx.stream("GET", source_url, follow_redirects=True, timeout=120) as response:
            response.raise_for_status()
            with destination.open("wb") as handle:
                for block in response.iter_bytes(1024 * 1024):
                    digest.update(block)
                    if handle.tell() > MAX_UPDATE_BYTES:
                        raise HTTPException(status_code=413, detail="Update archive is too large")
                    handle.write(block)
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    actual_hash = digest.hexdigest()
    if actual_hash.lower() != expected_hash.lower():
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="Update SHA-256 does not match the reviewed manifest")
    files = _validate_archive(destination)
    with db.transaction() as connection:
        connection.execute(
            "INSERT INTO updates(id,version,source_url,archive_path,sha256,status,files_json,created_at) "
            "VALUES(?,?,?,?,?,?,?,?)",
            (update_id, version, source_url, str(destination), actual_hash, "pending_approval", dumps(files), utcnow()),
        )
    record("owner", "update.staged", update_id, {"version": version, "sha256": actual_hash, "files": len(files)})
    return get_update(update_id)


def get_update(update_id: str) -> dict[str, Any]:
    row = db.one("SELECT * FROM updates WHERE id=?", (update_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Update not found")
    result = dict(row)
    result["files"] = loads(result.pop("files_json"), [])
    return result


def approve_update(update_id: str) -> dict[str, Any]:
    update = get_update(update_id)
    if update["status"] != "pending_approval":
        raise HTTPException(status_code=409, detail="Update is not awaiting approval")
    if sha256_file(Path(update["archive_path"])) != update["sha256"]:
        raise HTTPException(status_code=409, detail="Staged update changed; approval refused")
    with db.transaction() as connection:
        connection.execute("UPDATE updates SET status='approved',approved_at=? WHERE id=?", (utcnow(), update_id))
    record("owner", "update.approved", update_id, {"sha256": update["sha256"]})
    return get_update(update_id)


def apply_update(update_id: str) -> dict[str, Any]:
    update = get_update(update_id)
    if update["status"] != "approved":
        raise HTTPException(status_code=409, detail="Owner approval is required before applying an update")
    if sha256_file(Path(update["archive_path"])) != update["sha256"]:
        raise HTTPException(status_code=409, detail="Approved update changed; application refused")
    release = RELEASES / update["version"]
    if release.exists():
        raise HTTPException(status_code=409, detail="This release version already exists")
    release.mkdir(parents=True)
    try:
        with zipfile.ZipFile(update["archive_path"]) as archive:
            archive.extractall(release)
        pointer = RELEASES / "current.json"
        temporary = RELEASES / "current.json.tmp"
        temporary.write_text(json.dumps({"version": update["version"], "path": str(release), "restart_required": True}, indent=2))
        temporary.replace(pointer)
    except Exception:
        for path in sorted(release.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
        release.rmdir()
        raise
    with db.transaction() as connection:
        connection.execute("UPDATE updates SET status='applied',applied_at=? WHERE id=?", (utcnow(), update_id))
    record("owner", "update.applied", update_id, {"release": str(release), "restart_required": True})
    return {**get_update(update_id), "release_path": str(release), "restart_required": True}

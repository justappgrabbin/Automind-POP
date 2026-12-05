from __future__ import annotations

import difflib
import hashlib
import json
import os
import shutil
import threading
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from fastapi import HTTPException

from .config import get_settings
from .models import ProjectCreate, ProjectUpdate, StepUpdate, WorkPlan
from .security import safe_path


SKIP_DIRECTORIES = {".git", "node_modules", "__pycache__", ".venv", "dist", "build"}
ENTRYPOINT_NAMES = {
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "Dockerfile",
    "docker-compose.yml",
    "Cargo.toml",
    "go.mod",
    "index.html",
    "main.py",
    "app.py",
    "README.md",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Concurrent job/UI writes must never share one temporary pathname.
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=500, detail=f"Cannot read state: {path.name}") from exc


class ComputerStore:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._lock = threading.RLock()

    def _project_dir(self, project_id: str) -> Path:
        if not project_id.replace("-", "").isalnum():
            raise HTTPException(status_code=400, detail="Invalid project id")
        path = self.settings.projects_dir / project_id
        if not path.is_dir():
            raise HTTPException(status_code=404, detail="Project not found")
        return path

    def workspace(self, project_id: str) -> Path:
        return self._project_dir(project_id) / "workspace"

    def artifacts_dir(self, project_id: str) -> Path:
        path = self._project_dir(project_id) / "artifacts"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def create_project(self, request: ProjectCreate) -> dict:
        project_id = uuid.uuid4().hex[:12]
        project_dir = self.settings.projects_dir / project_id
        workspace = project_dir / "workspace"
        workspace.mkdir(parents=True)
        (project_dir / "artifacts").mkdir()
        (project_dir / "history").mkdir()
        now = utc_now()
        record = {
            "id": project_id,
            "name": request.name.strip(),
            "goal": request.goal.strip(),
            "created_at": now,
            "updated_at": now,
            "source_integrations": [],
        }
        write_json(project_dir / "project.json", record)
        (workspace / "README.md").write_text(
            f"# {record['name']}\n\n{record['goal'] or 'No goal has been recorded yet.'}\n\n"
            "## Execution contract\n\n"
            "Implementation begins only after a work plan is approved. Original imported "
            "sources remain in the source vault; edits happen in this working copy.\n",
            encoding="utf-8",
        )
        return record

    def list_projects(self) -> list[dict]:
        projects = []
        for state_path in sorted(self.settings.projects_dir.glob("*/project.json")):
            record = read_json(state_path)
            plan = self.get_plan(record["id"], required=False)
            record["plan_status"] = plan["status"] if plan else "unplanned"
            record["plan_version"] = plan["version"] if plan else None
            projects.append(record)
        return sorted(projects, key=lambda item: item["updated_at"], reverse=True)

    def get_project(self, project_id: str) -> dict:
        record = read_json(self._project_dir(project_id) / "project.json")
        plan = self.get_plan(project_id, required=False)
        record["plan"] = plan
        return record

    def update_project(self, project_id: str, request: ProjectUpdate) -> dict:
        with self._lock:
            path = self._project_dir(project_id) / "project.json"
            record = read_json(path)
            record.update(
                name=request.name.strip(), goal=request.goal.strip(), updated_at=utc_now()
            )
            write_json(path, record)
            return record

    def get_plan(self, project_id: str, *, required: bool = True) -> dict | None:
        path = self._project_dir(project_id) / "plan.json"
        if not path.exists():
            if required:
                raise HTTPException(status_code=404, detail="No work plan exists")
            return None
        return read_json(path)

    def save_plan(self, project_id: str, plan: WorkPlan) -> dict:
        with self._lock:
            self._project_dir(project_id)
            existing = self.get_plan(project_id, required=False)
            version = int(existing["version"]) + 1 if existing else 1
            record = plan.model_dump()
            record.update(
                version=version,
                status="draft",
                created_at=existing["created_at"] if existing else utc_now(),
                approved_at=None,
                approved_by=None,
            )
            for step in record["steps"]:
                step["status"] = "pending"
            write_json(self._project_dir(project_id) / "plan.json", record)
            self._touch(project_id)
            return record

    def approve_plan(self, project_id: str, expected_version: int) -> dict:
        with self._lock:
            plan = self.get_plan(project_id)
            if plan["version"] != expected_version:
                raise HTTPException(status_code=409, detail="The plan changed; review it again")
            if plan["status"] not in {"draft", "needs_reapproval"}:
                raise HTTPException(status_code=409, detail=f"Cannot approve a {plan['status']} plan")
            plan.update(status="approved", approved_at=utc_now(), approved_by="owner")
            write_json(self._project_dir(project_id) / "plan.json", plan)
            self._touch(project_id)
            return plan

    def set_plan_status(self, project_id: str, status: str) -> dict:
        with self._lock:
            plan = self.get_plan(project_id)
            plan["status"] = status
            write_json(self._project_dir(project_id) / "plan.json", plan)
            return plan

    def update_step(self, project_id: str, step_id: str, update: StepUpdate) -> dict:
        with self._lock:
            plan = self.get_plan(project_id)
            if plan["status"] not in {"approved", "implementing"}:
                raise HTTPException(status_code=409, detail="The plan is not active")
            for step in plan["steps"]:
                if step["id"] == step_id:
                    step["status"] = update.status
                    step["note"] = update.note
                    break
            else:
                raise HTTPException(status_code=404, detail="Plan step not found")
            write_json(self._project_dir(project_id) / "plan.json", plan)
            return plan

    def require_approved_plan(self, project_id: str) -> dict:
        plan = self.get_plan(project_id)
        if plan["status"] not in {"approved", "implementing"}:
            raise HTTPException(
                status_code=409,
                detail="Owner approval of the current work plan is required first",
            )
        return plan

    def _touch(self, project_id: str) -> None:
        path = self._project_dir(project_id) / "project.json"
        record = read_json(path)
        record["updated_at"] = utc_now()
        write_json(path, record)

    def project_path(self, project_id: str, requested: str = "", *, allow_root: bool = False) -> Path:
        return safe_path(self.workspace(project_id), requested, allow_root=allow_root)

    def list_files(self, project_id: str, directory: str = "") -> list[dict]:
        root = self.project_path(project_id, directory, allow_root=True)
        if not root.exists() or not root.is_dir():
            raise HTTPException(status_code=404, detail="Directory not found")
        workspace = self.workspace(project_id).resolve()
        results: list[dict] = []
        for current, dirnames, filenames in os.walk(root, followlinks=False):
            dirnames[:] = sorted(name for name in dirnames if name not in SKIP_DIRECTORIES)
            for filename in sorted(filenames):
                path = Path(current) / filename
                if path.is_symlink():
                    continue
                relative = path.relative_to(workspace).as_posix()
                stat = path.stat()
                results.append(
                    {
                        "path": relative,
                        "name": filename,
                        "size": stat.st_size,
                        "modified_at": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
                        "kind": "file",
                    }
                )
                if len(results) >= 1000:
                    return results
        return results

    def read_file(self, project_id: str, requested: str) -> dict:
        path = self.project_path(project_id, requested)
        if not path.is_file():
            raise HTTPException(status_code=404, detail="File not found")
        if path.stat().st_size > self.settings.max_text_bytes:
            raise HTTPException(status_code=413, detail="File is too large for the text editor")
        content = path.read_bytes()
        if b"\x00" in content:
            raise HTTPException(status_code=415, detail="Binary files can be shared as artifacts, not edited as text")
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise HTTPException(status_code=415, detail="Only UTF-8 text can be edited") from exc
        return {"path": requested, "content": text, "sha256": sha256_bytes(content)}

    def write_file(self, project_id: str, requested: str, content: str, expected_sha256: str | None = None) -> dict:
        with self._lock:
            self.require_approved_plan(project_id)
            path = self.project_path(project_id, requested)
            if ".git" in path.relative_to(self.workspace(project_id)).parts:
                raise HTTPException(status_code=403, detail="Edit Git state through commands, not the file API")
            previous = None
            if path.exists():
                previous = path.read_bytes()
                actual = sha256_bytes(previous)
                if expected_sha256 is not None and actual != expected_sha256:
                    raise HTTPException(status_code=409, detail="The file changed since it was opened")
                history = self._project_dir(project_id) / "history" / hashlib.sha256(
                    requested.encode("utf-8")
                ).hexdigest()
                history.mkdir(parents=True, exist_ok=True)
                backup = history / f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}.txt"
                backup.write_bytes(previous)
            elif expected_sha256 is not None:
                raise HTTPException(status_code=409, detail="The expected file no longer exists; read it again before writing")
            path.parent.mkdir(parents=True, exist_ok=True)
            encoded = content.encode("utf-8")
            if len(encoded) > self.settings.max_text_bytes:
                raise HTTPException(status_code=413, detail="File exceeds the text size limit")
            path.write_bytes(encoded)
            self._touch(project_id)
            return {
                "path": requested,
                "sha256": sha256_bytes(encoded),
                "bytes": len(encoded),
                "previous_sha256": sha256_bytes(previous) if previous is not None else None,
            }

    def file_history(self, project_id: str, requested: str) -> list[dict]:
        self.project_path(project_id, requested)
        history = self._project_dir(project_id) / "history" / hashlib.sha256(
            requested.encode("utf-8")
        ).hexdigest()
        if not history.exists():
            return []
        return [
            {"id": path.name.removesuffix(".txt"), "created_at": path.name.removesuffix(".txt")}
            for path in sorted(history.glob("*.txt"), reverse=True)
        ]

    def diff_file(self, project_id: str, requested: str, history_id: str) -> dict:
        current = self.read_file(project_id, requested)["content"]
        history = self._project_dir(project_id) / "history" / hashlib.sha256(
            requested.encode("utf-8")
        ).hexdigest()
        path = safe_path(history, history_id + ".txt")
        if not path.is_file():
            raise HTTPException(status_code=404, detail="Revision not found")
        before = path.read_text(encoding="utf-8")
        return {
            "path": requested,
            "diff": "".join(
                difflib.unified_diff(
                    before.splitlines(keepends=True),
                    current.splitlines(keepends=True),
                    fromfile=f"history/{history_id}",
                    tofile=requested,
                )
            ),
        }

    def ingest_files(self, name: str, files: list[tuple[str, bytes]], origin: str = "upload") -> dict:
        source_id = uuid.uuid4().hex[:12]
        source_dir = self.settings.sources_dir / source_id
        original = source_dir / "original"
        original.mkdir(parents=True)
        total = sum(len(content) for _, content in files)
        if total > self.settings.max_upload_bytes:
            raise HTTPException(status_code=413, detail="Source exceeds the upload size limit")

        if len(files) == 1 and files[0][0].lower().endswith(".zip"):
            archive_name, archive = files[0]
            archive_path = source_dir / "original-upload.zip"
            archive_path.write_bytes(archive)
            self._extract_zip(archive_path, original)
        else:
            for filename, content in files:
                relative = filename.replace("\\", "/").lstrip("/")
                target = safe_path(original, relative)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)

        record = {
            "id": source_id,
            "name": name.strip() or "Imported source",
            "origin": origin,
            "created_at": utc_now(),
            "integration_status": "preserved",
            "inventory": self._inventory(original),
        }
        write_json(source_dir / "source.json", record)
        return record

    def _extract_zip(self, archive: Path, destination: Path) -> None:
        try:
            with zipfile.ZipFile(archive) as bundle:
                members = bundle.infolist()
                if len(members) > 5000:
                    raise HTTPException(status_code=413, detail="Archive contains too many files")
                total = sum(item.file_size for item in members)
                if total > self.settings.max_upload_bytes:
                    raise HTTPException(status_code=413, detail="Expanded archive exceeds the size limit")
                for item in members:
                    if item.is_dir():
                        continue
                    if (item.external_attr >> 16) & 0o170000 == 0o120000:
                        raise HTTPException(status_code=400, detail="Archive symlinks are not accepted")
                    target = safe_path(destination, item.filename)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with bundle.open(item) as source, target.open("wb") as output:
                        shutil.copyfileobj(source, output)
        except zipfile.BadZipFile as exc:
            raise HTTPException(status_code=400, detail="Invalid ZIP archive") from exc

    def _inventory(self, root: Path) -> dict:
        extensions: dict[str, int] = {}
        entrypoints: list[str] = []
        hashes: dict[str, str] = {}
        file_count = 0
        byte_count = 0
        for current, dirnames, filenames in os.walk(root):
            dirnames[:] = [name for name in dirnames if name not in SKIP_DIRECTORIES]
            for filename in filenames:
                path = Path(current) / filename
                relative = path.relative_to(root).as_posix()
                content = path.read_bytes()
                file_count += 1
                byte_count += len(content)
                extension = path.suffix.lower() or "[no extension]"
                extensions[extension] = extensions.get(extension, 0) + 1
                if path.name in ENTRYPOINT_NAMES:
                    entrypoints.append(relative)
                if len(hashes) < 2000:
                    hashes[relative] = sha256_bytes(content)
        return {
            "file_count": file_count,
            "byte_count": byte_count,
            "extensions": dict(sorted(extensions.items())),
            "entrypoints": sorted(entrypoints),
            "sha256": hashes,
        }

    def list_sources(self) -> list[dict]:
        sources = [read_json(path) for path in self.settings.sources_dir.glob("*/source.json")]
        return sorted(sources, key=lambda item: item["created_at"], reverse=True)

    def integrate_source(self, source_id: str, project_id: str, target_path: str = "") -> dict:
        source_dir = self.settings.sources_dir / source_id
        source_path = source_dir / "source.json"
        if not source_path.exists():
            raise HTTPException(status_code=404, detail="Source not found")
        record = read_json(source_path)
        destination_relative = target_path or f"incoming/{record['name'].strip() or source_id}"
        destination = self.project_path(project_id, destination_relative)
        if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
            raise HTTPException(status_code=409, detail="Integration target is not empty")
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source_dir / "original", destination, dirs_exist_ok=True)
        integration = {
            "source_id": source_id,
            "source_name": record["name"],
            "target_path": destination_relative,
            "integrated_at": utc_now(),
            "mode": "working_copy",
            "original_sha256_verified": self._verify_source_hash(source_dir / "original", record),
        }
        record["integration_status"] = "copied_to_workspace"
        record.setdefault("integrations", []).append(integration)
        write_json(source_path, record)
        project_path = self._project_dir(project_id) / "project.json"
        project = read_json(project_path)
        project.setdefault("source_integrations", []).append(integration)
        project["updated_at"] = utc_now()
        write_json(project_path, project)
        return {"source": record, "integration": integration}

    def _verify_source_hash(self, root: Path, record: dict) -> bool:
        expected = record["inventory"]["sha256"]
        for relative, digest in expected.items():
            path = root / relative
            if not path.is_file() or sha256_bytes(path.read_bytes()) != digest:
                return False
        return True

    def list_artifacts(self, project_id: str) -> list[dict]:
        root = self.artifacts_dir(project_id)
        artifacts = []
        for path in sorted(root.rglob("*")):
            if path.is_file():
                relative = path.relative_to(root).as_posix()
                artifacts.append(
                    {
                        "path": relative,
                        "name": path.name,
                        "size": path.stat().st_size,
                        "download_url": f"/api/v1/projects/{project_id}/artifacts/{relative}",
                    }
                )
        return artifacts

    def package_project(self, project_id: str) -> dict:
        workspace = self.workspace(project_id)
        artifacts = self.artifacts_dir(project_id)
        name = f"project-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:6]}.zip"
        destination = artifacts / name
        with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as bundle:
            for current, dirnames, filenames in os.walk(workspace):
                dirnames[:] = [item for item in dirnames if item not in SKIP_DIRECTORIES]
                for filename in filenames:
                    path = Path(current) / filename
                    if path.is_file() and not path.is_symlink():
                        bundle.write(path, path.relative_to(workspace).as_posix())
        return {
            "path": name,
            "name": name,
            "size": destination.stat().st_size,
            "download_url": f"/api/v1/projects/{project_id}/artifacts/{name}",
        }

    def artifact_path(self, project_id: str, requested: str) -> Path:
        return safe_path(self.artifacts_dir(project_id), requested)

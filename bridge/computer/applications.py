from __future__ import annotations

import asyncio
import hashlib
import json
import os
import shlex
import signal
import socket
import sys
import time
import uuid
from pathlib import Path
from typing import Any

import httpx
from fastapi import HTTPException

from .addressing import synthetic_address
from .config import PACKAGE_DIR, get_settings
from .jobs import JobManager
from .models import JobCreate
from .store import ComputerStore, read_json, utc_now, write_json


ACTIVE_STATUSES = {"preparing", "starting", "running"}
TERMINAL_JOB_STATUSES = {"succeeded", "failed", "stopped", "timed_out"}


class ApplicationManager:
    def __init__(self, store: ComputerStore, jobs: JobManager) -> None:
        self.store = store
        self.jobs = jobs
        self.settings = get_settings()
        self._processes: dict[str, asyncio.subprocess.Process] = {}
        self._tasks: dict[str, asyncio.Task] = {}
        self._tickets: dict[str, dict[str, Any]] = {}

    def _path(self, application_id: str) -> Path:
        if not application_id.isalnum():
            raise HTTPException(status_code=400, detail="Invalid application id")
        return self.settings.applications_dir / f"{application_id}.json"

    def _log_path(self, application_id: str) -> Path:
        return self.settings.applications_dir / f"{application_id}.log"

    @staticmethod
    def _alive(pid: int | None) -> bool:
        if not pid:
            return False
        try:
            os.kill(pid, 0)
            return True
        except (ProcessLookupError, PermissionError):
            return False

    def _reconcile(self, record: dict[str, Any]) -> dict[str, Any]:
        if record.get("status") in {"running", "starting"} and not self._alive(record.get("pid")):
            record.update(
                status="stopped",
                error="The preview process is not running. Launch it again to rebuild or restart.",
                finished_at=utc_now(),
            )
            write_json(self._path(record["id"]), record)
        return record

    def list(self, project_id: str | None = None) -> list[dict[str, Any]]:
        if project_id:
            self.store.workspace(project_id)
        records = [self._reconcile(read_json(path)) for path in self.settings.applications_dir.glob("*.json")]
        if project_id:
            records = [record for record in records if record["project_id"] == project_id]
        return sorted(records, key=lambda record: record["created_at"], reverse=True)

    def get(self, application_id: str, *, include_log: bool = True) -> dict[str, Any]:
        path = self._path(application_id)
        if not path.exists():
            raise HTTPException(status_code=404, detail="Application not found")
        record = self._reconcile(read_json(path))
        if include_log:
            log_path = self._log_path(application_id)
            content = log_path.read_bytes() if log_path.exists() else b""
            record["log"] = content[-96_000:].decode("utf-8", errors="replace")
            record["log_truncated"] = len(content) > 96_000
        return record

    def detect(self, project_id: str, requested_path: str = ".") -> dict[str, Any]:
        workspace = self.store.workspace(project_id).resolve()
        root = self.store.project_path(project_id, requested_path, allow_root=True)
        if not root.is_dir():
            raise HTTPException(status_code=404, detail="Application directory not found")
        root = self._select_root(root)
        relative = root.relative_to(workspace).as_posix() or "."
        package_path = root / "package.json"
        if package_path.is_file():
            recipe = self._node_recipe(root, package_path, workspace)
        elif (root / "index.html").is_file():
            recipe = {
                "kind": "static",
                "root_path": relative,
                "entrypoint": "index.html",
                "install_command": None,
                "build_command": None,
                "output_path": relative,
                "package_manager": None,
                "framework": "static-html",
                "warnings": [],
            }
        else:
            raise HTTPException(
                status_code=422,
                detail="No supported index.html or Node package.json with a build script was found",
            )
        application_id = hashlib.sha256(f"{project_id}/{relative}".encode()).hexdigest()[:16]
        path = self._path(application_id)
        existing = read_json(path) if path.exists() else None
        if existing and existing.get("status") in ACTIVE_STATUSES:
            raise HTTPException(status_code=409, detail="Stop the running application before changing its recipe")
        now = utc_now()
        record = {
            "id": application_id,
            "project_id": project_id,
            "name": root.name if relative != "." else self.store.get_project(project_id)["name"],
            "root_path": relative,
            "recipe": recipe,
            "status": "detected",
            "created_at": existing["created_at"] if existing else now,
            "updated_at": now,
            "started_at": None,
            "finished_at": None,
            "pid": None,
            "port": None,
            "preview_url": None,
            "build_job_id": None,
            "approved_plan_version": None,
            "error": None,
            "run_count": int(existing.get("run_count", 0)) if existing else 0,
            "semantic": existing.get("semantic") if existing else synthetic_address(f"{project_id}/{relative}"),
        }
        write_json(path, record)
        self._log_path(application_id).write_text(
            f"[{now}] Detected {recipe['framework']} application at {relative}\n"
            f"Install: {recipe['install_command'] or 'not required'}\n"
            f"Build: {recipe['build_command'] or 'not required'}\n",
            encoding="utf-8",
        )
        return record

    def _select_root(self, root: Path) -> Path:
        if (root / "package.json").is_file() or (root / "index.html").is_file():
            return root
        candidates: list[Path] = []
        for current, directories, files in os.walk(root):
            current_path = Path(current)
            depth = len(current_path.relative_to(root).parts)
            directories[:] = sorted(
                name for name in directories if name not in {"node_modules", ".git", "dist", "build"}
            )
            if depth >= 2:
                directories[:] = []
            if "package.json" in files or "index.html" in files:
                candidates.append(current_path)
        if len(candidates) == 1:
            return candidates[0]
        if candidates:
            relative = ", ".join(path.relative_to(root).as_posix() for path in candidates[:8])
            raise HTTPException(
                status_code=409,
                detail=f"Multiple application roots found. Choose one explicitly: {relative}",
            )
        return root

    def _node_recipe(self, root: Path, package_path: Path, workspace: Path) -> dict[str, Any]:
        try:
            package = json.loads(package_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise HTTPException(status_code=422, detail="Application package.json is not valid JSON") from exc
        scripts = package.get("scripts") if isinstance(package, dict) else None
        if not isinstance(scripts, dict) or not isinstance(scripts.get("build"), str):
            raise HTTPException(
                status_code=422,
                detail="The Node application needs a package.json build script; dev-server-only execution is not automatic",
            )
        dependencies = {
            **(package.get("dependencies") or {}),
            **(package.get("devDependencies") or {}),
        }
        if "next" in dependencies:
            raise HTTPException(
                status_code=422,
                detail="Next.js server applications are not yet supported by the static Application Runner",
            )
        framework = "node-frontend"
        output_name = "dist"
        if "react-scripts" in dependencies:
            framework = "react-scripts"
            output_name = "build"
        elif "vite" in dependencies or "vite" in str(scripts["build"]):
            framework = "vite"
        build_script = str(scripts["build"])
        import re

        output_match = re.search(r"(?:--outDir|--out-dir|output)\s+([^\s;&]+)", build_script)
        if output_match:
            output_name = output_match.group(1).strip("'\"")
        output = (root / output_name).resolve()
        try:
            output.relative_to(root.resolve())
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="Build output must stay inside the application root") from exc
        install = "npm ci --no-audit --no-fund" if (root / "package-lock.json").is_file() else "npm install --no-audit --no-fund"
        relative = root.relative_to(workspace).as_posix() or "."
        return {
            "kind": "node",
            "root_path": relative,
            "entrypoint": "package.json",
            "install_command": install,
            "build_command": "npm run build",
            "output_path": output.relative_to(workspace).as_posix(),
            "package_manager": "npm",
            "framework": framework,
            "warnings": [
                "Dependency lifecycle and build scripts execute only after the owner approves the current project plan.",
                "The built frontend is served as static files; backend/API processes inside the uploaded app are not started.",
            ],
        }

    async def start(self, application_id: str, expected_plan_version: int) -> dict[str, Any]:
        record = self.get(application_id, include_log=False)
        plan = self.store.require_approved_plan(record["project_id"])
        if plan["version"] != expected_plan_version:
            raise HTTPException(status_code=409, detail="The plan changed; review the application launch again")
        if record["status"] in ACTIVE_STATUSES:
            await self.stop(application_id, reason="Rebuilding and restarting")
        run_count = int(record.get("run_count", 0)) + 1
        record.update(
            status="preparing",
            updated_at=utc_now(),
            started_at=utc_now(),
            finished_at=None,
            error=None,
            pid=None,
            port=None,
            preview_url=None,
            build_job_id=None,
            approved_plan_version=expected_plan_version,
            run_count=run_count,
        )
        write_json(self._path(application_id), record)
        task = asyncio.create_task(self._prepare_and_serve(application_id, run_count))
        self._tasks[application_id] = task
        return self.get(application_id)

    async def _prepare_and_serve(self, application_id: str, run_count: int) -> None:
        process: asyncio.subprocess.Process | None = None
        try:
            record = self.get(application_id, include_log=False)
            recipe = record["recipe"]
            if recipe["kind"] == "node":
                root = shlex.quote(recipe["root_path"])
                command = f"cd -- {root} && {recipe['install_command']} && {recipe['build_command']}"
                job = await self.jobs.create(
                    JobCreate(
                        project_id=record["project_id"],
                        command=command,
                        kind="build",
                        timeout=1800,
                        approved=False,
                    )
                )
                record = self.get(application_id, include_log=False)
                record["build_job_id"] = job["id"]
                write_json(self._path(application_id), record)
                while True:
                    current_job = self.jobs.get(job["id"], include_log=False)
                    if current_job["status"] in TERMINAL_JOB_STATUSES:
                        break
                    await asyncio.sleep(0.5)
                if current_job["status"] != "succeeded":
                    raise RuntimeError(f"Dependency installation/build ended as {current_job['status']}; inspect job {job['id']}")
            record = self.get(application_id, include_log=False)
            if record["status"] == "stopped" or record["run_count"] != run_count:
                return
            output = self.store.project_path(record["project_id"], recipe["output_path"], allow_root=True)
            if not (output / "index.html").is_file():
                raise RuntimeError(f"Build completed without the expected {output / 'index.html'}")
            port = self._available_port()
            environment = {
                "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
                "HOME": str(self.store._project_dir(record["project_id"]) / "home"),
                "LANG": "C.UTF-8",
                "PYTHONUNBUFFERED": "1",
            }
            with self._log_path(application_id).open("ab") as output_log:
                output_log.write(f"\n[{utc_now()}] Starting built preview on loopback port {port}\n".encode())
                output_log.flush()
                process = await asyncio.create_subprocess_exec(
                    sys.executable,
                    "-m",
                    "computer.preview_server",
                    "--root",
                    str(output),
                    "--port",
                    str(port),
                    cwd=str(PACKAGE_DIR.parent),
                    env=environment,
                    stdout=output_log,
                    stderr=asyncio.subprocess.STDOUT,
                    stdin=asyncio.subprocess.DEVNULL,
                    start_new_session=True,
                )
            self._processes[application_id] = process
            record.update(
                status="starting",
                pid=process.pid,
                port=port,
                preview_url=f"/api/v1/applications/{application_id}/preview/",
                updated_at=utc_now(),
            )
            write_json(self._path(application_id), record)
            await self._wait_ready(application_id, process, port, run_count)
            record = self.get(application_id, include_log=False)
            if record["status"] == "stopped" or record["run_count"] != run_count:
                self._terminate(process)
                return
            record.update(status="running", error=None, updated_at=utc_now())
            write_json(self._path(application_id), record)
            asyncio.create_task(self._monitor(application_id, process, run_count))
        except asyncio.CancelledError:
            if process:
                self._terminate(process)
            raise
        except Exception as exc:
            if process:
                self._terminate(process)
            record = self.get(application_id, include_log=False)
            if record["run_count"] == run_count and record["status"] != "stopped":
                record.update(status="failed", error=f"{type(exc).__name__}: {exc}", finished_at=utc_now())
                write_json(self._path(application_id), record)
        finally:
            self._tasks.pop(application_id, None)

    async def _wait_ready(
        self,
        application_id: str,
        process: asyncio.subprocess.Process,
        port: int,
        run_count: int,
    ) -> None:
        del application_id
        async with httpx.AsyncClient(timeout=1.0) as client:
            for _ in range(100):
                if process.returncode is not None:
                    raise RuntimeError(f"Preview server exited with code {process.returncode}")
                try:
                    response = await client.get(f"http://127.0.0.1:{port}/")
                    if response.status_code == 200:
                        return
                except httpx.HTTPError:
                    pass
                await asyncio.sleep(0.1)
        raise TimeoutError(f"Preview did not become ready on port {port} for run {run_count}")

    async def _monitor(
        self,
        application_id: str,
        process: asyncio.subprocess.Process,
        run_count: int,
    ) -> None:
        exit_code = await process.wait()
        record = self.get(application_id, include_log=False)
        if record.get("run_count") == run_count and record.get("status") != "stopped":
            record.update(
                status="stopped" if exit_code == 0 else "failed",
                error=None if exit_code == 0 else f"Preview process exited with code {exit_code}",
                finished_at=utc_now(),
            )
            write_json(self._path(application_id), record)
        self._processes.pop(application_id, None)

    async def stop(self, application_id: str, reason: str = "Stopped by owner") -> dict[str, Any]:
        record = self.get(application_id, include_log=False)
        if record["status"] not in ACTIVE_STATUSES:
            return record
        record.update(status="stopped", error=reason, finished_at=utc_now(), updated_at=utc_now())
        write_json(self._path(application_id), record)
        build_job_id = record.get("build_job_id")
        if build_job_id:
            job = self.jobs.get(build_job_id, include_log=False)
            if job["status"] in {"queued", "running"}:
                await self.jobs.stop(build_job_id)
        process = self._processes.get(application_id)
        if process:
            self._terminate(process)
        elif record.get("pid"):
            try:
                os.killpg(int(record["pid"]), signal.SIGTERM)
            except (ProcessLookupError, PermissionError):
                pass
        task = self._tasks.get(application_id)
        if task and not task.done():
            task.cancel()
        with self._log_path(application_id).open("a", encoding="utf-8") as log:
            log.write(f"\n[{utc_now()}] {reason}\n")
        return self.get(application_id)

    def preview_target(self, application_id: str) -> tuple[dict[str, Any], str]:
        record = self.get(application_id, include_log=False)
        if record.get("status") != "running" or not record.get("port"):
            raise HTTPException(status_code=409, detail="The application preview is not running")
        plan = self.store.get_plan(record["project_id"])
        if plan["status"] not in {"approved", "implementing", "completed"} or plan["version"] != record.get("approved_plan_version"):
            raise HTTPException(status_code=409, detail="The preview needs the original approved plan version")
        if not self._alive(record.get("pid")):
            raise HTTPException(status_code=409, detail="The application process is not available")
        return record, f"http://127.0.0.1:{record['port']}"

    def create_ticket(self, application_id: str) -> dict[str, Any]:
        record = self.get(application_id, include_log=False)
        if record["status"] != "running":
            raise HTTPException(status_code=409, detail="Start the application before opening its preview")
        token = uuid.uuid4().hex + uuid.uuid4().hex
        expires = time.time() + 30 * 60
        self._tickets[token] = {"application_id": application_id, "expires": expires}
        return {
            "ticket": token,
            "expires_in": 1800,
            # Path-carried tickets survive opaque-origin iframe subresources:
            # relative URLs inherit this base without any owner credential.
            "url": f"{record['preview_url']}t/{token}/",
            "sandbox": "opaque-origin iframe; no allow-same-origin; owner credentials are not shared with the uploaded app",
        }

    def valid_ticket(self, application_id: str, token: str) -> bool:
        record = self._tickets.get(token)
        if not record or record["application_id"] != application_id:
            return False
        if record["expires"] < time.time():
            self._tickets.pop(token, None)
            return False
        return True

    @staticmethod
    def _available_port() -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", 0))
            return int(listener.getsockname()[1])

    @staticmethod
    def _terminate(process: asyncio.subprocess.Process) -> None:
        if process.returncode is not None:
            return
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass

from __future__ import annotations

import asyncio
import os
import signal
import uuid
from pathlib import Path

from fastapi import HTTPException

from .config import get_settings
from .models import JobCreate
from .store import ComputerStore, utc_now, write_json, read_json
from .security import command_requires_approval


class JobManager:
    def __init__(self, store: ComputerStore) -> None:
        self.store = store
        self.settings = get_settings()
        self._tasks: dict[str, asyncio.Task] = {}
        self._processes: dict[str, asyncio.subprocess.Process] = {}

    async def create(self, request: JobCreate) -> dict:
        self.store.workspace(request.project_id)
        if request.kind == "implement":
            self.store.require_approved_plan(request.project_id)
        if command_requires_approval(request.command) and not request.approved:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "explicit_approval_required",
                    "message": "This command can affect external or system state. Resubmit only after reviewing it.",
                    "command": request.command,
                },
            )
        job_id = uuid.uuid4().hex[:16]
        now = utc_now()
        record = {
            "id": job_id,
            "project_id": request.project_id,
            "command": request.command,
            "kind": request.kind,
            "timeout": request.timeout,
            "status": "queued",
            "created_at": now,
            "started_at": None,
            "finished_at": None,
            "exit_code": None,
            "log_path": f"{job_id}.log",
        }
        write_json(self.settings.jobs_dir / f"{job_id}.json", record)
        task = asyncio.create_task(self._run(job_id, request))
        self._tasks[job_id] = task
        return record

    async def _run(self, job_id: str, request: JobCreate) -> None:
        record_path = self.settings.jobs_dir / f"{job_id}.json"
        log_path = self.settings.jobs_dir / f"{job_id}.log"
        record = read_json(record_path)
        record.update(status="running", started_at=utc_now())
        write_json(record_path, record)
        workspace = self.store.workspace(request.project_id)
        project_home = self.store._project_dir(request.project_id) / "home"
        project_home.mkdir(exist_ok=True)
        environment = {
            "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
            "HOME": str(project_home),
            "LANG": "C.UTF-8",
            "TERM": "dumb",
            "CI": "1",
            "NO_COLOR": "1",
            "PYTHONUNBUFFERED": "1",
            "PYTHONPATH": str(self.settings.automind_dir),
            "npm_config_cache": str(project_home / ".npm-cache"),
            "PIP_CACHE_DIR": str(project_home / ".pip-cache"),
        }
        try:
            with log_path.open("wb") as output:
                output.write(
                    f"$ {request.command}\n[job {job_id}; timeout {request.timeout}s]\n".encode("utf-8")
                )
                output.flush()
                process = await asyncio.create_subprocess_exec(
                    "/bin/bash",
                    "-lc",
                    request.command,
                    cwd=str(workspace),
                    env=environment,
                    stdout=output,
                    stderr=asyncio.subprocess.STDOUT,
                    stdin=asyncio.subprocess.DEVNULL,
                    start_new_session=True,
                )
                self._processes[job_id] = process
                record = read_json(record_path)
                record["pid"] = process.pid
                write_json(record_path, record)
                try:
                    exit_code = await asyncio.wait_for(process.wait(), timeout=request.timeout)
                    status = "succeeded" if exit_code == 0 else "failed"
                    timed_out = False
                except asyncio.TimeoutError:
                    timed_out = True
                    status = "timed_out"
                    exit_code = None
                    output.write(f"\n[timeout after {request.timeout}s]\n".encode("utf-8"))
                    output.flush()
                    self._terminate_process_group(process)
                except asyncio.CancelledError:
                    status = "stopped"
                    exit_code = None
                    self._terminate_process_group(process)
                    raise
            record = read_json(record_path)
            if record.get("status") == "stopped":
                status = "stopped"
            record.update(
                status=status,
                finished_at=utc_now(),
                exit_code=exit_code,
                timed_out=timed_out,
            )
            write_json(record_path, record)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            with log_path.open("ab") as output:
                output.write(f"\n[computer error: {type(exc).__name__}: {exc}]\n".encode("utf-8"))
            record = read_json(record_path)
            record.update(status="failed", finished_at=utc_now(), exit_code=None)
            write_json(record_path, record)
        finally:
            self._processes.pop(job_id, None)
            self._tasks.pop(job_id, None)

    @staticmethod
    def _terminate_process_group(process: asyncio.subprocess.Process) -> None:
        if process.returncode is not None:
            return
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            return

    async def stop(self, job_id: str) -> dict:
        record = self.get(job_id, include_log=False)
        if record["status"] not in {"queued", "running"}:
            raise HTTPException(status_code=409, detail="Job has already finished")
        task = self._tasks.get(job_id)
        process = self._processes.get(job_id)
        # Persist the owner's stop decision before signalling the process. The
        # runner then observes "stopped" and performs its own final cleanup;
        # cancelling an active runner here would race that final state write.
        record.update(status="stopped", finished_at=utc_now())
        write_json(self.settings.jobs_dir / f"{job_id}.json", record)
        if process:
            self._terminate_process_group(process)
        elif record.get("pid"):
            try:
                os.killpg(int(record["pid"]), signal.SIGTERM)
            except (ProcessLookupError, PermissionError):
                pass
        if task and process is None:
            task.cancel()
        return record

    def get(self, job_id: str, *, include_log: bool = True) -> dict:
        if not job_id.isalnum():
            raise HTTPException(status_code=400, detail="Invalid job id")
        path = self.settings.jobs_dir / f"{job_id}.json"
        if not path.exists():
            raise HTTPException(status_code=404, detail="Job not found")
        record = read_json(path)
        if include_log:
            log_path = self.settings.jobs_dir / f"{job_id}.log"
            content = log_path.read_bytes() if log_path.exists() else b""
            record["log"] = content[-96_000:].decode("utf-8", errors="replace")
            record["log_truncated"] = len(content) > 96_000
        return record

    def list(self, project_id: str | None = None) -> list[dict]:
        records = [read_json(path) for path in self.settings.jobs_dir.glob("*.json")]
        if project_id:
            self.store._project_dir(project_id)
            records = [item for item in records if item["project_id"] == project_id]
        return sorted(records, key=lambda item: item["created_at"], reverse=True)

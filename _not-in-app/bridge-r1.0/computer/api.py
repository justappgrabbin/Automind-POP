from __future__ import annotations

import os
import sys
from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import __version__
from .automind_adapter import AutoMindAdapter, AutoMindExecute
from .browser import run_browser_check
from .coder import ImplementationManager
from .config import PACKAGE_DIR, get_settings
from .drive import DriveConnector
from .jobs import JobManager
from .models import (
    BrowserCheckCreate,
    DriveImport,
    FileWrite,
    ImplementRequest,
    JobCreate,
    ProjectCreate,
    ProjectUpdate,
    SourceIntegrate,
    StepUpdate,
    WorkPlan,
)
from .security import require_admin
from .store import ComputerStore
from .tools import ComputerTools


settings = get_settings()
store = ComputerStore()
jobs = JobManager(store)
tools = ComputerTools(store, jobs)
automind = AutoMindAdapter(store)
drive = DriveConnector(store)
implementations = ImplementationManager(store, tools)

app = FastAPI(
    title="AutoMind Personal Computer",
    version=__version__,
    description="Owner-controlled execution computer with approved plans, real tools, artifacts, and MCP.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/api/v1/health")
def health() -> dict:
    return {
        "status": "online",
        "service": "AutoMind Personal Computer",
        "version": __version__,
        "automind_source_present": (settings.automind_dir / "automind" / "agent.py").is_file(),
        "model_configured": bool(settings.model_base_url),
        "drive_configured": drive.status()["configured"],
        "mcp_remote_url": settings.mcp_public_url,
    }


@app.get("/api/v1/capabilities", dependencies=[Depends(require_admin)])
def capabilities() -> dict:
    return tools.manifest()


@app.get("/api/v1/connections", dependencies=[Depends(require_admin)])
def connections() -> dict:
    return {
        "local": {
            "transport": "stdio",
            "command": sys.executable,
            "args": ["-m", "computer.mcp_server", "--stdio"],
            "working_directory": str(PACKAGE_DIR.parent),
            "note": "For a connector on the same Linux host. OS process isolation applies.",
        },
        "remote": {
            "transport": "streamable-http",
            "url": settings.mcp_public_url,
            "authorization": "Bearer <agent token>",
            "agent_token": settings.agent_token,
            "note": "Use HTTPS outside localhost. The agent token differs from the owner token.",
        },
        "openapi": settings.public_url + "/openapi.json",
    }


@app.post("/api/v1/connections/test", dependencies=[Depends(require_admin)])
async def test_connection(mode: str = Query(default="remote", pattern="^(remote|local)$")) -> dict:
    from mcp import ClientSession

    if mode == "remote":
        from mcp.client.streamable_http import streamable_http_client

        try:
            async with httpx.AsyncClient(
                headers={"Authorization": f"Bearer {settings.agent_token}"}, timeout=20
            ) as http_client:
                async with streamable_http_client(
                    settings.mcp_internal_url, http_client=http_client
                ) as (read_stream, write_stream, _):
                    async with ClientSession(read_stream, write_stream) as session:
                        await session.initialize()
                        response = await session.list_tools()
                        names = [tool.name for tool in response.tools]
            return {"mode": mode, "ok": True, "tool_count": len(names), "tools": names}
        except Exception as exc:
            return {
                "mode": mode,
                "ok": False,
                "error": f"{type(exc).__name__}: {exc}",
                "url": settings.mcp_internal_url,
            }

    from mcp.client.stdio import StdioServerParameters, stdio_client

    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "computer.mcp_server", "--stdio"],
        cwd=str(PACKAGE_DIR.parent),
        env=os.environ.copy(),
    )
    try:
        async with stdio_client(parameters) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                response = await session.list_tools()
                names = [tool.name for tool in response.tools]
        return {"mode": mode, "ok": True, "tool_count": len(names), "tools": names}
    except Exception as exc:
        return {"mode": mode, "ok": False, "error": f"{type(exc).__name__}: {exc}"}


@app.get("/api/v1/projects", dependencies=[Depends(require_admin)])
def list_projects() -> list[dict]:
    return store.list_projects()


@app.post("/api/v1/projects", dependencies=[Depends(require_admin)])
def create_project(request: ProjectCreate) -> dict:
    return store.create_project(request)


@app.get("/api/v1/projects/{project_id}", dependencies=[Depends(require_admin)])
def get_project(project_id: str) -> dict:
    return store.get_project(project_id)


@app.patch("/api/v1/projects/{project_id}", dependencies=[Depends(require_admin)])
def update_project(project_id: str, request: ProjectUpdate) -> dict:
    return store.update_project(project_id, request)


@app.get("/api/v1/projects/{project_id}/plan", dependencies=[Depends(require_admin)])
def get_plan(project_id: str) -> dict:
    plan = store.get_plan(project_id, required=False)
    return plan or {}


@app.put("/api/v1/projects/{project_id}/plan", dependencies=[Depends(require_admin)])
def save_plan(project_id: str, request: WorkPlan) -> dict:
    return store.save_plan(project_id, request)


@app.post("/api/v1/projects/{project_id}/plan/approve", dependencies=[Depends(require_admin)])
def approve_plan(project_id: str, expected_version: int = Query(ge=1)) -> dict:
    return store.approve_plan(project_id, expected_version)


@app.post("/api/v1/projects/{project_id}/plan/steps/{step_id}", dependencies=[Depends(require_admin)])
def update_plan_step(project_id: str, step_id: str, request: StepUpdate) -> dict:
    return store.update_step(project_id, step_id, request)


@app.get("/api/v1/projects/{project_id}/files", dependencies=[Depends(require_admin)])
def list_files(project_id: str, directory: str = "") -> list[dict]:
    return store.list_files(project_id, directory)


@app.get("/api/v1/projects/{project_id}/file", dependencies=[Depends(require_admin)])
def read_file(project_id: str, path: str) -> dict:
    return store.read_file(project_id, path)


@app.put("/api/v1/projects/{project_id}/file", dependencies=[Depends(require_admin)])
def write_file(project_id: str, request: FileWrite) -> dict:
    return store.write_file(
        project_id, request.path, request.content, request.expected_sha256
    )


@app.get("/api/v1/projects/{project_id}/history", dependencies=[Depends(require_admin)])
def file_history(project_id: str, path: str) -> list[dict]:
    return store.file_history(project_id, path)


@app.get("/api/v1/projects/{project_id}/diff", dependencies=[Depends(require_admin)])
def diff_file(project_id: str, path: str, history_id: str) -> dict:
    return store.diff_file(project_id, path, history_id)


@app.get("/api/v1/sources", dependencies=[Depends(require_admin)])
def list_sources() -> list[dict]:
    return store.list_sources()


@app.post("/api/v1/sources/upload", dependencies=[Depends(require_admin)])
async def upload_source(
    files: list[UploadFile] = File(...),
    name: str = Form(default="Uploaded source"),
) -> dict:
    incoming: list[tuple[str, bytes]] = []
    total = 0
    for upload in files:
        content = await upload.read(settings.max_upload_bytes + 1)
        total += len(content)
        if total > settings.max_upload_bytes:
            raise HTTPException(status_code=413, detail="Upload exceeds the configured size limit")
        incoming.append((upload.filename or f"file-{len(incoming)}", content))
    if not incoming:
        raise HTTPException(status_code=400, detail="No files supplied")
    return store.ingest_files(name, incoming)


@app.post("/api/v1/sources/{source_id}/integrate", dependencies=[Depends(require_admin)])
def integrate_source(source_id: str, request: SourceIntegrate) -> dict:
    return store.integrate_source(source_id, request.project_id, request.target_path)


@app.post("/api/v1/jobs", dependencies=[Depends(require_admin)])
async def create_job(request: JobCreate) -> dict:
    return await jobs.create(request)


@app.get("/api/v1/jobs", dependencies=[Depends(require_admin)])
def list_jobs(project_id: str | None = None) -> list[dict]:
    return jobs.list(project_id)


@app.get("/api/v1/jobs/{job_id}", dependencies=[Depends(require_admin)])
def get_job(job_id: str) -> dict:
    return jobs.get(job_id)


@app.post("/api/v1/jobs/{job_id}/stop", dependencies=[Depends(require_admin)])
async def stop_job(job_id: str) -> dict:
    return await jobs.stop(job_id)


@app.post("/api/v1/browser/check", dependencies=[Depends(require_admin)])
async def browser_check(request: BrowserCheckCreate) -> dict:
    return await run_browser_check(store, request, allow_private=request.allow_private)


@app.get("/api/v1/projects/{project_id}/artifacts", dependencies=[Depends(require_admin)])
def list_artifacts(project_id: str) -> list[dict]:
    return store.list_artifacts(project_id)


@app.post("/api/v1/projects/{project_id}/artifacts/package", dependencies=[Depends(require_admin)])
def package_project(project_id: str) -> dict:
    return store.package_project(project_id)


@app.get("/api/v1/projects/{project_id}/artifacts/{artifact_path:path}", dependencies=[Depends(require_admin)])
def download_artifact(project_id: str, artifact_path: str) -> FileResponse:
    path = store.artifact_path(project_id, artifact_path)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Artifact not found")
    return FileResponse(path, filename=path.name)


@app.post("/api/v1/implementations", dependencies=[Depends(require_admin)])
async def start_implementation(request: ImplementRequest) -> dict:
    return await implementations.start(request.project_id, request.expected_plan_version)


@app.get("/api/v1/implementations", dependencies=[Depends(require_admin)])
def list_implementations(project_id: str | None = None) -> list[dict]:
    return implementations.list(project_id)


@app.get("/api/v1/implementations/{implementation_id}", dependencies=[Depends(require_admin)])
def get_implementation(implementation_id: str) -> dict:
    return implementations.get(implementation_id)


@app.get("/api/v1/automind/status", dependencies=[Depends(require_admin)])
def automind_status() -> dict:
    return automind.status()


@app.post("/api/v1/automind/execute", dependencies=[Depends(require_admin)])
async def automind_execute(request: AutoMindExecute) -> dict:
    return await automind.execute_python(request)


@app.get("/api/v1/drive/status", dependencies=[Depends(require_admin)])
def drive_status() -> dict:
    return drive.status()


@app.get("/api/v1/drive/auth-url", dependencies=[Depends(require_admin)])
def drive_auth_url() -> dict:
    return drive.authorization_url()


@app.get("/api/v1/drive/callback")
async def drive_callback(code: str = "", state: str = "", error: str = "") -> RedirectResponse:
    if error:
        return RedirectResponse(settings.dashboard_url + f"/?drive={error}")
    await drive.complete_authorization(code, state)
    return RedirectResponse(settings.dashboard_url + "/?drive=authorized")


@app.get("/api/v1/drive/files", dependencies=[Depends(require_admin)])
async def drive_files(query: str = "") -> list[dict]:
    return await drive.list_files(query)


@app.post("/api/v1/drive/import", dependencies=[Depends(require_admin)])
async def drive_import(request: DriveImport) -> dict:
    return await drive.import_files(request.file_ids, request.name)


@app.delete("/api/v1/drive/authorization", dependencies=[Depends(require_admin)])
def drive_disconnect() -> dict:
    return drive.disconnect()


dashboard_dist = PACKAGE_DIR.parent / "dist"
if dashboard_dist.exists():
    app.mount("/", StaticFiles(directory=dashboard_dist, html=True), name="dashboard")

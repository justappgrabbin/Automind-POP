from __future__ import annotations

import argparse
import json
import os
from typing import Literal

import uvicorn
from mcp.server.fastmcp import FastMCP

from . import __version__
from .addressing import parse_address, read_address, synthetic_address, transition_address
from .applications import ApplicationManager
from .automind_adapter import AutoMindAdapter, AutoMindExecute
from .browser import run_browser_check
from .config import get_settings
from .jobs import JobManager
from .models import (
    BrowserCheckCreate,
    FileWrite,
    JobCreate,
    ProjectCreate,
    StepUpdate,
    WorkPlan,
)
from .store import ComputerStore
from .tools import ComputerTools


settings = get_settings()
store = ComputerStore()
jobs = JobManager(store)
tools = ComputerTools(store, jobs)
applications = ApplicationManager(store, jobs)
automind = AutoMindAdapter(store)

mcp = FastMCP(
    name="AutoMind Personal Computer",
    instructions=(
        "This is the owner's real persistent computer. Create a project and draft a WorkPlan first. "
        "The owner approves plans through their own interface; agents cannot approve their own work. "
        "After approval, use the real file, shell, browser, AutoMind, application, addressing, and artifact tools. "
        "Application detection is read-only; installation, building, launch, and stop require the current approved plan. "
        "Never claim success without returned execution evidence."
    ),
    host=os.environ.get("MCP_HOST", "127.0.0.1"),
    port=int(os.environ.get("MCP_PORT", "8788")),
    streamable_http_path="/mcp",
    json_response=True,
    stateless_http=True,
)


@mcp.tool()
def list_projects() -> list[dict]:
    """List persistent projects and their current plan status."""
    return store.list_projects()


@mcp.tool()
def create_project(name: str, goal: str = "") -> dict:
    """Create a persistent working project. Implementation still needs an approved plan."""
    return store.create_project(ProjectCreate(name=name, goal=goal))


@mcp.tool()
def get_work_plan(project_id: str) -> dict:
    """Read the current work plan, including its version and approval state."""
    return store.get_plan(project_id, required=False) or {}


@mcp.tool()
def save_work_plan(
    project_id: str,
    outcome: str,
    definition_of_done: list[str],
    steps: list[dict],
) -> dict:
    """Draft or revise a plan. Saving invalidates earlier approval and increments its version."""
    return store.save_plan(
        project_id,
        WorkPlan(outcome=outcome, definition_of_done=definition_of_done, steps=steps),
    )


@mcp.tool()
def list_workspace(project_id: str, directory: str = "") -> list[dict]:
    """List real files in a project working copy."""
    return store.list_files(project_id, directory)


@mcp.tool()
def read_workspace_file(project_id: str, path: str) -> dict:
    """Read a UTF-8 workspace file and its SHA-256."""
    return store.read_file(project_id, path)


@mcp.tool()
async def write_workspace_file(
    project_id: str,
    path: str,
    content: str,
    expected_sha256: str | None = None,
) -> dict:
    """Write a workspace file after owner approval; previous content enters revision history."""
    request = FileWrite(path=path, content=content, expected_sha256=expected_sha256)
    return await tools.execute(project_id, "write_workspace_file", request.model_dump())


@mcp.tool()
async def run_workspace_command(
    project_id: str,
    command: str,
    kind: Literal["shell", "build", "test", "media"] = "shell",
    timeout: int = 120,
) -> dict:
    """Execute a real Bash command after plan approval and return status plus logs."""
    store.require_approved_plan(project_id)
    return await tools.execute(
        project_id,
        "run_workspace_command",
        {"command": command, "kind": kind, "timeout": timeout},
    )


@mcp.tool()
def get_job(project_id: str, job_id: str) -> dict:
    """Read real terminal status and captured output for a project job."""
    record = jobs.get(job_id)
    if record["project_id"] != project_id:
        raise ValueError("Job belongs to another project")
    return record


@mcp.tool()
async def check_browser(
    project_id: str,
    url: str,
    viewport_width: int = 390,
    viewport_height: int = 844,
    allow_private: bool = False,
) -> dict:
    """Open a real page in Chromium and return errors, text, HTTP status, and screenshot artifact."""
    store.require_approved_plan(project_id)
    request = BrowserCheckCreate(
        project_id=project_id,
        url=url,
        viewport_width=viewport_width,
        viewport_height=viewport_height,
        allow_private=allow_private,
    )
    return await run_browser_check(store, request, allow_private=allow_private)


@mcp.tool()
def update_plan_step(
    project_id: str,
    step_id: str,
    status: Literal["pending", "running", "verified", "failed", "blocked"],
    note: str = "",
) -> dict:
    """Attach a truthful execution state and evidence note to an approved plan step."""
    return store.update_step(project_id, step_id, StepUpdate(status=status, note=note))


@mcp.tool()
def package_workspace(project_id: str) -> dict:
    """Create a real downloadable ZIP artifact of the working copy."""
    store.require_approved_plan(project_id)
    return store.package_project(project_id)


@mcp.tool()
def list_artifacts(project_id: str) -> list[dict]:
    """List generated screenshots, archives, and other downloadable results."""
    return store.list_artifacts(project_id)


@mcp.tool()
def list_sources() -> list[dict]:
    """List preserved imported source packages and their executable inventories."""
    return store.list_sources()


@mcp.tool()
async def execute_automind_python(project_id: str, code: str, timeout: int = 120) -> dict:
    """Execute Python through the preserved upstream AutoMind Interpreter after plan approval."""
    return await automind.execute_python(
        AutoMindExecute(project_id=project_id, code=code, timeout=timeout)
    )


@mcp.tool()
def detect_application(project_id: str, path: str = ".") -> dict:
    """Inspect a working copy and return its real static/Node build recipe without executing it."""
    return applications.detect(project_id, path)


@mcp.tool()
def list_applications(project_id: str) -> list[dict]:
    """List detected applications and their persisted runtime states."""
    return applications.list(project_id)


@mcp.tool()
def get_application(project_id: str, application_id: str) -> dict:
    """Read an application's recipe, process state, preview address, semantic address, and logs."""
    record = applications.get(application_id)
    if record["project_id"] != project_id:
        raise ValueError("Application belongs to another project")
    return record


@mcp.tool()
async def start_application(project_id: str, application_id: str, expected_plan_version: int) -> dict:
    """Install, build, and launch a detected frontend after exact-version owner plan approval."""
    record = applications.get(application_id, include_log=False)
    if record["project_id"] != project_id:
        raise ValueError("Application belongs to another project")
    return await applications.start(application_id, expected_plan_version)


@mcp.tool()
async def stop_application(project_id: str, application_id: str) -> dict:
    """Stop a managed preview and any active preparation job inside the approved project boundary."""
    record = applications.get(application_id, include_log=False)
    if record["project_id"] != project_id:
        raise ValueError("Application belongs to another project")
    store.require_approved_plan(project_id)
    return await applications.stop(application_id, reason="Stopped by an agent inside the approved plan")


@mcp.tool()
def create_semantic_address(seed: str, reading_dimension: str = "movement", section_count: int = 4) -> dict:
    """Derive a deterministic synthetic thirteen-field entity address; this is not an astronomical calculation."""
    return synthetic_address(seed, reading_dimension, section_count)


@mcp.tool()
def read_semantic_address(address: str, reading_dimension: str = "movement", section_count: int = 4) -> dict:
    """Read a complete address with dimension-dependent section ordering and all fields retained."""
    return read_address(parse_address(address), reading_dimension, section_count)


@mcp.tool()
def transition_semantic_address(
    address: str,
    binary_state: int,
    changes: dict,
    changing_lines: list[int],
    reading_dimension: str = "movement",
    section_count: int = 4,
) -> dict:
    """Apply explicit field changes and bottom-line-bit-zero XOR; derive How and the next place."""
    return transition_address(address, binary_state, changes, changing_lines, reading_dimension, section_count)


class BearerASGIMiddleware:
    def __init__(self, application):
        self.application = application

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.application(scope, receive, send)
            return
        headers = {key.decode().lower(): value.decode() for key, value in scope.get("headers", [])}
        supplied = headers.get("authorization", "").removeprefix("Bearer ").strip()
        import secrets

        if not secrets.compare_digest(supplied, settings.agent_token):
            body = json.dumps({"error": "Valid agent bearer token required"}).encode("utf-8")
            await send(
                {
                    "type": "http.response.start",
                    "status": 401,
                    "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())],
                }
            )
            await send({"type": "http.response.body", "body": body})
            return
        await self.application(scope, receive, send)


def main() -> None:
    parser = argparse.ArgumentParser(description="AutoMind Computer MCP connector")
    parser.add_argument("--stdio", action="store_true", help="Use local standard-input/output MCP")
    args = parser.parse_args()
    if args.stdio:
        mcp.run(transport="stdio")
        return
    application = BearerASGIMiddleware(mcp.streamable_http_app())
    uvicorn.run(
        application,
        host=settings_host(),
        port=int(os.environ.get("MCP_PORT", "8788")),
        log_level="info",
    )


def settings_host() -> str:
    return os.environ.get("MCP_HOST", "127.0.0.1")


if __name__ == "__main__":
    main()

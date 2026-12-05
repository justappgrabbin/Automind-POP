from __future__ import annotations

import asyncio
from typing import Any

from .browser import run_browser_check
from .jobs import JobManager
from .models import (
    BrowserCheckCreate,
    FileWrite,
    JobCreate,
    StepUpdate,
    WorkPlan,
)
from .store import ComputerStore


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "list_workspace",
            "description": "List real files in the approved project working copy.",
            "parameters": {
                "type": "object",
                "properties": {"directory": {"type": "string", "default": ""}},
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_workspace_file",
            "description": "Read a UTF-8 file and its current SHA-256 from the working copy.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_workspace_file",
            "description": "Create or replace a UTF-8 file. The current plan must already be owner-approved.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                    "expected_sha256": {"type": ["string", "null"]},
                },
                "required": ["path", "content"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_workspace_command",
            "description": "Run a real Bash command in the working copy and wait for its logged result.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "kind": {"type": "string", "enum": ["shell", "build", "test", "media"]},
                    "timeout": {"type": "integer", "minimum": 1, "maximum": 3600},
                },
                "required": ["command"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_browser",
            "description": "Open a real URL in Chromium, capture console/page/network errors, body text, and a screenshot artifact.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string"},
                    "viewport_width": {"type": "integer", "default": 390},
                    "viewport_height": {"type": "integer", "default": 844},
                    "allow_private": {"type": "boolean", "default": False},
                },
                "required": ["url"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_plan_step",
            "description": "Record a pending, running, verified, failed, or blocked state on an approved plan step.",
            "parameters": {
                "type": "object",
                "properties": {
                    "step_id": {"type": "string"},
                    "status": {"type": "string", "enum": ["pending", "running", "verified", "failed", "blocked"]},
                    "note": {"type": "string"},
                },
                "required": ["step_id", "status"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "package_workspace",
            "description": "Create a downloadable ZIP of the real working copy.",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "start_application",
            "description": "Install, build, and serve a detected static/Node frontend after exact-version owner plan approval.",
            "parameters": {
                "type": "object",
                "properties": {
                    "application_id": {"type": "string"},
                    "expected_plan_version": {"type": "integer", "minimum": 1},
                },
                "required": ["application_id", "expected_plan_version"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "transition_semantic_address",
            "description": "Apply explicit thirteen-field changes and bottom-line-bit-zero XOR; How and the next place are derived.",
            "parameters": {
                "type": "object",
                "properties": {
                    "address": {"type": "string"},
                    "binary_state": {"type": "integer", "minimum": 0, "maximum": 63},
                    "changes": {"type": "object"},
                    "changing_lines": {"type": "array", "items": {"type": "integer", "minimum": 1, "maximum": 6}},
                },
                "required": ["address", "binary_state", "changes", "changing_lines"],
                "additionalProperties": False,
            },
        },
    },
]


class ComputerTools:
    def __init__(self, store: ComputerStore, jobs: JobManager) -> None:
        self.store = store
        self.jobs = jobs

    async def execute(self, project_id: str, name: str, arguments: dict[str, Any]) -> dict | list:
        self.store.workspace(project_id)
        if name == "list_workspace":
            return self.store.list_files(project_id, arguments.get("directory", ""))
        if name == "read_workspace_file":
            return self.store.read_file(project_id, arguments["path"])
        if name == "write_workspace_file":
            request = FileWrite(
                path=arguments["path"],
                content=arguments["content"],
                expected_sha256=arguments.get("expected_sha256"),
            )
            return self.store.write_file(
                project_id, request.path, request.content, request.expected_sha256
            )
        if name == "run_workspace_command":
            request = JobCreate(
                project_id=project_id,
                command=arguments["command"],
                kind=arguments.get("kind", "shell"),
                timeout=min(int(arguments.get("timeout", 120)), 3600),
                approved=False,
            )
            job = await self.jobs.create(request)
            return await self.wait_for_job(job["id"])
        if name == "check_browser":
            request = BrowserCheckCreate(
                project_id=project_id,
                url=arguments["url"],
                viewport_width=arguments.get("viewport_width", 390),
                viewport_height=arguments.get("viewport_height", 844),
                allow_private=arguments.get("allow_private", False),
            )
            return await run_browser_check(
                self.store, request, allow_private=request.allow_private
            )
        if name == "update_plan_step":
            return self.store.update_step(
                project_id,
                arguments["step_id"],
                StepUpdate(status=arguments["status"], note=arguments.get("note", "")),
            )
        if name == "package_workspace":
            return self.store.package_project(project_id)
        raise ValueError(f"Unknown computer tool: {name}")

    async def wait_for_job(self, job_id: str) -> dict:
        for _ in range(3700):
            record = self.jobs.get(job_id)
            if record["status"] not in {"queued", "running"}:
                return record
            await asyncio.sleep(1)
        raise TimeoutError("Job status wait exceeded one hour")

    @staticmethod
    def manifest() -> dict:
        return {
            "tools": TOOL_DEFINITIONS,
            "execution": "real Bash subprocesses with persistent logs and terminal status",
            "browser": "real Chromium navigation, errors, text, and screenshots",
            "applications": "owner-approved static/Node frontend detection, dependency installation, build, managed preview, stop, and restart",
            "addressing": "deterministic thirteen-field apc1 addresses, reading-dimension section orders, exact gate subdivision, and explicit XOR transitions",
            "file_policy": "working copies only; original imports are preserved",
            "approval_policy": "owner-approved plan required for agent file writes, application execution, and implementation orders",
            "model_policy": "a configured local OpenAI-compatible Qwen endpoint is used for autonomous implementation; no OpenAI service is required",
        }

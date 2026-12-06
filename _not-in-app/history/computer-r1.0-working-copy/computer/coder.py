from __future__ import annotations

import asyncio
import json
import uuid
from pathlib import Path

from fastapi import HTTPException

from .config import get_settings
from .store import ComputerStore, read_json, utc_now, write_json
from .tools import ComputerTools, TOOL_DEFINITIONS


IMPLEMENTATION_TOOLS = TOOL_DEFINITIONS + [
    {
        "type": "function",
        "function": {
            "name": "request_reapproval",
            "description": "Stop when the requested change would alter the approved outcome or add material scope.",
            "parameters": {
                "type": "object",
                "properties": {"reason": {"type": "string"}},
                "required": ["reason"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "finish_implementation",
            "description": "Finish only after every plan step is verified and real successful job evidence exists.",
            "parameters": {
                "type": "object",
                "properties": {
                    "summary": {"type": "string"},
                    "evidence_job_ids": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["summary", "evidence_job_ids"],
                "additionalProperties": False,
            },
        },
    },
]


class ImplementationManager:
    def __init__(self, store: ComputerStore, tools: ComputerTools) -> None:
        self.store = store
        self.tools = tools
        self.settings = get_settings()
        self._tasks: dict[str, asyncio.Task] = {}

    async def start(self, project_id: str, expected_plan_version: int) -> dict:
        if not self.settings.model_base_url:
            raise HTTPException(
                status_code=503,
                detail="Set MODEL_BASE_URL to a local Qwen-compatible server before autonomous implementation",
            )
        plan = self.store.get_plan(project_id)
        if plan["version"] != expected_plan_version:
            raise HTTPException(status_code=409, detail="Approval belongs to another plan version")
        if plan["status"] != "approved":
            raise HTTPException(status_code=409, detail="Only a newly approved plan can start implementation")
        implementation_id = uuid.uuid4().hex[:16]
        record = {
            "id": implementation_id,
            "project_id": project_id,
            "plan_version": expected_plan_version,
            "model": self.settings.model_name,
            "status": "queued",
            "created_at": utc_now(),
            "finished_at": None,
            "actions": [],
        }
        self._save(record)
        task = asyncio.create_task(self._run(record))
        self._tasks[implementation_id] = task
        return record

    async def _run(self, record: dict) -> None:
        record.update(status="running", started_at=utc_now())
        self._save(record)
        self.store.set_plan_status(record["project_id"], "implementing")
        try:
            result = await self._execute_agent(record)
            record.update(result)
            if record["status"] == "running":
                record["status"] = "failed"
        except Exception as exc:
            record.update(
                status="failed",
                error=f"{type(exc).__name__}: {exc}",
            )
            self.store.set_plan_status(record["project_id"], "failed")
        finally:
            record["finished_at"] = utc_now()
            self._save(record)
            self._tasks.pop(record["id"], None)

    async def _execute_agent(self, record: dict) -> dict:
        from openai import OpenAI

        project_id = record["project_id"]
        plan = self.store.get_plan(project_id)
        project = self.store.get_project(project_id)
        client = OpenAI(
            base_url=self.settings.model_base_url,
            api_key=self.settings.model_api_key,
            timeout=180,
            max_retries=1,
        )
        system = (
            "You are the coding engine inside the owner's persistent Linux computer. "
            "Implement the approved work order using real tools. Never claim execution or verification "
            "without tool evidence. Preserve imported originals and existing working functionality. "
            "Make targeted edits. Work within the approved outcome and ordered steps. "
            "If material scope or the outcome must change, call request_reapproval and stop. "
            "Before finishing, run the appropriate builds/tests, inspect failures, repair them, "
            "mark each plan step with update_plan_step, and call finish_implementation with real job IDs. "
            "A textual assertion is not verification."
        )
        messages: list[dict] = [
            {"role": "system", "content": system},
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "project": {"name": project["name"], "goal": project["goal"]},
                        "approved_plan": plan,
                        "workspace_inventory": self.store.list_files(project_id)[:300],
                    },
                    ensure_ascii=False,
                ),
            },
        ]

        for turn in range(self.settings.max_agent_turns):
            response = await asyncio.to_thread(
                client.chat.completions.create,
                model=self.settings.model_name,
                messages=messages,
                tools=IMPLEMENTATION_TOOLS,
                tool_choice="auto",
                temperature=0.1,
            )
            message = response.choices[0].message
            messages.append(message.model_dump(exclude_none=True))
            tool_calls = message.tool_calls or []
            if not tool_calls:
                messages.append(
                    {
                        "role": "user",
                        "content": "Continue with real tools, request reapproval, or finish with evidence. Do not only describe the work.",
                    }
                )
                continue

            for call in tool_calls:
                name = call.function.name
                try:
                    arguments = json.loads(call.function.arguments or "{}")
                except json.JSONDecodeError as exc:
                    result = {"error": f"Invalid tool JSON: {exc}"}
                    messages.append(
                        {"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)}
                    )
                    continue

                if name == "request_reapproval":
                    reason = str(arguments.get("reason", "Scope change requested"))
                    self.store.set_plan_status(project_id, "needs_reapproval")
                    record["actions"].append({"tool": name, "reason": reason})
                    return {"status": "needs_reapproval", "summary": reason}

                if name == "finish_implementation":
                    evidence_ids = arguments.get("evidence_job_ids", [])
                    evidence_errors = self._validate_completion(project_id, evidence_ids)
                    if evidence_errors:
                        result = {"finished": False, "errors": evidence_errors}
                        messages.append(
                            {"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)}
                        )
                        continue
                    record["actions"].append(
                        {"tool": name, "summary": arguments.get("summary", ""), "evidence_job_ids": evidence_ids}
                    )
                    self.store.set_plan_status(project_id, "completed")
                    return {
                        "status": "completed",
                        "summary": arguments.get("summary", ""),
                        "evidence_job_ids": evidence_ids,
                    }

                try:
                    result = await self.tools.execute(project_id, name, arguments)
                    action = {"tool": name, "arguments": self._safe_arguments(name, arguments)}
                    if isinstance(result, dict) and "id" in result:
                        action["result_id"] = result["id"]
                    if isinstance(result, dict) and "status" in result:
                        action["status"] = result["status"]
                    record["actions"].append(action)
                    self._save(record)
                except Exception as exc:
                    detail = getattr(exc, "detail", None) or str(exc)
                    result = {"error": f"{type(exc).__name__}", "detail": detail}
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": json.dumps(result, ensure_ascii=False, default=str),
                    }
                )

        self.store.set_plan_status(project_id, "failed")
        return {"status": "failed", "error": "Maximum implementation turns reached without verified completion"}

    def _validate_completion(self, project_id: str, evidence_ids: list[str]) -> list[str]:
        errors = []
        if not evidence_ids:
            errors.append("At least one real successful job is required")
        for job_id in evidence_ids:
            try:
                job = self.tools.jobs.get(job_id, include_log=False)
                if job["project_id"] != project_id or job["status"] != "succeeded":
                    errors.append(f"Job {job_id} is not successful evidence for this project")
            except Exception:
                errors.append(f"Job {job_id} does not exist")
        plan = self.store.get_plan(project_id)
        unverified = [step["id"] for step in plan["steps"] if step["status"] != "verified"]
        if unverified:
            errors.append("Unverified plan steps: " + ", ".join(unverified))
        return errors

    @staticmethod
    def _safe_arguments(name: str, arguments: dict) -> dict:
        safe = dict(arguments)
        if name == "write_workspace_file" and "content" in safe:
            safe["content"] = f"<{len(safe['content'])} characters written>"
        return safe

    def _save(self, record: dict) -> None:
        write_json(self.settings.implementations_dir / f"{record['id']}.json", record)

    def get(self, implementation_id: str) -> dict:
        if not implementation_id.isalnum():
            raise HTTPException(status_code=400, detail="Invalid implementation id")
        path = self.settings.implementations_dir / f"{implementation_id}.json"
        if not path.exists():
            raise HTTPException(status_code=404, detail="Implementation not found")
        return read_json(path)

    def list(self, project_id: str | None = None) -> list[dict]:
        records = [read_json(path) for path in self.settings.implementations_dir.glob("*.json")]
        if project_id:
            records = [record for record in records if record["project_id"] == project_id]
        return sorted(records, key=lambda record: record["created_at"], reverse=True)

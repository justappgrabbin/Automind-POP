from __future__ import annotations

import asyncio
import importlib.util
import json
import sys
from pathlib import Path

from fastapi import HTTPException
from pydantic import BaseModel, Field

from .config import get_settings
from .store import ComputerStore


class AutoMindExecute(BaseModel):
    project_id: str = Field(min_length=1, max_length=100)
    code: str = Field(min_length=1, max_length=1_000_000)
    timeout: int = Field(default=120, ge=1, le=3600)
    reset_session: bool = True


class AutoMindAdapter:
    """Additive bridge to the preserved upstream AutoMind implementation."""

    def __init__(self, store: ComputerStore) -> None:
        self.store = store
        self.settings = get_settings()
        source = str(self.settings.automind_dir)
        if source not in sys.path:
            # A unified app already loaded its canonical AutoMind package. Do not
            # introduce a different first match for multiprocessing spawn.
            if "automind" in sys.modules:
                sys.path.append(source)
            else:
                sys.path.insert(0, source)

    def status(self) -> dict:
        provenance_path = self.settings.automind_dir.parent / "AutoMind.upstream.json"
        provenance = json.loads(provenance_path.read_text(encoding="utf-8")) if provenance_path.exists() else {}
        try:
            from automind.interpreter import Interpreter
            from automind.trajectory import Trajectory
            from automind.coder import MixtureCoder

            core_import = True
            import_error = None
            classes = [Interpreter.__name__, Trajectory.__name__, MixtureCoder.__name__]
        except Exception as exc:
            core_import = False
            import_error = f"{type(exc).__name__}: {exc}"
            classes = []
        optional = {
            name: bool(importlib.util.find_spec(name))
            for name in ("faiss", "sentence_transformers", "torch", "openai")
        }
        return {
            "source_present": (self.settings.automind_dir / "automind" / "agent.py").is_file(),
            "source_path": str(self.settings.automind_dir),
            "core_import": core_import,
            "import_error": import_error,
            "connected_classes": classes,
            "optional_runtime": optional,
            "full_agent_ready": core_import and all(optional.values()) and bool(self.settings.model_base_url),
            "model_base_url_configured": bool(self.settings.model_base_url),
            "model_name": self.settings.model_name,
            "provenance": provenance,
            "scope": "The upstream ML submission verifier remains task-specific; app builds use real job and browser evidence.",
        }

    async def execute_python(self, request: AutoMindExecute) -> dict:
        self.store.require_approved_plan(request.project_id)
        workspace = self.store.workspace(request.project_id)
        return await asyncio.to_thread(self._execute_sync, workspace, request)

    @staticmethod
    def _execute_sync(workspace: Path, request: AutoMindExecute) -> dict:
        try:
            from automind.interpreter import Interpreter

            interpreter = Interpreter(
                workspace,
                timeout=request.timeout,
                agent_file_name="runfile.py",
            )
            try:
                result = interpreter.run(request.code, reset_session=request.reset_session)
                payload = result.to_dict()
                payload["engine"] = "upstream-automind-interpreter"
                payload["succeeded"] = result.exc_type is None
                return payload
            finally:
                interpreter.cleanup_session()
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"AutoMind interpreter failed: {type(exc).__name__}: {exc}",
            ) from exc

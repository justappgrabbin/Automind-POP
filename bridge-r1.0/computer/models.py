from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    goal: str = Field(default="", max_length=12000)


class ProjectUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    goal: str = Field(default="", max_length=12000)


class PlanStep(BaseModel):
    id: str = Field(min_length=1, max_length=60)
    title: str = Field(min_length=1, max_length=240)
    details: str = Field(default="", max_length=12000)
    verification: str = Field(min_length=1, max_length=4000)
    status: Literal["pending", "running", "verified", "failed", "blocked"] = "pending"


class WorkPlan(BaseModel):
    version: int = 1
    outcome: str = Field(min_length=1, max_length=12000)
    definition_of_done: list[str] = Field(min_length=1, max_length=30)
    steps: list[PlanStep] = Field(min_length=1, max_length=100)
    status: Literal["draft", "approved", "implementing", "needs_reapproval", "completed", "failed"] = "draft"
    created_at: str = ""
    approved_at: str | None = None
    approved_by: str | None = None


class FileWrite(BaseModel):
    path: str = Field(min_length=1, max_length=1000)
    content: str = Field(max_length=4_000_000)
    expected_sha256: str | None = None


class FileMove(BaseModel):
    source: str = Field(min_length=1, max_length=1000)
    destination: str = Field(min_length=1, max_length=1000)


class JobCreate(BaseModel):
    project_id: str = Field(min_length=1, max_length=100)
    command: str = Field(min_length=1, max_length=12000)
    kind: Literal["shell", "build", "test", "media", "implement"] = "shell"
    timeout: int = Field(default=120, ge=1, le=3600)
    approved: bool = False

    @field_validator("command")
    @classmethod
    def reject_null_bytes(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("Commands cannot contain null bytes")
        return value


class BrowserCheckCreate(BaseModel):
    project_id: str = Field(min_length=1, max_length=100)
    url: str = Field(min_length=8, max_length=4000)
    viewport_width: int = Field(default=390, ge=320, le=1920)
    viewport_height: int = Field(default=844, ge=480, le=1600)
    wait_ms: int = Field(default=500, ge=0, le=5000)
    full_page: bool = True
    allow_private: bool = False

    @field_validator("url")
    @classmethod
    def require_http(cls, value: str) -> str:
        if not value.startswith(("http://", "https://")):
            raise ValueError("Only HTTP and HTTPS URLs are supported")
        return value


class SourceIntegrate(BaseModel):
    project_id: str = Field(min_length=1, max_length=100)
    target_path: str = Field(default="", max_length=1000)


class ImplementRequest(BaseModel):
    project_id: str = Field(min_length=1, max_length=100)
    expected_plan_version: int = Field(ge=1)


class StepUpdate(BaseModel):
    status: Literal["pending", "running", "verified", "failed", "blocked"]
    note: str = Field(default="", max_length=8000)


class DriveImport(BaseModel):
    file_ids: list[str] = Field(min_length=1, max_length=30)
    name: str = Field(default="Google Drive import", max_length=100)

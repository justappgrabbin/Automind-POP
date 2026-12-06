from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class StepInput(BaseModel):
    title: str
    kind: Literal["command", "delegate", "package", "github", "device_action"] = "command"
    command: list[str] = Field(default_factory=list)
    cwd: str = "."
    task: str = ""
    provider: str = "auto"
    capability: str = "code"
    timeout: int = Field(default=600, ge=1, le=3600)
    risk: Literal["normal", "sensitive", "critical"] = "normal"
    config: dict[str, Any] = Field(default_factory=dict)


class MissionInput(BaseModel):
    objective: str = Field(min_length=3, max_length=12000)
    steps: list[StepInput] = Field(default_factory=list)


class MissionPatch(BaseModel):
    objective: str = Field(min_length=3, max_length=12000)
    steps: list[StepInput]


class ApprovalInput(BaseModel):
    plan_sha256: str


class ObservationInput(BaseModel):
    device_id: str = Field(min_length=1, max_length=128)
    kind: str = Field(min_length=1, max_length=64)
    package_name: str = ""
    text: str = Field(default="", max_length=200000)
    screenshot_base64: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)


class ProviderTestInput(BaseModel):
    provider: str


class UpdateInput(BaseModel):
    version: str = Field(pattern=r"^[0-9A-Za-z._-]{1,64}$")
    source_url: str
    sha256: str = Field(pattern=r"^[0-9a-fA-F]{64}$")


class DeviceResultInput(BaseModel):
    status: Literal["completed", "failed", "rejected"]
    result: dict[str, Any] = Field(default_factory=dict)


class GitConfig(BaseModel):
    repository: str
    branch: str = "main"
    message: str = "AutoMind: approved workspace update"
    create_private: bool = True

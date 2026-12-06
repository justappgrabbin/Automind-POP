from __future__ import annotations

import os
import secrets
from functools import lru_cache
from pathlib import Path


PACKAGE_DIR = Path(__file__).resolve().parent


def _read_or_create_secret(path: Path, environment_name: str) -> str:
    configured = os.environ.get(environment_name, "").strip()
    if configured:
        return configured
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    value = secrets.token_urlsafe(32)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value + "\n", encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass
    return value


class Settings:
    def __init__(self) -> None:
        self.data_dir = Path(os.environ.get("COMPUTER_DATA_DIR", PACKAGE_DIR / "data")).resolve()
        self.projects_dir = self.data_dir / "projects"
        self.sources_dir = self.data_dir / "sources"
        self.jobs_dir = self.data_dir / "jobs"
        self.implementations_dir = self.data_dir / "implementations"
        self.applications_dir = self.data_dir / "applications"
        self.secrets_dir = self.data_dir / "secrets"
        for directory in (
            self.data_dir,
            self.projects_dir,
            self.sources_dir,
            self.jobs_dir,
            self.implementations_dir,
            self.applications_dir,
            self.secrets_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)

        self.automind_dir = Path(
            os.environ.get("AUTOMIND_SOURCE_DIR", PACKAGE_DIR / "vendor" / "AutoMind")
        ).resolve()
        self.admin_token = _read_or_create_secret(
            self.secrets_dir / ".admin-token", "COMPUTER_TOKEN"
        )
        self.agent_token = _read_or_create_secret(
            self.secrets_dir / ".agent-token", "AGENT_TOKEN"
        )
        if self.admin_token == self.agent_token:
            raise RuntimeError("COMPUTER_TOKEN and AGENT_TOKEN must be different")

        self.cors_origins = [
            origin.strip()
            for origin in os.environ.get(
                "COMPUTER_CORS_ORIGINS",
                "http://localhost:5173,http://localhost:4173,http://127.0.0.1:4173",
            ).split(",")
            if origin.strip()
        ]
        self.public_url = os.environ.get("COMPUTER_PUBLIC_URL", "http://localhost:8787").rstrip("/")
        self.mcp_public_url = os.environ.get(
            "MCP_PUBLIC_URL", "http://localhost:8788/mcp"
        ).rstrip("/")
        self.mcp_internal_url = os.environ.get(
            "MCP_INTERNAL_URL", "http://127.0.0.1:8788/mcp"
        ).rstrip("/")
        self.dashboard_url = os.environ.get("DASHBOARD_URL", "http://localhost:5173").rstrip("/")

        self.model_base_url = os.environ.get("MODEL_BASE_URL", "").rstrip("/")
        self.model_name = os.environ.get("MODEL_NAME", "qwen2.5-coder:7b")
        self.model_api_key = os.environ.get("MODEL_API_KEY", "local-not-required")
        self.max_agent_turns = min(int(os.environ.get("MAX_AGENT_TURNS", "32")), 64)

        self.google_client_id = os.environ.get("GOOGLE_CLIENT_ID", "")
        self.google_client_secret = os.environ.get("GOOGLE_CLIENT_SECRET", "")
        self.google_redirect_uri = os.environ.get(
            "GOOGLE_REDIRECT_URI", self.public_url + "/api/v1/drive/callback"
        )

        self.max_upload_bytes = int(os.environ.get("MAX_UPLOAD_BYTES", str(100 * 1024 * 1024)))
        self.max_text_bytes = int(os.environ.get("MAX_TEXT_BYTES", str(2 * 1024 * 1024)))
        self.default_job_timeout = int(os.environ.get("DEFAULT_JOB_TIMEOUT", "120"))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

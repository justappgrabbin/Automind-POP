from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any

import httpx

from .config import DATA_DIR


class GitHubError(RuntimeError):
    pass


def _run(command: list[str], cwd: Path, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
        timeout=180,
        check=False,
    )
    if result.returncode:
        raise GitHubError((result.stderr or result.stdout or "git command failed")[-2000:])
    return result.stdout.strip()


def _repository_url(repository: str, create_private: bool) -> str:
    if repository.startswith("/"):
        path = Path(repository).resolve()
        if DATA_DIR not in path.parents:
            raise GitHubError("Local test remotes must remain inside the AutoMind data directory")
        path.mkdir(parents=True, exist_ok=True)
        if not (path / "HEAD").exists():
            subprocess.run(["git", "init", "--bare", str(path)], check=True, capture_output=True)
        return str(path)
    if repository.startswith("https://github.com/"):
        return repository if repository.endswith(".git") else f"{repository}.git"
    if repository.count("/") == 1 and not repository.startswith("http"):
        token = os.getenv("GITHUB_TOKEN", "")
        if not token:
            raise GitHubError("GITHUB_TOKEN is required to create or publish a GitHub repository")
        owner, name = repository.split("/", 1)
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
        with httpx.Client(timeout=45, headers=headers) as client:
            check = client.get(f"https://api.github.com/repos/{owner}/{name}")
            if check.status_code == 404:
                created = client.post(
                    "https://api.github.com/user/repos",
                    json={"name": name, "private": create_private, "auto_init": False},
                )
                if created.status_code not in {200, 201, 422}:
                    raise GitHubError(f"GitHub repository creation failed with HTTP {created.status_code}")
            elif check.status_code != 200:
                raise GitHubError(f"GitHub repository lookup failed with HTTP {check.status_code}")
        return f"https://github.com/{owner}/{name}.git"
    raise GitHubError("Repository must be owner/name, a GitHub HTTPS URL, or an approved local test remote")


def publish(workspace: Path, config: dict[str, Any]) -> dict[str, Any]:
    repository = config.get("repository", "")
    branch = config.get("branch", "main")
    message = config.get("message", "AutoMind: approved workspace update")
    remote = _repository_url(repository, bool(config.get("create_private", True)))
    env = dict(os.environ)
    env.update({"GIT_TERMINAL_PROMPT": "0", "GIT_AUTHOR_NAME": "AutoMind Operator", "GIT_AUTHOR_EMAIL": "automind@localhost", "GIT_COMMITTER_NAME": "AutoMind Operator", "GIT_COMMITTER_EMAIL": "automind@localhost"})
    token = os.getenv("GITHUB_TOKEN", "")
    if token and remote.startswith("https://github.com/"):
        env["GIT_CONFIG_COUNT"] = "1"
        env["GIT_CONFIG_KEY_0"] = "http.https://github.com/.extraheader"
        env["GIT_CONFIG_VALUE_0"] = f"AUTHORIZATION: basic {__import__('base64').b64encode(f'x-access-token:{token}'.encode()).decode()}"
    if not (workspace / ".git").exists():
        _run(["git", "init", "-b", branch], workspace, env)
    _run(["git", "checkout", "-B", branch], workspace, env)
    _run(["git", "add", "-A"], workspace, env)
    _run(["git", "commit", "--allow-empty", "-m", message], workspace, env)
    remotes = _run(["git", "remote"], workspace, env)
    if "origin" in remotes.splitlines():
        _run(["git", "remote", "set-url", "origin", remote], workspace, env)
    else:
        _run(["git", "remote", "add", "origin", remote], workspace, env)
    output = _run(["git", "push", "-u", "origin", branch], workspace, env)
    commit = _run(["git", "rev-parse", "HEAD"], workspace, env)
    return {"repository": repository, "branch": branch, "commit": commit, "output": output}

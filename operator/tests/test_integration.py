"""Real local integration checks for AutoMind Operator.

Run from the project root with: python3 tests/test_integration.py
No external AI provider, GitHub repository, or update server is contacted.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SCRATCH = tempfile.TemporaryDirectory(prefix="automind-integration-")
DATA = Path(SCRATCH.name) / "data"


class FixtureServer(BaseHTTPRequestHandler):
    update_bytes = b""

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
        if self.path == "/update.zip":
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Length", str(len(self.update_bytes)))
            self.end_headers()
            self.wfile.write(self.update_bytes)
        else:
            self.send_error(404)

    def do_POST(self) -> None:  # noqa: N802 - stdlib handler API
        if self.path != "/v1/chat/completions":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        request = json.loads(self.rfile.read(length))
        task = request["messages"][-1]["content"]
        text = "AUTOMIND_PROVIDER_OK" if "AUTOMIND_PROVIDER_OK" in task else f"Delegated locally: {task}"
        payload = {
            "model": request["model"],
            "choices": [{"message": {"role": "assistant", "content": text}}],
            "usage": {"prompt_tokens": 12, "completion_tokens": 5},
        }
        content = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, *_args: object) -> None:
        return


fixture = ThreadingHTTPServer(("127.0.0.1", 0), FixtureServer)
threading.Thread(target=fixture.serve_forever, daemon=True).start()
PORT = fixture.server_address[1]

os.environ.update({
    "AUTOMIND_OWNER_TOKEN": "integration-owner",
    "AUTOMIND_AGENT_TOKEN": "integration-agent",
    "AUTOMIND_DATA_DIR": str(DATA),
    "AUTOMIND_EXCLUDED_PACKAGES": "com.example.private",
    "LOCAL_PROVIDER_URL": f"http://127.0.0.1:{PORT}/v1",
    "LOCAL_PROVIDER_MODEL": "integration-model",
})

from fastapi.testclient import TestClient  # noqa: E402
from automind_operator.main import app  # noqa: E402

OWNER = {"X-AutoMind-Token": "integration-owner"}
AGENT = {"X-AutoMind-Token": "integration-agent"}
PASSED: list[str] = []


def ok(name: str) -> None:
    PASSED.append(name)
    print(f"PASS {name}", flush=True)


def create(objective: str, steps: list[dict]) -> dict:
    response = client.post("/api/missions", headers=AGENT, json={"objective": objective, "steps": steps})
    assert response.status_code == 201, response.text
    assert response.json()["status"] == "draft"
    return response.json()


def approve(mission: dict) -> dict:
    wrong = client.post(f"/api/missions/{mission['id']}/approve", headers=OWNER, json={"plan_sha256": "0" * 64})
    assert wrong.status_code == 409
    denied = client.post(
        f"/api/missions/{mission['id']}/approve", headers=AGENT,
        json={"plan_sha256": mission["plan_sha256"]},
    )
    assert denied.status_code == 401
    response = client.post(
        f"/api/missions/{mission['id']}/approve", headers=OWNER,
        json={"plan_sha256": mission["plan_sha256"]},
    )
    assert response.status_code == 200, response.text
    return response.json()


def start(mission: dict) -> None:
    response = client.post(f"/api/missions/{mission['id']}/start", headers=AGENT)
    assert response.status_code == 200, response.text


def wait(mission_id: str, states: set[str] = {"completed"}, timeout: float = 30) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        mission = client.get(f"/api/missions/{mission_id}", headers=AGENT).json()
        if mission["status"] in states:
            return mission
        if mission["status"] == "failed" and "failed" not in states:
            raise AssertionError(json.dumps(mission, indent=2))
        time.sleep(0.05)
    raise AssertionError(f"Timed out waiting for {states}; last state: {mission}")


def command(title: str, code: str, **extra: object) -> dict:
    return {"title": title, "kind": "command", "command": ["python3", "-c", code], **extra}


def zip_bytes(files: dict[str, str]) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, text in files.items():
            archive.writestr(name, text)
    return output.getvalue()


with TestClient(app) as client:
    assert client.get("/api/state").status_code == 401
    assert client.get("/api/session", headers=OWNER).status_code == 200
    assert client.get("/api/session", headers=AGENT).status_code == 401
    ok("owner and agent authorization boundaries")

    mission = create("Execute twice and package evidence", [
        command("Append real execution evidence", "from pathlib import Path; Path('runs.txt').open('a').write('run\\n')"),
        {"title": "Package evidence", "kind": "package"},
    ])
    assert client.post(f"/api/missions/{mission['id']}/start", headers=AGENT).status_code == 409
    approve(mission)
    start(mission)
    first = wait(mission["id"])
    assert len(first["jobs"]) == 2
    artifact = first["jobs"][-1]["evidence"]["artifact_id"]
    download = client.get(f"/api/artifacts/{artifact}/download", headers=AGENT)
    assert download.status_code == 200 and zipfile.ZipFile(io.BytesIO(download.content)).read("runs.txt") == b"run\n"
    reapproved = approve(first)
    assert reapproved["jobs"] == [], "fresh approval retained old jobs"
    start(reapproved)
    second = wait(mission["id"])
    assert len(second["jobs"]) == 2
    assert (DATA / "workspaces" / mission["id"] / "runs.txt").read_text() == "run\nrun\n"
    ok("real command execution, artifact download, and fresh rerun")

    provider = client.post("/api/providers/test", headers=OWNER, json={"provider": "local"})
    assert provider.status_code == 200 and provider.json()["ok"]
    delegated = create("Delegate to a local OpenAI-compatible provider", [{
        "title": "Delegate implementation", "kind": "delegate", "provider": "local",
        "capability": "code", "task": "Return a concrete local result",
    }])
    approve(delegated)
    start(delegated)
    result = wait(delegated["id"])
    evidence = result["jobs"][0]["evidence"]
    assert evidence["provider"] == "local" and evidence["model"] == "integration-model"
    assert "Delegated locally" in result["jobs"][0]["stdout"]
    ok("live local provider test and delegated mission output")

    remote = DATA / "remotes" / "published.git"
    published = create("Publish approved bytes to a repository", [{
        "title": "Push repository", "kind": "github",
        "config": {"repository": str(remote), "branch": "main", "message": "Integration publish"},
    }])
    write = client.put(
        f"/api/missions/{published['id']}/file", headers=AGENT, params={"path": "published.txt"},
        json={"text": "published-by-approved-mission\n"},
    )
    assert write.status_code == 200, write.text
    approve(published)
    start(published)
    result = wait(published["id"])
    shown = subprocess.run(
        ["git", "--git-dir", str(remote), "show", "main:published.txt"],
        check=True, capture_output=True, text=True,
    ).stdout
    assert shown == "published-by-approved-mission\n"
    assert result["jobs"][0]["evidence"]["commit"]
    ok("real Git commit and push to a local bare remote")

    update_payload = zip_bytes({"release/VERSION.txt": "1.3.0\n", "release/app.py": "print('updated')\n"})
    FixtureServer.update_bytes = update_payload
    digest = hashlib.sha256(update_payload).hexdigest()
    bad = client.post("/api/updates/stage", headers=OWNER, json={
        "version": "1.3.0", "source_url": f"http://127.0.0.1:{PORT}/update.zip", "sha256": "0" * 64,
    })
    assert bad.status_code == 400
    staged_response = client.post("/api/updates/stage", headers=OWNER, json={
        "version": "1.3.0", "source_url": f"http://127.0.0.1:{PORT}/update.zip", "sha256": digest,
    })
    assert staged_response.status_code == 201, staged_response.text
    staged = staged_response.json()
    assert client.post(f"/api/updates/{staged['id']}/apply", headers=OWNER).status_code == 409
    assert client.post(f"/api/updates/{staged['id']}/approve", headers=OWNER).status_code == 200
    applied = client.post(f"/api/updates/{staged['id']}/apply", headers=OWNER)
    assert applied.status_code == 200 and applied.json()["restart_required"]
    assert (DATA / "releases" / "1.3.0" / "release" / "VERSION.txt").read_text() == "1.3.0\n"
    tampered_response = client.post("/api/updates/stage", headers=OWNER, json={
        "version": "1.3.1", "source_url": f"http://127.0.0.1:{PORT}/update.zip", "sha256": digest,
    })
    tampered = tampered_response.json()
    client.post(f"/api/updates/{tampered['id']}/approve", headers=OWNER)
    archive_path = DATA / "updates" / f"{tampered['id']}-1.3.1.zip"
    with archive_path.open("ab") as handle:
        handle.write(b"tampered")
    assert client.post(f"/api/updates/{tampered['id']}/apply", headers=OWNER).status_code == 409
    ok("update hash staging, approval, apply, restart pointer, and tamper refusal")

    assembly = create("Assemble a nested static application", [])
    archive = zip_bytes({"export/nested/app/index.html": "<h1>Real nested app</h1>"})
    uploaded = client.post(
        f"/api/missions/{assembly['id']}/upload-zip", headers=AGENT,
        files={"file": ("source.zip", archive, "application/zip")},
    )
    assert uploaded.status_code == 201 and uploaded.json()["original_preserved"]
    recipe = client.post(f"/api/missions/{assembly['id']}/assemble", headers=AGENT)
    assert recipe.status_code == 200, recipe.text
    planned = recipe.json()
    assert planned["steps"][-1]["kind"] == "package"
    approve(planned)
    start(planned)
    result = wait(assembly["id"])
    artifact = result["jobs"][-1]["evidence"]["artifact_id"]
    content = client.get(f"/api/artifacts/{artifact}/download", headers=AGENT).content
    assert "export/nested/app/index.html" in zipfile.ZipFile(io.BytesIO(content)).namelist()

    unsafe_mission = create("Reject an unsafe application archive", [])
    unsafe = io.BytesIO()
    with zipfile.ZipFile(unsafe, "w") as archive_file:
        link = zipfile.ZipInfo("escape")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        archive_file.writestr(link, "/etc/passwd")
    rejected = client.post(
        f"/api/missions/{unsafe_mission['id']}/upload-zip", headers=AGENT,
        files={"file": ("unsafe.zip", unsafe.getvalue(), "application/zip")},
    )
    assert rejected.status_code == 400
    assert not (DATA / "workspaces" / unsafe_mission["id"] / "escape").exists()
    ok("nested application assembly and ZIP symlink rejection")

    paused = client.post("/api/observation-mode", headers=OWNER, json={"paused": True})
    assert paused.status_code == 200
    blocked = client.post("/api/observations", headers=AGENT, json={
        "device_id": "phone-1", "kind": "screen", "text": "Build failed: hidden",
    })
    assert blocked.json()["accepted"] is False
    client.post("/api/observation-mode", headers=OWNER, json={"paused": False})
    excluded = client.post("/api/observations", headers=AGENT, json={
        "device_id": "phone-1", "kind": "screen", "package_name": "com.example.private", "text": "Build failed",
    })
    assert excluded.json()["accepted"] is False
    observed = client.post("/api/observations", headers=AGENT, json={
        "device_id": "phone-1", "kind": "screen", "package_name": "com.example.build",
        "text": "Build failed: cannot find module react-dropzone",
    })
    assert observed.status_code == 201 and observed.json()["suggestions"]
    recommendation = observed.json()["suggestions"][0]
    accepted = client.post(f"/api/recommendations/{recommendation['id']}/accept", headers=OWNER)
    assert accepted.status_code == 200 and accepted.json()["mission"]["status"] == "draft"
    ok("observation pause, exclusions, proactive suggestion, and reviewed acceptance")

    device = create("Perform one approved device action and resume", [
        {"title": "Tap approved target", "kind": "device_action", "config": {
            "device_id": "phone-1", "type": "tap", "x": 100, "y": 200,
        }},
        command("Record device continuation", "from pathlib import Path; Path('device-resumed.txt').write_text('yes')"),
    ])
    approve(device)
    start(device)
    waiting = wait(device["id"], {"awaiting_device"})
    pending = client.get("/api/device-actions/pending", headers=AGENT, params={"device_id": "phone-1"})
    actions = [a for a in pending.json()["actions"] if a["mission_id"] == device["id"]]
    assert len(actions) == 1 and actions[0]["plan_sha256"] == device["plan_sha256"]
    completed = client.post(f"/api/device-actions/{actions[0]['id']}/result", headers=AGENT, json={
        "status": "completed", "result": {"local_allow_once": True},
    })
    assert completed.status_code == 200
    wait(device["id"])
    assert (DATA / "workspaces" / device["id"] / "device-resumed.txt").read_text() == "yes"
    ok("approved device action, plan binding, result, and automatic continuation")

    revision = create("Invalidate approval when the plan changes", [command("Original", "print('original')")])
    approve(revision)
    revised = client.patch(f"/api/missions/{revision['id']}", headers=AGENT, json={
        "objective": "A materially revised objective", "steps": [command("Changed", "print('changed')")],
    })
    assert revised.status_code == 200 and revised.json()["approved_by"] is None
    assert client.post(f"/api/missions/{revision['id']}/start", headers=AGENT).status_code == 409
    changed_bytes = create("Invalidate approval when workspace bytes change", [command("Run", "print('safe')")])
    approve(changed_bytes)
    client.put(f"/api/missions/{changed_bytes['id']}/file", headers=AGENT, params={"path": "input.txt"}, json={"text": "new"})
    assert client.post(f"/api/missions/{changed_bytes['id']}/start", headers=AGENT).status_code == 409
    ok("material plan and workspace changes invalidate approval")

    stopped = create("Stop a running process without reporting failure", [
        command("Wait for cancellation", "import time; time.sleep(30)", timeout=60),
    ])
    approve(stopped)
    start(stopped)
    time.sleep(0.4)
    response = client.post(f"/api/missions/{stopped['id']}/stop", headers=OWNER)
    assert response.status_code == 200
    result = wait(stopped["id"], {"paused"})
    assert result["jobs"][0]["status"] == "stopped"
    ok("owner cancellation stops the process and leaves a resumable paused mission")

    audit = client.get("/api/audit", headers=OWNER)
    assert audit.status_code == 200 and audit.json()["chain"]["valid"]
    ok("append-only audit chain verification")

fixture.shutdown()
fixture.server_close()
SCRATCH.cleanup()
print(f"\n{len(PASSED)} integration groups passed.")

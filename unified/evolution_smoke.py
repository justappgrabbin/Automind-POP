"""Check all review transitions and original workspace persistence; no model download."""
import base64
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from fastapi.testclient import TestClient


def check():
    with TemporaryDirectory() as folder:
        base = Path(folder)
        os.environ.update(AUTOMIND_HOME=folder, COMPUTER_DATA_DIR=folder, RESONANCE_DATA_ROOT=folder,
                          RESONANCE_DB=str(base/"resonance.db"), RESONANCE_MODEL_AUTO_DOWNLOAD="0")
        from unified.app import app
        from computer.config import get_settings
        from .evolution import examine
        assert not examine("The result is ready.", True, "")[-1]
        assert not examine("print(", False, "")[-1]
        assert not examine("x=1", True, "x=1")[-1]
        assert examine("```python\nx=2\n```", True, "x=1")[-1]
        owner = {"Authorization": "Bearer " + get_settings().admin_token}
        original = "def meaning():\n    return 41\n"
        safe = "def meaning():\n    return 42\n"
        z = BytesIO()
        with ZipFile(z, "w") as archive:
            archive.writestr("logic.py", original)
            archive.writestr("readme.txt", "Leave this file alone.")
        encoded = base64.b64encode(z.getvalue()).decode()
        with TestClient(app) as client:
            def post(url, action, code=200, **fields):
                r = client.post(url, json={"action": action, **fields}, headers=owner)
                assert r.status_code == code, (action, r.status_code, r.text[:500])
                return r.json()
            def source(action, code=200, **fields):
                return post("/source-lab/api", action, code, **fields)
            def evolution(action, code=200, **fields):
                return post("/foundry/api", action, code, tool="evolution", **fields).get("result")
            fake_token = {"tool": "evolution", "action": "history"}
            assert client.post("/foundry/api", json=fake_token).status_code == 401
            assert client.post("/foundry/api", json=fake_token, headers=owner | {"Origin": "https://outside.invalid"}).status_code == 403
            preview = source("archive-preview", archive=encoded)
            project = source("archive-import", archive=encoded,
                             archiveSha256=preview["archiveSha256"],
                             selected={r["path"]:r["sha256"] for r in preview["files"]},
                             approved=True,name="Original test workspace")["workspace"]
            assert evolution("files", project=project["id"])["files"] == ["logic.py"]
            item = evolution("open", project=project["id"], path="logic.py")
            assert item["text"] == original
            request = {"project":project["id"],"path":"logic.py","sourceDigest":item["digest"],
                       "instruction":"Return 42 instead.","file":"fixture.gguf","sha256":"0"*64,"approved":True}
            evolution("propose", 422, **(request | {"sourceDigest":"0"*64}))
            evolution("propose", 422, **(request | {"approved":False}))
            evolution("propose", 422, **request)  # no weights: never uses a remote provider or mock.
            assert evolution("history")["drafts"] == []

            # Contract fixture only, not evidence that this new path ran an inference.
            replies = [{"text":safe, "complete":True, "identity":{"sha256":"0"*64}},
                       {"text":"def incomplete(", "complete":False, "identity":{"sha256":"0"*64}}]
            async def completion(data, weights, tmp, installed, purpose, prompt_limit):
                assert purpose == "evolution" and original in data["prompt"] and data["context"] == 4096
                return replies.pop(0)
            with patch("unified.foundry.local_completion", completion):
                draft = evolution("propose", **request)
                partial = evolution("propose", **request)
            assert draft["status"] == "pending" and draft["valid"]
            assert draft["candidateDigest"] == sha256(safe.encode()).hexdigest()
            assert not partial["valid"]
            save = {"id":draft["id"],"candidateDigest":draft["candidateDigest"],"approved":True,"name":"Reviewed test copy"}
            evolution("save", 422, **(save | {"approved":False}))
            evolution("save", 422, **(save | {"id":partial["id"],"candidateDigest":partial["candidateDigest"]}))
            approved = evolution("save", **save)
            assert approved["status"] == "saved-copy"
            evolution("save", 422, **save)
            assert source("workspace-open",id=project["id"],path="logic.py")["text"] == original
            assert source("workspace-open",id=approved["workspace"]["id"],path="logic.py")["text"] == safe
            assert source("workspace-open",id=approved["workspace"]["id"],path="readme.txt")["text"] == "Leave this file alone."
            rejected=evolution("reject",id=partial["id"],candidateDigest=partial["candidateDigest"],approved=True)
            assert rejected["status"]=="rejected"
            assert [x["status"] for x in evolution("history")["drafts"]]==["rejected","saved-copy"]
    print("Evolution: actual workspace/history/approval and unchanged originals verified. Model reply fixture only; real inference not exercised here.")


if __name__=="__main__":
    check()

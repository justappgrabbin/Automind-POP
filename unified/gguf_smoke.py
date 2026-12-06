"""Test the owner boundary and, when supplied, real isolated local completion."""
from hashlib import sha256
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient

fixture=os.environ.get("AUTOMIND_GGUF_TEST_FILE")
with TemporaryDirectory() as home:
    base=Path(home)
    os.environ.update(AUTOMIND_HOME=home,COMPUTER_DATA_DIR=home,RESONANCE_DATA_ROOT=home,
                      RESONANCE_DB=str(base/"resonance.db"),RESONANCE_MODEL_AUTO_DOWNLOAD="0")
    from unified.app import app
    from computer.config import get_settings
    owner={"Authorization":"Bearer "+get_settings().admin_token}
    with TestClient(app) as client:
        def post(action,code=200,**fields):
            r=client.post("/foundry/api",json={"tool":"gguf","action":action,**fields},headers=owner)
            assert r.status_code==code, (action,r.status_code,r.text[:550])
            return r.json()
        assert client.post("/foundry/api",json={"tool":"gguf","action":"catalog"}).status_code==401
        assert client.post("/foundry/api",json={"tool":"gguf","action":"catalog"},
                           headers={**owner,"Origin":"https://other.invalid"}).status_code==403
        facts=post("catalog")["result"]
        assert not facts["files"]
        weights=base/"foundry/local-gguf"
        (weights/"not-weights.gguf").write_bytes(b"ordinary input")
        (weights/"shortcut.gguf").symlink_to(weights/"not-weights.gguf")
        assert [f["file"] for f in post("catalog")["result"]["files"]]==["not-weights.gguf"]
        options={"file":"not-weights.gguf","sha256":"0"*64,"prompt":"Output one sentence."}
        post("infer",422,**options)
        post("infer",422,**(options|{"file":"../not-weights.gguf"}),approved=True)
        post("infer",422,**(options|{"file":"shortcut.gguf"}),approved=True)
        post("infer",422,**(options|{"sha256":"not-a-digest"}),approved=True)
        if facts["runtime"]:
            post("infer",422,**options,approved=True)
        else:
            post("infer",503,**options,approved=True)
        if fixture and not facts["runtime"]:
            raise AssertionError("An actual fixture was supplied but the real runtime is absent.")
        if fixture:
            source=Path(fixture)
            path=weights/"fixture.gguf"
            shutil.copyfile(source,path)
            with path.open("rb") as handle:
                digest=sha256(handle.read()).hexdigest()
            post("infer",422,**(options|{"file":"fixture.gguf"}),approved=True)
            out=post("infer",**(options|{"file":"fixture.gguf","sha256":digest,
                     "prompt":"Reply with exactly one word: hello."}),approved=True,tokens=64)["result"]
            assert out["identity"]["sha256"]==digest and out["identity"]["gpuLayers"]==0
            assert out["text"].strip() and out["outputTokens"]>0 and type(out["complete"]) is bool
            print("Foundry GGUF: real POP LocalModel CPU completion with exact checkpoint SHA, no network fallback.")
        else:
            print("Foundry GGUF: owner/origin gate, no path escape, no symlinks, explicit approval, missing runtime and empty catalog verified. Inference not exercised.")

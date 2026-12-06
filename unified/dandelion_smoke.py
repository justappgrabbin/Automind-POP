"""Real local Dandelion seed-model discovery and artifact download through the UI API."""
import base64,io,os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from fastapi.testclient import TestClient

with TemporaryDirectory() as folder:
    root=Path(folder)
    (root/"resonance").mkdir()
    os.environ.update(RESONANCE_DATA_ROOT=str(root/"resonance"),COMPUTER_DATA_DIR=str(root/"computer"))
    from unified.app import app
    from computer.config import get_settings
    with TestClient(app) as client:
        headers={"Authorization":"Bearer "+get_settings().admin_token}
        def call(action,**values):
            r=client.post("/foundry/api",headers=headers,json={"tool":"specialists","action":action,**values})
            assert r.status_code==200,(action,r.status_code,r.text[:1000])
            return r.json()["result"]
        catalog=call("catalog")
        assert len(catalog["specialists"])==4 and catalog["modelsReady"]
        assert call("retrieve",specialist="Movement",text="gate center evidence")["hits"]
        call("note",specialist="Evolution",text="Independent test notebook entry")
        assert "Independent test notebook entry" in call("notebook",specialist="Evolution")["text"]
        result=call("cycle",text="Compare original gate and center source evidence.")
        assert len(result["cycle"])==12 and all(name["title"] in result["text"] for name in catalog["specialists"].values())
        archive=call("download")
        with ZipFile(io.BytesIO(base64.b64decode(archive["base64"]))) as z:
            assert z.testzip() is None
            assert set(z.namelist())=={"search.py","discovery-index.json"}
            compile(z.read("search.py"),"search.py","exec")
        print("Dandelion verified: real four seed models, original retrieval, persistent note and local discovery artifact.")

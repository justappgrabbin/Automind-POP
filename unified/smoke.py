"""Repeatable test of the combined local app using a disposable owner workspace."""
import os
from pathlib import Path
import tempfile
from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    rd = root / "resonance"
    rd.mkdir()
    os.environ.update(
        AUTOMIND_HOME=folder, RESONANCE_DATA_ROOT=str(rd),
        RESONANCE_DB=str(rd / "resonance.db"), RESONANCE_MODEL_AUTO_DOWNLOAD="0",
        COMPUTER_DATA_DIR=str(root / "computer"),
    )
    from unified.app import app
    from computer.config import get_settings
    with TestClient(app) as client:
        html = client.get("/")
        assert html.status_code == 200 and "/computer/" in html.text and "<iframe" not in html.text
        life=client.get("/life-tools/")
        assert life.status_code==200 and "<iframe" not in life.text and "/life-tools/" in html.text
        assert client.get("/life-tools/core.mjs").headers["content-type"].startswith("text/javascript")
        assert client.get("/life-tools/source",params={"group":"vault","name":"life_compass"}).status_code==200
        assert client.get("/life-tools/source",params={"group":"vault","name":"../life_compass"}).status_code==404
        computer = client.get("/computer/")
        assert computer.status_code == 200 and "/computer/assets/" in computer.text
        import re
        assets = re.findall(r'(?:src|href)="(/computer/assets/[^"]+)"', computer.text)
        assert assets and all(client.get(url).status_code == 200 for url in assets)
        assert client.get("/manifest.webmanifest").json()["scope"] == "/"
        assert client.get("/app-icon.png").headers["content-type"] == "image/png"
        resident = client.post("/api/residents", json={
            "name":"Assembly Test", "birth_date":"1990-01-01",
            "birth_time":"12:00", "place":"San Francisco",
        })
        assert resident.status_code == 201, resident.text
        rid = resident.json()["resident"]["id"]
        purpose = "Test moving a goal to the owner-controlled computer"
        endeavor = client.post(f"/api/mylife/{rid}/endeavors", json={"title":"Assembly verification", "purpose":purpose})
        assert endeavor.status_code == 201, endeavor.text
        assert client.get("/computer/api/v1/projects").status_code == 401
        headers = {"Authorization": "Bearer " + get_settings().admin_token}
        created = client.post("/computer/api/v1/projects", headers=headers, json={"name":"Assembly verification","goal":purpose})
        assert created.status_code == 200, created.text
        assert any(p["name"] == "Assembly verification" for p in client.get("/computer/api/v1/projects",headers=headers).json())
        pid = created.json()["id"]
        planpath = f"/computer/api/v1/projects/{pid}/plan"
        plan = {"outcome":"Write a test receipt", "definition_of_done":["Receipt exists"],
                "steps":[{"id":"receipt","title":"Write receipt","verification":"Read receipt.txt"}]}
        saved=client.put(planpath,headers=headers,json=plan)
        assert saved.status_code==200 and saved.json()["status"]=="draft",saved.text
        version=saved.json()["version"]
        stale=client.post(f"{planpath}/approve?expected_version={version+1}",headers=headers)
        assert stale.status_code in (400,409),stale.text
        approved=client.post(f"{planpath}/approve?expected_version={version}",headers=headers)
        assert approved.status_code==200 and approved.json()["status"]=="approved",approved.text
        edit=client.put(planpath,headers=headers,json={**plan,"outcome":"Write a revised test receipt"})
        assert edit.status_code==200 and edit.json()["status"] in ("draft","needs_reapproval"),edit.text
        coords = {
            "micro":{"gate":41,"line":4,"color":2,"tone":5,"base":3},
            "macro":{"planet":0,"dimension":0,"zodiac":0,"house":0},
            "emergent":{"degree":1,"minute":0,"second":0,"arcSecond":0},
        }
        result = client.post("/api/field/mission",json={"capability":"resolve-address","input":coords})
        assert result.status_code == 200, result.text
        assert result.json()["result"]["address"]["gate"] == 42
        assert (root / "field-state.json").is_file()
        assert client.get("/vendor/synthia-swarm/living.html").status_code == 404
        print("Unified core passed: same origin and static assets, real resident and endeavor, gated Computer project, original field computation and persistence.")

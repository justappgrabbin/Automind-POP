"""Verify the in-process Biverse provider remains the authoritative field calculator."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient

with TemporaryDirectory() as path:
    work=Path(path);(work/"resonance").mkdir()
    os.environ.update(RESONANCE_DATA_ROOT=str(work/"resonance"),RESONANCE_DB=str(work/"resonance"/"data.sqlite"),COMPUTER_DATA_DIR=str(work/"computer"))
    from unified.app import app
    with TestClient(app) as client:
        def call(cap,data):
            r=client.post("/api/field/mission",json={"capability":cap,"input":data})
            assert r.status_code==200,r.text
            return r.json()["result"]
        proof=call("resolve-address",{"micro":{"gate":41,"line":4,"color":2,"tone":5,"base":3},
            "macro":{"planet":0,"dimension":0,"zodiac":0,"house":0},"emergent":{"degree":1,"minute":0,"second":0,"arcSecond":0}})
        assert proof["address"]["gate"]==42
        assert call("locate-perspective",{"expressions":{"Where":"I move"}})["observed"]["proportions"]["Movement"]==1
        print("Embedded Node field receipt passed with original in-process Biverse calculator.")

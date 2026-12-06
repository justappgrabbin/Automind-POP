"""HTTP contract using the original CPU model and ARLM, without mock outputs."""
import json, os
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient

with TemporaryDirectory() as t:
    p=Path(t); (p/"resonance").mkdir()
    os.environ.update(AUTOMIND_HOME=t,RESONANCE_DATA_ROOT=str(p/"resonance"),
                      RESONANCE_DB=str(p/"resonance"/"smoke.db"),COMPUTER_DATA_DIR=str(p/"computer"))
    from unified.app import app
    from computer.config import get_settings
    with TestClient(app) as client:
        url="/foundry/api"
        assert client.get("/foundry/").status_code==200
        assert client.post(url,json={"tool":"model","action":"status"}).status_code==401
        admin={"Authorization":"Bearer "+get_settings().admin_token}
        agent={"Authorization":"Bearer "+get_settings().agent_token}
        assert client.post(url,headers=agent,json={"tool":"model","action":"status"}).status_code==401
        assert client.post(url,headers={**admin,"origin":"https://bad.example"},json={"tool":"model","action":"status"}).status_code==403
        def request(tool,action,code=200,**x):
            response=client.post(url,headers=admin,json={"tool":tool,"action":action,**x})
            assert response.status_code==code,(action,response.status_code,response.text)
            return response.json()
        csv="group,outcome\nfirst,2\nfirst,4\nsecond,9\nsecond,11"
        compare=request("research","compare",csv=csv,group="group",outcome="outcome",iterations=100)["result"]
        assert compare["counts"]==[2,2] and compare["mean_difference"]==-7 and 0<compare["two_sided_permutation_p"]<=1
        other=request("research","compare",code=422,csv=csv,group="missing",outcome="outcome")
        assert "columns" in other["detail"]
        state=request("model","status")
        assert state["result"] is None
        design={"theme":"Syntax","role":"Code specialist","direction":"Verify a test revision","heads":["code"],
                "hardware":{"memoryMiB":2048,"maxTrainingSteps":32}}
        created=request("model","design",design=design)["result"]
        assert created["specification"]["architecture"]=="portable"
        def corpus(words):
            return "\n".join(json.dumps({"prompt":f"Reply to {word}.","response":"OK","head":"code"}) for word in words.split())
        work={"head":"code","steps":16,"corpus":corpus("alpha beta"),"holdout":corpus("river delta")}
        request("model","train",code=422,**work,approved=False)
        request("ledger","history",code=422)
        if state["cpuRuntimeInstalled"]:
            trained=request("model","train",**work,approved=True)["result"]
            assert trained["qualifiedHeads"]==["code"],trained
            qualified=request("model","activate",revision=trained["revision"],head="code")["result"]
            assert qualified["revision"]==trained["revision"]
            assert request("model","generate",prompt="Reply to river.")["result"]["bytes"]>0
            fixture=json.loads((Path(__file__).resolve().parents[1]/"pop/tests/fixtures/arlm_positional_meaning.json").read_text())
            coordinates=fixture["assertions"][0]["position"]["coordinates"]
            for cap,body in (("resolve-address",coordinates),("locate-perspective",{"expressions":{"Where":"I move"}})):
                r=client.post("/api/field/mission",json={"capability":cap,"input":body})
                assert r.status_code==200,r.text
            initial=request("ledger","init")["result"]
            assert initial["revision"]==1,initial
            request("ledger","record",code=422,request=fixture["encounter"],approved=False)
            recording=request("ledger","record",request=fixture["encounter"],approved=True)["result"]
            assert recording["event"]["type"]=="encounter",recording
            evidence=request("ledger","index-evidence",encounter=recording["revision"],request=fixture["assertions"])["result"]
            assert evidence["event"]["type"]=="arlm-evidence",evidence
            frame={"frame":{"observer":"observer:field","referenceFrame":"domain","scale":"term","context":"river","knowledge":"edition-1","temporalReference":"2026-01-01T12:00:00Z"},"expressions":{"Where":"local context","What":"bank"},"weights":{"Where":2,"What":1},"clarify":"Movement"}
            meaning=request("ledger","interpret",encounter=recording["revision"],evidence=evidence["revision"],request=frame)["result"]
            canonical=request("ledger","interpretation-artifacts",revision=meaning["revision"])["result"]
            assert canonical["perspective"] and canonical["address"],canonical.keys()
            request("ledger","rollback",code=422,revision=evidence["revision"],approved=False)
            request("ledger","rollback",revision=evidence["revision"],approved=True)
            status=request("ledger","history")["result"]
            assert len(status["revisions"])>=3,list(status)
            assert request("ledger","export")["result"]["jsonl"]==""
            request("ledger","approve",anchor=fixture["encounter"]["id"],approved=True)
            exported=request("ledger","export")["result"]
            assert len(exported["jsonl"].splitlines())==1 and "rows=1" in exported["receipt"],exported
            audit=request("ledger","dataset-build",inventory={"sources":{},"cases":{}},labels={})["result"]
            assert audit["audit"]["passed"] and audit["coverage"]["shortfall"]==600,audit
            print("Foundry passed real CPU training, qualification, activation, generation, ARLM evidence, approval and export.")
        else:
            request("model","train",code=503,**work,approved=True)
            print("Foundry design saved; missing optional CPU runtime was explicitly reported.")

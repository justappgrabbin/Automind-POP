"""Exercise original relationship graph and consent/revocation via app HTTP."""
import hashlib,json,os,secrets
from urllib.parse import quote
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient

with TemporaryDirectory() as temp:
    p=Path(temp);(p/"resonance").mkdir()
    os.environ.update(AUTOMIND_HOME=temp,RESONANCE_DATA_ROOT=str(p/"resonance"),RESONANCE_DB=str(p/"resonance"/"test.db"),COMPUTER_DATA_DIR=str(p/"computer"))
    from unified.app import app
    from computer.config import get_settings
    with TestClient(app) as client:
        url="/exchange/api"
        token={"Authorization":"Bearer "+get_settings().admin_token}
        assert client.get("/exchange/").status_code==200
        assert client.post(url,json={"action":"roster"}).status_code==401
        assert client.post(url,headers={**token,"Origin":"https://elsewhere.example"},json={"action":"roster"}).status_code==403
        def call(action,code=200,**fields):
            r=client.post(url,headers=token,json={"action":action,**fields})
            assert r.status_code==code,(action,r.status_code,r.text[:600])
            return r.json()
        response=client.post("/api/residents",json={"name":"Private test resident","birth_date":"1990-01-01","birth_time":"12:00","place":"San Francisco"})
        assert response.status_code==201,response.text[:500]
        rid=response.json()["resident"]["id"]
        r=client.put("/api/mylife/"+rid,json={"values":{"needs":"drawing","skills":"editing"}})
        assert r.status_code==200,r.text
        call("prepare",code=422,resident=rid,name="Local alias")
        own=call("prepare",resident=rid,name="Local alias",skills="editing",approved=True)["package"]
        assert "design" not in own["profile"] and own["profile"]["skills"]==["editing"]
        revised=call("prepare",resident=rid,name="Local alias",includeCenters=True,approved=True)["package"]
        assert len(revised["profile"]["design"]["centers"])==9 and revised["revision"]==2
        assert "San Francisco" not in json.dumps(revised) and "1990-01-01" not in json.dumps(revised) and "12:00" not in json.dumps(revised)
        assert call("revoke",resident=rid,approved=True)["package"]["revoked"]
        call("accept",code=422,package=own,approved=True)
        peer={"format":own["format"],"id":"person_"+secrets.token_hex(16),"revision":1,"revoked":False,
              "profile":{"name":"Peer alias","skills":["drawing"],"needs":["editing"]}}
        call("accept",code=422,package=peer)
        call("accept",code=422,package={**peer,"profile":{**peer["profile"],"birth_date":"2000-01-01"}},approved=True)
        call("accept",package=peer,approved=True)
        graph=call("network",resident=rid)
        assert graph["matches"][0]["peerName"]=="Peer alias" and graph["matches"][0]["overlap"]["theirSkillsForMyNeeds"]==["drawing"] and "Klein" in graph["graph"]["engine"]
        def place(body=b"",status=201,extra_headers=None,**updates):
            meta={"resident":rid,"title":"Editing drawing notebook","kind":"research","approved":True,**updates}
            headers={**token,"X-AutoMind-Placement":quote(json.dumps(meta),safe=""),**(extra_headers or {})}
            response=client.post("/exchange/items",headers=headers,content=body)
            assert response.status_code==status,response.text[:600]
            return response.json()
        content=(b"\x00\x40\xff\r\n"*200000)
        place(content,422,filename="../escape")
        place(content,403,filename="safe.bin",extra_headers={"Origin":"https://elsewhere.example"})
        place(content,422,filename="unapproved.bin",approved=False)
        place(b"x",413)
        place(title="Drawing project",kind="project")
        placed=place(content,filename="drawing.bin",address="fixture:14")["item"]
        assert placed["bytes"]==len(content) and placed["sha256"]==hashlib.sha256(content).hexdigest()
        file_url="/exchange/items/"+placed["id"]+"/attachment"
        assert client.get(file_url).status_code==401
        file=client.get(file_url,headers=token)
        assert file.content==content and file.headers["content-type"]=="application/octet-stream"
        assert file.headers["content-disposition"].startswith("attachment")
        private=call("placements",resident=rid)
        assert private["peers"]==[] and len(private["items"])==2
        item=next(x for x in private["items"] if x["id"]==placed["id"])
        assert item["placement"]["kind"]=="research" and any("drawing" in a["terms"] for a in item["placement"]["anchors"])
        assert any(edge["relation"]=="holds-address" and edge["to"]=="address:fixture:14" for edge in private["graph"]["edges"])
        assert call("network",resident=rid)["items"]==[]
        assert "drawing.bin" not in json.dumps(call("prepare",resident=rid,name="Local alias",approved=True))
        tomb={k:v for k,v in peer.items() if k!="profile"}
        call("accept",package={**tomb,"revoked":True,"revision":2},approved=True)
        call("accept",code=422,package=peer,approved=True)
        assert call("network",resident=rid)["peers"]==[]
        print("Exchange verified: owner gate, field-by-field consent, no birth export, original graph/matching, manual revocation and replay rejection; exact local binary with original graph placement, attachment isolation and no exchange export.")

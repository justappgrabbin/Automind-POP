import base64
import hashlib
import os
from pathlib import Path
import tempfile
from io import BytesIO
from zipfile import ZipFile
from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    (root/"resonance").mkdir()
    os.environ.update(AUTOMIND_HOME=folder,RESONANCE_DATA_ROOT=str(root/"resonance"),
        RESONANCE_DB=str(root/"resonance"/"state.db"),COMPUTER_DATA_DIR=str(root/"computer"),
        RESONANCE_MODEL_AUTO_DOWNLOAD="0")
    from unified.app import app
    from computer.config import get_settings
    with TestClient(app) as client:
        site=client.get("/source-lab/")
        assert site.status_code==200 and "<iframe" not in site.text
        assert client.post("/source-lab/api",json={"action":"list"}).status_code==401
        assert client.post("/source-lab/api",json={"action":"list"},headers={"Authorization":"Bearer "+get_settings().agent_token}).status_code==401
        headers={"Authorization":"Bearer "+get_settings().admin_token}
        assert client.post("/source-lab/api",json={"action":"list"},headers={**headers,"Origin":"https://invalid.example"}).status_code==403
        def call(action,**kwargs):
            result=client.post("/source-lab/api",json={"action":action,**kwargs},headers=headers)
            assert result.status_code==200,(action,result.text)
            return result.json()
        assert call("list")=={"files":[]}
        source='// desert-lantern\nconsole.log(7*6);\n'.encode()
        saved=call("import",name="demo.js",base64=base64.b64encode(source).decode())["file"]
        assert saved["digest"]==hashlib.sha256(source).hexdigest() and saved["addressKey"]
        assert call("list")["files"][0]=={**saved,"parent":None}
        locator={"path":saved["path"],"addressKey":saved["addressKey"]}
        recall=call("recall",**locator)
        assert recall["automaton"]=="addressed-file-recall" and base64.b64decode(recall["base64"])==source
        matches=call("search",query="desert lantern")["matches"]
        assert any(x["path"]==saved["path"] and "desert-lantern" in x["text"] for x in matches),matches
        run=call("run",**locator)
        assert run["ok"] and run["receipt"]["stdout"]==["42"] and run["receipt"]["stages"]==11,run
        opened=call("open",**locator)
        assert opened["text"].encode()==source
        rejected=client.post("/source-lab/api",json={"action":"revise",**locator,"expectedDigest":"stale","text":"console.log(9);"},headers=headers)
        assert rejected.status_code==422
        updated=call("revise",**locator,expectedDigest=saved["digest"],text="console.log(9);")
        assert updated["file"]["path"]!=saved["path"] and updated["parent"]["digest"]==saved["digest"]
        assert base64.b64decode(call("recall",**locator)["base64"])==source
        assert call("workspace-save",**locator,name="Regression workspace")["workspace"]["name"]=="Regression workspace"
        assert call("workspace-list")["workspaces"][0]["name"]=="Regression workspace"
        def bundle(items):
            blob=BytesIO()
            with ZipFile(blob,"w") as archive:
                for name,data in items:
                    archive.writestr(name,data)
            return base64.b64encode(blob.getvalue()).decode()
        def deny(action,**fields):
            result=client.post("/source-lab/api",json={"action":action,**fields},headers=headers)
            assert result.status_code==422,result.text[:600]
        archive=bundle([("src/demo.js",source),("img.bin",b"\x00\xff"),("src/config.txt","local only")])
        review=call("archive-preview",archive=archive)
        assert review["files"][0]["sha256"]==hashlib.sha256(source).hexdigest() and "reason" in review["files"][1]
        request={"archive":archive,"archiveSha256":review["archiveSha256"],"name":"Reviewed source package",
                 "selected":{"src/demo.js":review["files"][0]["sha256"]}}
        deny("archive-import",**request)
        deny("archive-import",**{**request,"selected":{"src/demo.js":"changed"}},approved=True)
        project=call("archive-import",**request,approved=True)["workspace"]
        assert project["paths"]==["src/demo.js"]
        deny("archive-import",**request,approved=True)
        assert call("workspace-files",id=project["id"])["files"]==["src/demo.js"]
        opened=call("workspace-open",id=project["id"],path="src/demo.js")
        assert opened["text"].encode()==source
        change={"id":project["id"],"path":"src/demo.js","text":"console.log(43);","name":"Edited ZIP copy"}
        deny("workspace-copy-edit",**change,expectedDigest="stale")
        copy=call("workspace-copy-edit",**change,expectedDigest=opened["digest"])["workspace"]
        assert call("workspace-open",id=copy["id"],path="src/demo.js")["text"]=="console.log(43);"
        assert call("workspace-open",id=project["id"],path="src/demo.js")["text"].encode()==source

        deny("archive-preview",archive=bundle([("../unsafe.txt","no")]))
        deny("archive-preview",archive=bundle([("src/file.txt","first"),("src/FILE.txt","second")]))
        call("journal-write",text="Original survived a revision")
        assert call("journal-list")["entries"][0]["task"]=="Original survived a revision"
        print("Source Lab passed: owner only, original bytes, address/recall, search, isolated run, non-destructive editor revisions, remembered workspace, reviewed project ZIP with selection, and journal.")

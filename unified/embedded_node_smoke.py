"""Exercise the app-private persistent Node adapter with no per-action processes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os, json, secrets, subprocess, sys
import httpx

root=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as tmp:
    key=secrets.token_urlsafe(48)
    for module in ("unified.source_lab_smoke","unified.exchange_smoke","unified.embedded_field_smoke","unified.embedded_evidence_smoke"):
        with TemporaryDirectory(dir=tmp) as state:
            env={**os.environ,"AUTOMIND_HOME":state,"AUTOMIND_EMBEDDED_SOURCE_STATE":str(Path(state)/"source"),
                 "AUTOMIND_EMBEDDED_TOKEN":key,"AUTOMIND_EMBEDDED_PORT":"0"}
            process=subprocess.Popen(["node",str(root/"unified/embedded-node.mjs")],env=env,stdout=subprocess.PIPE,text=True)
            try:
                port=json.loads(process.stdout.readline())["port"]
                env["AUTOMIND_EMBEDDED_PORT"]=str(port)
                with httpx.Client(trust_env=False,timeout=5) as client:
                    boundary=f"http://127.0.0.1:{port}"
                    assert client.post(boundary+"/source",json={"action":"list"}).status_code==403
                    headers={"x-automind-embedded-token":key}
                    assert client.post(boundary+"/execute",headers=headers,json={"command":"anything"}).status_code==422
                    assert client.post(boundary+"/field",headers=headers,json={"capability":"shell"}).status_code==422
                subprocess.run([sys.executable,"-m",module],env=env,cwd=root,check=True,timeout=90)
            finally:
                process.terminate()
                process.wait(timeout=8)

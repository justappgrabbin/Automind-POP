from tempfile import TemporaryDirectory
from pathlib import Path
import os
import hmac
import hashlib
from fastapi.testclient import TestClient

with TemporaryDirectory() as folder:
    root=Path(folder)
    (root/"resonance").mkdir()
    os.environ.update(RESONANCE_DATA_ROOT=str(root/"resonance"), COMPUTER_DATA_DIR=str(root/"computer"),
                      RESONANCE_MODEL_AUTO_DOWNLOAD="0", AUTOMIND_ANDROID_WEBVIEW_KEY="smoke-only-key")
    from unified.app import app
    with TestClient(app) as client:
        nonce="0123456789abcdef"*2
        assert client.get("/_android/ready").status_code==403
        assert client.get(f"/_android/ready?challenge={nonce}").json()=={"ready":True,"proof":hmac.new(b"smoke-only-key",nonce.encode(),hashlib.sha256).hexdigest()}
        for url in ("/","/computer/","/api/residents","/source-lab/","/src/main.js"):
            assert client.get(url).status_code==403
        client.cookies.set("automind_android_session","smoke-only-key")
        assert client.get("/").status_code==200
        assert client.get("/computer/").status_code==200
        assert client.post("/source-lab/api",json={"action":"list"}).status_code==401
        print("Android loopback cookie authenticates this WebView; the owner gate stays separate.")

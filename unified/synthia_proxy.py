"""Serve the Synthia organism desktop (its own Node server) at /synthia/ on AutoMind's origin.
Requests a Synthia page makes to absolute paths (/api/..., /assets/...) are sent back to Synthia
by the page they came from, so its original code runs unchanged next to Resonance's /api."""
import os
from urllib.parse import urlsplit
import httpx
from starlette.responses import Response, RedirectResponse

PORT = int(os.environ.get("SYNTHIA_PORT", "8765"))
UPSTREAM = f"http://127.0.0.1:{PORT}"
HOP = {"host", "connection", "keep-alive", "transfer-encoding", "te", "upgrade", "content-length", "accept-encoding"}

def _from_synthia(scope) -> bool:
    for k, v in scope.get("headers", []):
        if k == b"referer":
            return urlsplit(v.decode("latin-1")).path.startswith("/synthia/")
    return False

class SynthiaProxy:
    def __init__(self, app):
        self.app = app
        self.client = httpx.AsyncClient(timeout=60)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        path = scope["path"]
        if path == "/synthia":
            return await RedirectResponse("/synthia/")(scope, receive, send)
        if path.startswith("/synthia/"):
            target = path[len("/synthia"):]
        elif _from_synthia(scope) and not path.startswith(("/os/", "/grove/", "/computer", "/operator")):
            target = path
        else:
            return await self.app(scope, receive, send)
        body = b""
        while True:
            msg = await receive()
            body += msg.get("body", b"")
            if not msg.get("more_body"):
                break
        raw = {k.decode(): v.decode("latin-1") for k, v in scope["headers"]}
        headers = {k: v for k, v in raw.items() if k not in HOP}
        own = f"http://{raw.get('host', '')}"
        if headers.get("origin") == own:
            headers["origin"] = UPSTREAM
        if "referer" in headers and headers["referer"].startswith(own):
            headers["referer"] = UPSTREAM + urlsplit(headers["referer"]).path.replace("/synthia", "", 1)
        url = UPSTREAM + target + (("?" + scope["query_string"].decode()) if scope["query_string"] else "")
        try:
            r = await self.client.request(scope["method"], url, headers=headers, content=body)
        except httpx.HTTPError:
            return await Response("The Synthia desktop is not running.", 503)(scope, receive, send)
        out = {k: v for k, v in r.headers.items() if k.lower() not in HOP and k.lower() != "content-encoding"}
        await Response(r.content, r.status_code, out)(scope, receive, send)

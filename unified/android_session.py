"""When installed on Android, restrict loopback HTTP to this app's WebView."""
import os
import hashlib
import hmac
import re
from urllib.parse import parse_qs
import secrets
from http.cookies import SimpleCookie, CookieError
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Scope, Receive, Send

COOKIE="automind_android_session"

class AndroidSession:
    def __init__(self, app: ASGIApp):
        self.app=app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        expected=os.environ.get("AUTOMIND_ANDROID_WEBVIEW_KEY")
        if not expected or scope["type"]!="http":
            await self.app(scope,receive,send)
            return
        raw=[v for k,v in scope["headers"] if k==b"cookie"]
        jar=SimpleCookie()
        supplied=""
        try:
            for candidate in raw:
                jar.load(candidate.decode("latin-1"))
            if COOKIE in jar: supplied=jar[COOKIE].value
        except (ValueError,CookieError):
            pass
        if supplied and secrets.compare_digest(supplied.encode("utf-8"),expected.encode("utf-8")):
            await self.app(scope,receive,send)
            return
        # The Android health poll checks readiness without exposing app state.
        if scope["path"]=="/_android/ready" and scope["method"]=="GET":
            query=parse_qs(scope.get("query_string",b"").decode("ascii",errors="ignore"))
            nonce=query.get("challenge",[""])[0]
            if re.fullmatch(r"[0-9a-f]{32}",nonce):
                proof=hmac.new(expected.encode(),nonce.encode(),hashlib.sha256).hexdigest()
                await JSONResponse({"ready":True,"proof":proof},headers={"Cache-Control":"no-store"})(scope,receive,send)
                return
        await JSONResponse({"detail":"Open AutoMind from the Android app."},status_code=403,
                           headers={"Cache-Control":"no-store"})(scope,receive,send)

"""Isolated ASGI surface: no charts, owner console, files, or other app routes."""
import json
import os
import sqlite3
from pathlib import Path

from cryptography.exceptions import InvalidTag
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from .peer_exchange import ENDPOINT, MAX_BODY, PeerInbox


def create_ingress(data_dir=None):
    async def receive(request):
        data=bytearray()
        headers={"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}
        try:
            base=data_dir or os.environ.get("COMPUTER_DATA_DIR")
            if not base:
                return JSONResponse({"detail":"Peer reception is not configured."},status_code=503,headers=headers)
            async for chunk in request.stream():
                data.extend(chunk)
                if len(data)>MAX_BODY:
                    return JSONResponse({"detail":"Exchange packet too large."},status_code=413,headers=headers)
            result=PeerInbox(Path(base)).receive(json.loads(data))
            return JSONResponse(result,status_code=202,headers=headers)
        except (ValueError,TypeError,UnicodeDecodeError,InvalidTag,sqlite3.IntegrityError):
            return JSONResponse({"detail":"Exchange packet not accepted."},status_code=403,headers=headers)
    return Starlette(routes=[Route(ENDPOINT,receive,methods=["POST"])])


app=create_ingress()

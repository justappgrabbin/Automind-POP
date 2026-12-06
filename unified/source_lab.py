"""Owner-gated entry to original addressed admission, recall, search and bounded JS execution."""
import asyncio
import json
import os
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from computer.config import get_settings
from computer.security import require_admin
from . import embedded_node
from .source_archive import archive_action

ROOT=Path(__file__).resolve().parents[1]
router=APIRouter(prefix="/source-lab", include_in_schema=False)
lock=asyncio.Lock()
MAX_BYTES=1_500_000

@router.get("/")
def page():
    return FileResponse(ROOT/"unified/source-lab.html", media_type="text/html",headers={
        "Content-Security-Policy":"default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'self'",
        "X-Content-Type-Options":"nosniff","Cache-Control":"no-store"})

@router.post("/api")
async def run(request: Request, _owner: str=Depends(require_admin)):
    origin=request.headers.get("origin")
    if origin and origin!=f"{request.url.scheme}://{request.url.netloc}":
        raise HTTPException(403,"Cross-origin requests are disabled.")
    payload=bytearray()
    async for chunk in request.stream():
        payload.extend(chunk)
        if len(payload)>MAX_BYTES:
            raise HTTPException(413,"Source Lab request exceeds the file limit.")
    try:
        value=json.loads(payload)
    except (ValueError,UnicodeDecodeError) as error:
        raise HTTPException(400,"Use JSON.") from error
    if not isinstance(value,dict) or value.get("action") not in ("list","import","recall","search","run","open","revise","workspace-save","workspace-list","workspace-files","workspace-open","workspace-copy-edit","journal-write","journal-list","archive-preview","archive-import"):
        raise HTTPException(400,"Unknown Source Lab action.")
    if value["action"] in ("archive-preview","archive-import"):
        try:
            requested=value["action"]
            value=await asyncio.to_thread(archive_action,value)
        except (ValueError,OSError) as error:
            raise HTTPException(422,str(error)) from error
        if requested=="archive-preview":
            return value
    return await operate(value)


async def operate(value):
    """Call the same original workspace backend from other owner-gated routes."""
    payload=json.dumps(value,ensure_ascii=False).encode()
    if embedded_node.enabled():
        return await embedded_node.call("source",value)
    state=get_settings().data_dir/"source-lab"
    state.mkdir(exist_ok=True,mode=0o700)
    async with lock:
        try:
            child=await asyncio.create_subprocess_exec(
                "node",str(ROOT/"unified/source-lab-worker.mjs"),str(state),
                stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE,
                cwd=str(state),env={**{k:os.environ[k] for k in ("PATH","LANG","LC_ALL","AUTOMIND_QEMU_TIMING") if k in os.environ},
                                   "HOME":str(state),"AUTOMIND_EXECUTION_MODE":"mobile-quickjs"},
            )
        except FileNotFoundError as error:
            raise HTTPException(503,"The bundled Node runtime could not be started.") from error
        try:
            out,_=await asyncio.wait_for(child.communicate(bytes(payload)),20)
        except (TimeoutError,asyncio.CancelledError):
            if child.returncode is None:
                try: child.kill()
                except ProcessLookupError: pass
            await child.wait()
            if asyncio.current_task().cancelling(): raise
            raise HTTPException(504,"The Source Lab took too long.")
    try:
        response=json.loads(out)
    except (ValueError,UnicodeDecodeError) as error:
        raise HTTPException(503,"The Source Lab runtime or source package is unavailable.") from error
    if response.get("ok") is not True:
        raise HTTPException(422,response.get("error","Source Lab operation failed."))
    return response["result"]

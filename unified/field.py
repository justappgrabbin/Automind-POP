from __future__ import annotations
import asyncio
import json
import importlib.util
import sys
from . import embedded_node
import os
from pathlib import Path
from fastapi import APIRouter, HTTPException, Request

router = APIRouter(prefix="/api/field")
ROOT = Path(__file__).resolve().parents[1]
MISSIONS = ("resolve-address", "locate-perspective", "compare-position")
LOCK = asyncio.Lock()

@router.get("/capabilities")
async def capabilities():
    return {"capabilities": MISSIONS}

@router.post("/mission")
async def mission(request: Request):
    origin = request.headers.get("origin")
    if origin and origin != f"{request.url.scheme}://{request.url.netloc}":
        raise HTTPException(403, "Cross-origin requests are disabled.")
    data = bytearray()
    async for part in request.stream():
        data.extend(part)
        if len(data) > 32768:
            raise HTTPException(413, "Mission request too large.")
    try:
        payload = json.loads(data)
    except (ValueError, UnicodeDecodeError) as error:
        raise HTTPException(400, "Expected a JSON mission.") from error
    if not isinstance(payload, dict) or payload.get("capability") not in MISSIONS or not isinstance(payload.get("input"), dict):
        raise HTTPException(400, "Select a listed field tool and supply a JSON object.")
    if embedded_node.enabled():
        if payload["capability"]=="locate-perspective":
            key="automind_original_biverse_dimensional"
            if key not in sys.modules:
                spec=importlib.util.spec_from_file_location(key,ROOT/"pop/vendor/biverse/human_design/dimensional.py")
                module=importlib.util.module_from_spec(spec)
                sys.modules[key]=module
                spec.loader.exec_module(module)
            module=sys.modules[key]
            x=payload["input"]
            try:
                engine=module.PerspectiveEngine()
                observed=engine.locate(x["expressions"],x.get("weights"))
                clarity=x.get("clarify")
                payload["providerResult"]={"observed":observed.to_dict(),
                    "clarified":engine.clarify(observed,clarity).to_dict() if clarity is not None else None}
            except (ValueError,TypeError,KeyError) as error:
                raise HTTPException(422,"Biverse requires valid question expressions.") from error
        return {"ok":True,"result":await embedded_node.call("field",payload)}
    path = Path(os.environ.get("AUTOMIND_HOME", str(Path.home() / ".local/share/automind")))
    path.mkdir(parents=True, exist_ok=True)
    async with LOCK:
        try:
            child = await asyncio.create_subprocess_exec(
                "node", str(ROOT / "pop/src/cli.mjs"), payload["capability"],
                str(path / "field-state.json"), json.dumps(payload["input"]),
                cwd=str(ROOT / "pop"),
                env={k: os.environ[k] for k in ("PATH", "HOME", "LANG", "LC_ALL", "POP_PYTHON") if k in os.environ},
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            )
        except FileNotFoundError as error:
            raise HTTPException(503, "Node.js is required.") from error
        try:
            stdout, _ = await asyncio.wait_for(child.communicate(), 30)
        except (TimeoutError, asyncio.CancelledError) as error:
            if child.returncode is None:
                child.kill()
            await child.wait()
            if isinstance(error, asyncio.CancelledError):
                raise
            raise HTTPException(504, "Field mission timed out.") from error
        if child.returncode:
            raise HTTPException(422, "The original field engine rejected the request.")
        return {"ok": True, "result": json.loads(stdout)}

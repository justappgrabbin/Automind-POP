"""Manual consented exchange using the original Resonance Node's relationship engine."""
from contextlib import closing
import asyncio, hashlib, json, os, re, secrets, sqlite3
from urllib.parse import unquote
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from computer.config import get_settings
from computer.security import require_admin
from . import embedded_node
from .peer_exchange import PeerInbox, fingerprint, send_to_peer, validate_packet
from automind.resonance.api import store
from automind.resonance.human_design import bodygraph

ROOT=Path(__file__).resolve().parents[1]
router=APIRouter(prefix="/exchange",include_in_schema=False)
VERSION="automind-resonance-summary-v1"
CENTERS={"Head","Ajna","Throat","G","Heart","Spleen","Solar Plexus","Sacral","Root","G Center","Ego"}
lock=asyncio.Lock()
TEXT_FIELDS={"name","skills","needs","goals","interests","dream"}
ITEM_KINDS={"project","idea","need","offer","resource","research","art","code","media","note","other"}
MAX_BINARY=250*1024*1024
MAX_TOTAL=2*MAX_BINARY
NO_STORE={"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}

def connect():
    path=get_settings().data_dir/"resonance-exchange.sqlite"
    db=sqlite3.connect(path,timeout=5)
    db.execute("PRAGMA journal_mode=WAL")
    with db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS outgoing(resident TEXT PRIMARY KEY, id TEXT UNIQUE NOT NULL, revision INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS prepared_exchange(id TEXT PRIMARY KEY, revision INTEGER NOT NULL, digest TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS imported(id TEXT PRIMARY KEY, revision INTEGER NOT NULL, revoked INTEGER NOT NULL, profile TEXT);
        CREATE TABLE IF NOT EXISTS placements(id TEXT PRIMARY KEY, resident TEXT NOT NULL, item TEXT NOT NULL, bytes INTEGER NOT NULL);
        """)
    return db

def person_id(value):
    if not isinstance(value,str) or not re.fullmatch(r"person_[0-9a-f]{32}",value):raise ValueError("Invalid exchange ID.")
    return value

def resident_id(value):
    if not isinstance(value,str) or not re.fullmatch(r"[0-9a-f]{32}",value):raise ValueError("Choose one of your local profiles.")
    return value

def text(value,maximum):
    if not isinstance(value,str):return ""
    return value.strip()[:maximum]

def terms(value):
    if isinstance(value,str):value=re.split(r"[,\n]",value)
    if not isinstance(value,list):return []
    return [s for v in value[:24] if (s:=text(v,90))]

def summary(value,strict=False):
    if not isinstance(value,dict):raise ValueError("Invalid summary.")
    if strict and set(value)-TEXT_FIELDS-{"design"}:raise ValueError("This file contains fields outside the shared-summary format.")
    p={k:terms(value.get(k)) for k in ("skills","needs","goals","interests")}
    p.update(name=text(value.get("name"),90),dream=text(value.get("dream"),320))
    if not p["name"]:raise ValueError("Choose a display name or alias.")
    if "design" in value:
        design=value["design"]
        if not isinstance(design,dict) or set(design)!={"centers"} or not isinstance(design["centers"],dict):
            raise ValueError("Exchange supports chart center states only, not full charts.")
        centers=design["centers"]
        if len(centers)>9 or any(k not in CENTERS or v not in ("Defined","Undefined","Open") for k,v in centers.items()):
            raise ValueError("Invalid chart center state.")
        p["design"]={"centers":centers}
    return p

def prepare(value):
    resident=store.get_resident(resident_id(value.get("resident")))
    identity=value["resident"]
    with closing(connect()) as db,db:
        row=db.execute("SELECT id,revision FROM outgoing WHERE resident=?",(identity,)).fetchone()
        identifier,revision=(row[0],row[1]+1) if row else ("person_"+secrets.token_hex(16),1)
        revoke=value.get("action")=="revoke"
        if value.get("approved") is not True:raise ValueError("Review the exact summary or revocation and confirm before making a file.")
        result={"format":VERSION,"id":identifier,"revision":revision,"revoked":revoke}
        if not revoke:
            staged={k:value.get(k) for k in TEXT_FIELDS}
            if value.get("includeCenters") is True:
                centers={r["name"]:("Defined" if r["defined"] else "Undefined") for r in bodygraph(resident["chart"])["centers"]}
                staged["design"]={"centers":centers}
            result["profile"]=summary(staged)
        elif not row:
            raise ValueError("This profile has not made an exchange file yet.")
        db.execute("INSERT INTO outgoing VALUES (?,?,?) ON CONFLICT(resident) DO UPDATE SET revision=excluded.revision",(identity,identifier,revision))
        db.execute("INSERT INTO prepared_exchange VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET revision=excluded.revision,digest=excluded.digest",
                   (identifier,revision,fingerprint(result)))
    return {"package":result}

def accept(value):
    if value.get("approved") is not True:raise ValueError("Review the exact exchange file before importing.")
    package=value.get("package")
    if not isinstance(package,dict) or package.get("format")!=VERSION or set(package)-{"format","id","revision","revoked","profile"}:
        raise ValueError("Choose a valid AutoMind exchange file.")
    identifier=person_id(package.get("id"))
    revision=package.get("revision")
    revoke=package.get("revoked")
    if type(revision) is not int or not 1<=revision<=2147483647 or type(revoke) is not bool:
        raise ValueError("Invalid exchange revision.")
    if revoke and "profile" in package:raise ValueError("A revocation cannot carry profile data.")
    profile=None if revoke else summary(package.get("profile"),strict=True)
    with closing(connect()) as db,db:
        if db.execute("SELECT 1 FROM outgoing WHERE id=?",(identifier,)).fetchone():
            raise ValueError("This is one of your own exchange files.")
        previous=db.execute("SELECT revision FROM imported WHERE id=?",(identifier,)).fetchone()
        if previous and previous[0]>=revision:raise ValueError("This revision is not newer than the one already imported.")
        if not previous and db.execute("SELECT count(*) FROM imported").fetchone()[0]>=150:
            raise ValueError("The local exchange has reached its 150-profile limit.")
        db.execute("INSERT INTO imported VALUES (?,?,?,?) ON CONFLICT(id) DO UPDATE SET revision=excluded.revision,revoked=excluded.revoked,profile=excluded.profile",
                   (identifier,revision,int(revoke),json.dumps(profile,ensure_ascii=False) if profile is not None else None))
    return {"revision":revision,"revoked":revoke,"id":identifier}

async def network(value, placements=False):
    mine=None
    if value.get("resident"):
        local=store.get_resident(resident_id(value.get("resident")))
        mylife=store.personal_profile(local["id"])
        mine={**summary({"name":local["name"],"skills":mylife.get("skills"),"needs":mylife.get("needs"),"dream":mylife.get("dream"),
                      "goals":[r["title"] for r in store.list_endeavors(local["id"])]}),"id":"local-"+local["id"]}
        if not placements and value.get("compareCenters") is True:
            mine["design"]={"centers":{r["name"]:("Defined" if r["defined"] else "Undefined") for r in bodygraph(local["chart"])["centers"]}}
    with closing(connect()) as db:
        peers=[{"id":i,**json.loads(p)} for i,p in db.execute("SELECT id,profile FROM imported WHERE revoked=0").fetchall()] if not placements else []
        local_items=[json.loads(item) for (item,) in db.execute(
            "SELECT item FROM placements WHERE resident=? ORDER BY rowid DESC LIMIT 100",(local["id"],))] if placements and mine else []
    payload={"mine":mine,"peers":peers,"localItems":local_items}
    if embedded_node.enabled():
        return {"peers":peers,**await embedded_node.call("exchange",payload)}
    child=await asyncio.create_subprocess_exec("node",str(ROOT/"unified/exchange-worker.cjs"),
        stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE,stdin=asyncio.subprocess.PIPE,
        env={k:os.environ[k] for k in ("PATH","LANG","HOME") if k in os.environ})
    try:
        out,_=await asyncio.wait_for(child.communicate(json.dumps(payload,ensure_ascii=False).encode()),12)
    except (TimeoutError,asyncio.CancelledError) as error:
        if child.returncode is None:child.kill()
        await child.wait()
        if isinstance(error,asyncio.CancelledError):raise
        raise HTTPException(504,"The local relationship engine timed out.") from error
    if child.returncode:raise HTTPException(503,"The original Resonance graph engine is unavailable.")
    return {"peers":peers,**json.loads(out)}

def inbox():
    return PeerInbox(get_settings().data_dir)


def verify_outgoing(packet):
    packet=validate_packet(packet)
    with closing(connect()) as db:
        row=db.execute("SELECT revision,digest FROM prepared_exchange WHERE id=?",(packet["id"],)).fetchone()
    if row!=(packet["revision"],fingerprint(packet)):
        raise ValueError("Make a fresh summary or revocation in this app, then select the exact file.")
    return packet


def peer_action(code, x):
    box=inbox()
    if code=="peer-state":
        return box.state()
    if x.get("approved") is not True:
        raise ValueError("Review and confirm this peer action first.")
    if code=="peer-create":
        return box.create(x.get("label"))
    if code=="peer-close":
        box.close(x.get("pair"))
        return {"closed":True}
    if code in ("peer-accept","peer-decline"):
        return box.review(x.get("packetId"),code=="peer-accept",x.get("digest"),
                          lambda packet:accept({"approved":True,"package":packet}))
    raise ValueError("Choose an Exchange action.")


@router.get("/")
def page():
    return FileResponse(ROOT/"unified/exchange.html",media_type="text/html",headers={**NO_STORE,
        "Content-Security-Policy":"default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'self'"})

def check_origin(request: Request):
    origin=request.headers.get("origin")
    if origin and origin!=f"{request.url.scheme}://{request.url.netloc}":
        raise HTTPException(403,"Cross-origin requests are disabled.")


def item_directory():
    return get_settings().data_dir/"resonance-assets"


@router.post("/items",status_code=201)
async def register_item(request:Request,_owner:str=Depends(require_admin)):
    check_origin(request)
    encoded=request.headers.get("x-automind-placement","")
    if not encoded or len(encoded)>12000:
        raise HTTPException(422,"Provide bounded placement details.")
    try:
        meta=json.loads(unquote(encoded,errors="strict"))
        if not isinstance(meta,dict) or meta.get("approved") is not True:
            raise ValueError("Review and approve the local placement first.")
        resident=store.get_resident(resident_id(meta.get("resident")))["id"]
        title=text(meta.get("title"),180)
        if not title:
            raise ValueError("Enter an item title.")
        name=text(meta.get("filename"),160)
        if name and (name in {".",".."} or re.search(r"[/\\\x00-\x1f\x7f]",name)):
            raise ValueError("Use a plain attachment filename.")
        kind=meta.get("kind")
        if kind and (not isinstance(kind,str) or kind not in ITEM_KINDS):
            raise ValueError("Choose a supported content type.")
    except (ValueError,KeyError) as error:
        raise HTTPException(422,str(error)) from error
    identifier="item_"+secrets.token_hex(16)
    item={"id":identifier,"ownerId":"local-"+resident,"title":title,"kind":kind or None,
          "description":text(meta.get("description"),1800),"tags":terms(meta.get("tags"))[:12],
          "address":text(meta.get("address"),220) or None,"filename":name,
          "mime":text(meta.get("mime"),120) if name else "",
          "hasFile":bool(name)}
    async with lock:
        with closing(connect()) as db:
            count,total=db.execute("SELECT count(*),coalesce(sum(bytes),0) FROM placements").fetchone()
            if count>=100:
                raise HTTPException(409,"This workspace has reached the 100-placement limit.")
            allowed=min(MAX_BINARY,MAX_TOTAL-total) if name else 0
            size=0
            digest=hashlib.sha256()
            folder=item_directory()
            folder.mkdir(mode=0o700,exist_ok=True)
            target=folder/(identifier+".bin")
            created=False
            saved=False
            try:
                with target.open("xb") as stream:
                    created=True
                    target.chmod(0o600)
                    async for chunk in request.stream():
                        size+=len(chunk)
                        if size>allowed:
                            raise HTTPException(413,"Attachment exceeds the file or workspace storage limit.")
                        if chunk:
                            stream.write(chunk)
                            digest.update(chunk)
                if name:
                    item.update(bytes=size,sha256=digest.hexdigest())
                with db:
                    db.execute("INSERT INTO placements VALUES (?,?,?,?)",(identifier,resident,json.dumps(item,ensure_ascii=False),size))
                saved=bool(name)
            finally:
                if created and not saved:
                    target.unlink(missing_ok=True)
    return {"item":item}


@router.get("/items/{identifier}/attachment")
def attachment(identifier:str,request:Request,_owner:str=Depends(require_admin)):
    check_origin(request)
    if not re.fullmatch(r"item_[0-9a-f]{32}",identifier):
        raise HTTPException(404,"Attachment not found.")
    with closing(connect()) as db:
        row=db.execute("SELECT item FROM placements WHERE id=?",(identifier,)).fetchone()
    entry=json.loads(row[0]) if row else {}
    path=item_directory()/(identifier+".bin")
    if not entry.get("hasFile") or not path.is_file():
        raise HTTPException(404,"Attachment not found.")
    return FileResponse(path,media_type="application/octet-stream",filename=entry["filename"],
                        headers={**NO_STORE,"Content-Security-Policy":"default-src 'none'; sandbox"})


@router.post("/api")
async def action(request:Request,_owner:str=Depends(require_admin)):
    check_origin(request)
    raw=bytearray()
    async for chunk in request.stream():
        raw.extend(chunk)
        if len(raw)>64000:raise HTTPException(413,"Exchange file exceeds 64 KB.")
    try:
        x=json.loads(raw)
        if not isinstance(x,dict):raise ValueError("Use a JSON object.")
        code=x.get("action")
        if code=="peer-send":
            if x.get("approved") is not True:
                raise ValueError("Review this exact file and receiver before sending.")
            async with lock:
                packet=verify_outgoing(x.get("package"))
            return await send_to_peer(x.get("address"),x.get("invite"),packet)
        async with lock:
            if isinstance(code,str) and code.startswith("peer-"):
                return peer_action(code,x)
            if code in ("prepare","revoke"):return prepare(x)
            if code=="accept":return accept(x)
            if code=="network":return await network(x)
            if code=="placements":return await network(x,placements=True)
            if code=="roster":
                return {"residents":[{"id":r["id"],"name":r["name"]} for r in store.list_residents()]}
            raise ValueError("Select a local exchange action.")
    except (ValueError,KeyError,UnicodeDecodeError) as error:raise HTTPException(422,str(error)) from error

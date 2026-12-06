"""Explicit one-peer delivery of approved AutoMind summaries, never app access."""
import base64
from contextlib import closing
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import secrets
import sqlite3
import time
from urllib.parse import urlsplit

import httpx
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

WIRE="automind-direct-v1"
SUMMARY="automind-resonance-summary-v1"
ENDPOINT="/peer/v1/receive"
MAX_BODY=65536
LAN=tuple(ipaddress.ip_network(net) for net in ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16","fc00::/7"))
SECRET=re.compile(r"[0-9a-f]{64}")
ID=re.compile(r"[0-9a-f]{32}")
PROFILE_ID=re.compile(r"person_[0-9a-f]{32}")


def json_bytes(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def fingerprint(packet):
    return hashlib.sha256(json_bytes(packet)).hexdigest()


def validate_packet(packet):
    if not isinstance(packet,dict) or packet.get("format")!=SUMMARY:
        raise ValueError("Choose an AutoMind summary or revocation.")
    name=packet.get("id")
    revision=packet.get("revision")
    revoked=packet.get("revoked")
    if (not isinstance(name,str) or not PROFILE_ID.fullmatch(name) or
        type(revision) is not int or not 1<=revision<=2147483647 or type(revoked) is not bool):
        raise ValueError("Invalid profile revision.")
    keys={"format","id","revision","revoked"}
    if set(packet)!=(keys if revoked else keys|{"profile"}):
        raise ValueError("The summary has fields outside the exchange format.")
    if not revoked:
        p=packet["profile"]
        if (not isinstance(p,dict) or set(p)-{"name","dream","skills","needs","goals","interests","design"} or
            not isinstance(p.get("name"),str) or not p["name"].strip() or len(p["name"])>90):
            raise ValueError("Invalid public summary.")
        if "dream" in p and (not isinstance(p["dream"],str) or len(p["dream"])>320):
            raise ValueError("Invalid dream field.")
        for field in ("skills","needs","goals","interests"):
            value=p.get(field,[])
            if not isinstance(value,list) or len(value)>24 or any(not isinstance(v,str) or len(v)>90 for v in value):
                raise ValueError("Invalid summary terms.")
        if "design" in p:
            d=p["design"]
            if not isinstance(d,dict) or set(d)!={"centers"} or not isinstance(d["centers"],dict) or len(d["centers"])>9:
                raise ValueError("Only selected chart center states can accompany a summary.")
            centers={"Head","Ajna","Throat","G","Heart","Spleen","Solar Plexus","Sacral","Root","G Center","Ego"}
            if any(k not in centers or v not in ("Defined","Undefined","Open") for k,v in d["centers"].items()):
                raise ValueError("Invalid chart center state.")
    if len(json_bytes(packet))>22500:
        raise ValueError("The summary is too large.")
    return packet


def peer_address(raw, *, allow_loopback=False):
    try:
        u=urlsplit(raw)
        ip=ipaddress.ip_address(u.hostname)
        port=u.port
    except (AttributeError,TypeError,ValueError) as err:
        raise ValueError("Enter the receiver's private IP address and port.") from err
    if (u.scheme not in ("http","https") or u.username is not None or u.password is not None or
        u.path not in ("","/") or u.query or u.fragment or
        not any(ip in net for net in LAN) and not (allow_loopback and ip.is_loopback) or
        not port or port<1024 or "%" in str(ip)):
        raise ValueError("Use a private network IP and a receiver port of 1024 or higher.")
    host=f"[{ip}]" if ip.version==6 else str(ip)
    return f"{u.scheme}://{host}:{port}"


def parse_invite(value):
    parts=value.strip().split(".") if isinstance(value,str) else []
    if len(parts)!=3 or parts[0]!="AM1" or not ID.fullmatch(parts[1]) or not SECRET.fullmatch(parts[2]):
        raise ValueError("Enter the complete private pairing code.")
    return parts[1],bytes.fromhex(parts[2])


def aad(direction,pair):
    return f"{WIRE}:{direction}:{pair}".encode()


def seal(pair,key,packet,now):
    nonce=secrets.token_bytes(12)
    data=json_bytes({"time":int(now),"packet":packet})
    box=ChaCha20Poly1305(key).encrypt(nonce,data,aad("send",pair))
    return {"version":WIRE,"pair":pair,"box":base64.b64encode(nonce+box).decode()}


def decode_box(raw):
    if not isinstance(raw,str) or not 38<=len(raw)<=MAX_BODY:
        raise ValueError("Invalid envelope.")
    blob=base64.b64decode(raw,validate=True)
    if len(blob)<28:
        raise ValueError("Invalid envelope.")
    return blob[:12],blob[12:]


class PeerInbox:
    def __init__(self, data_dir, *, clock=time.time):
        self.root=Path(data_dir).resolve()
        self.clock=clock

    def connect(self):
        self.root.mkdir(exist_ok=True,parents=True,mode=0o700)
        file=self.root/"private-peer-exchange.sqlite"
        file.touch(mode=0o600,exist_ok=True)
        file.chmod(0o600)
        db=sqlite3.connect(file,timeout=4)
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("""
            CREATE TABLE IF NOT EXISTS pairs(
                id TEXT PRIMARY KEY, label TEXT NOT NULL, key BLOB NOT NULL, profile TEXT UNIQUE,
                last_revision INTEGER NOT NULL DEFAULT 0, expires INTEGER NOT NULL, closed INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS inbox(
                id TEXT PRIMARY KEY, peer TEXT NOT NULL REFERENCES pairs(id), payload TEXT NOT NULL,
                received INTEGER NOT NULL, state TEXT NOT NULL DEFAULT 'pending'
            );
        """)
        return db

    def create(self,label):
        if not isinstance(label,str) or not label.strip() or len(label)>80:
            raise ValueError("Name the person you're pairing with.")
        label=label.strip()
        pair,key=secrets.token_hex(16),secrets.token_bytes(32)
        expiry=int(self.clock())+7*86400
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT count(*) FROM pairs WHERE closed=0 AND expires>?",(int(self.clock()),)).fetchone()[0]>=30:
                raise ValueError("Close an existing pairing before adding another one.")
            db.execute("INSERT INTO pairs(id,label,key,expires) VALUES (?,?,?,?)",(pair,label,key,expiry))
        return {"pair":pair,"label":label,"invite":f"AM1.{pair}.{key.hex()}","expires":expiry}

    def close(self,pair):
        with closing(self.connect()) as db,db:
            if not db.execute("UPDATE pairs SET closed=1,key=x'',profile=NULL WHERE id=? AND closed=0",(pair,)).rowcount:
                raise ValueError("No active pairing with that ID.")

    def state(self):
        with closing(self.connect()) as db:
            pairs=[dict(x) for x in db.execute("SELECT id,label,expires,profile FROM pairs WHERE closed=0 AND expires>? ORDER BY label",(int(self.clock()),))]
            pending=[{"id":r["id"],"label":r["label"],"received":r["received"],"package":json.loads(r["payload"]),"digest":hashlib.sha256(r["payload"].encode()).hexdigest()} for r in db.execute(
                "SELECT inbox.id,payload,received,label FROM inbox JOIN pairs ON inbox.peer=pairs.id WHERE state='pending' ORDER BY received DESC")]
        return {"pairs":pairs,"pending":pending}

    def review(self,identifier,approve,expected,importer):
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            row=db.execute("SELECT payload FROM inbox WHERE id=? AND state='pending'",(identifier,)).fetchone()
            if row is None:
                raise ValueError("That packet is no longer pending.")
            packet=json.loads(row["payload"])
            if fingerprint(packet)!=expected:
                raise ValueError("Review the current packet first.")
            if approve:
                result=importer(packet)
            else:
                result={"declined":True}
            # Clear the reviewed copy; last_revision remains to reject repeats.
            db.execute("UPDATE inbox SET state=?,payload='' WHERE id=?",("accepted" if approve else "declined",identifier))
            return result

    def receive(self,envelope):
        if (not isinstance(envelope,dict) or set(envelope)!={"version","pair","box"} or envelope["version"]!=WIRE or
            not isinstance(envelope["pair"],str) or not ID.fullmatch(envelope["pair"])):
            raise ValueError("Invalid envelope.")
        pair=envelope["pair"]
        nonce,blob=decode_box(envelope["box"])
        received=int(self.clock())
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            link=db.execute("SELECT * FROM pairs WHERE id=? AND closed=0 AND expires>?",(pair,received)).fetchone()
            if link is None:
                raise ValueError("Invalid envelope.")
            crypto=ChaCha20Poly1305(link["key"])
            inner=json.loads(crypto.decrypt(nonce,blob,aad("send",pair)))
            if (not isinstance(inner,dict) or set(inner)!={"time","packet"} or
                type(inner["time"]) is not int or abs(inner["time"]-received)>300):
                raise ValueError("Expired envelope.")
            p=validate_packet(inner["packet"])
            if link["profile"] is not None and link["profile"]!=p["id"]:
                raise ValueError("A pairing is valid for a single profile.")
            if link["last_revision"]>=p["revision"]:
                raise ValueError("The summary is not newer.")
            if db.execute("SELECT count(*) FROM inbox WHERE state='pending'").fetchone()[0]>=100:
                raise ValueError("Review inbox is full.")
            db.execute("UPDATE pairs SET profile=NULL WHERE profile=? AND expires<=? AND id!=?",(p["id"],received,pair))
            row=secrets.token_hex(16)
            db.execute("INSERT INTO inbox(id,peer,payload,received) VALUES (?,?,?,?)",(row,pair,json_bytes(p).decode(),received))
            db.execute("UPDATE pairs SET profile=?,last_revision=? WHERE id=?",(p["id"],p["revision"],pair))
        receipt_nonce=secrets.token_bytes(12)
        proof=crypto.encrypt(receipt_nonce,b"queued",aad("ack",pair)+nonce)
        return {"receipt":base64.b64encode(receipt_nonce+proof).decode()}


async def send_to_peer(url,invite,packet,*,now=None,allow_loopback=False,transport=None):
    address=peer_address(url,allow_loopback=allow_loopback)
    pair,key=parse_invite(invite)
    body=seal(pair,key,validate_packet(packet),time.time() if now is None else now)
    original_nonce,_=decode_box(body["box"])
    try:
        async with httpx.AsyncClient(trust_env=False,follow_redirects=False,timeout=5,transport=transport) as client:
            async with client.stream("POST",address+ENDPOINT,json=body) as response:
                if response.status_code!=202:
                    raise ValueError("The receiver did not accept this summary or pairing.")
                result=bytearray()
                async for chunk in response.aiter_bytes():
                    result.extend(chunk)
                    if len(result)>1024:
                        raise ValueError("Could not verify the receiver's receipt.")
        receipt=json.loads(result)
        nonce,proof=decode_box(receipt["receipt"])
        if ChaCha20Poly1305(key).decrypt(nonce,proof,aad("ack",pair)+original_nonce)!=b"queued":
            raise ValueError("Invalid receipt.")
    except (httpx.HTTPError,InvalidTag,KeyError,TypeError) as err:
        raise ValueError("Could not verify delivery to that private receiver.") from err
    return {"queued":True}

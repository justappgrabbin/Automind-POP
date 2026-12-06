"""Use a disposable receiver over real loopback HTTP; contact no real peers."""
import asyncio
import base64
from contextlib import closing
import json
import os
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
from threading import Thread
import time

from fastapi.testclient import TestClient
from httpx import AsyncClient
import uvicorn

from .peer_exchange import ENDPOINT, PeerInbox, fingerprint, parse_invite, peer_address, seal, send_to_peer
from .peer_ingress import create_ingress

with TemporaryDirectory() as testdir:
    base=Path(testdir)
    state=base/"receiver"
    os.environ.update(COMPUTER_DATA_DIR=str(state),AUTOMIND_HOME=str(base),RESONANCE_DATA_ROOT=str(base),
                      RESONANCE_DB=str(base/"resonance.db"),RESONANCE_MODEL_AUTO_DOWNLOAD="0")
    from unified.app import app
    from computer.config import get_settings
    owner={"Authorization":"Bearer "+get_settings().admin_token}
    box=PeerInbox(state)
    with TestClient(app) as ui:
        def req(action,status=200,**fields):
            r=ui.post("/exchange/api",json={"action":action,**fields},headers=owner)
            assert r.status_code==status,r.text[:500]
            return r.json()
        assert ui.post("/exchange/api",json={"action":"peer-state"}).status_code==401
        req("peer-create",422,label="Fixture contact")
        invite=req("peer-create",label="Fixture contact",approved=True)
        paired=req("peer-state")
        assert not any(key in paired["pairs"][0] for key in ("invite","key"))
        assert req("peer-state")["pending"]==[]
        seed={"format":"automind-resonance-summary-v1","id":"person_"+"0"*32,"revision":1,"revoked":False,
              "profile":{"name":"Fixture alias","skills":["drawing"],"needs":["editing"]}}
        loop=socket.socket()
        loop.bind(("127.0.0.1",0))
        address="http://127.0.0.1:"+str(loop.getsockname()[1])
        server=uvicorn.Server(uvicorn.Config(create_ingress(state),log_level="error"))
        thread=Thread(target=lambda:server.run(sockets=[loop]),daemon=True)
        thread.start()
        deadline=time.monotonic()+7
        while not server.started and time.monotonic()<deadline:
            time.sleep(.025)
        assert server.started
        async def packet():
            async with AsyncClient(trust_env=False) as client:
                assert (await client.get(address+"/exchange/")).status_code==404
                pair,key=parse_invite(invite["invite"])
                wire=seal(pair,key,seed,int(time.time()))
                assert "Fixture alias" not in json.dumps(wire) and invite["invite"] not in json.dumps(wire)
                raw=bytearray(base64.b64decode(wire["box"]));raw[-1]^=1
                forged={**wire,"box":base64.b64encode(raw).decode()}
                assert (await client.post(address+ENDPOINT,json=forged)).status_code==403
                expired=seal(pair,key,seed,int(time.time())-1000)
                assert (await client.post(address+ENDPOINT,json=expired)).status_code==403

                assert (await client.get(address+"/api/residents")).status_code==404
                pair,key=parse_invite(invite["invite"])
                forged=seal(pair,bytes(32),seed,time.time())
                assert (await client.post(address+ENDPOINT,json=forged)).status_code==403
                stale=seal(pair,key,seed,time.time()-400)
                assert (await client.post(address+ENDPOINT,json=stale)).status_code==403
            assert await send_to_peer(address,invite["invite"],seed,allow_loopback=True)=={"queued":True}
            for bad in [seed,{**seed,"id":"person_"+"9"*32,"revision":2}]:
                try:
                    await send_to_peer(address,invite["invite"],bad,allow_loopback=True)
                except ValueError:
                    pass
                else:
                    raise AssertionError("Replay or second profile was not rejected.")
        try:
            asyncio.run(packet())
            assert req("network")["peers"]==[]
            item=req("peer-state")["pending"][0]
            assert item["package"]==seed and item["digest"]==fingerprint(seed)
            req("peer-accept",422,packetId=item["id"],digest="stale",approved=True)
            req("peer-accept",packetId=item["id"],digest=item["digest"],approved=True)
            assert req("network")["peers"][0]["name"]=="Fixture alias"
            tomb={k:v for k,v in seed.items() if k!="profile"}|{"revision":2,"revoked":True}
            asyncio.run(send_to_peer(address,invite["invite"],tomb,allow_loopback=True))
            assert req("network")["peers"]
            item=req("peer-state")["pending"][0]
            req("peer-accept",packetId=item["id"],digest=item["digest"],approved=True)
            assert req("network")["peers"]==[]
            req("peer-close",pair=invite["pair"],approved=True)
            assert req("peer-state")["pairs"]==[]
            sender=ui.post("/api/residents",json={"name":"Fixture owner","birth_date":"1990-01-01","birth_time":"12:00","place":"San Francisco"}).json()["resident"]["id"]
            prepared=req("prepare",resident=sender,name="Reviewed alias",approved=True)["package"]
            req("peer-send",422,package=prepared,address=address,invite=invite["invite"],approved=True)
            edited={**prepared,"profile":{**prepared["profile"],"name":"Not reviewed"}}
            req("peer-send",422,package=edited,address="http://192.168.1.20:9061",invite=invite["invite"],approved=True)
            for addr in (address,"http://169.254.169.254:9000","http://example.com:8160","http://192.168.1.20:9000/other"):
                try:peer_address(addr)
                except ValueError:pass
                else:raise AssertionError("Unsafe or unrelated destination allowed.")
        finally:
            server.should_exit=True
            thread.join(timeout=7)
    print("Direct Exchange: isolated receiver, private approval, encrypted real loopback handoff, receipt validation, tamper/replay rejection, review, revocation and pairing closure passed.")

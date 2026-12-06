"""Private localhost adapter shared by asynchronous routes and sync donor APIs."""
import os
import httpx
from fastapi import HTTPException

def enabled():
    return bool(os.environ.get("AUTOMIND_EMBEDDED_PORT"))

def endpoint(path):
    raw=os.environ.get("AUTOMIND_EMBEDDED_PORT","")
    key=os.environ.get("AUTOMIND_EMBEDDED_TOKEN","")
    if not raw.isascii() or not raw.isdecimal() or not 1<=int(raw)<=65535 or len(key)<40:
        raise HTTPException(503,"The embedded Node runtime is not configured.")
    return f"http://127.0.0.1:{int(raw)}/{path}", {"X-AutoMind-Embedded-Token":key}

def unpack(response):
    result=response.json()
    if not isinstance(result,dict) or response.status_code!=200 or result.get("ok") is not True:
        raise HTTPException(422,result.get("error","Embedded tool failed.") if isinstance(result,dict)
                            else "Embedded tool failed.")
    return result["result"]

async def call(path,value):
    url,headers=endpoint(path)
    try:
        async with httpx.AsyncClient(timeout=22,trust_env=False,follow_redirects=False) as client:
            return unpack(await client.post(url,json=value,headers=headers))
    except (httpx.HTTPError,ValueError) as error:
        raise HTTPException(503,"The embedded Node runtime is unavailable.") from error

def call_sync(path,value):
    url,headers=endpoint(path)
    try:
        with httpx.Client(timeout=22,trust_env=False,follow_redirects=False) as client:
            return unpack(client.post(url,json=value,headers=headers))
    except (httpx.HTTPError,ValueError) as error:
        raise HTTPException(503,"The embedded Node runtime is unavailable.") from error

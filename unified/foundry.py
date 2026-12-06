"""Owner-only workbench preserving POP's native TRIDENT/ARLM CLI contracts."""
import asyncio
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from computer.config import get_settings
from computer.security import require_admin

ROOT=Path(__file__).resolve().parents[1]
router=APIRouter(prefix="/foundry",include_in_schema=False)
lock=asyncio.Lock()
HEADS={"code","math","research"}
NO_STORE={"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}
MAX_BODY=2_200_000

@router.get("/")
def page():
    return FileResponse(ROOT/"unified/foundry.html",media_type="text/html",headers={**NO_STORE,
        "Content-Security-Policy":"default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' blob:; object-src 'none'; base-uri 'none'; frame-ancestors 'self'"})

def text_field(data,name,length):
    value=data.get(name)
    if not isinstance(value,str) or not value.strip() or len(value)>length:
        raise ValueError(f"{name} is required and limited to {length:,} characters.")
    return value.strip()

def num(data,name,minimum,maximum,default=None):
    value=data.get(name,default)
    if type(value) is not int or not minimum<=value<=maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}.")
    return str(value)

def head(data):
    value=data.get("head")
    if not isinstance(value,str) or value not in HEADS:
        raise ValueError("Select code, math, or research.")
    return value

def data_file(directory,data,key,plain=False):
    value=data.get(key)
    if plain:
        value=text_field(data,key,1_000_000)
        for line in value.splitlines():
            if line.strip():
                row=json.loads(line)
                if not isinstance(row,dict):raise ValueError(f"Each {key} line must be an object.")
    else:
        if not isinstance(value,(dict,list)):raise ValueError(f"{key} must be JSON.")
        value=json.dumps(value,ensure_ascii=False,allow_nan=False)
    path=directory/key
    path.write_text(value+"\n",encoding="utf-8")
    return str(path)

def model_args(action,data,tmp):
    if action=="design":
        design=data.get("design")
        if not isinstance(design,dict) or set(design)-{"theme","role","direction","heads","hardware"}:
            raise ValueError("Use the TRIDENT design fields.")
        for key in ("theme","role","direction"):text_field(design,key,300)
        if not isinstance(design.get("hardware"),dict) or set(design["hardware"])-{"memoryMiB","maxTrainingSteps"}:
            raise ValueError("Specify a training memory budget.")
        num(design["hardware"],"memoryMiB",1024,32768)
        num(design["hardware"],"maxTrainingSteps",1,128)
        return ["init",data_file(tmp,data,"design")]
    if action=="train":
        if data.get("approved") is not True:raise ValueError("Approve the exact training and holdout files first.")
        return ["train",data_file(tmp,data,"corpus",True),data_file(tmp,data,"holdout",True),
                "--head",head(data),"--steps",num(data,"steps",1,128),"--seed",num(data,"seed",0,2147483647,42),"--approved"]
    if action=="activate":
        revision=text_field(data,"revision",41)
        if not re.fullmatch(r"revision-[0-9a-f]{32}",revision):raise ValueError("Select a registered checkpoint.")
        return ["activate",revision,head(data)]
    if action=="generate":
        return ["generate","--bytes",num(data,"bytes",1,128,32),"--seed",num(data,"seed",0,2147483647,42),"--",text_field(data,"prompt",2000)]
    if action in {"status","rollback"}:return [action]
    raise ValueError("Unknown Model Maker action.")

def ledger_args(action,data,tmp,foundry):
    if action=="init":
        home=Path(os.environ.get("AUTOMIND_HOME",get_settings().data_dir.parent))
        pop=home/"field-state.json"
        if not pop.is_file():raise ValueError("Save a real Field Tools address before initializing the ledger.")
        if not (foundry/"registry.json").is_file():raise ValueError("Save a Model Maker design before initializing the ledger.")
        return ["init",str(foundry),str(pop)]
    if action=="record":
        if data.get("approved") is not True:raise ValueError("Confirm that this encounter may be retained locally.")
        return ["record",data_file(tmp,data,"request")]
    if action=="index-evidence":
        return [action,num(data,"encounter",1,2147483647),data_file(tmp,data,"request")]
    if action in {"interpret","inference-artifact"}:
        return [action,num(data,"encounter",1,2147483647),num(data,"evidence",1,2147483647),data_file(tmp,data,"request")]
    if action=="dataset-build":
        return [action,data_file(tmp,data,"inventory"),data_file(tmp,data,"labels"),"--view","report"]
    if action=="approve":
        if data.get("approved") is not True:raise ValueError("Explicit approval is required for the supplied encounter anchor.")
        anchor=text_field(data,"anchor",128)
        if not re.fullmatch(r"[a-zA-Z0-9_-]+",anchor):raise ValueError("Use the exact encounter anchor.")
        return [action,anchor,"local-owner"]
    if action=="interpretation-artifacts":
        return [action,num(data,"revision",1,2147483647)]
    if action=="rollback":
        if data.get("approved") is not True:raise ValueError("Confirm the exact ledger revision to restore.")
        return [action,num(data,"revision",1,2147483647)]
    if action in {"show","history","export"}:return [action]
    raise ValueError("Unknown ARLM action.")

async def execute(cli,base,args,timeout):
    env={**{k:os.environ[k] for k in ("PATH","HOME","LANG","PYTHONPATH","PYTHONHOME","LD_LIBRARY_PATH") if k in os.environ},
         "OMP_NUM_THREADS":"2","MKL_NUM_THREADS":"2","OPENBLAS_NUM_THREADS":"2","PYTHONDONTWRITEBYTECODE":"1"}
    labs_path=os.environ.get("AUTOMIND_DANDELION_PYTHONPATH") if cli=="unified/dandelion_worker.py" else None
    if cli=="unified/gguf_worker.py":
        labs_path=os.environ.get("AUTOMIND_GGUF_PYTHONPATH")
    if cli=="unified/chitra_worker.py":
        labs_path=os.environ.get("AUTOMIND_CHITRA_PYTHONPATH")
    if labs_path:env["PYTHONPATH"]=os.pathsep.join(filter(None,(labs_path,env.get("PYTHONPATH"))))
    process=await asyncio.create_subprocess_exec(os.environ.get("AUTOMIND_FOUNDRY_PYTHON",sys.executable),str(ROOT/cli),str(base),*args,
        cwd=str(ROOT/"pop"),stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE,stdin=asyncio.subprocess.DEVNULL,env=env)
    try:
        stdout,stderr=await asyncio.wait_for(process.communicate(),timeout)
    except (TimeoutError,asyncio.CancelledError) as error:
        if process.returncode is None:
            try:process.kill()
            except ProcessLookupError:pass
        await process.wait()
        if isinstance(error,asyncio.CancelledError):raise
        raise HTTPException(504,"The local engine exceeded its time limit.") from error
    if process.returncode:
        lines=stderr.decode(errors="replace").strip().splitlines()
        detail=(lines[-1] if lines else "The original engine rejected this operation.").replace(str(ROOT),"AutoMind").replace(str(base),"local workspace")
        raise HTTPException(422,detail[:500])
    if len(stdout)>4_000_000:raise HTTPException(413,"Result is too large for this screen.")
    if cli.endswith("arlm_cli.py") and args[0]=="export":
        return {"jsonl":stdout.decode(),"receipt":stderr.decode().strip()}
    try:return json.loads(stdout)
    except (ValueError,UnicodeDecodeError) as error:raise HTTPException(502,"Invalid local engine response.") from error

async def local_completion(data,weights,tmp,installed,purpose="text",prompt_limit=2400):
    if data.get("approved") is not True:raise ValueError("Approve the exact weights and prompt first.")
    name=text_field(data,"file",180)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._ -]{0,174}\.gguf",name):
        raise ValueError("Select a valid .gguf checkpoint filename.")
    source=weights/name
    if source.is_symlink() or not source.is_file() or source.stat().st_size>8*1024**3:
        raise ValueError("Select a regular .gguf file under 8 GiB from the local weights folder.")
    sha=text_field(data,"sha256",64).lower()
    if not re.fullmatch(r"[0-9a-f]{64}",sha):raise ValueError("Enter the expected SHA-256 for these exact weights.")
    if not installed:
        raise HTTPException(503,"The optional local llama.cpp adapter is not installed. No network inference was attempted.")
    prepared={"file":name,"sha256":sha,"prompt":text_field(data,"prompt",prompt_limit),
              "context":int(num(data,"context",1024,4096,1024)),"threads":int(num(data,"threads",1,4,2)),
              "tokens":int(num(data,"tokens",16,512,256)),"temperature":0,"purpose":purpose}
    path=data_file(tmp,{"request":prepared},"request")
    async with lock:
        return await execute("unified/gguf_worker.py",weights,[path],120)

@router.post("/api")
async def operate(request:Request,_owner:str=Depends(require_admin)):
    origin=request.headers.get("origin")
    if origin and origin!=f"{request.url.scheme}://{request.url.netloc}":raise HTTPException(403,"Cross-origin requests are disabled.")
    raw=bytearray()
    async for chunk in request.stream():
        raw.extend(chunk)
        if len(raw)>MAX_BODY:raise HTTPException(413,"Input exceeds the local two-megabyte limit.")
    try:
        data=json.loads(raw)
        if not isinstance(data,dict) or data.get("tool") not in ("model","ledger","research","specialists","gguf","chitra","evolution"):raise ValueError("Select a Foundry tool.")
        action=data.get("action")
        if not isinstance(action,str):raise ValueError("Select a Foundry action.")
        root=get_settings().data_dir/"foundry"
        root.mkdir(exist_ok=True,mode=0o700)
        registry=root/"models"
        runtime_installed=importlib.util.find_spec("torch") is not None
        with TemporaryDirectory(dir=root) as temporary:
            tmp=Path(temporary)
            model=data["tool"]=="model"
            if data["tool"]=="evolution":
                from .evolution import action as evolve
                weights=root/"local-gguf"
                if weights.is_symlink():raise ValueError("The private weights folder cannot be a symbolic link.")
                weights.mkdir(mode=0o700,exist_ok=True)
                installed=bool(os.environ.get("AUTOMIND_GGUF_PYTHONPATH")) or importlib.util.find_spec("llama_cpp") is not None
                async def complete(prepared):
                    return await local_completion(prepared,weights,tmp,installed,"evolution",8600)
                return {"result":await evolve(root,action,data,complete)}
            if data["tool"]=="chitra":
                from .chitra_worker import RELEASE, REVISION, missing
                weights=root/"local-chitra"
                if weights.is_symlink():raise ValueError("The private weights folder cannot be a symbolic link.")
                absent=missing(weights)
                installed=bool(os.environ.get("AUTOMIND_CHITRA_PYTHONPATH")) or all(
                    importlib.util.find_spec(m) for m in ("onnxruntime","tokenizers","PIL","numpy"))
                if action=="catalog":
                    return {"result":{"runtime":installed,"missing":absent,"release":RELEASE,
                                      "revision":REVISION,"placement":"foundry/local-chitra"}}
                if action!="infer":raise ValueError("Select a local image action.")
                if data.get("approved") is not True:raise ValueError("Approve this one local image run first.")
                if absent:raise ValueError("Missing or mismatched original Chitra files: "+", ".join(absent))
                if not installed:raise HTTPException(503,"The optional local Chitra runtime is not installed.")
                prepared={"prompt":text_field(data,"prompt",500),
                          "steps":int(num(data,"steps",8,50,24)),
                          "seed":int(num(data,"seed",0,2147483647,0))}
                path=data_file(tmp,{"request":prepared},"request")
                async with lock:
                    result=await execute("unified/chitra_worker.py",weights,[path],210)
                return {"result":result}
            if data["tool"]=="gguf":
                weights=root/"local-gguf"
                if weights.is_symlink():raise ValueError("The private weights folder cannot be a symbolic link.")
                weights.mkdir(mode=0o700,exist_ok=True)
                installed=bool(os.environ.get("AUTOMIND_GGUF_PYTHONPATH")) or importlib.util.find_spec("llama_cpp") is not None
                if action=="catalog":
                    files=[{"file":p.name,"bytes":p.stat().st_size} for p in sorted(weights.glob("*.gguf"))[:100]
                           if not p.is_symlink() and p.is_file()]
                    return {"result":{"runtime":installed,"files":files,"placement":"foundry/local-gguf"}}
                if action!="infer":raise ValueError("Select a local GGUF action.")
                result=await local_completion(data,weights,tmp,installed)
                return {"result":result}
            if data["tool"]=="research":
                if action!="compare":raise ValueError("Select two-group comparison.")
                csv=text_field(data,"csv",400_000)
                if csv.count("\n")>10001:raise ValueError("Use at most 10,000 rows.")
                group=text_field(data,"group",100)
                outcome=text_field(data,"outcome",100)
                iterations=int(num(data,"iterations",100,1500,500))
                if (csv.count("\n")+1)*iterations>5_000_000:
                    raise ValueError("Use fewer iterations for a large dataset.")
                from donors.dandelion.research_tools import permutation_test
                file=tmp/"data.csv"
                file.write_text(csv+"\n",encoding="utf-8")
                async with lock:
                    result=await asyncio.to_thread(permutation_test,file,group,outcome,iterations)
                return {"result":result,"cpuRuntimeInstalled":runtime_installed}
            if data["tool"]=="specialists":
                if action not in ("catalog","notebook","note","retrieve","chat","cycle","download"):
                    raise ValueError("Unknown specialist action.")
                if not os.environ.get("AUTOMIND_DANDELION_PYTHONPATH") and not all(importlib.util.find_spec(module) for module in ("torch","transformers","gradio","tokenizers")):
                    raise HTTPException(503,"The optional local Dandelion runtime is not installed. No external service was contacted.")
                obj={"action":action,"specialist":data.get("specialist"),"text":data.get("text","")}
                path=data_file(tmp,{"request":obj},"request")
                async with lock:
                    result=await execute("unified/dandelion_worker.py",root/"specialists",[path],100)
                return {"result":result,"cpuRuntimeInstalled":runtime_installed}
            if model:
                args=model_args(action,data,tmp)
                if action in {"train","generate","activate","rollback"} and not runtime_installed:
                    raise HTTPException(503,"The optional local TRIDENT CPU runtime (PyTorch) is not installed. No data was sent to an external service.")
            else:
                args=ledger_args(action,data,tmp,registry)
                if action!="init" and not (root/"encounters.sqlite").is_file():
                    raise ValueError("Initialize the ARLM encounter ledger first.")
            async with lock:
                result=await execute("pop/src/model_maker.py" if model else "pop/src/arlm_cli.py",registry if model else root/"encounters.sqlite",args,180 if action=="train" else 30)
    except (ValueError,UnicodeDecodeError) as error:raise HTTPException(422,str(error)[:320]) from error
    return {"result":result,"cpuRuntimeInstalled":runtime_installed}

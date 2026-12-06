"""Local-only adapter to the original Dandelion research and discovery runtime."""
import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import sys

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("workspace",type=Path)
    parser.add_argument("request",type=Path)
    args=parser.parse_args()
    original=Path(__file__).resolve().parents[1]/"donors/dandelion"
    request=json.loads(args.request.read_text())
    sys.path.insert(0,str(original))
    for name in ("http_proxy","https_proxy","all_proxy","HTTP_PROXY","HTTPS_PROXY","ALL_PROXY"):
        os.environ.pop(name,None)
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false",
                      GRADIO_ANALYTICS_ENABLED="False")
    # Use original source and seeds; leave original data histories in Drive.
    from experiment import Experiment
    from discovery import Discovery
    from specialties import SPECIALTIES
    import torch
    torch.set_num_threads(2)
    work=args.workspace.resolve()
    engine=Experiment(work)
    if not (work/"materials").exists():
        shutil.copytree(original/"materials",work/"materials")
    engine.set("source",str(work/"materials"))
    for key in SPECIALTIES:
        target=work/key/"model"
        if not target.exists():
            shutil.copytree(original/"data"/key/"model",target)
    discovery=Discovery(engine)
    engine.discovery=discovery
    action=request.get("action")
    key=request.get("specialist")
    if action=="catalog":
        result={"specialists":SPECIALTIES,"trainingAuthority":"Dandelion donor weights, unchanged",
                "activation":"manual/local only","modelsReady":all((work/k/"model/model.safetensors").is_file() for k in SPECIALTIES)}
    elif action=="cycle":
        question=request.get("text","")
        if not isinstance(question,str) or not question.strip() or len(question)>1200:raise ValueError("Enter a short research question.")
        output=discovery.cycle(question)
        result={"text":output,"cycle":engine.get("last_discovery")["cycle"]}
    elif action=="download":
        stored=engine.get("product:Design")
        path=Path(stored).resolve() if stored else None
        if not path or not path.is_relative_to(work/"Design"/"products") or not path.is_file() or path.stat().st_size>2_000_000:
            raise ValueError("Run a local discovery round to build a research artifact first.")
        result={"name":"dandelion-research-tool.zip","base64":base64.b64encode(path.read_bytes()).decode()}
    elif key in SPECIALTIES:
        if action=="notebook":result={"text":discovery.notebook(key)}
        elif action in ("retrieve","chat","note"):
            text=request.get("text","")
            if not isinstance(text,str) or not text.strip() or len(text)>1800:raise ValueError("Enter text up to 1,800 characters.")
            if action=="note":
                result={"text":discovery.note(key,text)}
            elif action=="retrieve":
                result={"hits":discovery.retrieve(key,text)}
            else:
                result={"text":discovery.chat(key,text,[])}
        else:raise ValueError("Choose a local specialist action.")
    else:raise ValueError("Select a specialist.")
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))

if __name__=="__main__":
    try:main()
    except (OSError,KeyError,TypeError,ValueError,ImportError,RuntimeError) as error:
        print(str(error),file=sys.stderr)
        sys.exit(1)

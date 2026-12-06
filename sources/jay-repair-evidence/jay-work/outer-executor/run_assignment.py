"""Human-directed repair experiment using AutoMind's original Interpreter implementation.
Not the full model-driven AutoMind Agent. No API calls. Only a working copy is edited.
"""
from pathlib import Path
from dataclasses import asdict
from interpreter import Interpreter
import json,sys
ROOT=Path(__file__).resolve().parent
WORK=ROOT.parent/'cynthia'
EVID=ROOT.parent.parent/'jay-evidence'

def run(interpreter, name, code, expect=None):
    result=interpreter.run(code)
    payload=asdict(result)
    (EVID/(name+'.json')).write_text(json.dumps(payload,indent=2,default=str))
    print(name, result.exc_type, ''.join(result.term_out)[-2000:])
    if expect is None:
        assert result.exc_type is None, payload
    else:
        assert result.exc_type==expect,payload

def main():
    independent=Interpreter(ROOT, timeout=10)
    try:
        run(independent,'executor-independent', 'assert 2+3==5; print("original interpreter executed Python")')
        run(independent,'executor-error-capture','raise ValueError("intentional interpreter test")','ValueError')
    finally: independent.cleanup_session()
    outer=Interpreter(WORK,timeout=15)
    probe='''from pathlib import Path
import subprocess,tempfile,re
p=Path("synthia-server/Index.html")
s=p.read_text(); match=re.search(r'<script src="https://cdn.jsdelivr.net/pyodide/v0.24.1/full/pyodide.js">(.*?)</script>',s,re.S); assert match
with tempfile.NamedTemporaryFile(suffix=".js",mode="w") as f:
 f.write(match.group(1)); f.flush(); r=subprocess.run(["node","--check",f.name],capture_output=True,text=True)
 print(r.stderr); assert r.returncode != 0 and "Invalid or unexpected token" in r.stderr
print("Reproduced ignored and syntactically invalid inline backend script")'''
    repair='''from pathlib import Path
import re,subprocess,tempfile
p=Path("synthia-server/Index.html"); s=p.read_text()
old="return '⚠ Trident server not connected.\\nRun: python loop_server.py\\nThen reconnect in Models → Training → Reconnect WS';"
new="return `⚠ Trident server not connected.\\nRun: python loop_server.py\\nThen reconnect in Models → Training → Reconnect WS`;"
assert s.count(old)==1
s=s.replace(old,new,1)
old_tag='<script src="https://cdn.jsdelivr.net/pyodide/v0.24.1/full/pyodide.js">'
assert s.count(old_tag)==1
s=s.replace(old_tag,old_tag+'</script>\\n<script>',1)
blocks=re.findall(r'<script(?:\\s[^>]*)?>(.*?)</script>',s,re.S)
for i,block in enumerate(blocks):
 if not block.strip(): continue
 with tempfile.NamedTemporaryFile(suffix=".js",mode="w") as f:
  f.write(block);f.flush();r=subprocess.run(["node","--check",f.name],capture_output=True,text=True)
  assert r.returncode==0, (i,r.stderr[:1000])
p.write_text(s)
print("Repaired original backend script tag and multiline string; all inline scripts passed node --check")'''
    try:
        run(outer,'assignment-1-diagnosis',probe)
        run(outer,'assignment-1-repair',repair)
        run(outer,'assignment-1-verify','''from pathlib import Path
import hashlib,json,re,subprocess,tempfile
s=Path('synthia-server/Index.html').read_text(); assert '<script src="https://cdn.jsdelivr.net/pyodide/v0.24.1/full/pyodide.js"></script>\\n<script>' in s
assert 'function setBackend(name)' in s
r=Path('vendor/klein-agent'); m=json.loads((r/'run/artifact_manifest.json').read_text()); assert all(hashlib.sha256((r/k).read_bytes()).hexdigest()==v for k,v in m.items()); print(f'{len(m)} pinned Cynthia artifacts unchanged')''')
    finally: outer.cleanup_session()
if __name__=='__main__':main()

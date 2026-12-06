"""Separate human-directed regression task through original interpreter."""
from run_assignment import run,WORK
from interpreter import Interpreter
PROBE=r'''from pathlib import Path
import re, subprocess, tempfile
p=Path('synthia-server/Index.html'); html=p.read_text(); js=re.search(r'<script>\s*(.*?)</script>',html,re.S).group(1)
probe="""const vm=require('node:vm'), assert=require('node:assert/strict');
const code=SOURCE;
for (const [value,expected] of [['{oops','claude'],['null','claude'],['[]','claude'],['{\"backend\":\"trident\"}','trident']]) {
 const ctx=vm.createContext({localStorage:{getItem:()=>value}});
 vm.runInContext(code,ctx); assert.equal(vm.runInContext('currentBackend',ctx),expected);
} console.log('4 stored-config cases passed');"""
import json
with tempfile.NamedTemporaryFile(suffix='.cjs',mode='w') as f:
 f.write(probe.replace('SOURCE',json.dumps(js),1)); f.flush(); result=subprocess.run(['node',f.name],capture_output=True,text=True); print(result.stdout); print(result.stderr[:1400]); assert result.returncode==0
'''
REPAIR=r'''from pathlib import Path
p=Path('synthia-server/Index.html'); s=p.read_text()
old="const backendCfg = JSON.parse(localStorage.getItem('backend_cfg') || '{}');"
new="""const backendCfg = (() => {
  try {
    const value = JSON.parse(localStorage.getItem('backend_cfg') || '{}');
    return value && typeof value === 'object' && !Array.isArray(value) ? value : {};
  } catch (error) {
    console.warn('Invalid stored backend configuration; using defaults.', error);
    return {};
  }
})();"""
assert s.count(old)==1; p.write_text(s.replace(old,new,1)); print('Protected backend startup without discarding stored data or altering valid settings.')
'''
if __name__=='__main__':
 engine=Interpreter(WORK,timeout=15)
 try:
  run(engine,'assignment-2-reproduce',PROBE,'AssertionError')
  run(engine,'assignment-2-repair',REPAIR)
  run(engine,'assignment-2-verify',PROBE)
 finally: engine.cleanup_session()

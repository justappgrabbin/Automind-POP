from __future__ import annotations
from pathlib import Path
import json, os
ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "data" / "stellar" / "system_registry.json"
DEFAULT = {
  "Stellar Proximology": {"id":"stellar","role":"Scientific R&D laboratory; designs experiments, tracks evidence, publishes findings.","kind":"lab","status":"local","actions":["status","create_experiment","publish_findings","build_public_site"]},
  "Synthia": {"id":"synthia","role":"Distributed computational capability used by the laboratory; personal and computational operation across tools, memory, projects and context.","kind":"computer","status":"local","actions":["status","index_workspace","route_task","inspect_systems"]},
  "YOU-N-I-VERSE": {"id":"you-n-i-verse","role":"Persistent experiential environment where systems can be experienced rather than only described.","kind":"environment","status":"registered","actions":["status"]},
  "Resonance Network": {"id":"resonance","role":"Social/public laboratory for discovering useful relationships among people, projects, capabilities and opportunities.","kind":"network","status":"registered","actions":["status"]},
  "HumanDesigned Growth": {"id":"human-designed-growth","role":"Research program testing structured descriptions against lived experience over time.","kind":"program","status":"registered","actions":["status"]},
  "Adaptive Coupling Systems": {"id":"adaptive-coupling","role":"Research program studying whether assistance increases capability or hides unresolved dependency.","kind":"program","status":"registered","actions":["status"]},
  "Pathways to Purpose": {"id":"pathways","role":"Research program carrying developing self-knowledge into actual participation, learning and collaboration.","kind":"program","status":"registered","actions":["status"]}
}

def load_registry():
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not REGISTRY_PATH.exists(): REGISTRY_PATH.write_text(json.dumps(DEFAULT,indent=2),encoding='utf-8')
    try: return json.loads(REGISTRY_PATH.read_text(encoding='utf-8'))
    except Exception: return DEFAULT.copy()

def save_registry(reg):
    REGISTRY_PATH.write_text(json.dumps(reg,indent=2),encoding='utf-8')

def workspace_index():
    roots=[ROOT]
    result=[]
    skip={'.git','__pycache__','.venv','venv','data/uploads'}
    for base in roots:
      for p in base.rglob('*'):
        rel=str(p.relative_to(ROOT))
        if any(part in skip for part in p.parts): continue
        if p.is_file() and p.stat().st_size <= 2_000_000:
          result.append({'path':rel,'size':p.stat().st_size,'suffix':p.suffix.lower()})
    return result

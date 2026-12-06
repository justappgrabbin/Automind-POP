from __future__ import annotations
import re
from .storage import create_experiment, list_experiments, list_findings, recent_events
from .registry import load_registry, workspace_index
from .site_builder import build_public_site


NAV = {
    "synthia computer": "✦ Synthia Computer",
    "computer": "✦ Synthia Computer",
    "research": "🔬 Stellar Research",
    "stellar research": "🔬 Stellar Research",
    "findings": "📑 Findings & Evidence",
    "evidence": "📑 Findings & Evidence",
    "systems": "🧬 Ecosystem Registry",
    "registry": "🧬 Ecosystem Registry",
    "public site": "🌐 Public Site Builder",
    "site builder": "🌐 Public Site Builder",
    "dashboard": "🏠 Existing Lab Dashboard",
    "consciousness bodies": "🧠 Consciousness Bodies",
    "shadow oracle": "🔮 Shadow Oracle",
    "birth chart": "⭐ Birth Chart",
    "tracker": "📊 Consciousness Tracker",
    "field activations": "⚡ Field Activations",
    "wisdom library": "📚 Wisdom Library",
    "field friends": "👥 Field Friends",
    "file upload": "📁 File Upload",
    "database": "🗄️ Database",
    "settings": "⚙️ Settings",
}

HELP="""I can operate the local Stellar laboratory. Try: “status”, “list experiments”, “create experiment: <title>”, “list findings”, “publish site”, “list systems”, or “index workspace”."""

def handle(text: str):
    q=(text or '').strip(); low=q.lower()
    if not q: return {'type':'help','message':HELP}
    mnav=re.search(r'(?:open|go to|show me|take me to)\s+(?:the\s+)?(.+?)(?:\s+page)?$', q, re.I)
    if mnav:
        target=mnav.group(1).strip().lower()
        for key,page in NAV.items():
            if key in target:
                return {'type':'navigate','message':f'Opening {page}.','navigate':page}
    if low in {'help','what can you do','commands'}: return {'type':'help','message':HELP}
    if 'status' in low or "what's going on" in low or 'what is going on' in low:
        return {'type':'status','message':f"Stellar has {len(list_experiments())} experiment(s), {len(list_findings())} finding(s), and {len(load_registry())} registered systems.", 'data':recent_events(8)}
    if 'list experiments' in low or 'show experiments' in low:
        return {'type':'experiments','message':'Current Stellar experiments','data':list_experiments()}
    m=re.search(r'(?:create|start|new) experiment\s*[:\-]?\s*(.+)',q,re.I)
    if m:
        title=m.group(1).strip(); eid=create_experiment(title)
        return {'type':'created','message':f'Created experiment “{title}” as #{eid}.','data':{'id':eid}}
    if 'list findings' in low or 'show findings' in low:
        return {'type':'findings','message':'Current findings archive','data':list_findings()}
    if ('publish' in low or 'build' in low or 'rebuild' in low) and ('site' in low or 'stellar' in low):
        p=build_public_site(); return {'type':'published','message':f'Public Stellar site rebuilt at {p}.'}
    if 'list systems' in low or 'show systems' in low or 'registry' in low:
        return {'type':'systems','message':'Registered Stellar ecosystem systems','data':load_registry()}
    if 'index' in low and ('workspace' in low or 'files' in low or 'system' in low):
        idx=workspace_index(); return {'type':'index','message':f'Indexed {len(idx)} local files.','data':idx[:100]}
    if 'cynthia' in low or 'synthia' in low:
        s=load_registry().get('Synthia',{}); return {'type':'system','message':'Synthia is registered as the laboratory’s distributed computational capability. This container is the Synthia Computer shell around Stellar and the existing FileUploadUtility lab.','data':s}
    return {'type':'unknown','message':"I understood this as a lab request, but no registered local action matches it yet. I did not run arbitrary shell code. Add the capability to the System Registry or use one of the built-in actions.\n\n"+HELP}

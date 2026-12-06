"""Keep the original POP life-tools app intact; apply only shell and navigation changes."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
html = (ROOT / "pop/web/index.html").read_text()
html = re.sub(r"(?m)^.*(?:#swarm|data-tab=\"swarm\").*\n", "", html)
html = re.sub(r'<section id="swarm".*?</section>', "", html, flags=re.S)
html = html.replace("<title>AutoMind POP · Personal Workspace</title>", '<title>AutoMind · Life Tools</title><link rel="manifest" href="/manifest.webmanifest">')
html = html.replace("<body><header>", '<body><nav class="workspace" aria-label="AutoMind workspace"><a href="/">Resonance</a><a href="/computer/">Computer</a><a href="/life-tools/" aria-current="page">Life Tools</a></nav><header>')
html = html.replace('AutoMind <span style="color:#d8aafa">POP</span>', 'Life Tools')
html = html.replace("</style>", ".workspace a{padding:4px 10px;white-space:nowrap;color:#e5ccec}.workspace a[aria-current]{color:#72d7bd;font-weight:700}.workspace{background:#21162e}.panel{overflow-wrap:anywhere}.source{white-space:pre-wrap;max-height:60vh;overflow:auto}</style>")
html = html.replace("../src/personal-core.mjs", "./core.mjs").replace("/api/personal-source?", "./source?").replace("/api/capabilities", "/api/field/capabilities").replace("/api/mission", "/api/field/mission")
html = re.sub(r"if\(tab==='swarm'\)\{.*?\}", "", html)
html = html.replace("show(b.dataset.tab)", "openTool(b.dataset.tab)").replace("b.onclick=()=>show(", "b.onclick=()=>openTool(")
html = html.replace("persist();renderQ();renderManual();renderDoc();\n</script>", """function openTool(tab){if(location.hash==='#'+tab){show(tab);return;}location.hash=tab;}
function fromHash(){const tab=location.hash.slice(1);show(sections.some(s=>s.id===tab)?tab:'home');window.scrollTo(0,0);}
window.addEventListener('hashchange',fromHash);
el('readPlaybook').onclick=async()=>{try{const r=await fetch('./source?group=mimo&name=playbook');if(!r.ok)throw new Error('Original playbook unavailable');notify('playbook',await r.text());}catch(e){notify('playbook',e.message);}};
persist();renderQ();renderManual();renderDoc();fromHash();
</script>""")
html = html.replace('<h2>MIMO · Discover yourself</h2>', '<h2>MIMO · Discover yourself</h2><details><summary>Original interview playbook</summary><button id="readPlaybook" type="button">Open playbook</button><output class="source" id="playbook"></output></details>')
html = html.replace("update(next);show('goals');", "update(next);openTool('goals');")
# Add a user-initiated draft for an actual saved personal goal. Save or run still requires the existing Computer flow.
line = next(l for l in html.splitlines() if l.startswith('function renderGoals()'))
ending = 'list.append(row);'
assert ending in line and 'goal.text' in line
draft = """const draft=document.createElement('button');draft.type='button';draft.textContent='Draft in Computer';draft.onclick=()=>{try{const name=goal.text.slice(0,100);const detail=goal.decision?'\\n\\nPocket Sage recommendation: '+goal.decision.result.recommendation:'';sessionStorage.setItem('automind-computer-draft-v1',JSON.stringify({name,goal:(goal.text+detail).slice(0,4000)}));location.assign('/computer/#/projects');}catch(error){alert('Could not open this goal as a Computer draft.');}};row.append(draft);"""
html = html.replace(line,line.replace(ending,draft+ending))
assert '<iframe' not in html and "function show(" in html and "swarm" not in html.lower()
(ROOT / "unified/life-tools.html").write_text(html)

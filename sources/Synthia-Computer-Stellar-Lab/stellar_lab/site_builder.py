from __future__ import annotations
from pathlib import Path
from html import escape
from .storage import list_findings, event
ROOT=Path(__file__).resolve().parents[1]
TEMPLATE=Path(__file__).resolve().parent/'stellar_template.html'
OUT=ROOT/'published'/'stellar'/'index.html'

def render_findings():
    findings=list_findings(public_only=True)
    cards=[]
    for f in findings:
        cards.append(f'''<article class="principle-card" style="margin-bottom:18px">
          <div class="section-tag">{escape(f['evidence_state'])}</div>
          <div class="p-title" style="margin-top:8px">{escape(f['title'])}</div>
          <div class="p-body" style="margin-top:8px">{escape(f['summary'])}</div>
          <div style="margin-top:12px;font-size:12px;color:var(--text-soft)">{escape(f.get('experiment_title') or 'Stellar Proximology')}</div>
        </article>''')
    if not cards:
        cards=["<div class='principle-card'><div class='p-title'>Findings archive is ready.</div><div class='p-body'>Public findings will appear here after laboratory review and publication.</div></div>"]
    return '''<div class="section-divider"></div><section id="findings"><div class="container">
      <div class="section-tag">Published findings</div><h2 class="section-title">What the laboratory has observed</h2>
      <p class="section-body">Results are labeled by evidence state so hypotheses, observations, replications and established findings are not collapsed into one category.</p>
      <div style="margin-top:36px">%s</div></div></section>''' % ''.join(cards)

def build_public_site():
    html=TEMPLATE.read_text(encoding='utf-8',errors='ignore')
    block=render_findings()
    html=html.replace('</body>', block+'\n</body>') if '</body>' in html else html+block
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(html,encoding='utf-8')
    event('site.published','Rebuilt public Stellar Proximology site',{'path':str(OUT)})
    return OUT

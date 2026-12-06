from __future__ import annotations
import json, os, sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "stellar"
DB_PATH = DATA_DIR / "stellar_lab.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS experiments (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 slug TEXT UNIQUE NOT NULL,
 title TEXT NOT NULL,
 question TEXT DEFAULT '',
 hypothesis TEXT DEFAULT '',
 status TEXT DEFAULT 'draft',
 program TEXT DEFAULT 'Stellar Proximology',
 created_at TEXT NOT NULL,
 updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS observations (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 experiment_id INTEGER NOT NULL,
 observation TEXT NOT NULL,
 source TEXT DEFAULT 'manual',
 created_at TEXT NOT NULL,
 FOREIGN KEY(experiment_id) REFERENCES experiments(id)
);
CREATE TABLE IF NOT EXISTS findings (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 experiment_id INTEGER,
 title TEXT NOT NULL,
 summary TEXT NOT NULL,
 evidence_state TEXT NOT NULL DEFAULT 'Observed',
 public INTEGER NOT NULL DEFAULT 0,
 created_at TEXT NOT NULL,
 updated_at TEXT NOT NULL,
 FOREIGN KEY(experiment_id) REFERENCES experiments(id)
);
CREATE TABLE IF NOT EXISTS lab_events (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 kind TEXT NOT NULL,
 message TEXT NOT NULL,
 payload TEXT DEFAULT '{}',
 created_at TEXT NOT NULL
);
"""

def now(): return datetime.now(timezone.utc).isoformat()

def conn():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    return c

def slugify(text: str) -> str:
    import re
    s = re.sub(r'[^a-z0-9]+','-', text.lower()).strip('-') or 'experiment'
    return s[:80]

def event(kind, message, payload=None):
    with conn() as c:
        c.execute("INSERT INTO lab_events(kind,message,payload,created_at) VALUES(?,?,?,?)",
                  (kind,message,json.dumps(payload or {}),now()))

def create_experiment(title, question='', hypothesis='', program='Stellar Proximology'):
    base = slugify(title); slug = base; n = 2
    with conn() as c:
        while c.execute("SELECT 1 FROM experiments WHERE slug=?", (slug,)).fetchone():
            slug = f"{base}-{n}"; n += 1
        t = now()
        c.execute("INSERT INTO experiments(slug,title,question,hypothesis,status,program,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?)",
                  (slug,title,question,hypothesis,'draft',program,t,t))
        eid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    event('experiment.created', f'Created experiment: {title}', {'id':eid,'slug':slug})
    return eid

def list_experiments():
    with conn() as c: return [dict(r) for r in c.execute("SELECT * FROM experiments ORDER BY updated_at DESC").fetchall()]

def set_status(eid, status):
    with conn() as c: c.execute("UPDATE experiments SET status=?,updated_at=? WHERE id=?", (status,now(),eid))
    event('experiment.status', f'Experiment {eid} → {status}', {'id':eid,'status':status})

def add_observation(eid, text, source='manual'):
    with conn() as c: c.execute("INSERT INTO observations(experiment_id,observation,source,created_at) VALUES(?,?,?,?)", (eid,text,source,now()))
    event('observation.added', f'Observation added to experiment {eid}', {'id':eid})

def list_observations(eid=None):
    q="SELECT * FROM observations"; p=()
    if eid is not None: q += " WHERE experiment_id=?"; p=(eid,)
    q += " ORDER BY created_at DESC"
    with conn() as c: return [dict(r) for r in c.execute(q,p).fetchall()]

def add_finding(title, summary, evidence_state='Observed', experiment_id=None, public=False):
    t=now()
    with conn() as c:
        c.execute("INSERT INTO findings(experiment_id,title,summary,evidence_state,public,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",
                  (experiment_id,title,summary,evidence_state,1 if public else 0,t,t))
        fid=c.execute("SELECT last_insert_rowid()").fetchone()[0]
    event('finding.created', f'Created finding: {title}', {'id':fid,'public':public})
    return fid

def list_findings(public_only=False):
    q="SELECT f.*, e.title AS experiment_title FROM findings f LEFT JOIN experiments e ON e.id=f.experiment_id"
    if public_only: q += " WHERE f.public=1"
    q += " ORDER BY f.updated_at DESC"
    with conn() as c: return [dict(r) for r in c.execute(q).fetchall()]

def publish_finding(fid, public=True):
    with conn() as c: c.execute("UPDATE findings SET public=?,updated_at=? WHERE id=?", (1 if public else 0,now(),fid))
    event('finding.visibility', f'Finding {fid} public={public}', {'id':fid,'public':public})

def recent_events(limit=30):
    with conn() as c: return [dict(r) for r in c.execute("SELECT * FROM lab_events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()]

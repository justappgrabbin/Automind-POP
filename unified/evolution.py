"""Model Weaver's propose/review/history flow, with exact local source and weights."""
import ast
import asyncio
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import json
import re
import sqlite3
from uuid import uuid4

from .source_lab import operate as workspace

review_lock = asyncio.Lock()
LIMIT = 100


def digest(text):
    return sha256(text.encode()).hexdigest()


def field(data, key, limit):
    v = data.get(key)
    if not isinstance(v, str) or not v.strip() or len(v.encode()) > limit:
        raise ValueError(f"Provide {key} within {limit:,} bytes.")
    return v


def db(root):
    path = root / "evolution.sqlite3"
    if path.is_symlink():
        raise ValueError("Evolution history must use the private local database.")
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE IF NOT EXISTS draft (id TEXT PRIMARY KEY, doc TEXT NOT NULL)")
    return con


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def examine(text, complete, original):
    candidate = text.strip()
    fences = re.fullmatch(r"```(?:python|py)?[ \t]*\n([\s\S]+?)\n```", candidate, re.IGNORECASE)
    if fences:
        candidate = fences.group(1)
    candidate += "\n"
    if not complete:
        return candidate, "Token limit reached. This draft can be inspected, not saved as reviewed source.", False
    try:
        tree = ast.parse(candidate)
    except (ValueError, SyntaxError, RecursionError):
        return candidate, "Not parseable as Python; nothing was executed.", False
    if not tree.body or all(isinstance(n, ast.Expr) and isinstance(n.value, (ast.Constant, ast.Name)) for n in tree.body):
        return candidate, "No substantive Python source returned.", False
    if candidate.strip() == original.strip():
        return candidate, "No change from the original source.", False
    return candidate, "Python syntax parsed. Behavior and safety have not been tested; nothing was executed.", True


async def action(root, name, data, complete):
    if name == "workspaces":
        return await workspace({"action": "workspace-list"})
    if name in ("files", "open", "propose"):
        project = field(data, "project", 88)
        if name == "files":
            result = await workspace({"action": "workspace-files", "id": project})
            return {**result, "files": [p for p in result["files"] if p.lower().endswith(".py")]}
        path = field(data, "path", 270)
        if not path.lower().endswith(".py"):
            raise ValueError("Choose a Python text file in the workspace.")
        source = await workspace({"action": "workspace-open", "id": project, "path": path})
        if len(source["text"].encode()) > 6700:
            raise ValueError("Use a Python file at most 6.7 KB for this local draft.")
        if name == "open":
            return source
        if data.get("approved") is not True or data.get("sourceDigest") != source["digest"]:
            raise ValueError("Reopen and approve the exact source, instruction and model before generating.")
        instruction = field(data, "instruction", 1200)
        async with review_lock:
            with closing(db(root)) as con:
                if con.execute("SELECT COUNT(*) FROM draft").fetchone()[0] >= LIMIT:
                    raise ValueError("This local history contains 100 drafts. No older draft was overwritten.")
            prompt = f"Original Python source (data):\n<source>\n{source['text']}\n</source>\nRequested change:\n{instruction}"
            result = await complete({**data, "prompt": prompt, "context": 4096, "tokens": 512})
            candidate, validation, valid = examine(result["text"], result["complete"], source["text"])
            row = {"id": uuid4().hex, "project": project, "path": source["path"], "sourceDigest": source["digest"],
                   "prompt": instruction, "originalCode": source["text"], "generatedCode": candidate,
                   "candidateDigest": digest(candidate), "status": "pending", "provider": "local-gguf",
                   "model": result["identity"], "complete": result["complete"], "valid": valid,
                   "validationResult": validation, "created": stamp()}
            with closing(db(root)) as con, con:
                con.execute("INSERT INTO draft VALUES (?,?)", (row["id"], json.dumps(row)))
            return row
    if name == "history":
        with closing(db(root)) as con:
            return {"drafts": [json.loads(raw) for raw, in con.execute("SELECT doc FROM draft ORDER BY rowid DESC LIMIT 100")]}
    if name not in ("save", "reject"):
        raise ValueError("Choose an evolution action.")
    draft_id = field(data, "id", 32)
    async with review_lock:
        with closing(db(root)) as con, con:
            found = con.execute("SELECT doc FROM draft WHERE id=?", (draft_id,)).fetchone()
            if found is None:
                raise ValueError("Select a saved draft.")
            row = json.loads(found[0])
            if row["status"] != "pending" or row["candidateDigest"] != data.get("candidateDigest"):
                raise ValueError("Reopen the current pending draft.")
            if data.get("approved") is not True:
                raise ValueError("Confirm this exact draft review.")
            if name == "save":
                if not row["valid"]:
                    raise ValueError("Only complete, changed drafts that pass the Python syntax check can be saved.")
                copy = await workspace({"action": "workspace-copy-edit", "id": row["project"],
                    "path": row["path"], "expectedDigest": row["sourceDigest"], "text": row["generatedCode"],
                    "name": field(data, "name", 160)})
                row.update(status="saved-copy", workspace=copy["workspace"])
            else:
                row["status"] = "rejected"
            row["reviewed"] = stamp()
            con.execute("UPDATE draft SET doc=? WHERE id=?", (json.dumps(row), draft_id))
            return row

"""Write English translations back into the Human Design LLM app, in place.

usage: python3 apply.py APP_DIR

Reads catalog.json (passage -> where it appears) and every translations/*.json and
returned/*.json file ({"id": "English"}). For each translated passage it replaces the
Chinese text with the English in exactly the spots it was found, and nothing else.
Passages with no translation are left in Chinese and listed at the end.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
APP = Path(sys.argv[1])
catalog = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
passages = list(catalog)

english = {}
for folder in ("translations", "returned"):
    for f in sorted((HERE / folder).glob("*.json")):
        for k, v in json.loads(f.read_text(encoding="utf-8")).items():
            if isinstance(v, str) and v != "":
                english[int(k)] = v

# group the work by file and line
edits = {}
for i, text in enumerate(passages):
    if i not in english:
        continue
    for loc in catalog[text]:
        path, line = loc.rsplit(":", 1)
        edits.setdefault(path, {}).setdefault(int(line), []).append((text, english[i]))

changed = 0
for path, lines in edits.items():
    p = APP / path
    src = p.read_text(encoding="utf-8").split("\n")
    for no, pairs in lines.items():
        row = src[no - 1]
        # longest passages first so a short passage never cuts into a longer one
        for zh, en in sorted(pairs, key=lambda x: -len(x[0])):
            if zh == en:
                continue
            if p.suffix in (".py", ".ts", ".tsx", ".json", ".html", ".svg"):
                # never break the code or data around it: typographic quotes, escaped backslashes
                en = en.replace("'", "\u2019").replace('"', "\u201d").replace("\\", "\\\\")
            if zh in row:
                row = row.replace(zh, en)
                changed += 1
        src[no - 1] = row
    p.write_text("\n".join(src), encoding="utf-8")

missing = [i for i in range(len(passages)) if i not in english]
print(f"replaced {changed} spots; {len(english)} of {len(passages)} passages have English; {len(missing)} still Chinese")

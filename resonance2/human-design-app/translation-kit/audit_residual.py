#!/usr/bin/env python3
"""Read-only localization inventory. Run after apply.py from any working directory.

Scans tracked text in the active HD app and all five complete donor trees,
including nested files, comments, documentation, templates, JSON keys, and
literal Unicode escapes. Original HD archive and translation kit are not
runtime text and are excluded. Never rewrites code, keys, or patterns.
"""
import argparse
import collections
import json
import re
import subprocess
from pathlib import Path

CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]")
ESC = re.compile(r"\\u(?:\{([0-9a-fA-F]{4,6})\}|([0-9a-fA-F]{4}))|\\U([0-9a-fA-F]{8})")
DONORS = ("bazi-profile", "coach-os-frontend-v0.1", "here-evidence-memory",
          "jyotish-nadi-template", "sage-coach")
KIT = Path(__file__).resolve().parent
APP = KIT.parent
RESONANCE = APP.parent
ROOT = Path(subprocess.check_output(["git", "-C", str(APP), "rev-parse", "--show-toplevel"], text=True).strip())

def source_label(path):
    return path.relative_to(ROOT).as_posix()

def escaped_han(line):
    results = []
    for m in ESC.finditer(line):
        n = int(next(g for g in m.groups() if g), 16)
        if n <= 0x10ffff and CJK.search(chr(n)):
            results.append((m.start(), m.end(), chr(n)))
    return results

def read_text(path):
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    if b"\0" in raw:
        raise ValueError("binary/NUL-containing file")
    return raw.decode("utf-8-sig")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    catalog = json.loads((KIT / "catalog.json").read_text(encoding="utf-8"))
    passages = list(catalog)
    translations = {}
    for folder in ("translations", "returned"):
        for f in sorted((KIT / folder).glob("*.json")):
            for key, value in json.loads(f.read_text(encoding="utf-8")).items():
                if not key.isdecimal() or not 0 <= int(key) < len(passages):
                    raise ValueError(f"Invalid ID {key} in {f}")
                if not isinstance(value, str) or value == "":
                    raise ValueError(f"Invalid translation {key} in {f}")
                if key in translations and translations[key] != value:
                    raise ValueError(f"Conflicting translation {key} in {f}")
                translations[key] = value
    lookup = collections.defaultdict(list)
    for i, (zh, locations) in enumerate(catalog.items()):
        for loc in locations:
            rel, line = loc.rsplit(":", 1)
            lookup[(rel, int(line))].append((i, zh))
    scopes = {"human-design-app": APP}
    scopes.update({d: RESONANCE / "sources" / d for d in DONORS})
    files = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"], text=True).split("\0")
    residual = []
    skipped = []
    stats = {}
    for name, scope in scopes.items():
        stats[name] = {"text_files": 0, "residual_lines": 0, "skipped": 0, "exists": scope.is_dir()}
        for rel in files:
            if not rel:
                continue
            path = ROOT / rel
            if not path.is_relative_to(scope) or path.is_relative_to(KIT):
                continue
            if path.is_symlink() or not path.is_file():
                skipped.append({"scope": name, "file": rel, "reason": "symlink/submodule/missing"})
                stats[name]["skipped"] += 1
                continue
            try:
                content = read_text(path)
            except (UnicodeError, OSError, ValueError) as exc:
                skipped.append({"scope": name, "file": rel, "reason": str(exc)})
                stats[name]["skipped"] += 1
                continue
            stats[name]["text_files"] += 1
            for no, line in enumerate(content.splitlines(), 1):
                escapes = escaped_han(line)
                if not CJK.search(line) and not escapes:
                    continue
                stats[name]["residual_lines"] += 1
                covered = bytearray(len(line))
                known = []
                if name == "human-design-app":
                    candidates = lookup.get((path.relative_to(APP).as_posix(), no), [])
                    for i, zh in sorted(candidates, key=lambda p: -len(p[1])):
                        start = line.find(zh)
                        matches = []
                        while start >= 0:
                            end = start + len(zh)
                            if not any(covered[start:end]):
                                matches.append([start + 1, end])
                                covered[start:end] = b"\1" * (end-start)
                            start = line.find(zh, start + 1)
                        if matches:
                            key = str(i)
                            state = ("catalog_missing" if key not in translations else
                                     "catalog_unchanged_review" if translations[key] == zh else
                                     "catalog_supplied_still_present")
                            known.append({"id": i, "state": state, "text": zh, "columns": matches})
                unknown = [m.start() + 1 for m in CJK.finditer(line) if not covered[m.start()]]
                residual.append({"scope": name, "file": rel, "line": no,
                                 "known": known, "uncovered_han_columns": unknown,
                                 "escaped_han": [{"column": a+1, "text": ch} for a,b,ch in escapes],
                                 "source": line})
    missing = [i for i in range(len(passages)) if str(i) not in translations]
    unchanged = [i for i, zh in enumerate(passages) if translations.get(str(i)) == zh]
    counts = collections.Counter(k["state"] for line in residual for k in line["known"])
    summary = {"catalog_total": len(passages), "catalog_supplied": len(translations),
               "catalog_missing_ids": missing, "catalog_unchanged_ids": unchanged,
               "scopes": stats, "residual_lines": len(residual),
               "lines_with_uncovered_han": sum(bool(x["uncovered_han_columns"]) for x in residual),
               "lines_with_escaped_han": sum(bool(x["escaped_han"]) for x in residual),
               "known_residual_matches": dict(counts), "skipped_files": len(skipped)}
    for name, data in (("summary.json", summary), ("residual.json", residual),
                       ("unscanned.json", skipped)):
        (args.output / name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k not in ("catalog_missing_ids","catalog_unchanged_ids")}, indent=2))
    print("Residual entries are candidates, not permission to rewrite functional keys or patterns.")

if __name__ == "__main__":
    main()

"""Bridges to the exact, bundled third-party source snapshots."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "sources"


def calculate_bazi(birth_date: str, birth_time: str, gender: str, sect: int = 2) -> dict:
    if gender not in ("male", "female"):
        raise ValueError("Bazi calculation requires an explicit male/female engine input; nothing is inferred")
    if sect not in (1, 2):
        raise ValueError("Bazi sect must be 1 or 2")
    if os.environ.get("AUTOMIND_EMBEDDED_PORT"):
        from unified.embedded_node import call_sync
        signature = call_sync("bazi", {"date": birth_date, "time": birth_time, "gender": gender, "sect": sect})
    else:
        root = Path(os.environ.get("BAZI_PROFILE_ROOT", str(SOURCES / "bazi-profile")))
        environment = dict(os.environ)
        if os.environ.get("BAZI_NODE_MODULES"):
            environment["NODE_PATH"] = os.environ["BAZI_NODE_MODULES"]
        command = ["node", str(root / "scripts" / "extract_signature.cjs"), "--solar", f"{birth_date} {birth_time}:00",
                   "--gender", gender, "--sect", str(sect)]
        result = subprocess.run(command, cwd=root, env=environment, capture_output=True, text=True, timeout=45)
        if result.returncode:
            raise RuntimeError(f"Bazi engine failed: {result.stderr.strip()}")
        signature = json.loads(result.stdout)
    return {"engine": "bazi-profile 1.0.0", "gender_input": gender, "sect": sect,
            "true_solar_time_correction": False, "signature": signature}


def compare_bazi_signatures(first: dict, second: dict) -> list:
    signatures = {"first": first, "second": second}
    if os.environ.get("AUTOMIND_EMBEDDED_PORT"):
        from unified.embedded_node import call_sync
        return call_sync("bazi-compare", signatures)
    script = Path(__file__).with_name("bazi_compare_bridge.cjs")
    result = subprocess.run(["node", str(script)], input=json.dumps(signatures),
                            capture_output=True, text=True, timeout=20)
    if result.returncode:
        raise RuntimeError("The bundled BaZi comparator could not complete.")
    return json.loads(result.stdout)


def _run_bazi_tool(name: str, arguments: list[str]) -> dict:
    root = Path(os.environ.get("BAZI_PROFILE_ROOT", str(SOURCES / "bazi-profile")))
    environment = dict(os.environ)
    if environment.get("BAZI_NODE_MODULES"):
        environment["NODE_PATH"] = environment["BAZI_NODE_MODULES"]
    try:
        run = subprocess.run(["node", str(root / "scripts" / name), *arguments],
                             cwd=root, env=environment, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError("The bundled BaZi tool could not complete locally.") from exc
    if run.returncode:
        raise RuntimeError("The bundled BaZi tool could not process the input.")
    return json.loads(run.stdout)


def bazi_followup(date: str, time: str, gender: str, sect: int, year: int, focus: str) -> dict:
    guide = _run_bazi_tool("generate_followup_flow.cjs", [
        "--solar", f"{date} {time}:00", "--gender", gender, "--sect", str(sect),
        "--year", str(year), "--focus", focus, "--format", "json",
    ])
    return {key: guide[key] for key in ("year", "overview_round", "domain_rounds", "global_rules")}


def bazi_report_check(signature: dict, report: str, previous: str) -> dict:
    # Original donor CLI takes files; use private per-run scratch, not app storage.
    with TemporaryDirectory(prefix="automind-bazi-") as td:
        tmp = Path(td)
        files = {"signature": json.dumps(signature, ensure_ascii=False), "report": report}
        if previous:
            files["previous-report"] = previous
        args = []
        for name, content in files.items():
            path = tmp / name
            path.write_text(content, encoding="utf-8")
            args.extend(("--" + name, str(path)))
        return _run_bazi_tool("lint_distinctiveness.cjs", args)


def retrieve_verified_evidence(ideas: list[dict], resident_id: str, query: str) -> dict:
    sources = [{"id": idea["id"], "ownerId": resident_id, "sessionId": "resident-ideas", "role": "user",
                "text": idea["raw_text"], "observedAt": idea["created_at"], "status": "active"} for idea in ideas]
    options = {"ownerId": resident_id, "query": query, "memoryEnabled": True, "maxItems": 3, "maxCharacters": 1800}
    if os.environ.get("AUTOMIND_EMBEDDED_PORT"):
        from unified.embedded_node import call_sync
        return call_sync("evidence", {"sources": sources, "options": options})
    script = Path(__file__).with_name("evidence_bridge.mjs")
    result = subprocess.run(["node", str(script)], input=json.dumps({"sources": sources, "options": options}),
                            capture_output=True, text=True, timeout=20)
    if result.returncode:
        raise RuntimeError(f"Evidence memory failed: {result.stderr.strip()}")
    return json.loads(result.stdout)


def cabinet_context(query: str, limit: int = 2) -> dict:
    cabinet_root = SOURCES / "decision-cabinet"
    if str(cabinet_root) not in sys.path:
        sys.path.insert(0, str(cabinet_root))
    from cabinet.knowledge import knowledge_digest, search_knowledge
    cards = search_knowledge(query, limit=limit)
    return {"knowledge_ids": [card.id for card in cards], "digest": knowledge_digest(cards, max_chars=900)}


def sage_catalog() -> list[dict]:
    root = SOURCES / "sage-coach" / "skills"
    return [{"skill": path.parent.name, "text": path.read_text(encoding="utf-8"),
             "characters": len(path.read_text(encoding="utf-8"))}
            for path in sorted(root.glob("*/SKILL.md"))]


def sage_context(query: str) -> dict | None:
    lowered = query.lower()
    choices = (("crisis", ("crisis", "grief", "overwhelmed", "绝望", "危机")),
               ("career", ("career", "job", "work", "职业", "工作")),
               ("startup", ("startup", "business", "founder", "创业", "产品")),
               ("spiritual", ("spiritual", "meditation", "mind", "灵性", "冥想")))
    for skill, needles in choices:
        if any(needle in lowered for needle in needles):
            path = SOURCES / "sage-coach" / "skills" / skill / "SKILL.md"
            return {"skill": skill, "text": path.read_text(encoding="utf-8")}
    return None

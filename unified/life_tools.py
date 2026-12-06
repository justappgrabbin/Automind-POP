"""Expose original local POP life tools as an AutoMind workspace route."""
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter(prefix="/life-tools", include_in_schema=False)
ROOT = Path(__file__).resolve().parents[1]
PERSONAL = ROOT / "pop/vendor/personal"
VAULT = frozenset("philosophy self_profile life_os life_compass roadmap career_style love_style investment_style relationship_protocol side_project_strategy saju zodiac".split())
COACH = frozenset("career crisis startup spiritual".split())
CSP = "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"

@router.get("/")
def page():
    return FileResponse(ROOT / "unified/life-tools.html", media_type="text/html",
                        headers={"Content-Security-Policy": CSP, "X-Content-Type-Options": "nosniff"})

@router.get("/core.mjs")
def core():
    return FileResponse(ROOT / "pop/src/personal-core.mjs", media_type="text/javascript")

@router.get("/source")
def source(group: str, name: str):
    if group == "vault" and name in VAULT:
        path = PERSONAL / "mylife/templates" / f"{name}.md"
    elif group == "coach" and name in COACH:
        path = PERSONAL / "sage-coach/skills" / name / "SKILL.md"
    elif group == "mimo" and name == "playbook":
        path = PERSONAL / "mimo/references/interview-playbook.md"
    else:
        raise HTTPException(404, "Unknown life tool source.")
    if not path.is_file():
        raise HTTPException(404, "Original source not found.")
    return FileResponse(path, media_type="text/plain", headers={"X-Content-Type-Options": "nosniff"})

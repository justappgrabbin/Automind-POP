"""Human Design LLM web app (joyozhang333-lgtm/human-design-llm v0.7.1), English edition,
running inside AutoMind.

The edition lives in resonance2/human-design-app. Its package is loaded under the name
``human_design_en`` so it never collides with the untouched original in
resonance2/sources/human-design-llm, which Resonance's own Human Design view keeps using.

  /hd-api/...            the app's own FastAPI backend (unchanged routes, /api/* inside)
  /human-design-app/     the app's own React screens (built with base /human-design-app/)
"""
from __future__ import annotations

import importlib
import importlib.util
import sys
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, RedirectResponse

ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT / "resonance2" / "human-design-app"
DIST = EDITION / "web" / "dist"
PACKAGE = "human_design_en"


def load_backend():
    """Import the edition's package under its own name and return its FastAPI app."""
    if PACKAGE not in sys.modules:
        init = EDITION / "human_design" / "__init__.py"
        spec = importlib.util.spec_from_file_location(
            PACKAGE, init, submodule_search_locations=[str(init.parent)]
        )
        module = importlib.util.module_from_spec(spec)
        sys.modules[PACKAGE] = module
        spec.loader.exec_module(module)
    return importlib.import_module(f"{PACKAGE}.web_api").app


router = APIRouter()


@router.get("/human-design-app", include_in_schema=False)
def _redirect():
    return RedirectResponse("/human-design-app/")


@router.get("/human-design-app/{rel:path}", include_in_schema=False)
def screens(rel: str = ""):
    target = (DIST / (rel or "index.html")).resolve()
    if not str(target).startswith(str(DIST.resolve())):
        raise HTTPException(404)
    if not target.is_file():
        target = DIST / "index.html"  # single-page app: unknown paths open the app
    return FileResponse(target, headers={"cache-control": "no-store"})

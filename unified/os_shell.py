"""AutoMind phone OS: home screen, the always-visible five-button bar, and the Grove apps
(Autoassembler, Swarm, r65 primitives) served from the same local origin."""
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, RedirectResponse

ROOT = Path(__file__).resolve().parents[1]
OS = ROOT / "unified/os"
GROVE = ROOT / "grove"
INDIVERSE = ROOT / "resonance2" / "indiverse"
router = APIRouter()

def _file(base: Path, rel: str):
    target = (base / (rel or "index.html")).resolve()
    if target.is_dir():
        target = target / "index.html"
    if not str(target).startswith(str(base.resolve())) or not target.is_file():
        raise HTTPException(404)
    return FileResponse(target, headers={"cache-control": "no-store"})

@router.get("/os", include_in_schema=False)
@router.get("/os/", include_in_schema=False)
def os_root():
    # Home is the Swarm OS; apps open as their own pages with the AutoMind bar.
    return RedirectResponse("/grove/swarm/living.html")

@router.get("/os/{rel:path}", include_in_schema=False)
def os_files(rel: str = ""):
    return _file(OS, rel)

@router.get("/grove/{app}/{rel:path}", include_in_schema=False)
def grove_files(app: str, rel: str = ""):
    if app == "hexcodec":
        return _file(ROOT / "engine/hexcodec", rel or "README.md")
    if app not in {"autoassembler", "swarm", "r65", "instruction-foundry", "design-grove"}:
        raise HTTPException(404)
    return _file(GROVE / app, rel)


@router.get("/indiverse", include_in_schema=False)
@router.get("/indiverse/", include_in_schema=False)
def indiverse_page():
    """Indiverse (Endeavors-resonance indiverse-rc2), served unchanged inside the Resonance Network."""
    return _file(INDIVERSE, "index.html")

"""Single local origin for AutoMind's two original runtime modules."""
from pathlib import Path
import sys
from fastapi import FastAPI
from fastapi.responses import FileResponse
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bridge"))
sys.path.insert(0, str(ROOT / "resonance2"))
from automind.resonance.api import app as resonance
from computer.api import app as computer

# Starlette invokes lifespan only for the top-level app. Preserve Resonance's
# real cultivation scheduler, while keeping Computer's auth/router intact.
app = FastAPI(title="AutoMind", lifespan=resonance.router.lifespan_context)
from .field import router as field_router
app.include_router(field_router)
from .life_tools import router as life_router
app.include_router(life_router)
from .source_lab import router as lab_router
app.include_router(lab_router)
from .foundry import router as foundry_router
app.include_router(foundry_router)
from .exchange import router as exchange_router
app.include_router(exchange_router)
from .storyboard_routes import router as storyboard_router
app.include_router(storyboard_router)
from .os_shell import router as os_router
app.include_router(os_router)
from .human_design_app import router as hd_app_router, load_backend as load_hd_app
app.include_router(hd_app_router)
app.mount("/hd-api", load_hd_app())
app.mount("/computer", computer)
# AutoMind Operator (r1.2): mission runner + Android companion endpoint, at /operator.
sys.path.insert(0, str(ROOT / "operator"))
from automind_operator.main import app as operator_app, startup as operator_startup
app.mount("/operator", operator_app)
_resonance_lifespan = resonance.router.lifespan_context
from contextlib import asynccontextmanager
@asynccontextmanager
async def _lifespan(a):
    operator_startup()  # mounted apps do not get their own startup; run the Operator's here
    async with _resonance_lifespan(a):
        yield
app.router.lifespan_context = _lifespan
from .synthia_proxy import SynthiaProxy
app.add_middleware(SynthiaProxy)
from .taskbar_inject import TaskbarInject
app.add_middleware(TaskbarInject)
@app.get("/manifest.webmanifest", include_in_schema=False)
def manifest():
    return FileResponse(ROOT / "unified/manifest.webmanifest", media_type="application/manifest+json")

@app.get("/app-icon.png", include_in_schema=False)
def icon():
    return FileResponse(ROOT / "bridge/public/icons/icon-512.png", media_type="image/png")

app.mount("/", resonance)

from .android_session import AndroidSession
app.add_middleware(AndroidSession)

"""Serve the original AID Studio timeline tools as an in-app local workspace."""
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

ROOT=Path(__file__).resolve().parent/"storyboard"
router=APIRouter(prefix="/storyboard", include_in_schema=False)
ASSETS={
    "editor.mjs":"text/javascript",
    "screen.css":"text/css",
    "episodeTimelineMap.mjs":"text/javascript",
    "episodeTimelineTypes.mjs":"text/javascript",
    "episodeTimelineExportGroups.mjs":"text/javascript",
}
HEADERS={"Content-Security-Policy":"default-src 'none'; script-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
         "X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","Cache-Control":"no-store"}

@router.get("/")
def board():
    return FileResponse(ROOT/"index.html",media_type="text/html",headers=HEADERS)

@router.get("/{asset}")
def asset_file(asset: str):
    if asset not in ASSETS:
        raise HTTPException(404,"Storyboard asset not found.")
    return FileResponse(ROOT/asset,media_type=ASSETS[asset],headers=HEADERS)

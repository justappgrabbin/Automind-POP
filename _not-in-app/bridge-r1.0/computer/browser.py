from __future__ import annotations

import asyncio
import ipaddress
import os
import socket
import uuid
from datetime import datetime, timezone
from urllib.parse import urlparse

from fastapi import HTTPException

from .models import BrowserCheckCreate
from .store import ComputerStore


def _validate_destination(url: str, allow_private: bool) -> None:
    hostname = urlparse(url).hostname
    if not hostname:
        raise HTTPException(status_code=400, detail="URL has no hostname")
    try:
        addresses = {
            item[4][0]
            for item in socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)
        }
    except socket.gaierror as exc:
        raise HTTPException(status_code=400, detail=f"Cannot resolve browser destination: {hostname}") from exc
    if not allow_private:
        for address in addresses:
            ip = ipaddress.ip_address(address)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                raise HTTPException(
                    status_code=403,
                    detail="Local/private browser destinations require explicit permission",
                )


async def run_browser_check(
    store: ComputerStore,
    request: BrowserCheckCreate,
    *,
    allow_private: bool = False,
) -> dict:
    store.workspace(request.project_id)
    _validate_destination(request.url, allow_private)
    try:
        from playwright.async_api import async_playwright
    except ImportError as exc:
        raise HTTPException(status_code=503, detail="Playwright is not installed on the computer") from exc

    console: list[dict] = []
    errors: list[str] = []
    failed_requests: list[dict] = []
    started = asyncio.get_running_loop().time()
    try:
        async with async_playwright() as playwright:
            launch_options: dict = {
                "headless": True,
                "args": ["--no-sandbox", "--disable-dev-shm-usage"],
            }
            if os.environ.get("CHROMIUM_PATH"):
                launch_options["executable_path"] = os.environ["CHROMIUM_PATH"]
            browser = await playwright.chromium.launch(**launch_options)
            context = await browser.new_context(
                viewport={
                    "width": request.viewport_width,
                    "height": request.viewport_height,
                },
                ignore_https_errors=False,
            )
            page = await context.new_page()
            page.on("console", lambda message: console.append({"type": message.type, "text": message.text}))
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on(
                "requestfailed",
                lambda failed: failed_requests.append(
                    {"url": failed.url, "error": failed.failure or "request failed"}
                ),
            )
            response = await page.goto(request.url, wait_until="domcontentloaded", timeout=30_000)
            if request.wait_ms:
                await page.wait_for_timeout(request.wait_ms)
            title = await page.title()
            final_url = page.url
            artifact_dir = store.artifacts_dir(request.project_id) / "browser"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            filename = (
                datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                + "-"
                + uuid.uuid4().hex[:6]
                + ".png"
            )
            screenshot_path = artifact_dir / filename
            await page.screenshot(path=str(screenshot_path), full_page=request.full_page)
            body_text = (await page.locator("body").inner_text())[:4000]
            await context.close()
            await browser.close()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Browser execution failed: {type(exc).__name__}: {exc}",
        ) from exc

    relative_artifact = f"browser/{filename}"
    return {
        "id": uuid.uuid4().hex[:12],
        "project_id": request.project_id,
        "requested_url": request.url,
        "final_url": final_url,
        "http_status": response.status if response else None,
        "title": title,
        "body_excerpt": body_text,
        "console": console[-100:],
        "page_errors": errors[-100:],
        "failed_requests": failed_requests[-100:],
        "screenshot": {
            "path": relative_artifact,
            "size": screenshot_path.stat().st_size,
            "download_url": f"/api/v1/projects/{request.project_id}/artifacts/{relative_artifact}",
        },
        "duration_ms": round((asyncio.get_running_loop().time() - started) * 1000),
        "passed": bool(response and response.ok and not errors),
    }

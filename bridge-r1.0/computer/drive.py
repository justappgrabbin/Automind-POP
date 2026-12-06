from __future__ import annotations

import secrets
import time
from pathlib import Path
from urllib.parse import urlencode

import httpx
from fastapi import HTTPException

from .config import get_settings
from .store import ComputerStore


GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_DRIVE_URL = "https://www.googleapis.com/drive/v3"
DRIVE_SCOPE = "https://www.googleapis.com/auth/drive.readonly"


class DriveConnector:
    """Google Drive intake using the owner's read-only OAuth authorization."""

    def __init__(self, store: ComputerStore) -> None:
        self.store = store
        self.settings = get_settings()
        self.token_path = self.settings.secrets_dir / "google-drive-token.json"
        self.state_path = self.settings.secrets_dir / "google-drive-state.json"

    def status(self) -> dict:
        return {
            "configured": bool(self.settings.google_client_id and self.settings.google_client_secret),
            "authorized": self.token_path.exists(),
            "scope": DRIVE_SCOPE,
            "redirect_uri": self.settings.google_redirect_uri,
            "access": "read-only; imports are copied into the source vault",
            "verified": False,
        }

    def authorization_url(self) -> dict:
        self._require_configured()
        state = secrets.token_urlsafe(24)
        from .store import write_json

        write_json(self.state_path, {"state": state, "expires_at": time.time() + 600})
        query = urlencode(
            {
                "client_id": self.settings.google_client_id,
                "redirect_uri": self.settings.google_redirect_uri,
                "response_type": "code",
                "scope": DRIVE_SCOPE,
                "access_type": "offline",
                "prompt": "consent",
                "state": state,
            }
        )
        return {"url": f"{GOOGLE_AUTH_URL}?{query}", "expires_in": 600}

    async def complete_authorization(self, code: str, state: str) -> None:
        self._require_configured()
        from .store import read_json, write_json

        record = read_json(self.state_path)
        if record.get("state") != state or record.get("expires_at", 0) < time.time():
            raise HTTPException(status_code=403, detail="Invalid or expired Google authorization state")
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                GOOGLE_TOKEN_URL,
                data={
                    "code": code,
                    "client_id": self.settings.google_client_id,
                    "client_secret": self.settings.google_client_secret,
                    "redirect_uri": self.settings.google_redirect_uri,
                    "grant_type": "authorization_code",
                },
            )
        if response.status_code != 200:
            raise HTTPException(status_code=502, detail="Google token exchange failed")
        token = response.json()
        token["obtained_at"] = time.time()
        write_json(self.token_path, token)
        self.state_path.unlink(missing_ok=True)

    async def _access_token(self) -> str:
        if not self.token_path.exists():
            raise HTTPException(status_code=409, detail="Google Drive is not authorized")
        from .store import read_json, write_json

        token = read_json(self.token_path)
        expires_at = token.get("obtained_at", 0) + token.get("expires_in", 3600) - 60
        if time.time() < expires_at:
            return token["access_token"]
        refresh_token = token.get("refresh_token")
        if not refresh_token:
            raise HTTPException(status_code=401, detail="Google Drive authorization needs to be renewed")
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                GOOGLE_TOKEN_URL,
                data={
                    "client_id": self.settings.google_client_id,
                    "client_secret": self.settings.google_client_secret,
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token",
                },
            )
        if response.status_code != 200:
            raise HTTPException(status_code=401, detail="Google Drive authorization refresh failed")
        refreshed = response.json()
        token.update(refreshed)
        token["obtained_at"] = time.time()
        write_json(self.token_path, token)
        return token["access_token"]

    async def list_files(self, query: str = "") -> list[dict]:
        token = await self._access_token()
        clauses = ["trashed = false"]
        if query:
            escaped = query.replace("'", "\\'")[:200]
            clauses.append(f"name contains '{escaped}'")
        params = {
            "q": " and ".join(clauses),
            "pageSize": 100,
            "orderBy": "modifiedTime desc",
            "fields": "files(id,name,mimeType,size,modifiedTime,iconLink,webViewLink)",
        }
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{GOOGLE_DRIVE_URL}/files",
                params=params,
                headers={"Authorization": f"Bearer {token}"},
            )
        if response.status_code != 200:
            raise HTTPException(status_code=502, detail="Google Drive file listing failed")
        return response.json().get("files", [])

    async def import_files(self, file_ids: list[str], name: str) -> dict:
        token = await self._access_token()
        downloaded: list[tuple[str, bytes]] = []
        total = 0
        async with httpx.AsyncClient(timeout=60, follow_redirects=True) as client:
            for file_id in file_ids:
                metadata_response = await client.get(
                    f"{GOOGLE_DRIVE_URL}/files/{file_id}",
                    params={"fields": "id,name,mimeType,size"},
                    headers={"Authorization": f"Bearer {token}"},
                )
                if metadata_response.status_code != 200:
                    raise HTTPException(status_code=502, detail=f"Cannot read Drive metadata for {file_id}")
                metadata = metadata_response.json()
                mime = metadata.get("mimeType", "")
                export_types = {
                    "application/vnd.google-apps.document": "text/plain",
                    "application/vnd.google-apps.spreadsheet": "text/csv",
                    "application/vnd.google-apps.presentation": "text/plain",
                }
                if mime in export_types:
                    url = f"{GOOGLE_DRIVE_URL}/files/{file_id}/export"
                    params = {"mimeType": export_types[mime]}
                    suffix = {"text/plain": ".txt", "text/csv": ".csv"}[export_types[mime]]
                    filename = metadata["name"] + suffix
                elif mime.startswith("application/vnd.google-apps."):
                    raise HTTPException(
                        status_code=415,
                        detail=f"Drive shortcut or unsupported Google-native file: {metadata['name']}",
                    )
                else:
                    url = f"{GOOGLE_DRIVE_URL}/files/{file_id}"
                    params = {"alt": "media"}
                    filename = metadata["name"]
                content_response = await client.get(
                    url, params=params, headers={"Authorization": f"Bearer {token}"}
                )
                if content_response.status_code != 200:
                    raise HTTPException(status_code=502, detail=f"Cannot import {metadata['name']}")
                total += len(content_response.content)
                if total > self.settings.max_upload_bytes:
                    raise HTTPException(status_code=413, detail="Drive import exceeds the size limit")
                downloaded.append((filename, content_response.content))
        return self.store.ingest_files(name, downloaded, origin="google-drive-readonly")

    def disconnect(self) -> dict:
        self.token_path.unlink(missing_ok=True)
        self.state_path.unlink(missing_ok=True)
        return self.status()

    def _require_configured(self) -> None:
        if not self.settings.google_client_id or not self.settings.google_client_secret:
            raise HTTPException(
                status_code=503,
                detail="Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET on the computer first",
            )

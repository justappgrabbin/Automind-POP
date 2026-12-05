"""Bundled source registry and deny-by-default external refresh consent."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = ROOT / "sources"
COMMITS = {
    "sage-coach": "7b60a7d11360a910fe4647d2b661aa853639dfc3",
    "here-evidence-memory": "651b39f93cd248c2c603765239cb9bfd5c67aee8",
    "decision-cabinet": "c2b1451ac7a7fd2498fb50413fd35d92d752126b",
    "bazi-profile": "0681c16c92488a7da6b5cab9d6dcc5714658a94d",
    "mylife-vault": "39dad64cc42695a3de75ec93253527cd4cb0f2d1",
    "human-design-llm": "0d4590683b81542aedc15e4e7738f75ccbd3cbee",
}
REPOSITORIES = {
    **{source_id: f"https://github.com/joyozhang333-lgtm/{source_id}" for source_id in COMMITS},
    "mylife-vault": "https://github.com/yys5584/mylife-vault",
}
TERMS = {
    "sage-coach": ["LICENSE"],
    "here-evidence-memory": ["LICENSE", "SECURITY.md"],
    "decision-cabinet": ["LICENSE", "THIRD_PARTY_CONTENT.md", "SECURITY.md"],
    "bazi-profile": ["LICENSE"],
    "mylife-vault": ["LICENSE"],
    "human-design-llm": ["LICENSE"],
}


class SourceAccess:
    def __init__(self):
        self.data_root = Path(os.environ.get("RESONANCE_DATA_ROOT", "/tmp/automind-resonance-data"))
        self.data_root.mkdir(parents=True, exist_ok=True)
        self.permissions_path = Path(os.environ.get("RESONANCE_PERMISSIONS_FILE", str(self.data_root / "permissions.json")))
        self.refresh_root = self.data_root / "source-refreshes"
        self.refresh_root.mkdir(parents=True, exist_ok=True)

    def _read(self) -> dict:
        try:
            return json.loads(self.permissions_path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return {"external": {}}

    def _write(self, value: dict) -> None:
        self.permissions_path.write_text(json.dumps(value, indent=2), encoding="utf-8")

    def allowed(self, source_id: str) -> bool:
        self._validate(source_id)
        return self._read().get("external", {}).get(source_id) is True

    def set_permission(self, source_id: str, allowed: bool) -> dict:
        self._validate(source_id)
        value = self._read()
        value.setdefault("external", {})[source_id] = bool(allowed)
        self._write(value)
        return self.catalog()[source_id]

    @staticmethod
    def _validate(source_id: str) -> None:
        if source_id not in COMMITS:
            raise KeyError("Unknown bundled source")

    def catalog(self) -> dict:
        result = {}
        for source_id, commit in COMMITS.items():
            folder = SOURCE_ROOT / source_id
            refresh = self.refresh_root / f"{source_id}.json"
            metadata = json.loads(refresh.read_text(encoding="utf-8")) if refresh.exists() else None
            result[source_id] = {
                "id": source_id, "repository": REPOSITORIES[source_id],
                "commit": commit, "embedded": folder.is_dir(), "external_allowed": self.allowed(source_id),
                "terms_documents": TERMS[source_id], "last_external_refresh": metadata,
            }
        return result

    def terms(self, source_id: str) -> dict:
        self._validate(source_id)
        documents = []
        for name in TERMS[source_id]:
            path = SOURCE_ROOT / source_id / name
            documents.append({"name": name, "text": path.read_text(encoding="utf-8")})
        return {"source": self.catalog()[source_id], "documents": documents}

    def refresh(self, source_id: str) -> dict:
        """Fetch only the fixed allowlisted archive, only after explicit consent."""
        self._validate(source_id)
        if not self.allowed(source_id):
            raise PermissionError(f"External access to {source_id} is denied. Enable it explicitly first.")
        commit = COMMITS[source_id]
        repository = REPOSITORIES[source_id].removeprefix("https://github.com/")
        url = f"https://codeload.github.com/{repository}/tar.gz/{commit}"
        request = urllib.request.Request(url, headers={"User-Agent": "AutoMind-Resonance-Source-Refresh/1.1"})
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = response.read(50_000_001)
        if len(payload) > 50_000_000:
            raise ValueError("External source archive exceeds the 50 MB limit")
        archive = self.refresh_root / f"{source_id}-{commit}.tar.gz"
        archive.write_bytes(payload)
        metadata = {"url": url, "commit": commit, "bytes": len(payload), "archive": archive.name,
                    "fetched_at": datetime.now(timezone.utc).isoformat(), "embedded_original_modified": False}
        (self.refresh_root / f"{source_id}.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        return metadata


access = SourceAccess()

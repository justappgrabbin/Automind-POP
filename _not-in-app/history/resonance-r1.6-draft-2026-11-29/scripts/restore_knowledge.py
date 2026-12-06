#!/usr/bin/env python3
"""Restore the pristine Resonance Network upload from its checked-in payload."""

from __future__ import annotations

import base64
import hashlib
from pathlib import Path, PurePosixPath
import sys
import zipfile

EXPECTED_SHA256 = "871e7eaadeed57cb181c3ae71ed27cdd2ff511454b8bde27762cfab7fa9d8701"


def restore(root: Path) -> None:
    source_root = root / "sources" / "resonance-network-knowledge"
    payload = source_root / "Knowledge.zip.base64"
    parts = sorted((source_root / "Knowledge.zip.base64.parts").glob("*.txt"))
    destination = source_root / "Knowledge"
    if payload.exists():
        encoded = b"".join(payload.read_bytes().split())
    elif parts:
        encoded = b"".join(
            chunk for part in parts for chunk in part.read_bytes().split()
        )
    else:
        raise RuntimeError("Knowledge payload is missing; no files were extracted")
    archive_bytes = base64.b64decode(encoded, validate=True)
    actual_sha256 = hashlib.sha256(archive_bytes).hexdigest()
    if actual_sha256 != EXPECTED_SHA256:
        raise RuntimeError(
            f"Knowledge payload SHA-256 mismatch: expected {EXPECTED_SHA256}, "
            f"got {actual_sha256}; no files were extracted"
        )
    if destination.exists():
        print("Knowledge originals already present; leaving them untouched.")
        return

    source_root_resolved = source_root.resolve()
    with zipfile.ZipFile(__import__("io").BytesIO(archive_bytes)) as archive:
        corrupt_member = archive.testzip()
        if corrupt_member is not None:
            raise RuntimeError(f"Knowledge archive CRC failed for {corrupt_member}")
        for member in archive.infolist():
            member_path = PurePosixPath(member.filename)
            if member_path.is_absolute() or ".." in member_path.parts:
                raise RuntimeError(f"Unsafe Knowledge archive path: {member.filename}")
            if not member_path.parts or member_path.parts[0] != "Knowledge":
                raise RuntimeError(f"Unexpected Knowledge archive root: {member.filename}")
            target = (source_root / member.filename).resolve()
            if target != source_root_resolved and source_root_resolved not in target.parents:
                raise RuntimeError(f"Knowledge archive path escapes destination: {member.filename}")
        archive.extractall(source_root)
    print(f"Knowledge originals restored and SHA-256 verified: {EXPECTED_SHA256}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 scripts/restore_knowledge.py <repository-root>")
    restore(Path(sys.argv[1]).resolve())

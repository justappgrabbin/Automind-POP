#!/usr/bin/env python3
"""Stage a bounded repair through original AutoMind SEARCH/REPLACE functions.

Keyless model handoff: a human/ChatGPT/local model supplies the response file.
This tool never applies its patch to the running app or executes model code.
Its only output is a reviewable staged file, diff, and integrity receipt.
"""
from __future__ import annotations
import argparse
import ast
from datetime import datetime, timezone
import difflib
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

ORIGINAL = (Path(__file__).resolve().parents[2] / "bridge" / "computer" /
            "vendor" / "AutoMind" / "automind" / "utils" / "response.py")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def original_functions(source: Path = ORIGINAL):
    """AST-load unchanged original functions without unrelated ML dependencies."""
    tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
    names = {"extract_diff_blocks", "apply_diff_to_code"}
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    if {n.name for n in selected} != names:
        raise RuntimeError("Original AutoMind patch functions are missing")
    class Log:
        def warning(self, message):
            raise ValueError("Original AutoMind warning: " + str(message))
    namespace = {"re": re, "logger": Log()}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(source), "exec"), namespace)
    return namespace["extract_diff_blocks"], namespace["apply_diff_to_code"]


def stage(checkout: Path, file: str, response: Path, output: Path,
          expected_sha256: str, original: Path = ORIGINAL):
    checkout = checkout.resolve(strict=True)
    output = output.resolve()
    if checkout == output or checkout in output.parents or output in checkout.parents:
        raise ValueError("Stage outside the checkout, never into the original")
    relative = Path(file)
    if (not file or relative.is_absolute() or any(p in ("", "..", ".git") for p in relative.parts)):
        raise ValueError("Target must be checkout-relative and cannot traverse directories")
    target = checkout / relative
    if target.is_symlink() or not target.is_file() or not target.resolve().is_relative_to(checkout):
        raise ValueError("Target must be a regular source file within the checkout")
    raw = target.read_bytes()
    if len(raw) > 512 * 1024 or response.stat().st_size > 128 * 1024:
        raise ValueError("Repair size limit exceeded")
    if sha(raw) != expected_sha256:
        raise ValueError("Stale original: SHA-256 mismatch")
    before = raw.decode("utf-8")
    extract, apply = original_functions(original)
    blocks = extract(response.read_text(encoding="utf-8"))
    if not (1 <= len(blocks) <= 16):
        raise ValueError("Require 1 to 16 original SEARCH/REPLACE blocks")
    candidate = before
    for search, replace in blocks:
        if not search or search == replace or candidate.count(search) != 1:
            raise ValueError("SEARCH must uniquely match and change the source")
        proposed = apply(candidate, [(search, replace)])
        if proposed != candidate.replace(search, replace, 1):
            raise ValueError("Unexpected side effects in original patch application")
        candidate = proposed
    if candidate == before:
        raise ValueError("No source change")
    syntax = "not-applicable"
    if relative.suffix == ".py":
        compile(candidate, file, "exec")
        syntax = "python-compile"
    elif relative.suffix in (".js", ".mjs", ".cjs"):
        with tempfile.TemporaryDirectory(prefix="automind-syntax-") as tmp:
            check_file = Path(tmp) / ("source" + relative.suffix)
            check_file.write_text(candidate, encoding="utf-8")
            result = subprocess.run(["node", "--check", str(check_file)],
                                    capture_output=True, text=True, timeout=15)
            if result.returncode:
                raise SyntaxError(result.stderr.strip())
            syntax = "node-check"
    staged = output / "files" / relative
    if staged.exists() or staged.is_symlink():
        raise FileExistsError("Refusing to overwrite staged work")
    staged.parent.mkdir(parents=True, exist_ok=True)
    if not staged.parent.resolve().is_relative_to(output):
        raise ValueError("Staging directory escapes expected root")
    patch_path = output / "proposed.patch"
    receipt_path = output / "receipt.json"
    if patch_path.exists() or receipt_path.exists():
        raise FileExistsError("Refusing to overwrite old receipts")
    staged.write_text(candidate, encoding="utf-8")
    patch = "".join(difflib.unified_diff(before.splitlines(keepends=True),
        candidate.splitlines(keepends=True), fromfile="a/" + file, tofile="b/" + file))
    patch_path.write_text(patch, encoding="utf-8")
    receipt = {"status": "STAGED_REVIEW_REQUIRED", "source": file,
        "originalAutoMindSha256": sha(original.read_bytes()),
        "originalSha256": sha(raw), "proposedSha256": sha(candidate.encode("utf-8")),
        "responseSha256": sha(response.read_bytes()), "blocks": len(blocks),
        "syntaxCheck": syntax, "sourceUnchanged": target.read_bytes() == raw,
        "execution": "NO_MODEL_GENERATED_CODE_EXECUTED",
        "ownerApproval": "REQUIRED_BEFORE_APPLY",
        "createdUtc": datetime.now(timezone.utc).isoformat()}
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, required=True)
    parser.add_argument("--file", required=True)
    parser.add_argument("--response", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(stage(args.checkout, args.file, args.response, args.output,
                           args.expected_sha256), indent=2))


if __name__ == "__main__":
    main()

"""Use the actual bundled upstream functions to test staged headless repair."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "pop/tools/headless_repair.py"
module_spec = importlib.util.spec_from_file_location("headless_repair", TOOL)
tool = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(tool)


def expect_rejection(call, label):
    try:
        call()
    except (ValueError, FileExistsError, SyntaxError):
        return
    raise AssertionError("Unsafe patch accepted: " + label)


def main():
    assert tool.ORIGINAL.is_file(), "Preserved original AutoMind source missing"
    conductor = ROOT / "pop/src/conductor.py"
    source = conductor.read_text(encoding="utf-8")
    prefix = source.split("from automind.agent import Agent", 1)[0]
    assert len(prefix) < len(source)
    space = {"__file__": str(conductor)}
    exec(compile(prefix, str(conductor), "exec"), space)
    upstream = space["UPSTREAM"]
    assert upstream.resolve() == (ROOT / "bridge/computer/vendor/AutoMind").resolve(), upstream
    assert (upstream / "automind/coder.py").is_file()
    print("PASS: conductor resolves preserved original AutoMind package in unified tree")

    with tempfile.TemporaryDirectory(prefix="headless-repair-contract-") as temp:
        base = Path(temp)
        checkout = base / "checkout"
        checkout.mkdir()
        before = "def staged():\n    return 4\n"
        file = checkout / "build.py"
        file.write_text(before, encoding="utf-8")
        expected = hashlib.sha256(file.read_bytes()).hexdigest()
        response = base / "model-response.txt"
        response.write_text("<<<<<<< SEARCH\n    return 4\n=======\n    return 7\n>>>>>>> REPLACE\n")
        out = base / "review"
        receipt = tool.stage(checkout, "build.py", response, out, expected)
        assert receipt["sourceUnchanged"] is True
        assert receipt["syntaxCheck"] == "python-compile"
        assert receipt["ownerApproval"] == "REQUIRED_BEFORE_APPLY"
        assert file.read_text() == before
        staged = (out / "files/build.py").read_text()
        assert staged == "def staged():\n    return 7\n"
        assert "-    return 4" in (out / "proposed.patch").read_text()
        assert json.loads((out / "receipt.json").read_text())["proposedSha256"] == receipt["proposedSha256"]
        print("PASS: original AutoMind patched isolated source, generated diff, retained unmodified checkout")
        expect_rejection(lambda: tool.stage(checkout, "../build.py", response, base / "bad-path", expected), "traversal")
        expect_rejection(lambda: tool.stage(checkout, "build.py", response, base / "stale", "0" * 64), "stale hash")
        expect_rejection(lambda: tool.stage(checkout, "build.py", response, out, expected), "existing stage")
        response.write_text("<<<<<<< SEARCH\n    return 9\n=======\n    return 7\n>>>>>>> REPLACE\n")
        expect_rejection(lambda: tool.stage(checkout, "build.py", response, base / "miss", expected), "nonmatching search")
        response.write_text("<<<<<<< SEARCH\n\n=======\nfoo\n>>>>>>> REPLACE\n")
        expect_rejection(lambda: tool.stage(checkout, "build.py", response, base / "empty", expected), "empty search")
        print("PASS: stale SHA, unsafe paths, duplicate stage and nonmatching patches rejected")
    print("HEADLESS_REPAIR_CONTRACT_OK")


if __name__ == "__main__":
    main()

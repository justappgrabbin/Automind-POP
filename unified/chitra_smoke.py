"""Exercise the real owner-gated Chitra workflow with optional pinned release files."""
import base64
from io import BytesIO
import os
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient
from .chitra_worker import FILES, REVISION


def main():
    fixture = os.environ.get("AUTOMIND_CHITRA_TEST_FILES")
    with TemporaryDirectory() as home:
        root = Path(home)
        os.environ.update(AUTOMIND_HOME=home, COMPUTER_DATA_DIR=home, RESONANCE_DATA_ROOT=home,
                          RESONANCE_DB=str(root / "resonance.db"), RESONANCE_MODEL_AUTO_DOWNLOAD="0")
        from unified.app import app
        from computer.config import get_settings
        url = "/foundry/api"
        owner = {"Authorization": "Bearer " + get_settings().admin_token}
        points = {"tool": "chitra", "action": "infer", "prompt": "a lighthouse on a rocky coast at sunset",
                  "seed": 0, "steps": 20}
        with TestClient(app) as client:
            status = {"tool": "chitra", "action": "catalog"}
            assert client.post(url, json=status).status_code == 401
            assert client.post(url, json=status, headers=owner | {"Origin": "https://other.invalid"}).status_code == 403
            assert client.post(url, json=points, headers=owner).status_code == 422
            assert client.post(url, json=points | {"approved": True, "steps": 51}, headers=owner).status_code == 422
            facts = client.post(url, json=status, headers=owner).json()["result"]
            assert facts["revision"] == REVISION and set(facts["missing"]) == set(FILES)
            if not fixture:
                print("Chitra owner, origin, approval, limits and missing-files checks passed; inference not exercised.")
                return
            assert facts["runtime"]
            weights = root / "foundry/local-chitra"
            for name in FILES:
                p = weights / name
                p.parent.mkdir(exist_ok=True, parents=True)
                # Install a private test copy via hardlink on the same filesystem when available.
                source = Path(fixture) / name
                try:
                    os.link(source, p)
                except OSError:
                    copyfile(source, p)
            assert not client.post(url, json=status, headers=owner).json()["result"]["missing"]
            tokenizer = weights / "tokenizer/tokenizer.json"
            tokenizer.unlink()
            tokenizer.symlink_to(Path(fixture) / "tokenizer/tokenizer.json")
            assert client.post(url, json=status, headers=owner).json()["result"]["missing"] == ["tokenizer/tokenizer.json"]
            tokenizer.unlink()
            source = Path(fixture) / "tokenizer/tokenizer.json"
            tokenizer.write_bytes(b"X" + source.read_bytes()[1:])
            result = client.post(url, json=points | {"approved": True}, headers=owner)
            assert result.status_code == 422 and "integrity check failed" in result.text, result.text
            copyfile(source, tokenizer)
            response = client.post(url, json=points | {"approved": True}, headers=owner)
            assert response.status_code == 200, response.text[:700]
            result = response.json()["result"]
            from PIL import Image
            with Image.open(BytesIO(base64.b64decode(result["png"], validate=True))) as png:
                assert png.size == (256, 256) and png.mode == "RGB"
                assert len(png.getcolors(65536)) > 100
                assert REVISION in png.info["Software"] and png.info["Steps"] == "20"
            print("Chitra: real pinned CPU generation through Foundry, non-flat 256×256 PNG and local image check; integrity tampering and symlink rejected.")


if __name__ == "__main__":
    main()

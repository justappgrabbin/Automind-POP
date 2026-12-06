"""CPU inference for Udgam Labs' pinned Chitra-Tiny-ONNX export, never a network client."""
import base64
import hashlib
import io
import json
from pathlib import Path
import sys

REVISION = "569cfa961e1b503070b6aeae3ccccdd9587360ec"
RELEASE = "udgamlabs/Chitra-Tiny-ONNX"
FILES = {
    "onnx/transformer.onnx": (425094468, "b1537aa98e1fb08c7439deeaf782f99005fe63bd8b4fad35a9ede15c110ccc17"),
    "onnx/text_encoder.onnx": (219558333, "167bca8bd78b4ad78d8ff8ac503ffd0654ceb79968cee6962fb19b006a50e376"),
    "onnx/vae_decoder.onnx": (99180368, "2e851c807cade2e10f0fabd24701be7e8887bdf19860ce62fbeeb3c1fbf07306"),
    "onnx/safety.onnx": (86924762, "678f7b820820aec9b74784b06944de843e6a9dc9332c46e08034e1b2d1f5bd8e"),
    "tokenizer/tokenizer.json": (2424332, "4af3fac0ed2b3b96f45a6b6aaf50d76c43d8b87ba35b21290e7c69b96f1f15c8"),
}


def missing(directory):
    absent = []
    for name, (size, _) in FILES.items():
        path = directory / name
        if (directory.is_symlink() or path.parent.is_symlink() or path.is_symlink()
                or not path.is_file() or path.stat().st_size != size):
            absent.append(name)
    return absent


def generate(directory, request):
    if absent := missing(directory):
        raise ValueError("Missing or mismatched original Chitra files: " + ", ".join(absent))
    for name, (_, expected) in FILES.items():
        with (directory / name).open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != expected:
                raise ValueError("Pinned Chitra integrity check failed: " + name)
    import numpy as np
    import onnxruntime as ort
    from PIL import Image, PngImagePlugin
    from tokenizers import Tokenizer

    ort.disable_telemetry_events()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    opts.inter_op_num_threads = 1
    opts.log_severity_level = 3

    def session(name):
        return ort.InferenceSession(str(directory / "onnx" / (name + ".onnx")),
                                    sess_options=opts, providers=["CPUExecutionProvider"])

    tok = Tokenizer.from_file(str(directory / "tokenizer/tokenizer.json"))
    entries = [tok.encode(text) for text in (request["prompt"], "")]
    ids = np.array([e.ids for e in entries], np.int64)
    mask = np.array([e.attention_mask for e in entries], np.int64)
    encoder = session("text_encoder")
    text = encoder.run(None, {"input_ids": ids, "attention_mask": mask})[0]
    del encoder
    mask = mask.astype(bool)
    # Euler rectified-flow schedule and classifier-free guidance from the upstream ONNX card.
    steps, seed = request["steps"], request["seed"]
    times = np.linspace(1, 0, steps + 1, dtype=np.float32)
    x = np.random.default_rng(seed).standard_normal((1, 4, 32, 32)).astype(np.float32)
    transformer = session("transformer")
    for i in range(steps):
        velocity = transformer.run(None, {"x": np.concatenate([x, x]),
            "t": np.full(2, times[i], np.float32), "txt": text, "txt_mask": mask})[0]
        x += (times[i + 1] - times[i]) * (velocity[1:] + 7.0 * (velocity[:1] - velocity[1:]))
    del transformer
    decoder = session("vae_decoder")
    rgb = decoder.run(None, {"latent": x / 0.18215})[0][0]
    del decoder
    if rgb.shape != (3, 256, 256) or not np.isfinite(rgb).all():
        raise ValueError("Chitra did not produce a valid image.")
    image = Image.fromarray(((rgb.clip(-1, 1) + 1) * 127.5).round().astype(np.uint8).transpose(1, 2, 0))
    pixels = np.asarray(image.resize((224, 224), Image.Resampling.BILINEAR), dtype=np.float32)
    logits = session("safety").run(None, {"pixel_values": (pixels / 127.5 - 1).transpose(2, 0, 1)[None]})[0]
    if logits.shape != (1, 2) or not np.isfinite(logits).all() or logits[0, 1] >= logits[0, 0]:
        raise ValueError("The release's local image check did not clear this output.")
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Software", f"AI-generated with {RELEASE}@{REVISION}")
    metadata.add_text("Seed", str(seed))
    metadata.add_text("Steps", str(steps))
    out = io.BytesIO()
    image.save(out, "PNG", pnginfo=metadata)
    return {"png": base64.b64encode(out.getvalue()).decode("ascii"), "release": RELEASE,
            "revision": REVISION, "seed": seed, "steps": steps, "width": 256, "height": 256}


if __name__ == "__main__":
    directory, input_file = map(Path, sys.argv[1:])
    try:
        print(json.dumps(generate(directory, json.loads(input_file.read_text(encoding="utf-8")))))
    except ImportError:
        sys.exit("Optional local Chitra runtime not installed. No network fallback.")
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))

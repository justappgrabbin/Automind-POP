# AutoMind Foundry: local images

Open **Foundry → Local images**. This runs Udgam Labs' original
[Chitra Tiny ONNX release](https://huggingface.co/udgamlabs/Chitra-Tiny-ONNX/tree/569cfa961e1b503070b6aeae3ccccdd9587360ec)
on CPU. No service key, downloads during inference, or generated code execution.
The app includes the adapter, not the ~833 MB of model files.
It verifies the exact published release files before a run and needs owner approval
for each prompt. Missing files or components are reported, not simulated.

For a future maintainer: the optional Python engine needs ONNX Runtime, tokenizers,
NumPy and Pillow. If these are installed separately, point
`AUTOMIND_CHITRA_PYTHONPATH` at that environment's dependency directory, or
configure the existing Foundry Python runner. Copy the four released ONNX files
and `tokenizer/tokenizer.json` under `foundry/local-chitra` inside the private
Computer data folder, retaining the release's subdirectories. The original
checksums and lengths are in `chitra_worker.py` and the published release.
Do not copy HF cache symlinks as inputs.

The output is a 256×256 PNG with AI-generation metadata. The released local
image classifier runs before the workbench shows the output; it is not a
guarantee of safe or suitable images. Chitra (including Flan-T5 and the
classifier) is Apache-2.0; the released VAE has its separate MIT notice.
See the upstream LICENSE and NOTICE. This does not turn the separate Drishya
Tiny research/noncommercial model into a commercial video generator.

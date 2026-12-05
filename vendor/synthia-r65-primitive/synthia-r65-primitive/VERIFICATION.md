# Synthia r65 — Primitive Release — Verification Note

Release: **r65** (built from v64 `synthia_lean_v64`, which remains untouched)
Date: 2026-11-30

## What was tested

### Node-level checks — 44/44 passing (`node test.mjs`)

- **address.js (4)** — addressOf/parse/format roundtrips, no-skip law in matchDepth, hdType classification.
- **gatebits.js (3)** — King Wen masks ↔ king wen numbers, hexagram glyphs, address bit extraction.
- **klein.js (7)** — XNOR/ATO/analogy, NAND family, all 16 two-input gates by truth-table number, Klein-4 relation labels, fold, invertible-gate identification.
- **net.js (3)** — MLP trains XOR to low MSE at lr 0.1 (gradient clipping added after NaN at lr 0.3), save/load roundtrip, hebbian bounded growth.
- **lora.js (4)** — attach/detach, base W **and** b frozen while attached, detach(keep:true) bakes delta into base, save/load roundtrip.
- **emergent.js (7)** — channel keys normalized ascending, channelsBetween correct-connection rule, dissonance detection, flipLine Hamming-1 bit flips, morphogenesis ledger, nets() connected components, netDistance via Klein-fold essences.
- **statespace.js (3)** — ingest/step, formations, near() cosine retrieval.
- **grammar.js (4)** — tokenize/fromWords/run with trail.
- **memory.js (3)** — save/list/remove with prefix isolation.
- **swarm.js (2)** — seed64 determinism, snapshot roundtrip (addresses/positions/health + ≥90% synapse weights).
- **video.js + slides.js (4)** — planShort determinism, pickPartner with normalized keys, buildDeck via fromWords (operator slides present), renderSlide executes.

### Browser QA — 20/20 passing, zero console errors

Harness: headless Chromium (system binary), phone viewport 390×844, own static server.
Every control was clicked and asserted:

- **World mode** — canvas renders; swarm alive (units, synapses, nets counters updating); morphogenesis log fires; single tap → info; double tap → touch; stats bar live.
- **Slides mode** ("a PowerPoint") — topic input → deck builds with real operator/gate slides; ◀ ▶ wrap around both directions (JS negative-modulo bug found and fixed); swipe works; "Record deck → video" downloads a webm.
- **Video mode** ("a video short generation app") — seed/seconds inputs; Plan builds deterministic scene list with real channel partners (e.g. "gate 1 × 8 Inspiration"); Preview animates; Record downloads a webm.
- **Self mode** — save state → listed → reload page → restore; feed words → state-space bonds counter; Near: → cosine neighbors; Adapter Lab: attach → train → mse + adapter magnitude reported → detach; merge loads best adapter and bakes into base.
- **Intent router** — "slides about x" → deck; "video of x" → studio; "save NAME" / "load NAME"; plain words → ingested to state space.
- Screenshots captured of all four modes.

### Recorded output

- `deck-test.webm` — vp9, 1280×720, 245 KB (verified with ffprobe).
- `short-test.webm` — vp9, 1280×720, 1.2 MB (verified with ffprobe).

## Verified-works ledger (what is REAL, not staged)

| Capability | Status |
|---|---|
| Emergent nets from HD connections (Hebbian, only where channels exist) | Verified — 6–8 nets, biggest ~19 units |
| Morphogenesis (dissonance → line flip → gate change → rewiring) | Verified — ~4 flips / 2000 ticks, log + stats reflect flips |
| Locality (reach 0.16) preventing one giant net | Verified — was 1×64 net before, now distributed |
| Klein tools (16 gates, ATO, analogy, fold) | Verified (node checks) |
| Primitive MLP + backprop | Verified (XOR training) |
| LoRA adapters (frozen base, save/load, merge) | Verified — mechanism real; task is synthetic |
| State-space semantics (no vector DB, cosine near()) | Verified |
| Save states (localStorage) + restore | Verified across page reload |
| Grammar decks + deterministic short plans | Verified |
| Video recording (canvas.captureStream + MediaRecorder, main thread) | Verified in headless Chromium |

## What was NOT verified / known limits

- **Phone hardware** — recording (MediaRecorder codec support), touch gestures, and performance were tested only in headless Chromium at phone viewport. Real-device vp9 support varies; Safari records mp4/mov instead of webm.
- **Adapter Lab is a proof of mechanism, not a learned skill.** The lab trains on a synthetic gate-address→color mapping so you can watch LoRA attach/train/merge work. Synthia does not yet have a real downstream skill trained this way.
- **Short feeds often bond 0 times** — complementarity (channels/chain/sentence) is the real bonding rule, so 5 random words may produce no bonds. This is the rule working as designed, not a bug.
- **Performance at scale** — everything is main-thread by design; large decks or long recordings on a weak phone may stutter. Untested at extreme sizes.
- **No web workers, no network calls, no dependencies** — verified by construction (fetch only loads local channels.json).

## Kept vs cut from v64

**Kept (primitives):** address system, King Wen bits, Klein tools, primitive MLP + backprop, channels (36), state-space semantics, Unified Syntax Field grammar, memory snapshots, emergent-net/morphogenesis engine, deterministic video + slide rendering.

**Cut:** vendored Rust research code, tesseract WASM, MESSY kernel, AutoNovel, faces library, mesh, children/reproduction, trained_swarm model, TinyLlama/Qwen teachers. All v64 files remain untouched in the workspace.

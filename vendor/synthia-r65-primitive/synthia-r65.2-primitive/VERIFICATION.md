# Synthia r65.2 — "use my files" release — Verification Note

Release: **r65.2** (r65 and r65.1 remain intact; built from v64 `synthia_lean_v64`, also untouched)
Date: 2026-12-02

## What this release is

The user's correction: the build should actually USE her files — she has many. This release goes through the
v64 tree and matches the appropriate pieces into the primitive build. Her files ship **verbatim** wherever
they fit; my modules step aside or adapt call sites only.

## Her files now in the build (all verbatim, zero edits)

| Her file (v64 path) | Role in r65.2 |
|---|---|
| `vendor/klein-computer/klein_ato.js` | Sheldon Klein's semantic computer (since r65.1): BV, ATO, Table 8 grammar, trigram scheme, ATONet, BinaryEncoder, SemanticComputer |
| `address.js` | the 13-field address + HD connection laws (replaces my port; the 2 harmony helpers I had added already exist in her `bhantugh_ops.js` as `isHarmonic6`/`isHarmonicBase`) |
| `kingwen.js`, `hexagram.js` | gate-bit tables (replaces my `gatebits.js`) |
| `dimensions.js` | per-dimension orders (KingWen/Fuxi/Mawangdui), `orderFor/maskAt/positionIn/readLines/layers` |
| `expression.js` | sound→color→geometry from one state (her "sound first" order) |
| `lexicon.js` + `lexicon.json` | the chain lexicon — words per dimension, `sentence()`, `sentencesFor()` |
| `fourfold.js` | the dimension circle, part splits (Movement 1+2+3, Evolution 3+3, Being 2+2+2), `wordsIn`, `fourfold()` |
| `bhantugh_ops.js` | opcodes, programs, melodies, voice (NATO), `evaluateSwarmBond`, §19 harmony laws |
| `klein_local.js` | Klein computation INSIDE each unit: instinct (ATO analogy on lines), culture (AUTOLING-shaped rules + DISEMINER links), gossip by contact only |
| `statespace.js` | HER state space (chain-mesh + channel bonds + ATO transport + learned positions). Only additive change: a clearly-marked serialization block appended for save states |
| `living.js`, `relational.js`, `grow.js`, `encoding.js`, `vocabulary.js` (+`vocabulary.json`) | her organism spine (needed by `bhantugh_ops`; also bitsOf/soundOf/shapeOf, NAND-on-bond computation, picture grow, 8-layer encoding) |
| `vendor/boolean-ato.js` | her ATO operator port (Klein 1983), kept at `vendor/boolean-ato.js` for `relational.js`'s import path |
| `vendor/klein-computer/messy.js` | the full MESSY 1976 interpreter (Appelbaum, foreword Klein), zero-dep UMD |
| `vendor/klein-computer/klein-novel-writer.js` | the 1973 AutoNovel generator + compiler-driven simulation language |
| `vendor/klein-computer/murder-mystery.js` | the §7.5 weekend-houseparty murder mystery program |
| `vendor/klein-computer/computer.browser.mjs` → `klein-computer.js` | her composition: MESSY + writer + ATO as one machine |
| `vendor/kmge.js` | her bundled Klein game engine (AutolingGrammar, DiseMinerEngine, CompGramCoder, HistoricalChangeEngine, KleinMeshGameEngine) |
| `vendor/klein-js/diseminer-engine.js` + `.fixed.js` | DISEMINER (1968), original + paper-corrected subclass |
| `vendor/pure-synthia/automata/{automaton.js, tools/tool-14-autoling.js}` + `state-space/{transitions,sounds,colors,constants,addressing,dimensions}.js` | AUTOLING (Klein 1968 UWCS TR #43) canonical tool + its Automaton base |

Total release: ~9,800 lines including all her tools — vs v64's 95,000 lines across 500+ files.

## What was tested

### Node checks — 69/69 passing (`node test.mjs`)

- All 53 r65.1 checks still pass (retargeted to her `kingwen.js`/`bhantugh_ops.js` harmony exports).
- **Her spine (8 new)**: dimensions order round-trip per dimension; readLines; expression sound→color;
  lexicon sentence walking; fourfold circle + splits; bhantugh ops (opcodes/program/voice/bond eval);
  klein_local linesOf/instinct/changeLine/splitFor.
- **Her tool suite (6 new)**:
  - MESSY: compiles and runs a manual-syntax program; the asserted fact `JOHN LOVE MARY` is in the network.
  - AutoNovel: the murder mystery **simulates and narrates 93 paragraphs of real prose** (load 12 ms, run 22 ms).
  - kmge: all four engines exported from her bundle.
  - DISEMINER + Fixed: learns stem links from parsed text; corrected closure API present.
  - AUTOLING: `induceRule` induces `they runN` from 3 examples at confidence 1.0 → status `validated`.
  - KleinComputer: boots a MESSY-valid program, runs, writes; MESSY network carries the fact.

### Browser QA — 32/32 passing, zero console errors

Everything from r65.1 re-verified on the exact shipped files, plus:
- Klein panel "Run the houseparty": the murder mystery compiles, simulates, and narrates in the page —
  first paragraphs rendered from her files (Lady Buxley and all).
- UMD globals (MESSY / KleinNovelWriter / KleinMurderMystery) loaded via script tags; her tool suite
  reachable as `__S.TOOLS` (KMGE, DISEMINER, DISEMINERFixed, AutolingEngine, AutolingAutomaton).
- Screenshot: `shots/05-klein.png` (r65.1) + houseparty output observed in this run's log.

## Findings in her files (kept visible, not silently fixed)

1. **`klein-computer.js` `boot()` passes the full murder-mystery program to `MESSY.compile`, which cannot
   parse it.** The mystery is written in the NovelWriter's simulation dialect (`NA`/`NI` relation types,
   `$DICTIONARY`) — `messy.js` only accepts `NAME g1 g2` relations and has no `$DICTIONARY` command.
   The mystery runs correctly through `NovelWriter.load(PROGRAM).run().paragraphs()` (verified). The
   KleinComputer composition works with a MESSY-valid program (verified). Likely two generations of the
   simulation language in one folder — flagged for her to reconcile.
2. **`klein_local.js` needs a swarm shaped like her living swarm** (`units[].bonds`, `run()`, `predict()`,
   `clusters()`, `events[]`) — it is present, importable, and unit-tested (linesOf/instinct/changeLine/
   gossip/grow/exportCultures), but NOT yet wired into r65.2's Swarm class (different API generation).
   Next integration step.
3. Same status for `living.js`'s full organism loop (grow/relational/dress) — spine files are in and
   import-tested; the r65.2 shell still runs its own slim swarm loop.

## What was NOT verified / known limits

- Phone hardware recording/gestures untested (headless Chromium at 390×844 only).
- Adapter Lab remains a synthetic proof-of-mechanism.
- `living.js`'s `dress()` pulls `vocabulary.json` via fetch at call time — not exercised.
- The `codex3/` generation (primitive-swarm, morphogenesis.js, execution-spine) and `vendor/research-only`
  (ARCADIA), tesseract WASM, faces library, mesh, children/reproduction, trained models: **still cut** —
  they are the overbuilt generations this slimming was about. Nothing stops re-matching them later.

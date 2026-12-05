# Synthia r65.1 — Primitive Release — Verification Note

Release: **r65.1** (correction release on r65; built from v64 `synthia_lean_v64`, which remains untouched)
Date: 2026-11-30

## What changed since r65

r65 shipped Klein primitives re-derived in `klein.js` (a port of v64's slim `kernel/klein4.js`). The user
corrected this: her actual Sheldon Klein tools live in `vendor/klein-computer/klein_ato.js`. r65.1 ships that
engine **verbatim** and wires it in:

- `klein_ato.js` — copied word-for-word from `synthia_lean_v64/vendor/klein-computer/klein_ato.js`
  (BV Boolean vectors on BigInt, ATO with solve/plan/hierarchy, FeatureSpace, Boolean categorial grammar
  with Klein's Table 8, ClassificationScheme with the trigram domain, ATONet, BinaryEncoder,
  iconographic rendering, SemanticComputer kernel — zero deps, main thread).
- **Emergent-net essences are now computed by Klein's engine** (`emergent.js` folds member gate bits with
  BV.xnor — Klein's `*`), and net distance is BV.hamming.
- **New Klein mode** (bottom nav): gate analogy (hexagrams as 6-bit Boolean vectors, D = *C*AB, solved by
  the real ATO), trigram analogy via the ClassificationScheme, and sentence analogy through Klein's
  Table 8 grammar (CKY parse by Boolean cancellation, tree-ATO node-by-node, Table 9 resolution).
  Unknown words are reported honestly against the Table 8 lexicon.
- "klein / analogy / ato / sheldon" routes from the tell box.
- `window.__S.KLEIN` exposes the SemanticComputer instance.

r65 stays intact as shipped; this is an additive correction under a bumped version.

## What was tested

### Node-level checks — 53/53 passing (`node test.mjs`)

All 44 r65 checks still pass, plus 9 new ones for the real engine (`klein_ato` section):

- BV width-checked XNOR/XOR/hamming/flip/split/concat (width mismatch throws).
- Klein's identities from the 2002 paper: `*a*ab = b`, `*b*ab = a`.
- Analogy `D = *C*AB` from the real ATO agrees with the klein.js helper on identical bits.
- Klein's Table 3 group table recomputes from BV (`groupTable(2)` row 01 = `10 11 00 01`).
- Hierarchy (Table 10) and planning-by-analogy: plan ends exactly at the goal vector.
- Trigram scheme: **Heaven : Earth :: Thunder : ? = Wind** (and translate roundtrip).
- Table 8 grammar parses "the small mouse fears the lion" to exactly one S tree.
- FeatureSpace encode/decode/nearest over named features.
- SemanticComputer: SET/STAR/DIST instructions, `->name` memory binding, trace, LOOKUP through the scheme.

### Browser QA — 28/28 passing, zero console errors

Headless Chromium, phone viewport 390×844. All r65 checks still pass, plus:

- Klein mode opens from nav and from the tell box ("klein").
- Gate analogy auto-solves on open and re-solves after editing A/B/C (e.g. gates 34 : 20 :: 10 → gate 15 ䷎).
- Trigram analogy: Heaven : Earth :: Thunder → Wind; re-solves when C changes to Fire → Water.
- Sentence analogy runs Klein's real parser + tree-ATO; unresolved leaves print Klein's own `?[*...]`
  notation rather than inventing words.
- Out-of-lexicon sentences report the Table 8 word list instead of crashing.
- Screenshot: `shots/05-klein.png`.

## Verified-works ledger

Everything from r65's ledger still holds (44 → 53 node checks, world/slides/video/self all re-clicked),
plus: **Sheldon Klein's actual semantic computer is now the engine under the Klein mode and the
emergent-net essences** — not a re-derivation.

## What was NOT verified / known limits (unchanged from r65 unless noted)

- Phone hardware recording, gestures, and performance at scale remain untested (headless Chromium only).
- Adapter Lab remains a synthetic proof-of-mechanism.
- Klein's ATONet / BinaryEncoder / SVG renderers ship in the file but have no UI surface yet —
  present, exported, and importable, not yet exercised by the app or the QA.
- Sentence analogy is bounded by Klein's printed Table 8 lexicon (13 words); leaves the parser cannot
  resolve are shown as Kleinian star-expressions, exactly as his Fig 12 notation prescribes.

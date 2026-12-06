# Synthia Factor Listing — what each part of the swarm IS

Audit of the three uploaded archives, built from the code itself (`inventory.json`, 65 files, plus direct reading of the module headers, README, and HANDOFF v48–v54). Nothing here is inferred from filenames.

**Archives received:**
- `synthia_lean_v64 (3).zip` — the swarm proper (~80 JS modules + data tables + tests)
- `klein-agent-qwen-models.zip` — the Klein agent's Layer 2: neural dialogue (`skilled_agent.py`, `dialogue_experiment.py`, `qwen_voice.py`) with a local web UI. Python/torch — a companion service, not browser code.
- `kinigami-main.zip` — **Kinigami (Kinetic Origami)**: a physically grounded, deterministic, distributed swarm of robotic units ("Kins") written in Zig, with an append-only decision log and preregistered acceptance criteria. This is the *mechanical* swarm — bodies with physics, energy transfer, articulation — not the semantic one.

---

## 1. The four primitives (the thing it was supposed to be)

From `fourfold.js` — the four parts of the address ARE the four dimensions:

| Part | Dimension | Address fields |
|---|---|---|
| WHERE | Movement | planetary, dimension, zodiac |
| WHAT | Evolution | gate, line, color, tone, base |
| WHEN | Being | degree, minute, second |
| WHY | Design | arc (arc-second), house |
| WHO | Space | *emergent — never a part of itself* |

Everything else in the archive is expression, memory, or tooling built on top of these four. This matches Design Grove's full-address layer exactly (r2.7: Dimension → Body → Zodiac → Gate → Line → Color → Tone → Base → DMS → House). **The two systems already speak the same address.**

## 2. The particle qualities (what each unit carries)

From `swarm_model.js` — the trained five-dimension swarm (Badalov math, pure JS, no deps):

- **Four primaries:** Size, Closeness, Reach, Gaps — each fused from one metric + one topological raw feature
- **Perspective** — the fifth, the interplay of the four (pairwise product sum; emergent, like Space)
- **Ten raw local features per unit** (the paper's): mean/min/max/std of neighbor distance, degree, local clustering gap λ, γ, two-hop count, formation flag
- **Bonds by three laws** (`address.js`): CHANNEL (gate partners), CENTER (same center), WHEEL (within arc radius r) — weighted by match-depth

Design Grove's `distributed-behavior.ts` implements a compatible subset (5 structural + 5 distance features, gossip averaging). Synthia's version additionally has the *trained* classifier (`trained_swarm.json`) and the CHANNEL/CENTER/WHEEL bond laws — those are the pieces worth porting.

## 3. Module factor listing, by layer

### Core substrate — the irreducibles
| Module | What it is |
|---|---|
| `address.js` | The exact 13-field address; HD connection laws; no-skip match law; Type rule |
| `fourfold.js` | The 4 primitives; per-dimension reading orders; Boolean 2-bit dimension vectors (Gray code) |
| `encoding.js` | BHANTUGH: Binary, Hex, ASCII, NATO(+IPA), Transliteration, Unicode, Geometry, HTML + SHA-256; reversible |
| `hexagram.js` / `kingwen.js` | 6-bit extraction, trigrams, changing lines, verified King Wen table |
| `expression.js` | Sound → color → geometry from ONE state, sound first; register = 4 fields |
| `lexicon.js` + `vocabulary.js` | The Section-6 sentence engine (23,040 valid sentences); your Black Book gate vocabulary |
| `statespace.js` | Semantic state space — words bond like nucleotides |

### The swarm itself
| Module | What it is |
|---|---|
| `organism.js` | Agents: 5 dims × 2 aspects (function/visual), relations, actions, outcomes, learning, text intake |
| `organism_swarm.js` | The assembled swarm: bonds as 16 Boolean functions, Burgess link types per dimension, shared focal point, primitive-search, file ingestion, self-formation-recognition |
| `swarm_model.js` | The trained recognizer (graph → features → gossip → 5 dims) |
| `resonance_rules.js` | How particles meet, cross, wear, pass on — every rule cites its source |
| `relational.js` | Computation ON the bond, not just attraction |
| `formation.js` / `formation_motion.js` | Reads its own shape from inside; recursive/multiscale formations |
| `dimensions.js` | Each dimension deep: per-dimension I Ching reading orders |
| `gate_engine.js` | What each gate DOES and how the doing is expressed (line modes, trigrams) |

### Memory and learning
| Module | What it is |
|---|---|
| `experience.js` | The swarm remembers what it has been; every formation recorded |
| `placememory.js` | Memory of PLACES and what it BECAME there |
| `faces.js` + `faces_functions.json` | 733 harvested real functions worn as faces, earned per-gate in the sealed chamber |
| `selfknow.js` | Discovers what it can do, by itself |
| `qlearn.js` | Learning from consequences (Q-table, no neural net) |
| `fpgrowth.js` | What keeps showing up together → association rules |

### Language (AUTOLING / Klein)
| Module | What it is |
|---|---|
| `klein_local.js` / `klein_bridge.js` | Klein inside each unit — instinct + culture, rules travel by contact only; observer, not controller |
| `reading.js` | Every unit reads with its own AUTOLING (Klein 1968 informant model) |
| `grammar.js` | Unified Syntax Field — punctuation as operators |
| `computer_world.js` | The full MESSY 1976 interpreter running the swarm; AutoNovel narrates what changed |
| `messy_world.js` (reduced kernel) | The world as a MESSY fact network, ticking on its own clock |
| *klein-agent-qwen-models.zip* | Layer 2: neural dialogue (Qwen) — a Python companion, not wired to the browser swarm |

### Growth, reproduction, worlds
| Module | What it is |
|---|---|
| `morph.js` / `morphogenesis.js` / `morphmatter.js` | Morphing: form from state |
| `become.js` / `grow.js` | Becoming; the picture grows from what has settled |
| `child.js` / `reproduce.js` | "Build another me" — in the live swarm |
| `selfhost.js` | The organism grows ITSELF; its own code folder is the host |
| `unitbuild.js` | Units construct and select their own formations |
| `health.js` | The swarm's PAIN SIGNAL — a condition, not a fixer |
| `needs.js` / `jobs.js` | Tools run only when something needs them |

### Fun extras (the over-build — good, but not the four)
`warp.js` (perspective un-warping), `glb.js` (GLB surface sampling), `research.js` (arXiv/PubMed lookup), `bookshelf.js` (phone PDF reading), `scene.js` (model-free scene parsing), `hosts.js`/`hostworld.js`, `opp.js` (Orientation·Position·Perception), `chamber.js` + `repo_abilities.js` + `sandbox_bridge.js` (sealed-chamber repo adoption), `finish.js`, `maps.js`, `vectors.js`, `mesh.js`, `emergent_net.js`, `lifecycle.js`, `toolbox.js`, `charts.js` (4-chart engine — Design Grove's r2.6/2.7 ephemeris now supersedes it), and the Kinigami Zig repo (mechanical bodies — a future *physical* layer, not needed for the semantic village).

## 4. What morphs into Design Grove as what

| Synthia piece | Becomes in the You-N-I-Verse |
|---|---|
| 13-field address (`address.js`) | Already unified — r2.7 full address |
| Bond laws (CHANNEL / CENTER / WHEEL) | Agent relationships: channels already known; WHEEL arc-proximity adds the "new connection" case |
| `swarm_model.js` (trained recognizer) | Replaces the hand-weighted feature vector in `distributed-behavior.ts` |
| `expression.js` (sound→color→shape) | The particle qualities' visual layer — frontend morphs into the world |
| `faces.js` (733 earned functions) | What agents can actually DO to uploads — abilities, tried in a chamber |
| `placememory.js` / `experience.js` | The village remembers what it became in each place |
| AUTOLING / `reading.js` | Agents speak from field states — the upload digestion's voice |
| `health.js` | The pain signal surfacing in the HUD |
| Kinigami (Zig) | Nothing yet — it's the physical-robotics layer; parked |

## 5. Marked caveats from the code itself (kept visible)

- HANDOFF flags as PROVISIONAL: face "success" = ran-and-answered (not yet the exalted/detriment test); bond operator per leading dimension (all `xnor` placeholder); Evolution/Design reading orders unconfirmed.
- `lexicon.js`: anchors "Orientation" (7, 31) and "Being" (10) aren't words in any chain — author's readings, marked for correction.
- Synthia's test charts were synthetic; Design Grove now supplies the real ephemeris.

# AutoMind — master inventory

Everything that has been given for AutoMind, where it lives, and whether the running app actually
uses it. "Wired" means a screen or route in the running app reaches it and it was tested.
Only verified facts are marked Wired, Partial or Not wired; anything not yet examined says Not checked.

New material goes in `intake/` (see `intake/README.md`) so it is never lost or scattered.

Last updated: 2026-12-07 (branch `integration/automind-unified-os`).

## The running app (what the phone downloads)

| Part | Folder | Where it shows | Status |
|---|---|---|---|
| AutoMind host server | `unified/` | everything runs through it, port 6969 | Wired |
| Phone shell: home, five-button bar, Grove | `unified/os/` | bar on every page, `/os/`, `/os/grove.html` | Wired |
| Resonance Network (main screen) | `resonance2/` | `/` | Wired |
| Self-cultivation (practice engine) | `resonance2/automind/resonance/cultivation.py` | Resonance > Practice | Wired (cycle tested) |
| Daily check-ins, pods | `resonance2/` (from Knowledge app) | Resonance > Daily | Wired |
| MyLife profile, endeavors | `resonance2/sources/mylife-vault` | Resonance > MyLife | Wired |
| Indiverse (Pathways to Purpose) | `resonance2/indiverse/` | Agentic Reality button in the bar (`/indiverse/`), also Resonance menu | Wired (journey tested on phone size) |
| Human Design LLM — Resonance's chart view | `resonance2/sources/human-design-llm` | Resonance > Human Design | Partial: chart, BodyGraph, gate/channel lists are real; reading text is stand-in English, the app's own readings are discarded |
| Human Design LLM — full app | `resonance2/human-design-app/` | `/human-design-app/` (backend `/hd-api`) | Wired; 1,840 of 4,050 numbered entries applied after native chart/reading verification, another 460 returned in the kit but not yet applied; 1,750 entries remain |
| Jyotish (sidereal) | `resonance2/automind/resonance/jyotish.py` | Resonance > Jyotish | Wired, but the builder's own version (see Jyotish Nadi Template below) |
| Bazi Profile | `resonance2/sources/bazi-profile` | Resonance (optional Bazi) | Wired, runs the source's own engine |
| Decision Cabinet | `resonance2/sources/decision-cabinet` | Resonance > Decide | Wired, source's own council |
| Sage Coach | `resonance2/sources/sage-coach` | Resonance > Coach | Wired, source's own skill documents |
| Here Evidence Memory | `resonance2/sources/here-evidence-memory` | evidence checks inside Resonance | Wired, source's own code |
| Stellar Lab (your Consciousness Platform) | `resonance2/sources/Synthia-Computer-Stellar-Lab` | Resonance > Stellar | Partial: only the experiment registry and storage. Not wired: 9 body agents, shadow oracle, field friends, field awareness, daily energy, embodiment engine, genetic matrix calculator, glyph system, consciousness tracker, sentence generator/streaming, wisdom library, its HD calculators (~9,500 lines, Streamlit app) |
| Knowledge app (ResonanceNetwork iOS/React) | `resonance2/sources/resonance-network-knowledge` | Daily, pods | Partial: questionnaire, welcome/walkthrough, home dashboard, profile, theme, forecast data not ported |
| Personal Computer r1.1 | `bridge/` | `/computer/` | Wired |
| Operator r1.2 | `operator/` | `/operator/` | Wired |
| Synthia organism (Node, Docker removed) | `donors/codex2/` | `/synthia/*` | Wired (test suites pass) |
| Dandelion worker | `donors/dandelion/` | Foundry | Wired |
| POP runtime, Life Tools, Foundry, Exchange, Storyboard | `pop/`, `unified/` | `/life-tools/`, `/foundry/`, `/exchange/` | Wired |
| Swarm (living field) | `grove/swarm/` | home screen | Wired; morph-to-interface not built yet |
| Autoassembler, Design Grove, Instruction Foundry, r65 | `grove/` | Grove | Wired |
| Hexcodec | `engine/hexcodec/` | `/grove/hexcodec/` | Served |

## Given, not in the app yet

| Item | Where it is | Status |
|---|---|---|
| Jyotish Nadi Template (joyozhang333-lgtm) | `resonance2/sources/jyotish-nadi-template` | All 50 tracked upstream files verified; native interface wiring not yet verified |
| Coach OS frontend v0.1 (joyozhang333-lgtm) | `resonance2/sources/coach-os-frontend-v0.1` | All 92 tracked upstream files verified; native interface wiring not yet verified |
| bazi-profile, here-evidence-memory, sage-coach latest (joyozhang333-lgtm) | `resonance2/sources/` | Complete upstream trees verified (38, 16, 8 files); previous copies preserved; updated runtime integration still needs verification |
| knowledgegpt 0.0.3b0 | `_not-in-app/sources/` | Not wired (Resonance uses a stand-in document search) |
| SynthAi (C# I Ching / HD / Gene Keys) | Endeavors-resonance repo | Left out on request |
| Agentic Reality | bar button opens Indiverse | Indiverse is its first piece; the rest not built |
| Phone APK (PRoot + Linux) | — | Not built; debug only when it is |

## Kept outside the app (not downloaded to phones)

`_not-in-app/` holds old releases, drafts, duplicate copies and stored sources. Nothing there is
used by the running app; each was checked before moving. See `_not-in-app/README.md`.

## Order of work

1. Human Design LLM: finish English (translation kit), then show its real readings in Resonance.
2. Stellar Lab: run its modules from the source unchanged and give each a screen in Resonance.
3. Knowledge app: port the missing screens.
4. joyozhang333-lgtm apps: all five complete donor trees are present; connect their original functions to the designated AutoMind interfaces, translate Chinese writing faithfully, and verify actual operation. Do not select or remove features.
5. Everything in `intake/`, in the order it arrived.

## Owner integration and localization scope (2026-12-07)

Import each supplied donor in full, as-is, at its designated location. Preserve original text meaning, structure, source functions, and code patterns; translate Chinese human-readable writing into natural English using the supplied numbered mechanism. Do not replace readings with interpretations, selectively omit features, or redesign the donor. Only the owner decides what to remove later. The exact source verification receipt is `resonance2/COMPLETE-DONOR-IMPORT.tsv`. Source import is not proof of runtime integration. The original app's location keys and code patterns must continue to work after localization.

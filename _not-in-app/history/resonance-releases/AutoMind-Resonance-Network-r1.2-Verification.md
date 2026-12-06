# AutoMind Resonance Network r1.2 — Verification

## Completed build

r1.2 adds MyLife Vault and opt-in autonomous self-cultivation to the actual upstream AutoMind extension. The new loop uses resident profile text and verified prior evidence to select a deterministic MyLife layer, prerecord an immutable prediction and playable practice, wait for human observation, record supported/contradicted/inconclusive, and choose the next practice. The original AutoMind search path, local Qwen gateway, resident network, idea intake, experience ledger, four prior source integrations, Linux container files, and r1.0/r1.1 artifacts remain in place.

## Change list

- Embedded `https://github.com/yys5584/mylife-vault.git` at exact commit `39dad64cc42695a3de75ec93253527cd4cb0f2d1` under `sources/mylife-vault/` (26 files including the integration's `SOURCE.json`). Its MIT code license and separate template-framework notice are preserved in `LICENSE`.
- Added owner-specific repository mapping and fixed-commit codeload refresh support. MyLife external access remains deny-by-default; refresh remains consent-gated and cannot modify the bundled original.
- Added `automind/resonance/cultivation.py`: six MyLife-derived practice protocols, exact-text evidence verification, Decision Cabinet/Sage Coach context, MyLife template hashes, deterministic layer/dose selection, duplicate prevention, background review, and a per-resident cycle ledger.
- Added additive SQLite tables for cultivation profiles and autonomous decisions. Existing prediction immutability triggers remain unchanged.
- Added `GET`/`PUT /api/cultivation/{resident_id}` and `POST /api/cultivation/{resident_id}/cycle`. Session completion now reviews the correct resident through the completed prediction's `resident_id`.
- Added the Cultivation desktop/mobile view: resident selector, opt-in control, starting layer, north star, quarter goal, current pattern, risk signal, sounding board, worker status, manual review, current-practice play control, six-layer path, and decision ledger.
- Updated source count, footer, Compose image tag, and documentation to r1.2. Added repeatable cultivation integration tests.

## Existing useful functions retained

- Actual AutoMind `Agent`, `Trajectory`, planner, coder, improver, `MixtureCoder`, interpreter, and inherited adaptive search remain present. `ExperienceAgent` still overrides only Resonance artifact verification.
- Local Qwen install/uninstall/off/on controls and local-first gateway remain. The r1.2 browser pass switched the idea model off and back on; it did not repeat model weight installation or a fresh generation/search benchmark.
- Source-aware idea intake, exact-quote Evidence Memory verification, Decision Cabinet retrieval, Sage Coach skill selection, deterministic chart calculation, and optional Bazi calculation remain.
- Immutable prediction-first experiences still record human choices and calculate supported, contradicted, or inconclusive outcomes. Replaying an experience does not rewrite its prediction.
- All five source notices are readable inside the application/container. External source access is per-source consent, fixed to the registered commit and codeload URL, limited to 50 MB, and stored separately from bundled originals.
- The Docker configuration remains non-root with a read-only root filesystem and `/data` persistence. The named volume continues to hold the database, models, source permissions/refreshes, searches, and Hugging Face cache.

## Setup steps

No additional MyLife service, API key, or model is required. Open **Cultivation**, select a resident, enter profile text, enable **Autonomous follow-through**, and save. The default background interval is 60 seconds; set `RESONANCE_CULTIVATION_INTERVAL` to change it. Self-hosting remains:

```bash
docker compose up --build
```

Docker was unavailable in this verification environment, so that command was not executed here.

## Verification performed

### Source and regression tests

- `python3 -m unittest tests.test_resonance tests.test_cultivation -v` — **6 tests passed**.
  - Original chart/design offset, prediction immutability, outcome calculation, and network detail tests passed.
  - Initial Layer 2/dose 2 creation passed with exact verified IDs for profile current pattern, risk signal, and quarter goal.
  - Re-review while open returned `waiting_for_observation` and created no duplicate.
  - Supported observation created a distinct Layer 3/dose 3 prediction with no outcome attached.
  - Contradicting that second prediction created a distinct Layer 3/dose 2 prediction with no outcome attached.
  - Inconclusive observation repeated layer and dose. Disabled consent created no new prediction. The original prediction hash and supported outcome remained intact.
- `python3 -m compileall -q automind/resonance tests`, `node --check src/main.js`, and `git diff --check` — passed.
- Five-source registry, MyLife MIT license terms, exact commit, and deny-by-default permission — passed.
- Recursive comparison of the bundled MyLife snapshot with the pristine clone, excluding `.git`, integration `SOURCE.json`, and bytecode — no differences.

### API and worker lifecycle

An isolated FastAPI `TestClient` run with a fresh SQLite database verified:

- r1.2 status and resident creation;
- enabled profile creating an unobserved initial prediction;
- worker running after startup;
- explicit background review recording `waiting_for_observation` without duplication;
- three recorded choices producing `supported` through the real completion endpoint;
- synchronous `observed-outcome` review creating Layer 3/dose 3, still unobserved;
- worker thread stopped after application shutdown.

### Real browser click-through

The exact r1.2 application was served on Linux and exercised in Chromium at 1440px and 375px. **21 checks passed with zero console errors, page errors, or failed requests.** Evidence is in `AutoMind-Resonance-r1.2-verification/browser-results.json` and the accompanying screenshots.

The pass covered:

- empty network and resident dialog controls;
- resident calculation and initial prerecorded predictions;
- five source rows and all five in-container license dialogs;
- MyLife consent grant/revoke, with refresh enabled only while consent was granted; **no external refresh was executed**;
- local model off/on restoration and adaptive-search missing-input validation;
- opted-out review creating nothing;
- profile save creating Layer 2/dose 2 with verified evidence;
- manual review preserving the same open prediction;
- three human target choices producing `supported` and automatically opening Layer 3/dose 3;
- three human alternative choices producing `contradicted` and automatically opening Layer 3/dose 2;
- opt-out preservation and re-enable without duplication;
- Experiments filtering and Network inspection;
- mobile Cultivation controls, practice dialog with both choices, close without recording an outcome, and five-source controls;
- no horizontal overflow at 375px.

## Not verified / known limits

- **Docker image build and container execution were not verified:** the `docker` executable is unavailable in this environment. Linux source, API, background worker, and browser runtime checks passed outside Docker.
- **No live external MyLife refresh was executed in r1.2.** Consent UI and revocation were tested; the fixed-commit refresh implementation was not represented as a completed network download.
- **No new tiny-Qwen idea generation or AutoMind adaptive-search run was performed for r1.2.** The earlier r1.1 real local-coder run took 561.22 seconds, visited 1 node, produced 0 valid solutions, and did not create the required `submission/experience.json`. Model readiness does not guarantee a useful search result.
- The cultivation policy is a deterministic heuristic, not a clinically or scientifically validated self-improvement method. Layer/dose changes are policy parameters, not evidence that a person improved.
- Experiences record self-reported choices inside the application. The system cannot observe a resident's life outside those records and does not contact the named sounding board.
- The background worker lifecycle and an explicit review tick were tested; a long-duration multi-resident soak test was not run.
- This remains a local prototype without production authentication or authorization isolation. Birth records and cultivation profile text are sensitive and should not be exposed on a public multi-user deployment without additional security controls.
- Supported/contradicted/inconclusive labels apply only to the recorded choices against the prerecorded rule. They do not validate astrology, Human Design, Bazi, MyLife, self-cultivation efficacy, or any scientific/relationship claim.

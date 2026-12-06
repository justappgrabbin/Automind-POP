# AutoMind Resonance Network r1.1 — Verification

## Completed build

r1.1 adds local-first tiny Qwen inference, Linux self-hosting files, four exact-commit bundled source snapshots, in-container notices, per-source external consent, optional deterministic Bazi calculation, and source-aware idea provenance. This is additive: the actual AutoMind upstream at `1a1ba234ee2bd1e831c6757cd2ec01c2e4ccf52e`, its original agent/search/interpreter paths, and the r1.0 release remain intact.

## Changes

- Added Qwen2.5 0.5B Instruct for ideas and Qwen2.5 Coder 0.5B Instruct for AutoMind search, with optional 1.5B catalog entries.
- Added model install, uninstall, on/off, download-state, error-state, and provider-status controls. OpenAI is no longer required; the original explicitly configured remote path remains available.
- Added compact local idea generation with schema validation. Mechanical repairs are recorded in immutable prediction provenance rather than concealed.
- Routed the original AutoMind planner/coder/improver query functions through the local coder provider without replacing AutoMind's search algorithm.
- Embedded Sage Coach, Here Evidence Memory, Decision Cabinet, and Bazi Profile at their registered exact commits, including license/security/third-party notices.
- Added exact-quote evidence verification, local Cabinet knowledge retrieval, keyword-selected Sage context, and stored source provenance.
- Added deny-by-default per-source external consent. Refresh is fixed-allowlist-only, limited to 50 MB, and stored separately from bundled originals.
- Added optional Bazi chart/signature calculation with explicit gender-engine input, sect selection, and `true_solar_time_correction: false`.
- Added a non-root, read-only-root Linux container definition, Node 20 build stages, persistent `/data`, Compose configuration, health check, and exclusions for weights/databases/dependency copies.
- Added the previously missing source-notices dialog and phone-safe source controls.
- No existing resident, prediction, play, outcome, network, original MLE, or optional remote-model feature was removed.

## Existing useful functions retained

- Birth data still produces a complete locally calculated coordinate record.
- Predictions are stored before play and SQLite triggers reject prediction updates/deletion.
- Experiences record choices and return supported, contradicted, or inconclusive observations against the prerecorded rule.
- The network retains shared-gate details and Jaccard structural overlap.
- The deterministic no-model draft remains explicitly labeled as making no model call.
- AutoMind's original agent, trajectory, planner, coder, improver, mixed coder, interpreter, and search policy remain present.

## Verification performed

### Regression and syntax

- `python3 -m unittest tests.test_resonance -v`: **4/4 passed** after the final engine edit — full chart/design offset, immutable predictions, all three outcome labels, and shared-gate network detail.
- Backend byte-compilation and `node --check src/main.js`: passed.
- Compose YAML parsed successfully; persistent `/data` and read-only root settings were asserted.

### Actual local model execution

- Both default 0.5B models were downloaded and actual local CPU inference was executed.
- A source-aware API idea request returned one playable local-Qwen design. Cabinet IDs and Sage `career` provenance were persisted; evidence verification was true.
- The tiny model omitted valid options/prompts on one run. The validator supplied two distinct options and missing prompts and recorded every repair in `validation_notes`.
- Browser idea submission was clicked through separately: a new prediction appeared, the toast identified Local Qwen, and no browser console error occurred.

### Source integrations and consent

- Bazi Profile's actual Node chart/signature pipeline completed through the application bridge using the runnable Linux dependency layout.
- Here Evidence Memory returned a relevant prior idea and `verified: true`; the quote exactly matched the supplied original.
- Decision Cabinet returned actual knowledge IDs/digest; Sage selected its actual `career` skill document.
- Source refresh API returned **403** before consent.
- A real Sage Coach codeload archive was then fetched after consent: **31,267 bytes**. The embedded license SHA-256 was unchanged, refresh metadata recorded `embedded_original_modified: false`, and revocation restored denial.

### AutoMind adaptive search

- An instrumented original-AutoMind search run completed in **561.22 seconds** using the real local Qwen coder.
- Multiple planner/coder calls completed; individual calls took approximately 34–51 seconds.
- Result: **1 node, 0 valid solutions, best_node null**. The tiny coder did not create the required `submission/experience.json`; code testing failed after retries.
- This verifies real provider execution and the preserved search path. It does **not** verify successful adaptive artifact generation.

### Browser click-through

A full Chromium pass against the real FastAPI backend completed **22 checks with zero console/page/request errors**:

- Cold load, network node inspection, and desktop navigation.
- Idea/coder model on/off state and adaptive-button availability.
- All four source-notices dialogs, close button/Escape behavior, consent-enabled refresh, and consent revocation.
- Resident-dialog close, resident creation with optional Bazi, and four initial predictions.
- A complete five-round experience, supported outcome, and ledger update.
- Mobile navigation, terms, model/source panels, play-dialog close, and no horizontal overflow at 375 px.

A separate browser pass clicked real local-Qwen idea generation successfully. A model-control pass also removed the isolated default coder weights and started a real re-download; that re-download did not finish inside its check window and is not counted as a completed browser reinstall.

Screenshots and machine-readable browser results are in `AutoMind-Resonance-r1.1-verification/`. They contain synthetic QA residents only.

## Not verified / known limits

- **Docker execution:** Docker is not installed in the verification environment. The image build, container startup, health check, volume persistence across container recreation, and read-only-root runtime were not executed. Dockerfile/Compose received static validation only; equivalent application/source tests ran directly on Linux.
- **Adaptive quality:** the 0.5B coder made real calls but produced zero valid solutions. A larger coder or the optional original remote backend may be needed for useful tree-search artifacts; that was not established here.
- **Optional models:** 1.5B downloads and inference were not tested. The browser re-download of the removed 0.5B coder did not complete within the check window, although both default downloads and local inference had previously completed.
- **External refresh coverage:** a real external refresh was completed for Sage Coach. The other three sources use the same fixed-consent path but their external archives were not re-downloaded in this pass.
- **Scientific interpretation:** outcome labels describe only observed choices against prerecorded game rules. They do not validate astrology, Human Design, Bazi, personality claims, relationships, or general scientific efficacy.
- **Deployment security:** this remains a local prototype without production authentication, authorization between residents, encrypted secret management, rate limiting, or multi-user isolation. Birth records are sensitive; do not expose this prototype directly as a public multi-user service.

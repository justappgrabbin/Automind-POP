# AutoMind Resonance Network r1.5 — Verification

## Completed build

r1.5 adds the requested English context and closes model-dependent blank reader areas without replacing any finished supplied application. Human Design and Jyotish now always present complete deterministic English readings; optional local Qwen generates a narrative rewrite from those structured results. Decision Cabinet, all twelve MyLife templates, and all four Sage Coach workflows include English context while original source text remains preserved.

The local model panel now exposes each official Qwen weights/license link beside on-demand installation. Weights are not bundled in the source archive. Existing r1.0–r1.4 releases, source snapshots, databases, resident records, local Qwen/AutoMind paths, evidence memory, pods, daily records, predictions, cultivation capabilities, and UI work remain intact.

Saved preview version: `c1ded68` (`1a2296fd-2562-8a62-8000-000044fc3839`).

## Change list

- Added complete English Human Design readings derived from native type, authority, profile, definition, centers, channels, and coordinate boundaries.
- Added complete English Jyotish readings derived from native sidereal ascendant, Moon/nakshatra/pada/house, current mahadasha, whole-sign domains, and navamsha results.
- Added optional actual local-Qwen narrative rewriting with deterministic fallback on unavailable weights, invalid output, or model failure.
- Added English decision context without altering native Cabinet deliberation, decision maps, evolution paths, persistence, or outcome reviews.
- Added English guides for all twelve MyLife templates and all four optional Coach workflows; complete original text remains accessible unchanged.
- Added official Hugging Face weights/license links for all four local Qwen catalog entries and retained on-demand install, enable, and uninstall controls.
- Added backend and Chromium assertions for the new reader and model-link behavior.
- Updated the active README and added `INTEGRATION-AUDIT-r1.5.md`; the r1.4 audit remains preserved.

## Existing useful functions preserved

- Original AutoMind source, MLE-bench material, model gateway, planner/coder/improver calls, and Resonance-specific verification remain.
- Human Design retains its nine-center BodyGraph, 64 gates, 36 channels, 24 activations, separate coordinate dimensions, relationship comparison, and transits without event prediction.
- Independent Jyotish retains Lahiri sidereal positions, whole-sign houses, nakshatras/padas, navamsha, and Vimshottari periods. Bazi remains separate and optional.
- Native Decision Cabinet, MyLife profiles/endeavors, local quoted knowledge retrieval, optional coaching, daily records, real pods, ideas, evidence, sealed experiments, and non-conformity cultivation remain.
- Additive SQLite migration preserves prior records. Original source snapshots remain read-only and old Lastapp endpoints remain inert source data.

## Setup steps

No weights or external account are required for deterministic charts, complete English readers, knowledge, profiles, decisions, coaching, daily records, pods, or experiments.

For optional local narrative generation, open **Ideas → Local models**, follow the displayed official Qwen link to review weights/license, then choose **Install now**. The default reader weights are `Qwen/Qwen2.5-0.5B-Instruct` (about 1 GB). Downloads require network access, Transformers, and PyTorch. `RESONANCE_MODEL_ROOT` selects the local weights directory. A failed or incomplete download does not blank any reader. Model files are excluded from both release archives.

## Verification executed

### Backend and syntax

Executed on the final r1.5 code:

```text
python3 -m unittest discover -s tests -v
node --check src/main.js
python3 -m compileall -q automind/resonance tests
```

Observed result: **22/22 backend tests passed**, JavaScript syntax passed, and Python compilation passed. Output is preserved in `test-results.txt`.

New coverage proves that both readers return substantial English without weights; Qwen receives the verified structured engine result; model failure returns the complete baseline; all twelve MyLife and four Coach guides are present; and every model status exposes its correct official Qwen URL.

### Clean real-browser gate

A fresh Chromium session used isolated Resonance and Cabinet databases and started without installed model weights. Result: **28/28 checks passed with zero console errors, page errors, or failed requests**.

The pass clicked and observed:

- Empty startup, resident dialog, model/source panels, four official weights links, five license dialogs, and consent grant/revoke.
- Human Design and Jyotish structured English readers and both reader buttons with no blank result.
- Nine centers, all 36 channels, 24 activations, transits, and relationship composites.
- Nine grahas, twelve houses, navamsha, and eighteen Vimshottari periods.
- MyLife profile, English template guide, original-source disclosure, endeavor creation/update, and persistence.
- Native offline council, competing advisors, English decision context, decision map, evolution paths, and outcome review.
- Text/Markdown ingestion, exact quoted retrieval, all four Coach workflows and English guides, and a saved resident session.
- Daily tags/editing, real pod creation/membership/messages, sealed predictions, independent responses, sealed idea experiments, and non-conformity outcomes.
- Two-resident desktop inspection, 768px/1024px workspaces, all eleven phone destinations, and phone practice controls without horizontal page overflow.

Machine-readable results are in `browser-results.json`. Screenshots include `desktop-qwen-on-demand-weights.png`, both reader workspaces, decision/MyLife/Coach context, and phone states.

### Actual local-Qwen generation

A separate Chromium check used the completed official `Qwen/Qwen2.5-0.5B-Instruct` download, loaded the weights locally through Transformers/PyTorch, clicked **Generate English narrative with local Qwen**, and observed the UI provider change to **Local Qwen2.5 0.5B Instruct** with a generated English narrative. There were zero browser errors.

Evidence is preserved in `live-qwen-results.json` and `desktop-live-local-qwen-reading.png`. This was real local inference, not a controlled/mock provider. The model received the deterministic structured result and performed no chart calculation. Its narrative is reflective language, not validated fact; the deterministic structured reader remains canonical when model output is unavailable or rejected.

## Not verified / known limits

- **No fresh adaptive tree search, coder-weight generation, or model benchmark.** Historical results remain historical.
- **No guarantee of tiny-model narrative quality.** Real generation was verified, not the scientific or interpretive correctness of every generated sentence.
- **No Docker, Swift/iOS, or legacy React execution.** Originals are preserved, not claimed compiled or running.
- **No fresh r1.5 Bazi calculation in the clean gate.** The optional engine remains separate from Jyotish.
- **PDF/DOCX readers were not exercised in the clean browser gate.** Markdown was; image-only/scanned PDF recognition is not claimed.
- **Unavailable source snapshots are not integrated.** Human Design, Jyotish Nadi Template, and KnowledgeGPT capabilities are independent local implementations with no fabricated repository provenance.
- **No scientific validation.** Structural calculations and narrow session outcomes do not establish general behavior, development, predictive validity, or scientific efficacy.
- **No production authentication or resident isolation.** Sensitive birth, personal, daily, pod, decision, and coaching data require a proper security boundary before multi-user deployment.
- **No external source refresh or Lastapp calls.** Consent and fixed-allowlist protections remain; bundled originals were not modified.
- **Weights are not embedded in the archives.** They download on demand from the displayed official links; a network failure leaves the complete deterministic application usable.
- **GitHub source-payload restoration is incomplete.** Parts `000`–`029` and `039` were previously verified; `030`–`038` and `040`–`142` remain unverified/missing. Complete restoration requires all 143 remote parts and a matching combined SHA-256; this release does not claim it.

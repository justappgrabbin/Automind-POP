# Resonance Network r1.5 — Additive Integration Audit

Date: 2026-11-30

This addendum preserves the ten-field source audit in `INTEGRATION-AUDIT-r1.4.md` and records only the r1.5 completeness corrections. It does not replace source provenance or convert independent local implementations into claimed repository integrations.

## English readers and local Qwen

1. **Original source and exact version:** the existing independent Human Design and Jyotish engines remain unchanged in provenance. Optional narrative language uses `Qwen/Qwen2.5-0.5B-Instruct`; the official model and license page is exposed in the active model panel.
2. **Original functionality:** deterministic engines calculate structure and cycles; Qwen generates language. Their roles remain separate.
3. **Preserved in source tree:** all r1.4 engine, resident, source, and UI work remains. Original MyLife and Sage Coach source text is served unchanged.
4. **Connected to active application:** `structured_reading()` always creates English context from engine output. `english_reading()` optionally sends that verified structure to local Qwen and falls back to the complete baseline on failure. Decision Cabinet responses include English decision context; all twelve MyLife templates and four Coach workflows include English guides.
5. **Exposed through UI:** Human Design and Jyotish each have a populated reader and a narrative button. Ideas → Local models exposes four official weights links and on-demand install controls. Decision, MyLife, and Coach display their added context inline.
6. **Executes successfully:** 22 backend tests passed. A clean 28-check Chromium pass verified the model links, complete readers, context surfaces, preserved workflows, responsive layouts, and zero browser errors. A separate live Chromium check loaded actual Qwen2.5 0.5B weights and generated an English Human Design narrative with zero browser errors.
7. **Missing functionality:** coder-weight generation and fresh adaptive tree search were not tested. Qwen narrative quality is not deterministic-engine validation and may be imprecise; the structured reader remains the canonical fallback.
8. **Replaced with an alternative:** no native engine was replaced. Deterministic English fills every reader before and without model execution rather than leaving a model-dependent blank surface.
9. **Technical reason:** the tiny local model is appropriate for optional narrative rewriting, not chart calculation, scientific validation, or guaranteed interpretation quality.
10. **Reproducible verification:** run the backend suite and JavaScript syntax check; inspect `browser-results.json`, `live-qwen-results.json`, `desktop-qwen-on-demand-weights.png`, and `desktop-live-local-qwen-reading.png` in the r1.5 verification package.

## Unchanged source boundaries

AutoMind, Sage Coach, Here Evidence Memory, Decision Cabinet, Bazi Profile, MyLife Vault, and the uploaded Swift/React projects retain their r1.4 versions and roles. Human Design, Jyotish Nadi Template, and KnowledgeGPT source snapshots were not supplied; their local capabilities remain independent implementations. No external source refresh, Lastapp call, scientific-validation claim, or complete GitHub source-payload restoration is added by this release.

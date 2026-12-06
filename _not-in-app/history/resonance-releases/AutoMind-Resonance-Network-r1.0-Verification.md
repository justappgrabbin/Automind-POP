# AutoMind Resonance Network r1.0 — Verification

## Completed build

This release adds the Resonance Network and prediction-first experiment layer to the actual `https://github.com/zjunlp/AutoMind.git` source at commit `1a1ba234ee2bd1e831c6757cd2ec01c2e4ccf52e`. It is not a substitute application. The original MLE-bench files and AutoMind execution path remain present.

## Changes added

- Resident registration with name, birth date, local birth time, and birth place.
- Offline populated-place resolution, timezone determination, and Swiss Ephemeris calculations.
- Personality and design coordinate records for twelve planetary points, including zodiac, house, gate, line, color, tone, base, degree/minute/second, gate arc-seconds, and available speed values.
- Immutable, timestamped predictions recorded before experience sessions.
- Playable choice-field experiences with persisted event streams.
- Observed proportions and supported, contradicted, or inconclusive outcomes.
- Open-ended idea intake using AutoMind’s real model backend when configured, plus an explicitly labeled local deterministic draft path without a key.
- `ExperienceAgent`, an additive AutoMind `Agent` subclass that inherits drafting, improvement, debugging, search policy, and step behavior while validating Resonance artifacts instead of MLE submissions.
- Resident network visualization with shared-gate lists and Jaccard overlap.
- Responsive desktop/phone interface, working dialogs, navigation, filters, playable sessions, and results ledger.
- FastAPI server, local SQLite storage, startup script, dependency list, Dockerfile, and unit tests.

## Existing functions preserved

A byte-level comparison checked 1,144 original files. None were missing. The only changed original path was `README.md`, which now documents the combined release; the upstream README is preserved verbatim as `README-AutoMind-original.md`. Original agent, trajectory, planner, coder, interpreter, retriever, MLE-bench, configuration, and script files remain byte-identical.

## Setup requiring user configuration

- Set `OPENAI_API_KEY` and, if needed, `OPENAI_BASE_URL` for live model generation and adaptive tree search.
- `AUTOMIND_RESONANCE_MODEL` selects the model; its default is `gpt-4.1-mini`.
- The default database is `/tmp/automind-resonance.db`. Set `RESONANCE_DB` to a writable persistent location for durable deployment storage.

## Verification performed

- Calculated charts for real test inputs for New York and London. New York resolved to New York City, US, with the expected UTC conversion for the tested date.
- Confirmed 12 personality and 12 design planetary records; gate/line/color/tone/base ranges passed.
- Confirmed the tested personality/design solar separation is 88 degrees to six decimal places.
- Confirmed SQLite rejects prediction modification.
- Executed supported, contradicted, and inconclusive outcome tests; all passed.
- Executed idea generation in local mode and confirmed the UI identifies it as a local deterministic draft.
- Browser-created two residents, generated an idea-derived experience, played five-round sessions, and observed both supported and contradicted results.
- Browser-tested desktop and mobile navigation, resident and play dialogs, resident node inspection, network edge creation, experiment filtering, result-ledger navigation, and brand/home control.
- Confirmed no horizontal overflow at 375 px and no browser console errors during the final regression pass.
- JavaScript syntax check, Python compile check, four unit tests, original-source integrity check, and AutoMind inheritance check passed.

## Not verified / known limits

- No live LLM request was made because no model API key was supplied. Live idea generation and a live adaptive tree-search run are therefore not claimed as tested.
- The `ExperienceAgent` bridge was imported and its inheritance/retained-method behavior checked, but its model-dependent execution was not run.
- The Dockerfile was supplied but not built or executed.
- The resource-intensive original MLE-bench pipeline was not rerun.
- Calculations were internally checked but not compared against an external Human Design chart provider.
- Offline place matching can require a more specific nearby city for ambiguous or absent place names.
- r1.0 provides choice-field experiences, not an unrestricted library of generated games.
- This is a local research prototype without authentication, authorization, multi-user access control, or production-grade sensitive-data management.
- The initial hypotheses are test templates derived from coordinates, not established scientific findings. Network overlap is structural descriptive information, not evidence of interpersonal resonance.

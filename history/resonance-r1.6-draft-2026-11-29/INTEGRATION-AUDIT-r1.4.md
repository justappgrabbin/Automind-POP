# Resonance Network r1.4 — Integration Audit

Date: 2026-11-30

This audit separates **source presence**, **active application connection**, **UI exposure**, and **successful execution**. A bundled file is not evidence that its capability is running. “Verified” below refers to the r1.4 backend suite and the clean Chromium pass recorded in `AutoMind-Resonance-r1.4-verification/browser-results.json` unless a narrower limit is stated.

## 1. AutoMind

1. **Original source and exact version:** `https://github.com/zjunlp/AutoMind.git`, commit `1a1ba234ee2bd1e831c6757cd2ec01c2e4ccf52e`; pristine comparison copy remains outside the release tree.
2. **Original functionality:** agent drafting, improvement, debugging, execution, mixed coding, trajectory search, planning/coding strategies, interpretation, retrieval, MLE-bench assets, and run scripts.
3. **Preserved in source tree:** original package, MLE-bench files, configurations, scripts, license, and `README-AutoMind-original.md` remain; no upstream source snapshot was overwritten.
4. **Connected to active application:** `ExperienceAgent` overrides Resonance artifact verification; original planner/coder/improver calls route through the task-specific model gateway. Resident ideas and prediction/session persistence are additive Resonance services, not upstream AutoMind features.
5. **Exposed through UI:** Ideas includes local-model controls and **Run adaptive tree search**; unavailable coder weights leave the search button disabled with an explanation.
6. **Executes successfully:** r1.4 verified status/model gating and the disabled unavailable-search path in Chromium. Original adaptive tree search was not rerun in r1.4 because no coder model was ready.
7. **Missing functionality:** no fresh r1.4 adaptive-search solution, fresh model benchmark, or claim of live autonomous research.
8. **Replaced with an alternative:** tiny local Qwen is the default model route; explicit OpenAI-compatible configuration remains an override. Resonance adds deterministic offline idea drafts, clearly labeled as no model call.
9. **Technical reason:** local weights were not installed in the verification environment; presenting a disabled control or deterministic draft as completed adaptive search would be false.
10. **Reproducible verification:** `python3 -m unittest discover -s tests -v`; `node --check src/main.js`; browser checks “Model and source panels open…” and “Resident idea creates…”. Historical r1.1 search results remain historical, not r1.4 evidence.

## 2. Sage Coach

1. **Original source and exact version:** `joyozhang333-lgtm/sage-coach`, commit `7b60a7d11360a910fe4647d2b661aa853639dfc3`.
2. **Original functionality:** four specialized workflow documents: career, crisis, spiritual, and startup.
3. **Preserved in source tree:** complete source snapshot and all four `SKILL.md` documents remain under `sources/sage-coach/`.
4. **Connected to active application:** `sage_catalog()` reads complete workflow text without the former 1,200-character truncation; coaching sessions persist in additive SQLite tables. Older idea/cultivation context retrieval remains for compatibility.
5. **Exposed through UI:** Coach provides four workflow tabs, complete source text, resident notes, and saved-session history. Workflows are explicitly optional and non-governing.
6. **Executes successfully:** backend test compares every served workflow byte-for-byte with its source and verifies session persistence; Chromium opened all four and saved a career session.
7. **Missing functionality:** no claim that the source documents themselves are an autonomous coach or that a model conducted a live coaching dialogue.
8. **Replaced with an alternative:** resident-owned working notes are stored instead of fabricating coach responses; earlier keyword-selected context remains only in the older idea/cultivation path.
9. **Technical reason:** the supplied native capability is workflow content, not a standalone conversational runtime; no unexecuted model conversation is presented as real.
10. **Reproducible verification:** `test_complete_optional_coaching_workflows_and_resident_records`; browser check “All four complete optional coaching workflows…”; `desktop-coach-workflow.png`.

## 3. Here Evidence Memory

1. **Original source and exact version:** `joyozhang333-lgtm/here-evidence-memory`, commit `651b39f93cd248c2c603765239cb9bfd5c67aee8`.
2. **Original functionality:** exact-text evidence records and verification/retrieval utilities.
3. **Preserved in source tree:** original source and built runtime remain under `sources/here-evidence-memory/`.
4. **Connected to active application:** prior ideas, daily reflection notes, and MyLife profile statements enter exact-text verification; relevant verified source IDs are attached to cultivation provenance.
5. **Exposed through UI:** Ideas, Daily, and Practice surfaces expose the records and provenance consequences rather than a separate evidence dashboard.
6. **Executes successfully:** backend tests verify daily-note evidence IDs and supported cultivation behavior; Chromium saved a daily note and used the resulting cultivation path.
7. **Missing functionality:** the complete original application/UI is not separately run; evidence verification is not semantic truth validation or KnowledgeGPT-style document ingestion.
8. **Replaced with an alternative:** document ingestion is implemented independently in `resonance/knowledge.py`; it does not impersonate Here Evidence Memory or KnowledgeGPT.
9. **Technical reason:** these systems have different native roles; exact evidence references cannot substitute for file extraction, chunking, and quoted retrieval.
10. **Reproducible verification:** `test_daily_checkin_upsert_and_cultivation_evidence`, cultivation tests, and browser Daily/Practice checks.

## 4. Decision Cabinet

1. **Original source and exact version:** `joyozhang333-lgtm/decision-cabinet`, commit `c2b1451ac7a7fd2498fb50413fd35d92d752126b`.
2. **Original functionality:** advisor catalog, clarifying/fact workflows, council deliberation, synthesis, decision maps, evolution paths, decision persistence/review, chat, web API, and MCP utilities.
3. **Preserved in source tree:** complete native package and knowledge assets remain under `sources/decision-cabinet/`.
4. **Connected to active application:** `DecisionService` directly calls native `deliberate`, `draft_decision_from_council`, `build_decision_map`, and `CabinetStore`; Qwen is adapted through `LLMProvider` for language only. Cabinet data persists beside the Resonance database as `.cabinet.db`.
5. **Exposed through UI:** Decide exposes advisor selection, native council records, five-layer synthesis, options/costs/second-order effects, evolution paths, and outcome review.
6. **Executes successfully:** backend tests execute native workflows with a controlled provider and with explicitly offline behavior; Chromium ran a three-advisor offline council, map, evolution paths, and review with zero browser errors.
7. **Missing functionality:** native one-to-one chat, standalone web API, MCP server, and model-generated live council speeches are not connected or claimed in r1.4.
8. **Replaced with an alternative:** when no language model is ready, native offline placeholders and decision-map skeletons are visibly labeled; they are not described as model-generated deliberation.
9. **Technical reason:** r1.4 integrates the resident decision workflow, not every upstream transport; local Qwen weights were unavailable during the clean run.
10. **Reproducible verification:** `test_native_decision_workflow_with_controlled_language_provider`, `test_offline_decision_workflow_is_explicitly_not_model_generated`, browser Decide checks, and `desktop-decision-deliberation.png`.

## 5. Bazi Profile

1. **Original source and exact version:** `joyozhang333-lgtm/bazi-profile`, commit `0681c16c92488a7da6b5cab9d6dcc5714658a94d`.
2. **Original functionality:** deterministic Bazi calculation with explicit gender and Zi-hour sect inputs.
3. **Preserved in source tree:** original engine and dependencies remain under `sources/bazi-profile/`.
4. **Connected to active application:** optional resident creation and `/api/residents/{id}/bazi` call the bundled engine only with explicit inputs; true-solar-time correction is not applied.
5. **Exposed through UI:** the resident dialog retains optional Bazi inputs, defaulting to **Do not calculate Bazi**. Bazi is not presented as Jyotish.
6. **Executes successfully:** r1.4 browser creation used the default no-Bazi path. No fresh r1.4 Bazi calculation was included in the clean gate.
7. **Missing functionality:** no inference from names, no true-solar-time claim, and no use as a substitute for Vedic calculation.
8. **Replaced with an alternative:** independent sidereal Jyotish now occupies the Jyotish workspace; Bazi remains a separate optional engine.
9. **Technical reason:** these are different computational traditions and outputs; substitution was architecturally incorrect.
10. **Reproducible verification:** source/API presence is reproducible, but r1.4 Bazi execution remains explicitly unverified in this release note; earlier release evidence is not relabeled.

## 6. MyLife Vault

1. **Original source and exact version:** `https://github.com/yys5584/mylife-vault.git`, commit `39dad64cc42695a3de75ec93253527cd4cb0f2d1`.
2. **Original functionality:** Life OS, roadmap and related personal templates, plus Saju/zodiac scripts and tests.
3. **Preserved in source tree:** complete templates, scripts, license, and separate template-framework notice remain under `sources/mylife-vault/`.
4. **Connected to active application:** complete optional templates are served; personal profiles, endeavors, and coaching records use additive SQLite tables. Cultivation reads the relevant Life OS section and records source hashes/provenance.
5. **Exposed through UI:** MyLife covers philosophy, aspirations, skills, needs, availability, career, burnout, relationships, investment principles, quarter goals, roadmap, endeavors, and native templates. Practice remains a separate opt-in surface.
6. **Executes successfully:** backend tests verify profile/endeavor persistence and corrected cultivation policy; Chromium saved all profile fields, created/updated an endeavor, opened templates, and completed a sealed practice.
7. **Missing functionality:** MyLife’s standalone Saju/zodiac scripts are not the active personal-profile engine and were not rerun in r1.4; the supplied vault is not treated as a universal six-layer government for residents.
8. **Replaced with an alternative:** broader resident-owned records replace the former narrowing to six cultivation layers; supported outcomes no longer advance a person and contradictions no longer reduce dose/layer.
9. **Technical reason:** the resident’s own direction is authoritative; a narrow three-response session cannot establish developmental progress or a general behavioral relationship.
10. **Reproducible verification:** `test_personal_profile_and_endeavors_persist`, both cultivation tests, browser MyLife/Practice checks, and `desktop-mylife-endeavors.png` / `desktop-sealed-prediction.png`.

## 7. Supplied Resonance Network / `Knowledge.zip`

1. **Original source and exact version:** user-supplied `/mnt/agents/upload/Knowledge.zip`, SHA-256 `871e7eaadeed57cb181c3ae71ed27cdd2ff511454b8bde27762cfab7fa9d8701`.
2. **Original functionality:** Swift/iOS and React birth-data, daily check-in, dashboard, log, pod, profile, questionnaire, walkthrough, splash, and welcome screens; models for state, challenge, dream, skills, needs, availability, gates, forecasts, logs, pods, members, and messages.
3. **Preserved in source tree:** pristine originals remain under `sources/resonance-network-knowledge/Knowledge/` with `SOURCE.json`; the separate pristine extraction is retained outside the release.
4. **Connected to active application:** native local daily records, pod creation/membership/messages, resident profile fields, and birth-data workflow inform the additive implementation. Old Lastapp endpoints and app identifiers remain text only.
5. **Exposed through UI:** Network, Human Design, MyLife, Daily, and pod interfaces expose the connected behavior; original Swift/React screens are not embedded or misrepresented as running.
6. **Executes successfully:** backend tests verify check-in upsert and real pod permissions/messages; Chromium tested all 15 tags, check-in editing, pod creation, joining, and two real resident messages.
7. **Missing functionality:** Swift/iOS compilation, legacy React execution, original questionnaire/forecast engines, and old hosted services are not active.
8. **Replaced with an alternative:** local SQLite behavior replaces hosted persistence; hardcoded demo pod members/messages/forecasts/shared metrics were not imported as observations.
9. **Technical reason:** no mobile build verification was available; legacy external services are forbidden, and demo content cannot become real resident evidence.
10. **Reproducible verification:** `test_daily_checkin_upsert_and_cultivation_evidence`, `test_real_local_pods_members_and_messages_without_demo_data`, browser Daily/pod checks, and `desktop-daily-and-pod.png`.

## 8. Human Design source requested in the architectural review

1. **Original source and exact version:** no Human Design LLM source snapshot or exact commit was present in the upload or existing source tree.
2. **Original functionality:** unavailable for a truthful source-level inventory.
3. **Preserved in source tree:** nothing was invented or labeled as that missing repository.
4. **Connected to active application:** new independent `resonance/human_design.py` derives activations, all 36 channels, nine centers, definition components, type, authority, profile, incarnation-cross coordinates, relationships, and timed overlays from the existing Swiss Ephemeris chart.
5. **Exposed through UI:** Human Design includes the BodyGraph, distinct coordinate columns, structural summaries, relationship comparison, and transits.
6. **Executes successfully:** backend tests cover structure, BodyGraph, relationships, and transits; Chromium rendered nine centers, 36 channels, 24 activations, a relationship composite, and a timed overlay.
7. **Missing functionality:** unavailable repository-specific interpretation, research, or other native features cannot be claimed; r1.4 does not present structural calculation as scientific behavioral validation.
8. **Replaced with an alternative:** an independent deterministic implementation is explicitly named as such, not as an integration of the absent source.
9. **Technical reason:** source availability could not be established; reproducible local computation is preferable to fabricated provenance.
10. **Reproducible verification:** `test_human_design_structure_bodygraph_relationship_and_transit`, browser Human Design checks, and the two Human Design screenshots.

## 9. Jyotish Nadi Template source requested in the architectural review

1. **Original source and exact version:** no Jyotish Nadi Template source snapshot or exact version was present.
2. **Original functionality:** unavailable for a truthful source-level inventory.
3. **Preserved in source tree:** no absent source was fabricated.
4. **Connected to active application:** new independent `resonance/jyotish.py` uses Swiss Ephemeris sidereal calculations with Lahiri ayanamsha, whole-sign houses, nakshatras/padas, navamsha, retrogression, and Vimshottari periods.
5. **Exposed through UI:** Jyotish shows ascendant, nine grahas, houses/life domains, navamsha, current mahadasha, and eighteen periods, with an explicit Bazi boundary.
6. **Executes successfully:** backend tests verify independent sidereal output and cross-system comparison; Chromium rendered all nine positions, twelve houses, and eighteen periods.
7. **Missing functionality:** unavailable Nadi-specific source methods, interpretations, and repository-native features are not claimed.
8. **Replaced with an alternative:** independent deterministic Jyotish computation replaces the incorrect Bazi substitution, without claiming the missing template’s provenance.
9. **Technical reason:** the requested source was unavailable, and Vedic calculation required a distinct implementation.
10. **Reproducible verification:** `test_jyotish_is_independent_sidereal_calculation`, browser Jyotish check, and `desktop-jyotish.png`.

## 10. KnowledgeGPT source requested in the architectural review

1. **Original source and exact version:** no KnowledgeGPT source snapshot or exact version was present.
2. **Original functionality:** unavailable for a truthful source-level inventory.
3. **Preserved in source tree:** no absent repository is represented as bundled.
4. **Connected to active application:** new independent `resonance/knowledge.py` provides local extraction, SHA-256 provenance, deterministic chunking, keywords, extractive summaries, lexical ranking, exact-phrase boosts, and verbatim quotes. Implemented readers cover UTF-8 text/Markdown/CSV/JSON/HTML and optional PDF/DOCX extraction.
5. **Exposed through UI:** Library supports text ingestion, file upload, document/extraction display, and quoted retrieval.
6. **Executes successfully:** backend and Chromium verified Markdown text/file ingestion and exact quoted retrieval. PDF and DOCX readers are implemented but were not exercised in the clean r1.4 gate; scanned/image-only PDF recognition is not claimed.
7. **Missing functionality:** unavailable KnowledgeGPT repository-native pipelines, embeddings, generative answers, and open-ended research are not claimed.
8. **Replaced with an alternative:** an independent local deterministic retrieval service is used and explicitly does not claim generative answering.
9. **Technical reason:** the requested source was unavailable; exact source quotes and transparent retrieval are preferable to simulated integration.
10. **Reproducible verification:** `test_knowledge_ingestion_and_exact_quote_retrieval`, browser Library check, and `desktop-knowledge-ingestion.png` / `mobile-library.png`.

## Research-policy verification boundary

- Chart creation now returns zero automatic behavioral predictions; no gate+line+color+tone+base parity generator remains.
- Gate, line, color, tone, and base remain separate columns and are never added or interchanged to generate a prediction.
- Open prediction statement, target, and expected value are sealed across list, idea, and cultivation API responses; completed sessions reveal the original record.
- Cultivation alternatives are neutral task/modality choices, not “aligned action” versus “approval seeking.”
- Supported, contradicted, and inconclusive apply only to the recorded session. Two of three responses cannot establish a general behavioral relationship or developmental progress.
- Contradiction changes the next system expectation; it does not reduce the resident. Support does not advance layer or dose.
- Immutable historical prediction rows and additive SQLite migrations remain intact.

## Release-wide limits

This remains a local prototype without production authentication or authorization isolation between residents. Birth records, personal profiles, daily logs, pod messages, decision backgrounds, and coaching notes are sensitive. No scientific validation, live local-Qwen generation in the clean browser run, fresh adaptive search, Docker build, iOS build, legacy React execution, external source refresh, or Lastapp call is claimed.

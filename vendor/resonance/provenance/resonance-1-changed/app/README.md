# AutoMind × Resonance Network — r1.6

Linux-native, local-first experiential resident network built on the actual AutoMind repository. The active application is a vanilla JavaScript frontend served by FastAPI; resident records, daily check-ins, pods, messages, ideas, immutable experiments, cultivation cycles, personal endeavors, knowledge documents, and coaching sessions persist additively in SQLite. Original Swift and React sources remain intact and are not represented as compiled or running.

## Run

```bash
cd app
python3 -m pytest -q tests
node --check src/main.js
python3 -m uvicorn automind.resonance.api:app --host 127.0.0.1 --port 8000
```

Open `http://localhost:8000`. Install the declared dependencies with `pip install -r requirements.txt -r resonance-requirements.txt`; document ingestion declares and tests pypdf and python-docx rather than treating them as optional silent omissions. `RESONANCE_DB` selects the resident database; the Decision Cabinet store uses the same path with `.cabinet.db` appended.

`RESONANCE_MODEL_ROOT` selects the local Qwen weights directory. Model weights are not bundled in the source archive; **Ideas → Local models → Install now** downloads them on demand from the official Hugging Face link shown beside each model. Transformers and PyTorch are required for local generation. The complete deterministic English readers do not require model weights.

The original `docker-compose.yml` is retained for upstream source parity. It was not executed in r1.6 and the Compose context issue documented in earlier releases is not claimed fixed.

## Native resident workflows

### Network

Residents begin with local birth and profile records. The network provides access to the actual connected workspaces rather than treating source availability as integration. When the designated local ideas model is ready, resident creation attempts one narrow automatic research prediction; the response reports the actual generation condition. If the model is off, unavailable, or returns invalid output, no prediction or substitute draft is manufactured.

### Human Design

The BodyGraph contains nine centers, 64 gate positions, and all 36 channels. Activation rows retain separate personality/design, gate, line, color, tone, base, longitude, and sign columns. Derived structure includes type, authority, profile, incarnation-cross coordinates, defined centers/channels, and definition components.

Relationship comparison includes shared gates, same-gate activations, electromagnetic channels, channels completed by the pair, composite channels, and combined defined centers. Network edges also expose lexical skill/endeavor collaboration prompts for resident review. None of these structures is a compatibility score or suitability judgment. Transit overlays use a stated timestamp and do not create event predictions.

Every calculated chart immediately includes a complete English structural reader covering type, authority, profile, definition, centers, channels, coordinate boundaries, and experimental interpretation limits. The optional local-Qwen button rewrites that verified structured result in narrative English; model failure falls back to the complete reader and never leaves a blank area.

This is an independent deterministic implementation using the existing Swiss Ephemeris tropical chart path. No requested Human Design repository snapshot was available, so repository-native interpretation is not claimed.

### Stellar Proximology and Proportion of Perspective

Every activation preserves the canonical address `Dimension → Planet → Zodiac → Gate → Line → Color → Tone → Base → Degree → Minute → Second → Arc-sec → House`. Movement, Evolution, Being, and Design are linked primary perspectives over shared coordinates; Space arises from their interaction rather than acting as a separate information owner. The 69,120 subdivisions describe only the Base-level wheel implementation, not the full state space.

### Stellar Lab

The uploaded `Synthia-Computer-Stellar-Lab.zip` is preserved intact and connected through a native registry/storage adapter. Residents can register experiments, attach independent observations, and record findings with the explicit evidence states Predicted, Observed, Replicated, Generalized, and Established. The seven-system ecosystem registry is visible without implying that every registered external system is executing. Runtime data is redirected through `RESONANCE_STELLAR_ROOT` (default `/tmp/automind-stellar-lab`); the uploaded database is not imported as new resident evidence. The original Streamlit application, Docker configuration, and public-site builder were not executed.

### Apps, games, functionality, and Settings

Each resident has an extension library for working HTTP/HTTPS app or game URLs, functionality registrations, and native assessed activities. Registration stores metadata and a launcher only—it does not generate a finished app or game and does not execute arbitrary backend code. Non-built-in extensions can be switched off without deleting their records.

Settings provides a phone-first on/off switch, an enabled-extension selector, and a local-time daily assessment setting. While the app is open, the browser checks its own local date and time every 60 seconds and on demand. A resident response is stored once per resident, extension, and local date; manual assessments are also available. Existing responses remain intact when a schedule or extension is switched off. No push notification, closed-app alarm, or background execution is claimed.

### MyLife practical assistance

The assistance endpoint and panel combine actual resident goals, skills, availability, endeavors, exact knowledge retrieval, Evidence Memory provenance, and an AutoMind planning brief. Cultivation separately proposes practical next actions toward resident-selected objectives. These are reviewable planning aids—not observations, predictions, source quotations, compulsory instructions, or automatically completed practices.

### Jyotish

Independent sidereal calculation uses Swiss Ephemeris with Lahiri ayanamsha. It exposes nine grahas, sidereal ascendant, whole-sign houses/life domains, nakshatras/padas, retrogression, navamsha, Vimshottari mahadashas, current period, and a cross-system calculation comparison. A complete English reader explains the calculated positions, current period, houses, navamsha, and non-predictive boundaries; optional local Qwen supplies narrative language only. Bazi remains a separate optional engine and is not a Jyotish substitute. No unavailable Nadi Template provenance is claimed.

### MyLife and resident endeavors

Profiles cover philosophy, aspirations, skills offered, help needed, availability, career, burnout, relationships, investment principles, quarter goals, and roadmap. Endeavors have their own status, next action, and progress records. All twelve MyLife Vault templates include an English usage guide while the complete original source text remains unchanged and accessible.

Dirty-form protection prevents an asynchronous refresh from erasing text while a resident is typing. Changing residents deliberately loads that resident’s own record.

### Decide

The actual bundled Decision Cabinet `deliberate`, `draft_decision_from_council`, `build_decision_map`, and `CabinetStore` functions run in the active application. The workspace exposes advisor selection, council records, native synthesis, options/costs/second-order effects, evolution paths, and outcome reviews. Decisions persist in the native Cabinet store.

Qwen is a language-only provider here: it can generate advisor language and synthesis but cannot replace Cabinet calculations or deterministic engines. Every deliberation includes complete English context for reading the council, options, consequences, scenarios, and later review. Without a ready model, the UI labels the run as native offline workflow and identifies model-dependent speeches/synthesis as ungenerated.

### Library

The independent local knowledge service ingests pasted text and UTF-8 TXT, Markdown, CSV, JSON, HTML, PDF, and DOCX content. It stores original-byte hashes, deterministic chunks, keywords, extractive summaries, and verbatim source quotes. Retrieval is lexical with exact-phrase boosts, not a generative answer engine or a claim of unavailable KnowledgeGPT integration. All seven formats passed backend extraction/ingestion tests in r1.6; the browser gate separately uploaded a real DOCX and retrieved an exact quote. Image-only/scanned PDF recognition is not claimed.

### Coach

All four complete Sage Coach workflows—career, crisis, spiritual, and startup—are optional. Each includes an English context guide and the unchanged complete source. Residents can add notes and save their own session records. No workflow is a universal governing rule, and no model-generated coaching dialogue is fabricated when no model ran.

### Ideas

- Real local Qwen weight download, deletion, status, loading, and generation through Transformers/PyTorch; no hosted inference key is required.
- Default `Qwen/Qwen2.5-0.5B-Instruct` for language, `Qwen/Qwen2.5-Coder-0.5B-Instruct` for code, and optional 1.5B variants; each has an official weights/license link and an on-demand install control.
- Real adaptive tree-search control, disabled until the configured coder model is ready.
- Resonance artifact verification through `ExperienceAgent.verify_solution`.
- Automatic and resident-idea prediction generation use strict local-Qwen JSON validation. The former SHA-256/hash/parity draft path is removed; there is no artificial fallback, schema repair, or implicit remote inference. Actual model failures are returned to the interface.
- Each prediction retains all thirteen canonical Stellar Proximology address fields and the five linked Proportion of Perspective views in its generation context.
- Open prediction details remain sealed in every response until the session is complete.

### Daily and pods

All 15 daily tags persist locally; the same resident/date check-in updates instead of duplicating. Pods are created by residents, have membership/permissions, and store actual messages. Original hardcoded demo pod members, messages, forecasts, and shared metrics were not imported as observations.

### Practice and Experiments

Original prediction records remain immutable. Open predictions are sealed until the resident has independently completed the experiment. Responses may be supported, contradicted, or inconclusive **within that recorded session only**.

Supporting an expectation does not advance a person through conformity. Contradiction revises the system’s next expectation rather than reducing the resident. Layer and dose are not changed by either outcome. Two of three responses cannot establish a general behavioral relationship or developmental progress. Alternatives are neutral task/modality choices, not “value-aligned action” versus “approval seeking.”

The system learns from the individual; it does not train the individual to satisfy system expectations.

## Source and integration inventory

| Source | Exact version | Active role and boundary |
|---|---|---|
| AutoMind | `1a1ba234ee2bd1e831c6757cd2ec01c2e4ccf52e` | Original agent/search source preserved; Resonance verification connected; fresh adaptive-search result and limits recorded in r1.6 verification |
| Sage Coach | `7b60a7d11360a910fe4647d2b661aa853639dfc3` | Four complete optional workflows plus resident sessions |
| Here Evidence Memory | `651b39f93cd248c2c603765239cb9bfd5c67aee8` | Exact evidence verification for ideas, daily notes, profiles, and cultivation provenance |
| Decision Cabinet | `c2b1451ac7a7fd2498fb50413fd35d92d752126b` | Native council, decision map, evolution paths, store, and reviews |
| Bazi Profile | `0681c16c92488a7da6b5cab9d6dcc5714658a94d` | Optional separate deterministic engine; no true-solar-time claim; not Jyotish |
| MyLife Vault | `39dad64cc42695a3de75ec93253527cd4cb0f2d1` | Full templates, personal profile/endeavor data, optional cultivation context |
| `Knowledge.zip` | SHA-256 `871e7eaadeed57cb181c3ae71ed27cdd2ff511454b8bde27762cfab7fa9d8701` | Original Swift/React preserved; local daily/pod/profile behavior connected; legacy apps not executed |
| `Synthia-Computer-Stellar-Lab.zip` | SHA-256 `c183f4a50b1088470876eb50b0e574142ee8e2c4715398fbafa8944512d48f0f` | Native experiment, observation, finding, evidence-state, and seven-system registry functions; original Streamlit/Docker/public-site surfaces not executed |

Pristine source copies are under `sources/`. See `INTEGRATION-AUDIT-r1.4.md` for the original audit fields, `INTEGRATION-AUDIT-r1.5.md` for the English-reader/model changes, and `INTEGRATION-AUDIT-r1.6.md` for strict generation, canonical addresses, practical assistance, social structure, evidence, and execution boundaries. Unavailable Human Design, Jyotish Nadi Template, and KnowledgeGPT snapshots remain explicitly unintegrated; independent replacements carry no fabricated repository provenance.

## Qwen and AutoMind configuration

No setup is required for deterministic charts, English readers, knowledge, profiles, decisions, coaching, daily records, pods, or sealed experiments. For optional local narrative generation, open **Ideas → Local models**, use the official weights link to review the model and license, then select **Install now**. The application downloads only the required model files into `RESONANCE_MODEL_ROOT` (default `/tmp/automind-resonance-models`). A failed or unfinished download does not blank any reader.

The default language weights are published at <https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct>. The default coder weights are at <https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct>. Weights are deliberately excluded from source and verification archives. Explicit `OPENAI_*` variables remain AutoMind's optional remote-backend override; they are not needed for local Qwen.

The clean r1.5 browser gate started without installed weights and verified complete deterministic readers and offline Cabinet behavior. A separate live Chromium check then loaded the actual downloaded Qwen2.5 0.5B weights and generated an English Human Design narrative. That live check did not test coder weights or adaptive tree search.

## Additional API surfaces

- `GET /api/models` and `POST /api/models` for official-link status and on-demand install/enable/uninstall
- `POST /api/models/{model_id}/exercise` for real exact-checkpoint local inference with returned output and timing
- `GET /api/development-resources` for the seven additional read-only source inventories and their explicit non-integration status
- `GET /api/assistance/{resident_id}` for MyLife, knowledge, Evidence Memory, cultivation, and AutoMind practical context
- `POST /api/readings/{resident_id}` with `{"focus":"human-design"}` or `{"focus":"jyotish"}`
- `GET /api/charts/{resident_id}/human-design`
- `GET /api/charts/{resident_id}/human-design/bodygraph`
- `POST /api/charts/{resident_id}/human-design/relationship`
- `GET /api/charts/{resident_id}/human-design/transit?local_datetime=...`
- `GET /api/charts/{resident_id}/jyotish`
- `GET /api/charts/{resident_id}/comparison`
- `GET /api/decision-cabinet/catalog`
- `POST /api/decision-cabinet/deliberate`
- `GET /api/decision-cabinet/decisions`
- `POST /api/decision-cabinet/decisions/{decision_id}/review`
- `GET /api/knowledge/{resident_id}`
- `POST /api/knowledge/{resident_id}/text`
- `POST /api/knowledge/{resident_id}/upload`
- `POST /api/knowledge/{resident_id}/search`
- `GET /api/coach/workflows`
- `GET /api/coach/{resident_id}/sessions`
- `POST /api/coach/{resident_id}/sessions`
- `GET/PUT /api/mylife/{resident_id}/profile`
- `GET/POST /api/mylife/{resident_id}/endeavors`
- `PATCH /api/mylife/{resident_id}/endeavors/{endeavor_id}`
- `GET /api/stellar/status`, `POST /api/stellar/experiments`, `POST /api/stellar/experiments/{experiment_id}/observations`, and `POST /api/stellar/findings`
- `GET/PUT /api/settings/{resident_id}`
- `GET/POST /api/extensions/{resident_id}` and `PATCH /api/extensions/{resident_id}/{extension_id}`
- `POST /api/assessments/{resident_id}/due`, `GET/POST /api/assessments/{resident_id}`

Earlier resident, model, idea, daily, pod, experiment, cultivation, evidence, Bazi, and source-consent endpoints remain. Existing databases are migrated additively; no upgrade deletes residents, logs, messages, evidence, or historical predictions.

## Verification

The final r1.6 application suite passes 30 backend tests. The final real Chromium gate passes 72 assertions with zero console errors: chart structure and relationships, MyLife assistance, real DOCX ingestion and exact-quote retrieval, cultivation, honest unavailable-model behavior, native Stellar experiment → observation → finding storage, all four extension kinds, safe launcher metadata, extension off/on, selected-game due assessment, one response per app/date, manual activity assessment, schedule off with history preserved, all fourteen phone destinations, and no horizontal page overflow at 390px. Desktop and phone screenshots are in `verification/`.

Real exact-checkpoint inference evidence is retained separately for the two 0.5B models. The four-checkpoint exercise set, live sealed model-generated prediction workflow, and fresh adaptive tree search are reported only to the extent actually completed in `AutoMind-Resonance-r1.6-Verification.md`. Not verified by the deterministic/browser gates: Docker, Swift/iOS, legacy React execution, scientific validation, external source refresh, old Lastapp services, push notifications, closed-app alarms, or production authentication.

## Consent and privacy boundaries

Birth records, profiles, daily logs, pod messages, decision backgrounds, and coaching notes are sensitive. This remains a local prototype, not a production authenticated multi-user service.

External source refresh remains consent-gated, fixed-allowlist-only, and never silently overwrites bundled originals. Historical evidence and third-party content are untrusted data, not elevated instructions. No credentials belong in source or evidence archives.

The autonomous cultivation service may evaluate only stored real responses; it cannot fabricate human observations or mark its own practices complete. Original Lastapp endpoints and app identifiers are inert source text only and were never called.

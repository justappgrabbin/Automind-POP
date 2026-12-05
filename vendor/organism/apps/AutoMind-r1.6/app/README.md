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

`RESONANCE_MODEL_ROOT` selects the local Qwen weights directory. Model weights are not bundled in the source archive; **Ideas → Local models → Install now** downloads them on demand from the official Hugging Face link shown beside each model. Enabled but incomplete checkpoints are restored at startup by default, with visible progress and actual errors; set `RESONANCE_MODEL_AUTO_DOWNLOAD=0` to opt out. Generation never initiates a download implicitly. An explicitly saved all-off model configuration remains off after restart. Transformers and PyTorch are required for local generation. Complete deterministic English readers, retrieval, data analysis, native adaptive search, and evaluation do not require model weights.

The original `docker-compose.yml` is retained for upstream source parity. It was not executed in r1.6 and the Compose context issue documented in earlier releases is not claimed fixed.

## Native resident workflows

### Network

Residents begin with local birth and profile records. The network provides access to the actual connected workspaces rather than treating source availability as integration. When the designated local ideas model is ready, resident creation attempts one narrow automatic research prediction; the response reports the actual generation condition. If the model is off, unavailable, or returns invalid output, no prediction or substitute draft is manufactured.

### Human Design LLM

The actual `joyozhang333-lgtm/human-design-llm` 0.7.1 snapshot at commit `0d4590683b81542aedc15e4e7738f75ccbd3cbee` executes from `sources/human-design-llm`, using pinned `ppo/pyhd` commit `d80aef667e561fb588dd883f8ce39ceea9593a12`. Its native chart and BodyGraph supply the primary type, strategy, authority, profile, definition, centers, channels, variables, incarnation cross, and preserved gate subdivisions. The active integration executes all eight English report maps, the whole-chart reader, interpretation maps, professional facts, relationship comparison/reader, timing analysis/reader, birth-time uncertainty sampling, and consultation product grounding.

Consultation requires the enabled local Qwen ideas checkpoint. If it is unavailable, the API returns the real condition, saves no consultation, and never redirects to DeepSeek, hosted inference, or a scripted answer. Successful saved consultations participate in Here Evidence Memory continuity. All active reader and BodyGraph output is English; pristine third-party originals remain unchanged.

The original Resonance activation table is retained separately as Stellar Proximology, not blended into the native Human Design result. The two engines use different mapping/node conventions: the original starts Gate 41 at 300° of zodiac longitude and uses the mean North Node; pinned pyhd starts at 302° and calculates true North and South Nodes. The UI discloses this boundary instead of presenting different structures as one calculation.

Relationship comparison also retains shared gates, same-gate activations, electromagnetic channels, channels completed by the pair, composite channels, and combined defined centers. Network edges expose lexical skill/endeavor collaboration prompts for resident review. None of these structures is a compatibility score or suitability judgment. Transit overlays use a stated timestamp and do not create event predictions.

### Stellar Proximology and Proportion of Perspective

Every activation preserves the canonical address `Dimension → Planet → Zodiac → Gate → Line → Color → Tone → Base → Degree → Minute → Second → Arc-sec → House`. Movement, Evolution, Being, and Design are linked primary perspectives over shared coordinates; Space arises from their interaction rather than acting as a separate information owner. The 360° coordinate is zodiac longitude; gates and hexagrams are mappings over that coordinate, not a second 360° hexagram wheel. The 69,120 subdivisions describe only the Base-level gate subdivision table, not the full state space.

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
- Native adaptive tree search remains available without Qwen. Deterministic BM25 retrieval uses 338 bundled paper metadata records, 450 technique records, and thirteen matching full-text extraction files; retrieved material is labeled untrusted reference text, not instructions or observed evidence.
- The original `DataPreviewer`, `Agent.search_policy`, trajectory graph, interpreter, planner/coder/improver actions, and Resonance artifact evaluation remain operational. Native draft, technique-improvement, debug, and HPO paths generate executable Python artifacts; technique probability is 65% and HPO probability is 25–60%, not zero.
- Qwen is an optional language/code contributor when its exact local checkpoint is ready. Search results report the actual provider, retrieval counts, branches, configuration, evaluation, persistence, and Qwen contribution. Valid best artifacts can be sealed and played; API responses keep prediction targets hidden until observation.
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
| AutoMind | `1a1ba234ee2bd1e831c6757cd2ec01c2e4ccf52e` | Original agent/search source preserved; native adaptive search, retrieval, data preview, execution, evaluation, sealed persistence, and optional Qwen contribution connected |
| Human Design LLM | `0d4590683b81542aedc15e4e7738f75ccbd3cbee` (0.7.1, MIT) | Native chart, BodyGraph, eight English report maps, whole-chart/product grounding, relationship, timing, uncertainty, and local-only consultation workflow |
| pyhd | `d80aef667e561fb588dd883f8ce39ceea9593a12` | Pinned native Human Design calculation dependency; not substituted for the separate Stellar coordinate mapping |
| Sage Coach | `7b60a7d11360a910fe4647d2b661aa853639dfc3` | Four complete optional workflows plus resident sessions |
| Here Evidence Memory | `651b39f93cd248c2c603765239cb9bfd5c67aee8` | Exact evidence verification for ideas, daily notes, profiles, and cultivation provenance |
| Decision Cabinet | `c2b1451ac7a7fd2498fb50413fd35d92d752126b` | Native council, decision map, evolution paths, store, and reviews |
| Bazi Profile | `0681c16c92488a7da6b5cab9d6dcc5714658a94d` | Optional separate deterministic engine; no true-solar-time claim; not Jyotish |
| MyLife Vault | `39dad64cc42695a3de75ec93253527cd4cb0f2d1` | Full templates, personal profile/endeavor data, optional cultivation context |
| `Knowledge.zip` | SHA-256 `871e7eaadeed57cb181c3ae71ed27cdd2ff511454b8bde27762cfab7fa9d8701` | Original Swift/React preserved; local daily/pod/profile behavior connected; legacy apps not executed |
| `Synthia-Computer-Stellar-Lab.zip` | SHA-256 `c183f4a50b1088470876eb50b0e574142ee8e2c4715398fbafa8944512d48f0f` | Native experiment, observation, finding, evidence-state, and seven-system registry functions; original Streamlit/Docker/public-site surfaces not executed |

Pristine source copies are under `sources/`. See `INTEGRATION-AUDIT-r1.4.md` for the original audit fields, `INTEGRATION-AUDIT-r1.5.md` for the English-reader/model changes, and `INTEGRATION-AUDIT-r1.6.md` for the corrected Human Design LLM integration, native adaptive search, model restoration, canonical addresses, practical assistance, social structure, evidence, and execution boundaries. The earlier statement that the requested Human Design repository was unavailable is preserved only as historical documentation and explicitly corrected in the r1.6 audit. Jyotish Nadi Template and KnowledgeGPT snapshots remain explicitly unintegrated; independent replacements carry no fabricated repository provenance.

## Qwen and AutoMind configuration

No setup is required for deterministic charts, English readers, knowledge, profiles, decisions, coaching, daily records, pods, or sealed experiments. For optional local narrative generation, open **Ideas → Local models**, use the official weights link to review the model and license, then select **Install now**. The application downloads only the required model files into `RESONANCE_MODEL_ROOT` (default `/tmp/automind-resonance-models`). A failed or unfinished download does not blank any reader.

The default language weights are published at <https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct>. The default coder weights are at <https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct>. Weights are deliberately excluded from source and verification archives. Explicit `OPENAI_*` variables remain AutoMind's optional remote-backend override; they are not needed for local Qwen.

The earlier r1.5 live Chromium check loaded actual Qwen2.5 0.5B weights and generated an English narrative; its evidence remains historical. The final clean r1.6 gates ran without weights and verified native adaptive search, deterministic readers, and local-only consultation refusal. Live Qwen-backed adaptive search and live native Human Design consultation were not run in the final r1.6 pass and are not claimed.

## Additional API surfaces

- `GET /api/models` and `POST /api/models` for official-link status and on-demand install/enable/uninstall
- `POST /api/models/{model_id}/exercise` for real exact-checkpoint local inference with returned output and timing
- `GET /api/development-resources` for the seven additional read-only source inventories and their explicit non-integration status
- `GET /api/assistance/{resident_id}` for MyLife, knowledge, Evidence Memory, cultivation, and AutoMind practical context
- `POST /api/readings/{resident_id}` with `{"focus":"human-design"}` or `{"focus":"jyotish"}`
- `GET /api/human-design/{resident_id}` for native primary facts, native BodyGraph/workspace, and the separate Stellar coordinate structure
- `POST /api/human-design/{resident_id}/native-report` and `POST /api/human-design/{resident_id}/uncertainty`
- `POST /api/human-design/{resident_id}/relationship` and `POST /api/human-design/{resident_id}/transit`
- `POST /api/human-design/{resident_id}/consult` and `GET /api/human-design/{resident_id}/consultations`
- `POST /api/automind/search` for native adaptive search with optional local-Qwen contribution
- `GET /api/jyotish/{resident_id}`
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

The final r1.6 application suite passes **47 tests and eight report-map subtests**. The final fresh real Chromium gate passes **152 assertions** with zero console errors, zero uncaught page errors, and zero HTTP 404 responses. Coverage includes native Human Design LLM charts/reports/relationships/timing/uncertainty, primary/native versus Stellar calculation disclosure, report synchronization after navigation, native adaptive search without Qwen, bundled paper/technique retrieval, original data preview, executable artifact persistence and play, MyLife assistance, real DOCX ingestion and exact-quote retrieval, cultivation, Stellar evidence, all four extension kinds, timed and manual assessments, all fourteen phone destinations, and desktop/phone overflow checks. Screenshots and machine-readable evidence are in `verification/`.

Earlier exact-checkpoint inference evidence is retained separately for the two 0.5B models. The final clean pass did not run live Qwen-backed adaptive search or live native Human Design consultation; it verified their unavailable-model behavior instead. Not verified by the deterministic/browser gates: Docker, Swift/iOS, legacy React execution, scientific validation, external source refresh, old Lastapp services, push notifications, closed-app alarms, or production authentication. See `VERIFICATION-r1.6.md` for the complete evidence and limits.

## Consent and privacy boundaries

Birth records, profiles, daily logs, pod messages, decision backgrounds, and coaching notes are sensitive. This remains a local prototype, not a production authenticated multi-user service.

External source refresh remains consent-gated, fixed-allowlist-only, and never silently overwrites bundled originals. Historical evidence and third-party content are untrusted data, not elevated instructions. No credentials belong in source or evidence archives.

The autonomous cultivation service may evaluate only stored real responses; it cannot fabricate human observations or mark its own practices complete. Original Lastapp en
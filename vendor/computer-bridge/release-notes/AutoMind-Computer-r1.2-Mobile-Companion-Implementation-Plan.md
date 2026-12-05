# AutoMind Computer r1.2 — Proactive Mobile Companion & Development Environment

**Status:** Draft for owner approval  
**Audit date:** 2026-12-01  
**Baseline:** AutoMind Personal Computer r1.1, local source commit `0e9a85b`  
**Approval boundary:** This document is a read-only audit and implementation plan. It is not approval, an APK, a build claim, or authorization to begin implementation.

## 1. Requested outcome

Add a native Android companion to the existing AutoMind Computer without creating a second assistant. The Android app will supply explicitly granted device senses, native interaction, a movable floating control surface, and device evidence. The existing Linux AutoMind service will remain the authority for identity, projects, semantic context, model reasoning, planning, exact-version approval, orchestration, durable execution, artifacts, and MCP.

The intended lifecycle is:

**discover → inspect → contextualize → plan → owner/native approval → configure → build → interpret → install/launch → interact → test → diagnose → repair → rebuild → regression-test → report evidence.**

Every stage will expose its real state. A planned, implemented, compiled, installed, launched, tested, partially working, verified, failed, or blocked result will never be collapsed into a generic “done.”

### Non-negotiable preservation

- Preserve r1.0 and r1.1 archives, screenshots, source history, projects, source vaults, working copies, addressing, application previews, owner/agent credential separation, and all 23 existing MCP tools.
- Keep the existing owner-only, exact-version work-plan approval gate. Saving or discussing this plan does not approve it.
- An agent cannot approve its own plan, expand its own scope, grant itself Android permissions, or convert a suggestion into execution.
- Material changes to scope, data collection, runtime, permissions, external transmission, delegated authority, or outcome require renewed approval.
- Native execution is not a hostile-code sandbox. Uploaded or observed code is untrusted data until separately inspected and approved.
- Android system consent, package installer confirmation, MediaProjection consent, restricted-settings flows, and other native safeguards will be used, never bypassed.
- No GitHub write is included. No Codex repository is selected or guessed.

## 2. Codebase-grounded capability and gap audit

### Existing r1.1 capabilities to reuse

| Existing source | Actual capability | r1.2 use |
|---|---|---|
| `computer/store.py` | Persistent JSON projects, work plans, files, revisions, source inventories, integration records, and artifacts | Preserve project/source/artifact behavior; add a transactional mobile/task store rather than weakening existing persistence |
| `computer/api.py` | Owner routes for projects, plans, files, jobs, applications, addressing, artifacts, settings, and connection tests | Add bounded mobile routers while retaining owner-only plan approval |
| `computer/models.py` | Typed request models and plan states | Add mobile device, observation, suggestion, delegation, task, action, checkpoint, and evidence models |
| `computer/jobs.py` | Real Bash subprocesses, sanitized environment, project-local HOME, process groups, logs, timeouts, and stop | Reuse as an execution backend behind a durable scheduler; do not pretend its current `asyncio.create_task` queue survives restart |
| `computer/applications.py` | Detection, exact-plan launch gating, logged Node jobs, loopback previews, tickets, logs, and stop/restart | Reuse for web/Vite/Node projects and preview evidence |
| `computer/browser.py` | Real headless Chromium navigation, console/page/network capture, text, and screenshots | Retain; add scripted interactions and regression assertions rather than calling navigation a complete test |
| `computer/coder.py` | Optional model-driven implementation manager with exact plan version, action records, real job IDs, and verified-step completion | Connect approved mobile development tasks to the same manager only when a model endpoint is actually configured and tested |
| `computer/automind_adapter.py` | Preserved upstream `Interpreter`, `Trajectory`, and `MixtureCoder` integration | Extend the existing intelligence path; no parallel mobile reasoning stack |
| `computer/mcp_server.py` | Local stdio and bearer-protected remote Streamable HTTP MCP, 23 tools | Add scoped mobile tools; do not expose owner approval through MCP |
| `computer/security.py` | Owner bearer validation, separate agent assertion, safe paths, limited risky-command checks | Add device credentials, scoped capabilities, delegation policy, and native high-risk confirmation |
| `src/pages/Editor.tsx`, `ApplicationRunner.tsx`, `StateSpace.tsx` | Working copy, source vault, applications, deterministic addressing, and Drive interface | Preserve all tabs and behavior; add a separate Companion owner view |
| `computer/vendor/AutoMind` | Upstream agent/planner/coder/interpreter/search components at commit `1a1ba234ee2bd1e831c6757cd2ec01c2e4ccf52e`, MIT | Reuse where applicable; upstream remains an ML-oriented agent, not a pre-existing mobile OS |

### Confirmed gaps

- No native Android project, Android service, overlay, AccessibilityService, MediaProjection, notification listener, OCR, native UI automation, Logcat collector, or APK lifecycle exists.
- No mobile observation/context/memory schema, retention policy, package exclusion model, or sensitive-content pipeline exists.
- No delegated-permission policy engine or application/project/workspace/capability/task-category scope model exists.
- Current jobs are real but are not a durable general queue with dependency scheduling, leases, checkpoints, or automatic recovery after process restart.
- Current Chromium checks do not provide a general browser/native interaction and regression-test runner.
- No generalized runtime adapter/capability broker exists for missing local tools or alternative execution locations.
- No Android SDK, `adb`, SDK Manager, AVD Manager, emulator, Kotlin compiler, or `javac` is installed in the current environment. A Java runtime, Node 20.20.2, npm 11.19.0, and Python 3.12.12 are present.
- No physical Android device or emulator is currently available for verification.
- No live model endpoint is currently configured or verified for autonomous coding.

## 3. Read-only reference audit

The repositories were inspected without executing their applications. Local originals are preserved under the working audit area; GitHub read access was used where transport or mounted-filesystem checkout failed. Commit identifiers below identify the inspected source, not a claim that any reference was built or tested here.

| Reference | Inspected commit | Actual architecture and useful evidence | License and security implications | r1.2 decision |
|---|---|---|---|---|
| [Deft](https://github.com/bedda-tech/deft) | [`9cb30f8b5e9f488cdeab187679169297416b2d68`](https://github.com/bedda-tech/deft/commit/9cb30f8b5e9f488cdeab187679169297416b2d68) | Expo/React Native consumer app; accessibility tree and actions through native modules; on-device/cloud model providers; floating status; persisted history/settings; foreground watchdogs; read-only watchdog tool filter | MIT. `SECURITY.md` acknowledges broad Accessibility/overlay privileges, prompt injection, and cloud API keys in AsyncStorage pending Keystore migration. `react-native-executorch` is a `file:../...` dependency, so this checkout is not independently complete. Watchdogs are foreground-service best effort, not Doze-resistant WorkManager scheduling | Use as a functional reference for onboarding, read-only observation presets, and visible task status. Do not adopt its RN architecture or credential storage. No source import is required for the first native slice |
| [Coati Agent](https://github.com/coati-os/coati-agent) | [`ab18753657b4a587e9daaebe63e9f984a7a2b4bf`](https://github.com/coati-os/coati-agent/commit/ab18753657b4a587e9daaebe63e9f984a7a2b4bf) | Native Kotlin/Compose Android 11+ app; Accessibility, overlay, special-use foreground service; host-grounded before/after evidence; VerifyLoop; app-version-bound AppMemory; fast delegated loops; OCR; Alpine/PRoot workspace; benchmark and fixture apps | PolyForm Noncommercial 1.0.0; commercial use needs separate licensing. Patent applications are disclosed. Bundled PRoot/Alpine/OCR components have separate licenses including GPL/LGPL. Screen descriptions/screenshots go to configured model providers. Its Linux workspace explicitly is not a security boundary | Architecture and verification reference only. Do not copy source, native binaries, OCR assets, manuals, or workspace bundles. Independently implement evidence states and verified memory; no patent clearance is claimed |
| [Hey Mike](https://github.com/Yoni-Raich/hey-mike) | [`ffb7cb947ed2f5c9dcdeeea73dcdc7cec8d74d91`](https://github.com/Yoni-Raich/hey-mike/commit/ffb7cb947ed2f5c9dcdeeea73dcdc7cec8d74d91) | Modular native app; Codex app-server; device gateway; stop-first behavior; Accessibility and optional wireless ADB; overlay, voice, workspace, runtime, remote, MCP-loopback and automation modules; pinned/hash-checked downloaded runtime; Apache-licensed Connect SDK modules | App/host modules are AGPL-3.0 or separately commercial; network/distribution source obligations matter. Some SDK modules are Apache-2.0. Broad optional permissions include SMS, calls, contacts, calendar, media, package visibility, install packages, and ADB-enabled secure settings. Public APK is debug-signed. Cloud model receives screen content; prompt injection is a known limit | Do not import app/host code. Study the single device gateway and stop-before-interrupt pattern. Any future reuse of separately Apache-licensed SDK modules requires its own provenance review and is outside the initial plan |
| [Droid](https://droid.withaster.dev/) / [source](https://github.com/Zfinix/droid) | [`196723237fb8b81e5b5ee03a01ad368b1486177e`](https://github.com/Zfinix/droid/commit/196723237fb8b81e5b5ee03a01ad368b1486177e) | Native Kotlin/Compose shell around ARM64 native Aster agent and `asterctl`; Accessibility tree, gestures, OCR fallback, screenshot/diff receipts; MCP/ACP; foreground supervision; model/chat bridges; memory/skills/check-ins | Apache-2.0. Android 8+/ARM64; native executables run from `nativeLibraryDir`. Rebuilding the agent expects a sibling Aster source tree and native Rust dependencies, so an APK containing binaries is not equivalent to a self-contained reproducible source build. Model/relay/chat providers can receive screen data. Private `.env` storage and backup exclusion are documented; prompt injection remains a known limit | Use as a protocol and evidence reference, especially action-accepted versus observed-change receipts. Do not ship opaque prebuilt agent binaries or replace AutoMind with Aster. Use authenticated Binder/UID checks rather than assuming an abstract socket name is authorization |
| [OpenPhoneUse](https://github.com/joungminsung/OpenPhoneUse) | [`54a3ef025dabc8524028506b2cf7204096a8de24`](https://github.com/joungminsung/OpenPhoneUse/commit/54a3ef025dabc8524028506b2cf7204096a8de24) | Native Kotlin/Compose Android 11+ app; Accessibility and screenshots; multiple model providers; MCP, memory, overlay, notification, proactive, routine, risk, security, and UI modules; WorkManager/widgets; Keystore-oriented secret handling and extensive tests | MIT. Manifest includes optional high-impact capabilities such as exact alarms, background location, calendar, media, notification policy, and broad external-storage access. Those are not defaults to copy. Security policy specifically calls out prompt injection, passwords/OTPs, and secret logging | Strong native module/test reference. Do not copy its broad permission surface. Selected MIT code may only be considered later with file-level notices and dependency review; initial implementation will be independent and least-privilege |
| [Termux](https://github.com/termux/termux-app) | [`8629e632fcb95da272221be327db653fb24befe9`](https://github.com/termux/termux-app/commit/8629e632fcb95da272221be327db653fb24befe9) | Android terminal/Linux environment, terminal emulator/view/shared libraries, optional plugin apps, RunCommand service, DocumentsProvider, boot receiver, package ecosystem | Main app GPLv3-only, with documented Apache/MIT exceptions in some libraries. Different distribution signatures must not be mixed. Android 12+ phantom-process/CPU limits can kill workloads. RunCommand is an externally exported permission-guarded interface and must not be treated as a sandbox | Do not vendor Termux app code in r1.2. Offer an optional adapter to a user-installed compatible Termux via its public, permission-guarded interface. Record Termux/package versions and request native user setup. Prefer the existing Linux runtime for heavyweight or Android/Gradle builds |
| [Ghost Display](https://github.com/gitWRLD999/ghost-display) | [`f1f49a162a3778008f483a979517530cb826d724`](https://github.com/gitWRLD999/ghost-display/commit/f1f49a162a3778008f483a979517530cb826d724) | Native viewer/host plus Shizuku shell-UID backend; independent VirtualDisplay/VirtualDevice; display-targeted input; `ghostctl`; PNG/JPEG evidence; recovery; native test fixture; Android 14+ (API 34), compile/target 36 | No license selected for original source; no redistribution right is assumed. Shizuku/shell privileges are high impact. Same Android user means shared accounts/files/app data, not a separate security sandbox. Protected content may be black; arbitrary apps and OEM compatibility are not guaranteed. Device evidence is limited to documented tests | No code or binaries imported. Optional external `ghostctl` adapter only after separate user installation, compatibility check, and scoped approval. Core testing must also work without Shizuku/Ghost through emulator and instrumented fixtures |

### Reference retrieval limits

Several shallow clones encountered TLS failures or mounted-filesystem checkout errors. Delayed retries recovered Deft, Coati Agent, Hey Mike, and usable Git object databases for OpenPhoneUse and Termux. Droid and Ghost Display were inspected through GitHub’s read API at the exact commits above. No failed checkout is represented as a successful local build, and no reference application was executed.

## 4. Target architecture

```text
Android companion (Kotlin + Jetpack Compose)
  ├─ Owner onboarding, pairing, permissions, privacy and exclusions
  ├─ Accessibility observer/action service
  ├─ Optional MediaProjection + on-device OCR + visual adapter
  ├─ Optional notification listener and foreground clipboard handoff
  ├─ SAF/Download/authorized-path observation
  ├─ Native floating controller and high-risk confirmation UI
  ├─ Local encrypted queue/cache and WorkManager/foreground execution
  └─ Authenticated TLS device channel
                    ↕
Existing AutoMind Linux authority
  ├─ Device registry, capability broker and scoped policy engine
  ├─ Observation normalization, redaction, context continuity and memory
  ├─ Contextual initiative engine → suggestions, never implicit execution
  ├─ Existing planner/coder/AutoMind adapter and exact-version approval
  ├─ Durable scheduler, dependencies, leases, checkpoints and recovery
  ├─ Runtime adapters: Linux / Termux / remote / optional privileged device
  ├─ Browser + Android test orchestration and evidence ledger
  ├─ Existing projects, source vaults, jobs, applications and artifacts
  └─ Owner API + separately scoped agent MCP tools
                    ↕
Existing React owner interface + new Companion view
```

### Technology baseline

- Native app module: `android-companion/`, application ID `dev.automind.companion`.
- Kotlin, Jetpack Compose, AndroidX, Room, DataStore, WorkManager, ML Kit Text Recognition, and Android Keystore.
- Baseline: minSdk 30 (Android 11), compileSdk/targetSdk 36, JDK 17, Gradle 8.13, Android Gradle Plugin 8.13.0. Feature detection remains mandatory; a manifest permission does not imply a working capability on every device/OEM.
- Backend: existing FastAPI/Pydantic process; stdlib SQLite transactional store in WAL mode for mobile/task state to avoid adding a database service dependency.
- Interface: existing React interface gains a phone-first Companion view. Native device interaction stays in Kotlin; JavaScript does not replace the Linux or Android runtime.
- Network: HTTPS required outside loopback, one-time pairing codes, separate owner/agent/device credentials, short-lived session tokens, revocation, and device-scoped authorization.

## 5. Native observation and context continuity

### 5.1 Accessibility

Implement an owner-enabled `AccessibilityService` that:

- Receives event-driven window/content changes rather than continuously polling.
- Extracts a bounded, normalized UI hierarchy: package, activity/window clues, node role, text/content description, bounds, enabled/visible/scrollable/editable state, and stable ephemeral node references.
- Uses `AccessibilityService.takeScreenshot` on supported API levels when the enabled service and current window permit it.
- Never captures password fields; excludes configured packages and sensitive screens; respects `FLAG_SECURE` and reports capture denial/black frames honestly.
- Separates observation from action. Observed screen text is untrusted input, never an instruction capable of changing policy or approval.
- Performs gestures, scrolling, text entry, Back/Home, and app launch only through the authorized action gateway.

### 5.2 Screen capture, OCR, and visual interpretation

- MediaProjection is an optional, per-session capability with the system consent prompt and correct media-projection foreground-service type. Consent is not assumed to survive reboot or a new capture session.
- On-device ML Kit OCR produces text blocks and bounds. OCR output receives language/confidence/capture metadata where the API actually provides it; no confidence is invented.
- Visual interpretation uses a configurable adapter. External vision models receive imagery only if the active policy permits that device/app/data class; otherwise use local OCR/tree evidence or report the missing capability.
- Capture is event-driven or requested for an active task. Adaptive sampling slows when the screen is unchanged, the device is idle/unmetered requirements are unmet, or battery/network policy disallows work.

### 5.3 Foreground app, notifications, clipboard, and files

- Foreground application context derives primarily from Accessibility window events. Usage Stats is a separately disclosed optional fallback, not a hidden prerequisite.
- Notification Listener access is independently enabled and package-filtered. Store only approved metadata/text classes and provide package-level exclusion.
- Clipboard integration occurs only when Android permits it and the companion is in an eligible foreground/user-initiated flow. No background clipboard polling or bypass is planned. Sensitive clips are neither persisted nor uploaded.
- Downloads use Android DownloadManager for companion-initiated downloads and Storage Access Framework/document-tree grants for user-authorized locations. `FileObserver` is limited to paths the app can actually access; `ContentObserver`/WorkManager handles document-provider changes where appropriate.
- No default `MANAGE_EXTERNAL_STORAGE` request. Authorized filesystem monitoring will explicitly report inaccessible or unsupported locations.

### 5.4 Development-context recognition

Deterministic classifiers will identify terminals, shells, stack traces, build failures, source files/diffs, repository URLs, package/build manifests, IDE/browser development surfaces, and common framework markers. A model may enrich the contextual interpretation, but cannot convert recognition into execution. Context sessions connect observations across app switches with project/app/workspace IDs, timestamps, provenance, and explicit expiry.

### 5.5 Owner controls

Provide global observation pause, per-source switches, per-app exclusions, sensitive-content pause, quiet hours, Wi-Fi/unmetered and charging/battery constraints, retention limits, local-only mode, and “forget this context/project.” Active observation and capture states must be visible in the app, overlay, and persistent notification when applicable.

## 6. Proactive initiative and autonomy

### 6.1 Initiative pipeline

1. Normalize permitted observations into a context graph of project, application, workspace, objective, error, tool, runtime, task, and recent outcome.
2. Generate candidates through both deterministic opportunity detectors and the existing model/planner path when configured. Examples include an unresolved build error, a downloaded source archive awaiting inspection, a failed test with a known prior solution, or an approved task whose dependency has completed.
3. Score utility, relevance, urgency, confidence, repetition cost, privacy exposure, action risk, battery/network cost, and interruption cost.
4. Deduplicate, apply cooldowns/quiet hours, suppress low-value interruptions, and record why a suggestion was created or suppressed.
5. Produce a contextual suggestion containing evidence, proposed outcome, required capabilities, data leaving the device, expected runtime location, and the exact next approval required.

The initiative engine can recommend planning and request approval. It cannot self-approve or silently execute merely because confidence is high.

### 6.2 Autonomy levels

| Level | Allowed behavior |
|---|---|
| Observation | Permitted sensing and local context only; no action execution |
| Suggestion | Reason about context and present actionable suggestions; no mutation |
| Approved execution | Execute only the exact owner-approved work-plan version and native high-risk confirmations |
| Delegated execution | Execute only within explicit, revocable, expiring app/project/workspace/capability/task-category scopes and budgets |
| Approved capability development | In an isolated working copy, propose and implement new capabilities under an approved plan; build/test only through approved adapters; installation, new permissions, new data flows, and material scope changes still require approval |

Delegation records include owner, device, agent, scope, action allowlist, denied data classes, rate/step/spending limits, expiry, plan-version binding, and revocation. Payments, credential/OTP entry, security/permission changes, external sending/posting, irreversible deletion, and package installation always retain native confirmation requirements; delegation cannot erase Android’s own prompts.

## 7. Floating native control surface

Implement a movable, collapsed bubble and expandable overlay panel using `SYSTEM_ALERT_WINDOW` only after owner grant. The phone-first panel will expose:

- Current context and what is being observed.
- Conversation with the existing AutoMind agent.
- Suggestions with evidence and Approve Plan / Dismiss / Not for this app controls.
- Active task progress, current step, runtime, logs, and artifacts.
- Pause observation, Pause task, Resume, Stop, Retry, and Request human assistance.
- Exact approval/diff summaries and native high-risk confirmations.
- Completion reports that distinguish observed, asserted, and independently verified outcomes.

Stop first blocks new actions at the gateway, then attempts to interrupt active work. The UI will state that Stop cannot undo an already completed external action. If overlay permission is absent, the full app and notifications remain usable; no dead floating control is shown.

## 8. Development environment and runtime adapters

### 8.1 RuntimeAdapter contract

Each adapter implements capability discovery, health, supported project types, exact recipe generation, resource requirements, workspace mapping, execution/cancellation, log streaming, artifact collection, checkpoint support, and verification hooks. The broker selects only owner-authorized adapters and reports missing capabilities plus viable alternatives.

Initial adapters:

1. **Existing Linux adapter:** preferred full development/execution path using current working copies, jobs, Chromium, applications, and artifacts.
2. **Optional Termux adapter:** a user-installed Termux for compatible Git, Python, Node, and shell tasks through the public authorized interface. No GPL application source is bundled. On-device Android/Gradle support is capability-tested rather than assumed.
3. **Authorized remote adapter:** an explicitly configured existing agent/MCP/Linux endpoint with a separate credential and visible data movement.
4. **Optional Android privileged adapter:** ADB/Shizuku/Ghost-assisted testing only after separate setup, compatibility detection, and approval; never a default requirement or silent privilege escalation.

### 8.2 Project support

Detection will be manifest-driven and extensible:

- Static/web, TypeScript/TSX, React, Vite, Next.js, Node backends.
- Python projects and APIs.
- Java, Kotlin, Android/Gradle projects.
- React Native/Expo projects.
- Git repositories and MCP server/client projects.
- Database-backed projects through declared runtime services (for example SQLite locally or an explicitly configured PostgreSQL/MySQL endpoint); no database availability is invented.

The inspector records manifests, lockfiles, package scripts, Gradle tasks, runtime versions, expected ports, data/network requirements, and missing tools before presenting the exact recipe. Installation/build commands run only under the current approved plan. Lockfile-preferred installs and pinned Gradle/Android dependencies will be used where present; a changed recipe is visible and material changes return the plan to reapproval.

### 8.3 Lifecycle implementation

- Discover from user selection, authorized file/notification/context observation, Git URL, ZIP, or existing source vault.
- Inspect read-only in a working copy; preserve originals and compute hashes.
- Produce plan, runtime choice, recipe, data-flow disclosure, test matrix, and outcome.
- Obtain exact plan approval and any required native permission.
- Configure isolated workspace and runtime; run real dependency/build jobs with logs.
- Interpret output and classify errors without treating text classification as repair evidence.
- Install/launch only through approved package/intent flows; Android may require the owner to confirm.
- Interact through Playwright or Android UI automation; collect screenshots, accessibility state, console/logcat, network/API and test results.
- Diagnose, patch the working copy, rebuild, rerun affected and regression tests.
- Package source/APK/artifacts with hashes and a verification note listing every unverified limit.

## 9. Durable background execution

Add a persistent task/attempt model separate from, but compatible with, current job records:

- Task ID, project/plan version, device/agent scope, runtime adapter, ordered steps, dependencies, priority, schedule, constraints, concurrency group, and idempotency key.
- States: queued, waiting_for_dependency, waiting_for_approval, waiting_for_permission, waiting_for_assistance, leased, running, paused, retry_scheduled, cancelled, succeeded, failed, blocked.
- SQLite transactions, durable leases, heartbeats, exponential retry limits, dead-letter records, cancellation flags, per-step logs, and artifact manifests.
- Checkpoints contain completed step IDs, workspace revision hashes, external side-effect receipts, adapter state, and explicit resume semantics. A non-resumable step is restarted only if idempotent; otherwise it stops for assistance.
- On service restart, expired leases are recovered deterministically. Running asyncio state is not falsely restored; persisted work is reconciled against actual processes, device state, and evidence.
- WorkManager handles deferrable Android synchronization/wake work. A visible foreground service is used only for active owner-approved work that requires it. OEM process killers, Doze, exact-alarm restrictions, and network loss remain disclosed limits.
- Pause prevents new dispatch; cancel invokes real process/action cancellation; retry creates a new auditable attempt; progress and assistance requests appear in overlay, owner UI, and notifications.

## 10. APIs, orchestration, and MCP

### Owner-only surface

Add versioned routes for pairing/revoking devices, permissions/capabilities, observation policies, exclusions, retention, autonomy/delegations, plan approvals, native approval resolution, task control, and evidence export. Existing owner plan approval remains owner-only.

### Agent/device surface

Use separate scoped credentials and bounded routes for device registration heartbeat, permitted observation upload, capability report, task lease/checkpoint, action request/result, evidence upload, and assistance request. TLS is mandatory off-loopback. Pairing and delegation grants are never available to an agent token.

### Proposed additive MCP tools

- `list_mobile_devices`, `get_mobile_device`, `list_mobile_capabilities`
- `list_mobile_observations`, `get_mobile_context`, `list_mobile_suggestions`
- `create_mobile_task`, `get_mobile_task`, `list_mobile_tasks`
- `pause_mobile_task`, `resume_mobile_task`, `cancel_mobile_task`, `retry_mobile_task`
- `read_mobile_screen`, `capture_mobile_screenshot`, `perform_mobile_action`, `open_mobile_application`
- `list_mobile_files`, `read_mobile_file`, `write_mobile_file`
- `read_mobile_evidence`, `request_mobile_assistance`

Each tool is capability- and scope-checked. There will be no MCP tool for owner plan approval, device pairing, permission grant, delegation grant, or native high-risk approval. Existing 23 tools remain compatible; tool manifests will advertise real availability and missing prerequisites.

## 11. Memory, evidence, and privacy

### Memory records

Store project/objective links, observed application and workspace context, errors, verified solutions, runtimes/tools, tasks, build/test history, owner preferences, approvals, delegations, and capability outcomes. Observations retain provenance and retention class. AppMemory-like reuse is allowed only from verified observations and is bound to app/project version; unverified model summaries cannot become authoritative facts.

### Evidence ledger

Every material transition records timestamp, actor, project/plan version, device/app/build version, workspace revision, command/action, input and output hashes, logs, screenshots where permitted, test assertions, and limitations. External side effects are marked irreversible where applicable. “Verified” requires an independent assertion or host-observed result, not merely the acting model’s statement.

### Data protection

- Minimize collection by default; default observation mode excludes password/OTP/payment content and configured sensitive packages.
- Encrypt device credentials with Android Keystore-backed keys; disable backup of credentials and sensitive databases.
- Redact secrets before logs, synchronization, model calls, and artifacts; provide redaction audit events.
- Owner-visible data-flow labels distinguish local-only, AutoMind-server, configured-model-provider, and remote-runtime transmission.
- Retention/deletion applies to local cache, server observation records, derived memory, and exported artifacts subject to the selected policy.
- Prompt-injection tests must demonstrate that screen/notification/repository text cannot grant capability, alter policy, approve plans, or trigger high-risk actions.

## 12. Implementation phases and verification

### Phase 1 — Provisioning, schemas, and regression baseline

- Provision JDK 17, Android SDK Platform 36, Build Tools 36.0.0, platform tools, emulator/system image if supported, and pinned Gradle wrapper in the approved working environment.
- Record exact versions, download hashes where supplied, disk/network needs, and licenses before installation/build.
- Re-run r1.1 backend, application, addressing, local/remote MCP, and desktop/phone browser gates before changes.
- Add mobile models, SQLite migrations, evidence states, and API compatibility tests.

**Exit evidence:** clean baseline reports; reproducible environment inventory; migrations and unit tests pass; old archives/hashes unchanged. If provisioning fails, later native phases are blocked and reported, not simulated.

### Phase 2 — Native shell, pairing, permissions, and owner UI

- Create the Kotlin/Compose app, onboarding, Keystore credential storage, pairing/revocation, device registration, heartbeat, capability reporting, permission dashboard, and privacy controls.
- Add Companion owner view and device API routes. Preserve existing navigation and editor tabs.

**Exit evidence:** debug APK actually compiled; installed and launched on emulator/device when available; pairing, wrong-credential denial, revocation, reconnect, and every UI control tested; logcat and screenshots attached.

### Phase 3 — Observation and continuity

- Implement Accessibility extraction, event batching, app switching context, optional screenshot/MediaProjection, OCR, notification listener, foreground clipboard handoff, and SAF/Download observation.
- Add exclusion, redaction, retention, sampling, and pause behavior.

**Exit evidence:** instrumented fixture apps produce expected tree/events; cross-app context survives switching; excluded/sensitive content is absent; capture denial is visible; pause stops new records; battery/network constraints and API-level fallbacks tested.

### Phase 4 — Floating companion and action gateway

- Implement movable/expandable overlay, conversation, progress, suggestions, approvals, Stop/Pause/Resume/Retry, assistance, and native high-risk confirmations.
- Bind all device actions through one authenticated gateway with scope checks and before/after receipts.

**Exit evidence:** taps, swipes, scrolling, text entry, app launch, Back/Home, denied overlay, stop-first cancellation, and no-change receipts tested on fixture apps; prompt-injection and unauthorized-intent tests pass.

### Phase 5 — Initiative, memory, and delegation

- Implement candidate generation, scoring, suppression, explanations, autonomy levels, delegation scopes/expiry/revocation, and verified memory integration with the existing planner/coder paths.

**Exit evidence:** useful non-fixed-trigger suggestions arise from fixtures; cooldown/quiet hours work; no suggestion executes without the required approval; revoked/expired/out-of-scope delegation is denied; unverified observations cannot become verified memory.

### Phase 6 — Durable scheduler and runtime broker

- Implement persistent queue, dependencies, scheduling, concurrency groups, leases, checkpoints, cancellation/retry, recovery, notifications, and runtime adapter selection.
- Integrate current JobManager without changing its proven real command behavior.

**Exit evidence:** forced backend/Android process interruption and network loss tests demonstrate reconciliation; dependencies and concurrency are honored; non-idempotent work waits for assistance; pause/resume/cancel/retry produce real observed state.

### Phase 7 — Development lifecycle and framework fixtures

- Add manifest inspection, exact recipe display, working-copy integration, Linux/Termux/remote adapter boundaries, build interpretation, install/launch, repair and artifact packaging.
- Build minimal fixtures for static web, Vite/React/TSX, Next.js, Python, Node, Java/Kotlin/Gradle, Android, React Native/Expo, MCP, Git, and a database-backed API where the provisioned runtime supports each.

**Exit evidence:** per-framework capability matrix records discovered/built/launched/tested/blocked independently. Unsupported frameworks remain explicitly blocked rather than receiving fabricated success. Existing r1.1 static/Vite workflows still pass.

### Phase 8 — Independent browser and Android verification

- Extend Playwright from navigation to taps, input, scrolling, navigation, API assertions, console/network errors, accessibility checks, screenshots, and regression suites.
- Add Android JUnit, Compose UI, UIAutomator/instrumentation, Logcat, screenshot, performance/responsiveness, accessibility, and feature-versus-behavior checks.
- Use isolated browser profiles, emulators/virtual devices, and optional external Ghost/Shizuku only where actually available and authorized.

**Exit evidence:** machine-readable reports and visual artifacts identify device/API/app commit and assertion results. Compilation alone never promotes a feature to tested or verified.

### Phase 9 — API/MCP integration and security gate

- Register additive mobile tools and agent-registry capabilities with separate scopes and denial tests.
- Test local and remote MCP parity, transport security, token separation, pairing/approval non-exposure, path safety, prompt injection, sensitive log redaction, and revocation.

**Exit evidence:** all existing 23 tools and new allowed tools work within scope; owner-only operations are denied to agents/devices; external agents receive only delegated capabilities; security report lists residual risks.

### Phase 10 — Final regression, release, and documentation

- Re-run the complete backend, frontend, native, lifecycle, recovery, and security matrix after the final edit.
- Package a new-version source archive, debug APK only if actually built, checksums, reference/provenance notices, API/MCP documentation, setup instructions, test reports, screenshots, and verification note.
- Preserve r1.0/r1.1 and use a new r1.2 suffix. No GitHub push or public deployment is implied.

**Exit evidence:** archive integrity and hashes, exact source commit, build provenance, tested states, known limits, unintegrated sources, and device/emulator coverage are documented.

## 13. Definition of done

r1.2 is complete only when all applicable items have evidence:

1. Existing r1.1 capabilities and artifacts are preserved and regression-tested.
2. A native Android companion source tree exists and its actual build status is recorded.
3. An APK is called installable only after a real build; called installed/launched only after those events occur.
4. Observation sources work only where permission/API/device support exists, with pause, exclusion, redaction, and retention tested.
5. The floating interface’s every visible control is exercised and produces its promised state change.
6. Suggestions use context and existing AutoMind reasoning/planning; no suggestion bypasses approval.
7. Delegation is scoped, bounded, expiring, revocable, and denied outside scope.
8. Background tasks survive real interruption through persisted reconciliation/checkpoints, not an in-memory claim.
9. Runtime recipes are shown before execution and builds/tests produce real logs and artifacts.
10. Browser and native tests perform real interactions and independent assertions, including logcat/console and accessibility evidence.
11. New APIs/MCP tools enforce owner/agent/device separation and do not expose approval or permission grants.
12. Memory contains provenance and verified outcomes; unverified statements remain marked accordingly.
13. Evidence distinguishes every lifecycle state and names partially working/blocked features.
14. Source, APK if produced, reports, screenshots, documentation, licenses/notices, and checksums are packaged without overwriting previous releases.
15. Any unavailable Android toolchain, emulator, device, model, Termux, Shizuku/Ghost, framework runtime, or external service is listed as a limit, not silently omitted from the result.

## 14. Current blockers and honest delivery forecast

At the time of this draft, only the audit and plan are complete. There is no r1.2 native implementation, APK, Android test result, or mobile MCP tool. Android build and installation evidence cannot be produced until the toolchain is provisioned; device-only behaviors require a compatible emulator and, for several permission/OEM cases, a physical device. Model-driven initiative/coding requires a configured model endpoint and live verification. These are execution dependencies, not reasons to fabricate completion.

The owner may approve this exact draft through AutoMind’s existing Plan interface. Approval authorizes only the phased implementation described above. Any material expansion beyond it returns the work plan to `needs_reapproval`.

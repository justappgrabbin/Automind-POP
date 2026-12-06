# AutoMind Personal Computer r1.0 — Verification

## Completed build

AutoMind Personal Computer r1.0 is the verified owner-controlled Linux computer dashboard and tool server built additively around the preserved `zjunlp/AutoMind` source. This release contains the complete source tree and the exact production frontend build that passed the final same-origin Chromium check. Development credentials, runtime project data, dependencies, Git metadata, and generated Python caches are excluded from the source archive.

Source archive SHA-256:

`c614e0fa0c68ff770ad8cc252d95114d5ac165808156f6b79d3e59f06dea397f`

The archive contains 1,481 files and is 17,071,398 bytes. Its ZIP integrity check passed.

## Change list

- Added the persistent project, exact-version work-plan, approval, execution-evidence, revision, source-vault, artifact, implementation, and connection models.
- Added the phone-first mission-control interface with Overview, Projects, Editor Mode, Work plan, Runs, Artifacts, and Settings.
- Added real Bash jobs, process-group stopping, persistent logs, risky-command review, Chromium evidence, AutoMind Interpreter execution, and authenticated artifact downloads.
- Added local stdio and remote Streamable HTTP MCP with 15 agent-facing tools and no agent plan-approval tool.
- Added truthful read-only Google Drive states and optional OpenAI-compatible model configuration; neither is represented as configured when it is not.
- Added SHA-256 optimistic concurrency, revision history, unified diffs, source inventories, original-hash verification, and separate working-copy integration.
- Preserved the complete upstream AutoMind source under `computer/vendor/AutoMind`; no upstream feature was replaced by a summary or prompt.
- Added Docker, Compose, environment initialization, PWA installation support, network-first navigation caching, and actual operating documentation.
- Final release edits synchronized the package name/version, excluded HTML from precache, and added network-first navigation. No existing application capability was intentionally removed.

## Existing useful functions and their real limits

- **Owner approval boundary:** the exact saved plan version must be owner-approved before agent writes or autonomous implementation. Saving a material edit creates a new draft and clears approval. The preserved rule is: **“once a project is approved a system may autonomously implement.”** Material changes require renewed owner approval.
- **Editor Mode:** real UTF-8 files, folders, ZIP intake, revision history, diffs, and working copies are supported. Image-only understanding, non-UTF-8 editing, and automatic semantic integration of arbitrary repositories are not claimed.
- **Source preservation:** intake files are hashed and retained separately from the editable workspace. Existing nonempty integration targets are rejected rather than overwritten.
- **Execution:** Bash commands run as real subprocesses with logs, timeouts, exit states, and stop support. Native development execution is host-level, not a hardened sandbox.
- **Browser verification:** Playwright Chromium records HTTP status, final URL, title, body text, console/page errors, failed requests, and screenshots. Private destinations require the explicit `allow_private` option.
- **AutoMind:** the upstream `Interpreter`, `Trajectory`, and `MixtureCoder` imports are connected, and a real Python execution through upstream `Interpreter` passed. The upstream ML submission verifier remains task-specific; it is not presented as generic application verification.
- **Artifacts:** project packaging, protected image previews, and authenticated ZIP downloads operate on real files.
- **MCP:** local and remote transports expose the same bounded tool surface and shared persistence. One agent credential currently covers the shared agent-visible computer; it must only be given to trusted agents.
- **Google Drive:** the implementation is read-only and configurable. It is currently unconfigured and unauthorized, so no Drive file has been listed, imported, or represented as read.
- **Self-modification:** the computer's own source can be ingested into a separate working project. The running installation and preserved upstream source are not silently rewritten.

## Setup steps

1. Extract `AutoMind-Personal-Computer-r1.0-source.zip` and enter the extracted directory.
2. Run `sh scripts/init-env.sh`. This creates `.env` with distinct random owner and agent tokens and refuses to overwrite an existing file.
3. For the supplied container setup, run `docker compose up --build`. For native Linux operation, follow `README.md` to install the Python and Node dependencies, build the frontend, load `.env`, and start MCP plus FastAPI.
4. Open `http://127.0.0.1:8787`, leave the API URL blank for same-origin operation, and enter only the owner token from `.env`.
5. In Settings, use the supplied local or remote MCP configuration for each trusted agent. Remote phone/agent access requires a reachable authenticated HTTPS deployment; plain-HTTP ports must not be exposed directly to the public internet.
6. Optionally configure an OpenAI-compatible model endpoint or Google Drive OAuth. Saving configuration does not itself prove that either integration works.

## Verification performed

### Final production build

- `npm run build` passed after the final PWA and package-metadata edits.
- Package and lockfile identity both report `automind-personal-computer` version `1.0.0`.
- The build produced the dashboard, manifest, icons, service worker, and 210 asset precache entries. HTML is not precached; navigation uses NetworkFirst.

### Final desktop owner workflow

The complete desktop Chromium workflow passed against the final source.

- Project: `1019e646be99`.
- Successful evidence job: `774a3be3ccd54a93`.
- Observed output included `PERSONAL_COMPUTER_VERIFIED`.
- Passed: owner connection, project creation/editing, ordered plan steps, exact-version approval, disabled autonomous start without a model, CodeMirror writes, revision history and diff, ZIP intake and source-hash verification, working-copy integration, honest Drive state, real shell execution, process stopping, risky-command review/cancel/one-time approval, real Chromium evidence, upstream AutoMind Interpreter execution, verified plan steps, protected artifact preview/download, local and remote MCP discovery, integration navigation, and disconnect.
- The downloaded project ZIP was opened and its expected file contents were validated.
- No page errors or failed requests occurred. The two recorded browser console resource messages were intentional HTTP 409 responses from the negative risky-command review checks, not JavaScript exceptions.

### Final same-origin production smoke check

The built app was served by FastAPI on port 8787 and passed:

- Health and preserved-source checks.
- Owner connection to the production dashboard.
- PWA manifest and install-icon checks.
- Service-worker activation and control after reload.
- AutoMind core imports shown as Connected.
- Model endpoint and Drive shown as Not configured; full agent readiness remained honestly set to no.
- Zero console errors, page errors, or failed requests.

### MCP mutation and authorization workflow

The full real-client mutation workflow passed with project `803127401005`.

- The agent credential could not call the owner approval API.
- The owner credential was rejected by agent-only remote MCP.
- Both transports exposed 15 tools and no approval tool.
- Pre-approval writes and stale/missing-file SHA writes were denied.
- Exact-version owner approval enabled remote write/read/execute.
- Remote job `34b7f468a8d748ad` and local job `268fe5900bc24c0f` returned real execution evidence.
- Local stdio saw the remotely created project and file, performed its own write/execution, and packaged a real ZIP.
- Evidence updates did not change approval.

This mutation pass predates only the later frontend/PWA, package-metadata, documentation, and self-hosting-file additions; MCP implementation code was not changed afterward. The final desktop run repeated live discovery on both MCP transports.

### Phone workflow

The phone-only Chromium workflow passed at 390×844 with project `09686e9480be` and shell job `a05e4c3b4c014e9e`.

- All seven bottom-navigation destinations were exercised.
- Project creation, plan approval, editing/history, shell execution, Chromium capture, artifact packaging/preview/download, MCP tests, and token visibility passed by touch-oriented interaction.
- Every checked view had viewport, document, and body widths of 390 pixels; no horizontal overflow or undersized checked touch targets was reported.
- The 436-byte project ZIP was accepted because its actual `phone.py` content matched, not because of an arbitrary size threshold.
- Console errors, page errors, and failed requests were empty.

The phone workflow predates the final PWA-cache, package-metadata, documentation, and self-hosting-file additions. No phone workflow code changed afterward. Final PWA activation was verified in desktop Chromium, not on a physical phone.

### Upstream preservation and dependency audit

- The preserved AutoMind files match the original clone at commit `1a1ba234ee2bd1e831c6757cd2ec01c2e4ccf52e`; only generated Python cache directories were excluded from the comparison.
- Final `npm audit` reported 10 moderate advisories and zero low, high, or critical advisories. Nonbreaking fixes were applied. Remaining fixes require breaking upgrades and were not forced during release verification.

## Not verified / known limits

- **Docker runtime:** the Dockerfile, Compose file, entrypoint, health check, and persistent volume configuration are supplied, but the image was not built or run. Docker persistence across recreation is therefore not verified.
- **Live autonomous implementation:** no Qwen or other model endpoint is configured. No live model-driven implementation loop has run. The passing AutoMind check is real upstream Python interpreter execution, not proof of autonomous coding.
- **Google Drive:** OAuth is unconfigured and unauthorized. No Drive intake was tested with an actual account.
- **External systems:** the Resonance Network and science lab remain explicit, unintegrated boundaries.
- **GitHub/Codex hosting:** the exact Codex-related repository URL is unknown. No repository was guessed, no GitHub write occurred, and this release is not hosted there.
- **External provider connections:** real local and remote MCP clients were tested with synthetic development credentials, but Kimi, ChatGPT, Claude, Grok, or other hosted provider accounts were not connected by this verification.
- **Physical devices and public networking:** no physical phone, public HTTPS reverse proxy, internet-hosted remote MCP endpoint, or cross-device installation was tested.
- **Security boundary:** native shell execution is not a production sandbox. Docker is a container boundary, not a hostile multi-tenant sandbox. Run only reviewed code from trusted agents on an appropriately isolated owner-controlled host.
- **Dependencies:** 10 moderate NPM advisories remain, principally in build-tool dependency chains. They are documented rather than hidden; no forced breaking upgrade was applied.
- **Release scope:** the verification demonstrates the tested workflows, not every possible command, upload, model, browser destination, repository, or agent behavior.

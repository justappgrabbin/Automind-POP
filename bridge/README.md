# AutoMind Personal Computer r1.1

A persistent, owner-controlled Linux computer for Kimi, ChatGPT, Claude, Grok, and other MCP-capable agents. The phone-first dashboard controls real projects, approved work plans, UTF-8 editing, source intake, managed application builds and previews, deterministic semantic addressing, Bash jobs, Chromium checks, AutoMind Python execution, and authenticated artifacts.

The complete upstream [`zjunlp/AutoMind`](https://github.com/zjunlp/AutoMind) source is preserved under `computer/vendor/AutoMind`; provenance and the pinned commit are recorded in `computer/vendor/AutoMind.upstream.json`. The personal computer is additive and does not replace upstream with a summary or prompt.

## Operating contract

1. Create a persistent project.
2. Draft the intended outcome, definition of done, ordered steps, and verification expectations.
3. The owner reviews and approves one exact plan version.
4. **Once a project is approved a system may autonomously implement.** Agents may edit, execute, debug, and repair inside that approved boundary.
5. Saving a material plan change creates a new draft and clears approval. Agent tools expose no plan-approval operation.
6. Completion requires real execution evidence and verified steps, not a textual assurance.

Owner and agent credentials are separate. The owner token opens the dashboard and approval API. The agent token is only for MCP. Do not give the owner token to an external agent.

## Run with Docker

Requirements: Docker with Compose, enough disk space for the Python/AutoMind runtime and Chromium, and a Linux host suitable for the workloads you intend to run.

```sh
sh scripts/init-env.sh
docker compose up --build
```

Open `http://127.0.0.1:8787`, leave **Computer API URL** blank for same-origin operation, and enter the owner token from `.env`. Project state, sources, jobs, revisions, implementation records, and artifacts persist in the `computer-data` volume at `/data`.

The container starts:

- Dashboard and owner API on port `8787`.
- Bearer-protected remote Streamable HTTP MCP on `8788/mcp`.

The Docker configuration is supplied for self-hosting; see the release Verification note for the exact checks that were and were not run against it.

## Run natively on Linux

Use Python 3.12 and Node.js 22 or compatible maintained versions.

```sh
python3 -m pip install -r computer/requirements.txt
python3 -m playwright install chromium
npm ci
npm run build
sh scripts/init-env.sh
set -a
. ./.env
set +a
python3 -m computer.mcp_server &
python3 -m uvicorn computer.api:app --host 127.0.0.1 --port 8787
```

For frontend development, run `npm run dev` and open `http://127.0.0.1:3000`; Vite proxies `/api` to port `8787`. For a production run, the FastAPI process serves the built `dist/` dashboard directly on port `8787`.

Without `COMPUTER_DATA_DIR`, native state persists under `computer/data/`. That directory and `.env` are excluded from Git.

## Phone control

The interface is responsive and installable as a PWA. After opening a reachable HTTPS deployment, use the browser's **Add to Home Screen** or **Install app** action. Live operations still require the computer to be reachable; the offline shell is not an offline Linux runtime.

Docker binds to loopback by default. To reach it from another device, configure suitable private-network addresses and put the services behind an authenticated HTTPS reverse proxy. Setting `COMPUTER_BIND=0.0.0.0` alone exposes bearer credentials and job traffic without TLS; do not expose those plain-HTTP ports directly to the public internet.

## Connect agents

Open **Settings** in the dashboard:

- **Local / stdio** supplies the command and working directory for an MCP client on the same Linux host.
- **Away / Streamable HTTP** supplies the remote endpoint and separate agent bearer token.
- **Test local MCP** and **Test remote MCP** perform actual client initialization and tool discovery.

The 23 agent tools cover projects, plans, workspace read/write, shell jobs, Chromium checks, AutoMind Python, evidence states, sources, artifacts, managed applications, and semantic addresses. No tool approves a plan. Application detection and address reads are non-executing; installation, build, launch, and agent-initiated stop require the current approved plan version. Remote MCP accepts the agent token, not the owner token. One agent credential currently has access to the shared computer's agent-visible projects, so use it only with agents you trust.

## Source intake and self-modification

Editor Mode accepts individual files and ZIP archives. Uploads are hashed into a preserved source vault. Integration copies them into an explicitly selected project's working copy only after checking the original hashes. Existing nonempty targets are rejected rather than overwritten. ZIP traversal, symlink entries, excessive expansion, and excessive entry counts are rejected.

To work on this computer's own source, preserve a source archive in the vault and integrate it into a separate working project. The running installation and preserved upstream tree are not silently rewritten.

## Application Runner

Editor Mode → **Applications** detects a static `index.html` or an npm frontend with a real `scripts.build`. It shows the exact install/build recipe before execution. Static applications launch directly; Node preparation runs `npm ci` when a lockfile exists (otherwise `npm install`) followed by `npm run build` as a logged job. Built output must contain `index.html` in `dist`, `build` for react-scripts, or an explicit `--outDir`/`--out-dir`.

Installation, lifecycle scripts, builds, launch, and agent-initiated stop require the current owner-approved plan version. Managed preview servers bind only to `127.0.0.1`. The owner interface issues expiring, application-scoped preview tickets in a dedicated preview path, so opaque-origin iframe assets and relative requests inherit only that ticket; uploaded code never receives the owner bearer token. Query-ticket responses also support path-scoped HttpOnly cookies. Interactive iframes use an opaque sandboxed origin without `allow-same-origin`. Stop, edit, rebuild/restart, logs, and Chromium checks operate on the working copy while original uploads stay in the vault.

Current limits: Next.js servers, arbitrary backend processes, dev-server-only packages, and unsupported output layouts are rejected rather than falsely previewed. Applications requiring persistent origin storage or service workers may need a dedicated preview origin. Native execution is not a hostile-code sandbox. npm installation and builds require symlink-capable filesystem storage; the release mount used for packaging does not support npm's required symlinks.

## State space addressing

Editor Mode → **State space** implements deterministic `apc1` addresses with all thirteen fields retained: planet, dimension, zodiac, gate, line, color, tone, base, degree, minute, second, arcsecond, and house. Movement, Evolution, Being, Design, and Space select different four-section reading orders; one-to-four-section views never discard stored coordinates. Space is derived from the four contributing fields. How and the next place are derived from explicit transitions rather than stored as coordinates.

Seeded addresses use SHA-256 and are explicitly synthetic, not astronomical birth or transit calculations. Binary transitions use XOR with line 1 as bit zero. Intra-gate subdivision uses exact rational arithmetic: one gate is `5°37′30″ = 20,250` arcseconds, subdivided into 6 lines × 6 colors × 6 tones × 5 bases. The engine does not infer an unverified zodiac-to-gate ephemeris mapping or claim that any fixed implementation table is the complete state space.

## Optional configuration

### Local Qwen autonomous implementation

Set `MODEL_BASE_URL` to an OpenAI-compatible endpoint, then set `MODEL_NAME` and `MODEL_API_KEY` as appropriate. With no endpoint configured, the dashboard disables autonomous implementation. A configured endpoint is not represented as tested until a real implementation run succeeds.

### Read-only Google Drive

Set `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, and `GOOGLE_REDIRECT_URI`. Complete the OAuth flow from Editor Mode before listing or importing files. Without configuration or authorization, the interface reports that state and does not claim unavailable files were read.

### Existing systems

The Resonance Network and science lab remain explicit integration points, not silently integrated components. Import their actual source and approve a separate integration plan. The Codex-related hosting repository is not configured; no GitHub destination is guessed and no GitHub write is performed by setup.

## Security boundaries

- Every protected owner API request requires the owner bearer token; artifact previews and downloads use the same authorization. Application previews instead use short-lived, application-scoped tickets and never expose the owner token to uploaded code.
- Child processes receive a sanitized environment without owner/model secrets and run in a separate process group with persistent logs, timeouts, and stop support. Managed application previews bind to loopback only.
- Risky external/system commands require one-time owner review in the dashboard.
- Browser checks reject private, loopback, link-local, and reserved destinations unless the owner explicitly permits them for that check.
- Workspace file APIs block path traversal and use SHA-256 optimistic concurrency with revision history.
- Native development execution is host-level, **not a production sandbox**. Docker supplies a container boundary, not a hostile multi-tenant sandbox. Run only reviewed code from trusted agents.

## Build and checks

```sh
npm run build
npm run lint
npm audit
python3 -m py_compile computer/*.py
```

The release Verification note records the real desktop, phone, MCP mutation, production, and preservation evidence, plus known limits and remaining dependency advisories.

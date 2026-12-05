# AutoMind Personal Computer r1.1 — Verification

## Completed build

AutoMind Personal Computer r1.1 adds the requested real Application Runner and deterministic `apc1` addressing engine without replacing the r1.0 computer, editor, source vault, Drive surface, execution system, artifacts, or MCP controls. The release contains the complete source tree and the exact 210-file production frontend bundle used in the final browser checks. Development credentials, runtime data, dependencies, Git metadata, and generated caches are excluded from the source archive.

- Source archive: `AutoMind-Personal-Computer-r1.1-source.zip`
- Source archive SHA-256: `a72652d78a5bc8acbf9625b4fc0e79c72845521c139a9a4a23308bb734bede8e`
- Archive contents: 1,487 files; 17,052,741 bytes; ZIP integrity passed
- Local source commit: `0e9a85b Personal Computer r1.1`
- Saved preview version: `af95971`; app version ID `1a232529-f8d2-8e48-8000-0000715ad925`
- The version service returned `CHANGE_SIGNAL_UNCHANGED` while saving this snapshot. That platform result is recorded rather than rewritten. Saving the snapshot is not public deployment.
- r1.0 remains intact. Its source archive still has SHA-256 `c614e0fa0c68ff770ad8cc252d95114d5ac165808156f6b79d3e59f06dea397f` and its local commit remains `0ccc758`.

## Change list

- Added **Application Runner** to Editor Mode. It detects static HTML and supported npm/Vite-style frontend applications, including selected nested roots, and displays the exact install/build/output recipe before execution.
- Added real `npm ci --no-audit --no-fund` when a lockfile exists, otherwise `npm install --no-audit --no-fund`, followed by `npm run build`. These run as logged jobs only inside the current exact-version owner-approved plan.
- Added managed loopback-only preview processes, readiness monitoring, expiring application-scoped tickets, interactive sandboxed iframes, refresh, stop, rebuild/restart, logs, semantic addresses, and Chromium verification.
- Preview tickets use a dedicated path so relative assets and application requests inherit preview authorization inside an opaque-origin sandbox. HTML/CSS rewriting supports path-prefixed assets; preview responses support Vite's CORS-mode module and stylesheet requests. Uploaded code never receives the owner bearer token.
- Added **State Space** to Editor Mode with deterministic SHA-256-seeded synthetic addresses, complete thirteen-field editing/encoding/reading, five reading dimensions, one-to-four-section views, explicit transitions, and exact gate subdivision.
- The thirteen retained fields are Planet, Dimension, Zodiac, Gate, Line, Color, Tone, Base, Degree, Minute, Second, Arcsecond, and House. The four sections are place, opcode, arc, and relation. Reading order changes presentation only.
- Space/Who remains derived from Movement, Evolution, Being, and Design. How and the next place are derived from explicit transitions rather than stored as another coordinate.
- Gate subdivision uses exact arithmetic: `5°37′30″ = 20,250` arcseconds, subdivided by 6 lines × 6 colors × 6 tones × 5 bases. XOR uses line 1 as bit zero. Synthetic addresses are explicitly not astronomical birth or transit calculations.
- Added eight bounded MCP tools for application detection/list/get/start/stop and address create/read/transition. Local and remote MCP now expose 23 tools and still expose no plan-approval tool.
- Preserved Working copy, Source vault, and Google Drive tabs. Editor Mode now has five tabs; no existing capability was intentionally removed.

## Existing useful functions and their real limits

- **Owner approval boundary:** the exact saved plan version must be owner-approved before agent writes, application installation/build/launch, or agent-initiated application stop. Saving a material plan edit clears approval. The preserved rule is: **“once a project is approved a system may autonomously implement.”**
- **Source preservation:** original ZIP uploads remain byte-for-byte in the source vault. Detection, editing, building, and restart operate on a working copy. Existing nonempty integration targets are rejected rather than overwritten.
- **Execution:** Bash and build commands run as real subprocesses with persistent logs, exit states, timeouts, process groups, and stop support. Native execution is not a hostile-code sandbox.
- **Preview boundary:** iframes omit `allow-same-origin`, use expiring application-scoped access, and do not receive the owner token. Persistent origin storage and service workers may still require a dedicated preview origin.
- **MCP:** local stdio and remote Streamable HTTP share persistent state. Remote MCP accepts the separate agent credential, not the owner credential. One agent credential covers the shared agent-visible computer and must only be given to trusted agents.
- **AutoMind:** the preserved upstream source and real Interpreter execution path remain in place. No upstream repository was flattened into a prompt or replaced with a summary.
- **Drive and models:** Drive remains read-only/configurable but unconfigured and unauthorized. No model endpoint is configured, and no live model-driven coding loop is claimed.

## Setup steps

1. Extract `AutoMind-Personal-Computer-r1.1-source.zip` onto a normal Linux filesystem that supports symlinks and enter the extracted directory.
2. Run `sh scripts/init-env.sh`. It creates `.env` with distinct random owner and agent tokens and refuses to overwrite an existing file.
3. Follow `README.md` for native Linux setup, or use the supplied Docker files. Docker was not run for this release. npm installation/builds require symlink-capable storage.
4. Open `http://127.0.0.1:8787`, leave the API URL blank for same-origin operation, and enter only the owner token from `.env`.
5. In Editor Mode, upload and integrate a ZIP through Source vault. In Applications, enter its working-copy path, detect it, review the exact recipe, approve the current work plan, and then launch it.
6. In Settings, use the supplied local or remote MCP configuration for each trusted agent. Remote access requires a reachable authenticated HTTPS deployment; plain-HTTP ports must not be exposed directly to the public internet.
7. Optionally configure an OpenAI-compatible model endpoint or Google Drive OAuth. Saving configuration does not itself prove that either integration works.

## Verification performed

### Production build and static checks

- The final Vite production build succeeded. Its output was copied without metadata operations into `dist/`; a recursive comparison against the successful build produced no differences.
- The final bundle contains 210 files and is included in the source archive.
- Python compilation passed for `computer/*.py`.
- Targeted ESLint passed for `StateSpace.tsx`, `ApplicationRunner.tsx`, and `Editor.tsx`.
- `git diff --check` passed before the local r1.1 commit.
- Package and lockfile identity report version `1.1.0`; backend `__version__` also reports `1.1.0`.

### Real application and addressing runtime — 12 passing checks

The final isolated runtime pass used project `c8a1023f0909` and real static/Vite fixture applications.

- Both original ZIPs were hash-preserved, integrated into working copies, detected at nested roots, and denied launch before approval.
- Exact-version launch approval passed; a stale plan version was denied.
- Static preview access without a ticket returned 401. Path-ticket HTML, rewritten JavaScript, and CSS loaded successfully.
- Real Chromium loaded the static application, clicked its counter, and observed the changed state.
- Application Runner's Chromium verification produced a passing protected screenshot and HTTP 200 evidence.
- A working-copy edit restarted the static application to a new PID, displayed the edited content, and left the original ZIP unchanged.
- Stopping the static application ended preview access; the stopped preview returned 409.
- The Vite application ran real `npm ci` and `npm run build` successfully, served its production assets, and responded to a real Chromium counter click.
- Both applications were stopped through managed process controls.
- Address APIs passed repeatability, thirteen-field reads, invalid-input rejection, derived How, bottom-line-bit-zero XOR, and exact upper-boundary subdivision. Offset `20249.999` produced line/color/tone/base `(6, 6, 6, 5)`.

### Final owner-interface browser gate

The exact production dashboard passed 10 desktop workflow groups and 2 phone workflow groups.

- Owner connection and all seven existing primary destinations worked.
- Existing Working copy, Source vault, and Drive tabs remained present and usable.
- State Space passed seed generation, existing-address reading, complete field encoding, reading-order changes, section views, copy, explicit field transitions, XOR evidence, exact subdivision, and apply-to-editor.
- Static detection, recipe review, approved launch, sandboxed iframe asset loading, and a real counter click passed.
- Preview refresh, a second iframe click, Chromium verification, logs, semantic address, copy, recipe, and inspector collapse/expand passed.
- Owner UI stop and rebuild/restart produced fresh interactive processes.
- Vite selection, real UI rebuild/restart, production iframe interaction, and stop passed.
- At 390×844, State Space and Application Runner supported generation, section controls, application launch, a real iframe counter click, and stop. Neither checked page had horizontal overflow.
- The final full run recorded **zero console errors, zero page errors, and zero failed requests**.

A separate control-inventory pass added 16 checks: every reading dimension, all one/two/three/four-section controls, all six XOR line toggles, and a final derived transition. It also recorded zero console errors, page errors, or failed requests.

### Local and remote MCP — 13 passing checks

The final real-client pass used project `4a80aa1d72d9` and application `bf34fd91efa723d0`.

- The agent credential could not call owner plan approval; the owner credential was rejected by agent-only remote MCP.
- Remote and local stdio MCP exposed the same 23 unique tools and no approval tool.
- Read-only application detection worked; application start was denied before owner approval.
- Exact-version owner approval enabled remote application start and stop; the managed process became running and then stopped.
- Remote address create/read/transition passed deterministic repeatability, complete-field retention, reading order, derived How, and XOR.
- Pre-approval writes and stale-SHA writes were denied.
- Remote MCP wrote/read a real file and executed job `78e8838c58294ec3` with observed output.
- Local stdio saw the remotely created project, file, and stopped application; performed its own write/execution; packaged and listed a real ZIP; and attached evidence without changing approval.
- The owner Settings local and remote discovery endpoints each returned success and 23 tools.

### Visual evidence

- `AutoMind-Personal-Computer-r1.1-State-Space-Desktop.png`
- `AutoMind-Personal-Computer-r1.1-Application-Runner-Desktop.png`
- `AutoMind-Personal-Computer-r1.1-Vite-Application-Desktop.png`
- `AutoMind-Personal-Computer-r1.1-State-Space-Phone.png`
- `AutoMind-Personal-Computer-r1.1-Application-Runner-Phone.png`

These screenshots show the tested dashboard and real iframe states. The phone images are Chromium viewport evidence, not physical-device evidence.

## Not verified / known limits

- **Docker runtime:** the Docker and Compose files are supplied, but no r1.1 image was built or run. Docker persistence across recreation is not verified.
- **Public deployment and providers:** no public HTTPS deployment, internet-hosted MCP endpoint, physical phone, cross-device installation, or real ChatGPT/Claude/Grok/hosted-provider account connection was tested. The saved website snapshot is not public deployment.
- **Drive and autonomous coding:** Drive OAuth is unconfigured and no actual Drive account was read. No model endpoint is configured and no live model-driven implementation loop ran.
- **Application support:** Next.js servers, arbitrary backend processes, dev-server-only packages, and unsupported output layouts are rejected rather than falsely previewed. Not every possible frontend framework or uploaded application is supported.
- **Opaque-origin behavior:** applications requiring persistent origin storage or service workers may need a dedicated preview origin later.
- **Security boundary:** native shell, dependency lifecycle scripts, builds, and preview processes are not a hostile multi-tenant sandbox. Run only reviewed code from trusted agents on an appropriately isolated owner-controlled host.
- **Filesystem requirement:** npm builds require symlink-capable storage. The release mount rejects npm's required symlinks, so the successful application builds ran on symlink-capable temporary storage. The application recipe was not weakened.
- **Earlier mounted-storage anomaly:** one valid Node ZIP extraction and one probe produced incomplete files during earlier mounted-storage testing. No source-code cause was established, so this is not described as fixed. Subsequent complete runs verified all five Node files, including `package-lock.json`, source hashes, real installation/build, and interaction.
- **Repository-wide lint:** pre-existing vendor/template lint failures remain, including vendored AutoMind JavaScript parsing, React refresh exports, an existing synchronous effect update, and an existing sidebar purity issue. The new/changed r1.1 frontend files pass targeted lint; repository-wide lint is not claimed to pass.
- **Build warning:** Vite retains a nonblocking warning that the Editor chunk exceeds 500 kB.
- **Dependencies:** the dependency set is unchanged from r1.0. Its documented 10 moderate NPM advisories are not represented as resolved; no forced breaking upgrade was applied.
- **Release scope:** verification demonstrates the tested workflows and controls, not every possible command, upload, application, browser destination, model, repository, or agent behavior.

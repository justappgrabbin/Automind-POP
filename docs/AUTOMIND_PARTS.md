# AutoMind parts — one name, one place, one door

Every part of AutoMind, the name it goes by everywhere, where its code lives and how you reach it.
Nothing is removed; earlier releases stay as back-button baselines.

| Name | Code | Door | Runs when |
| --- | --- | --- | --- |
| Home screen | `web/os` | `/` | always |
| POP Workspace (Home, MIMO, MyLife Vault, Pocket Sage, Sage Coach, Projects, Address, My data) | `src/workspace-server.mjs`, `web/index.html`, `vendor/personal` | `/web/index.html`, POP Workspace folder | always |
| Sign up (four charts: Movement mean draconic, Design true draconic, Being tropical, Evolution sidereal Fagan) | `src/four-charts.mjs`, `src/signup-core.mjs`, `src/place-lookup.mjs`, `vendor/v64-charts` | `/web/signup.html`, Sign up tile | always |
| Synthia Swarm | `vendor/synthia-swarm` | `/vendor/synthia-swarm/living.html` | always |
| r65 Primitives | `vendor/synthia-r65-primitive` | `/rooms/r65/` | always |
| Resonance Network (MyLife, Coach, Daily, Design, Jyotish, Stellar, Practice, Decide, Ideas, Network, Experiments, Library, Apps, Settings) | `vendor/resonance` (r1.6) | `/rooms/resonance/` | after `npm run setup` |
| Computer Bridge (+ MCP at `/mcp`) | `vendor/computer-bridge` (r1.1) | `/rooms/computer/` | after `npm run setup` |
| Synthia Organism | `vendor/organism` | `/rooms/synthia/` | after `npm run setup` |
| Autoassembler | `vendor/autoassembler` | `/rooms/autoassembler/` | after `npm run setup` (builds `dist`) |
| AutoMind conductor, ARLM, TRIDENT Model Maker | `src/conductor.py`, `src/arlm_*`, `vendor/automind`, `vendor/trident` | POP missions and CLI | Python env + Docker |

Kept as baselines, no door: `vendor/resonance-releases` (r1.0–r1.5), `vendor/computer-bridge-r1.0`,
`vendor/automind-original`, `vendor/organism/apps/AutoMind-r1.6`.

In the repo with no door yet: `vendor/gameenginex` (a Replit app that needs its own server and Postgres).

Donor submodules, empty until setup: `vendor/aid-studio`, `vendor/morphogenesis-resources`,
`vendor/semantic-model-generator`, `vendor/train-llm-from-scratch`.

Not yet the same everywhere:
- Two chart maps: Sign up follows the locked spec; Resonance's Design and Jyotish tabs use their own
  (personality/design sides, Lahiri sidereal).
- Five copies of the AutoMind source (`vendor/automind`, `vendor/automind-original`, `vendor/resonance/automind`,
  `vendor/computer-bridge/computer/vendor/AutoMind`, `vendor/organism/apps/AutoMind-r1.6/app/automind`)
  differ in a few files each; each room runs its own copy.
- The Grove lists every app; it is not gated by resonance with birth data yet.

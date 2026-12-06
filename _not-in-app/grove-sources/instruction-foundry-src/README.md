# Instruction Foundry r1.0

A mobile-first, local-only instruction compiler that turns plain-language briefs into inspectable standalone web apps.

## Core flow

1. Write or choose an instruction brief.
2. Review the interpreted build contract, including matched requirements, baseline assumptions, and unsupported integrations.
3. Compile one of six deterministic blueprints: task manager, habit tracker, notes journal, focus timer, quiz, or expense tracker.
4. Interact with the generated app in the live phone or desktop preview.
5. Inspect source, run structural checks, apply a refinement, and download standalone HTML or a ZIP containing `index.html`, `build-spec.json`, and a generated README.

Compiled projects are automatically saved to browser `localStorage`. They do not sync across devices; clearing browser site data removes them. Generated apps also use their own local storage and include JSON data export.

## Run locally

```sh
npm install
npm run dev
```

Production build:

```sh
npm run build
npm run preview
```

## Implementation

- React + TypeScript + Vite
- Deterministic keyword/recency-based instruction interpretation
- Six standalone HTML/CSS/JavaScript generators with no remote runtime assets
- Sandbox preview, structural JavaScript/document checks, and source inspection
- JSZip project packaging
- Local Figtree and JetBrains Mono fonts
- Installable PWA manifest and network-first navigation service worker

## Deliberate r1.0 boundaries

This is not an arbitrary autonomous software engineering agent. It compiles the six supported blueprints and labels other infrastructure requests for review. Accounts, cloud sync, databases, payments, external AI APIs, and arbitrary code execution require a separately implemented backend/runtime. Quiz content is starter science content embedded in the generated source, not generated subject-matter expertise.

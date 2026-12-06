# Design Grove r2.3 — Verification Note

**Version:** r2.3  
**Date:** 2026-11-24  
**Previous:** r2.2 (7420077)  

## What changed

**Face Morphing Engine** — photo upload + camera capture + texture projection onto 3D avatar head:
- Upload photo or use camera (front-facing, `facingMode: "user"`)
- Face guide overlay for positioning (oval outline, eye/mouth/chin markers)
- Drag to position face within guide
- Zoom controls (0.5x–2x), rotate controls (±15° steps), reset
- Texture applied to 3D head sphere with UV offset/repeat/rotation
- Hair renders as back-cap accent when face texture is active
- "Customize Appearance" button on AgentCard opens the flow

## What was verified

- [x] **Build succeeds** — `npm run build` passes
- [x] **FaceCapture component** — upload, camera, capture, adjustment UI all present
- [x] **Texture projection** — THREE.Texture with offset/repeat/rotation applied to head material
- [x] **4-chart HD engine** — unchanged, still working
- [x] **Humanoid avatars** — deterministic appearance from seed
- [x] **3D scene** — village, terrain, trees, rocks, houses
- [x] **Phone-first UI** — touch-friendly controls throughout

## What was NOT verified / known limits

- [ ] **3D screenshot** — sandbox WebGL uncertain; build passes but not visually confirmed
- [ ] **Camera access** — requires HTTPS or localhost; permission denied handling not tested
- [ ] **Face detection** — no automatic face detection; user must manually align
- [ ] **Texture wrapping** — sphere UV mapping may stretch at poles
- [ ] **Blend edges** — no alpha blending between face texture and skin tone
- [ ] **Persistence** — face texture not saved; lost on refresh
- [ ] **Multiple agents** — only selected agent gets face texture
- [ ] **AUTOLING** — not integrated
- [ ] **Save/load** — no persistence

## Architecture

- **Frontend:** React 18 + TypeScript + Vite + Tailwind CSS + shadcn/ui
- **3D:** Three.js + @react-three/fiber + @react-three/drei
- **HD Engine:** 4-chart system (Draconic/Tropical/Sidereal)
- **Face Morph:** Photo → THREE.Texture → sphere UV mapping
- **Theme:** Violet/cyan (Sovereign Orchestrator)

## Files

- Source: `/mnt/agents/output/DesignGrove-r2.3-source.zip`
- Runtime: Kimi version card `f1f10ba`

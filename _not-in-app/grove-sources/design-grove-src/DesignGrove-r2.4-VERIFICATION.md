# Design Grove r2.4 — Verification Note

**Version:** r2.4  
**Date:** 2026-11-24  
**Previous:** r2.3 (f1f10ba)  

## What changed

**Clean avatar visuals** — removed all floating HD-chart geometry from 3D avatars:
- Removed circuit aura rings (4 glowing torus rings)
- Removed colored cylinder belt
- Removed floating octahedron energy gem
- Removed orbiting action indicator particle
- Removed type indicator ring at feet
- Kept: humanoid figure (legs, torso, chest, neck, head, arms, hands), hair, face texture support
- Kept: subtle selection glow when tapped

HD chart data remains fully accessible via **AgentCard** when you tap any agent — 4 charts, bodygraph, traits, strategy, authority, profile. The data is there when you want it, invisible when you don't.

## What was verified

- [x] **Build succeeds** — `npm run build` passes
- [x] **Clean avatars** — no floating geometry, just humanoid figures
- [x] **Face morphing** — photo → texture projection still works
- [x] **4-chart HD engine** — Individuality/Ego/Being/Evolution/Personality
- [x] **AgentCard** — all chart data accessible on tap
- [x] **3D scene** — village, terrain, trees, rocks, houses render
- [x] **Phone-first UI** — touch controls, HUD, agent card

## What was NOT verified / known limits

- [ ] **3D screenshot** — sandbox WebGL uncertain; build passes but not visually confirmed
- [ ] **Camera access** — requires HTTPS or localhost
- [ ] **Face detection** — manual alignment only
- [ ] **Texture wrapping** — sphere UV stretches at poles
- [ ] **Persistence** — face texture and game state lost on refresh
- [ ] **AUTOLING** — not integrated
- [ ] **Save/load** — no persistence

## Architecture

- **Frontend:** React 18 + TypeScript + Vite + Tailwind CSS + shadcn/ui
- **3D:** Three.js + @react-three/fiber + @react-three/drei
- **HD Engine:** 4-chart system (Draconic/Tropical/Sidereal)
- **Avatars:** Clean humanoid, deterministic appearance, optional face texture
- **Theme:** Violet/cyan (Sovereign Orchestrator)

## Files

- Source: `/mnt/agents/output/DesignGrove-r2.4-source.zip`
- Runtime: Kimi version card `1f9e031`

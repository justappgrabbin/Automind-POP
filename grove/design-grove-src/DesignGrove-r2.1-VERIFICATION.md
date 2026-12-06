# Design Grove r2.1 — Verification Note

**Version:** r2.1  
**Date:** 2026-11-24  
**Previous:** r2.0 (6e6275d)  

## What changed

**4-Chart HD Engine** — replaced single-chart system with the 4-layer architecture:

| Chart | Zodiac | Dimension | Function |
|-------|--------|-----------|----------|
| Individuality | Draconic Tropical Mean | Where — Movement | Soul direction, gate resonance |
| Ego | Draconic Tropical Mean | Why — Design | Material will, ego force |
| Being | Tropical | When — Body | Present experience, embodiment |
| Evolution | Sidereal | What — Mind | Growth trajectory, mental field |
| **Personality** | **Emergent** | **Who — Space** | **Interplay of all 4 charts** |

Personality gates = gates appearing in 2+ charts (resonance). Type/Authority/Profile from Personality chart. Agent traits derive from all 4 charts + emergent Personality.

## What was verified

- [x] **Build succeeds** — `npm run build` completes without errors
- [x] **4 zodiac systems** — tropical, sidereal (Lahiri), draconic (mean node) all calculate
- [x] **4 sub-charts** — Individuality, Ego, Being, Evolution each with own type/authority
- [x] **Emergent Personality** — gate resonance across 4 charts creates Personality
- [x] **Agent traits** — individualityDrive, egoWill, beingPresence, evolutionGrowth + core traits
- [x] **AgentCard displays all 4 charts** with dimension labels (Where/Why/When/What/Who)
- [x] **3D scene** — unchanged, still renders village + agents
- [x] **PWA support** — manifest, icons, theme-color

## What was NOT verified / known limits

- [ ] **3D screenshot** — sandbox browser WebGL uncertain; build passes but not visually confirmed
- [ ] **Mobile touch** — designed for touch, not tested on device
- [ ] **True vs Mean node** — only mean node used for draconic
- [ ] **Planetary positions** — simplified; only Sun/Earth/nodes approximated
- [ ] **AUTOLING** — not yet integrated
- [ ] **Save/load** — no persistence
- [ ] **Agent social dynamics** — basic proximity detection only

## Architecture

- **Frontend:** React 18 + TypeScript + Vite + Tailwind CSS + shadcn/ui
- **3D:** Three.js + @react-three/fiber + @react-three/drei
- **HD Engine:** 4-chart system, deterministic, no external ephemeris
- **Theme:** Violet/cyan (Sovereign Orchestrator)
- **Stack:** Linux-native semantic substrate with JS interface only

## Files

- Source: `/mnt/agents/output/DesignGrove-r2.1-source.zip`
- Runtime: Kimi version card (pending save)

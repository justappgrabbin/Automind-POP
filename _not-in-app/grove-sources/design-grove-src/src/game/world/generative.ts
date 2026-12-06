/**
 * Generative Builder — architecture grown from a chart.
 *
 * Every structure the player's agent raises is grown, not placed: the
 * chart is the seed program, the building is its expression. Same chart
 * + same work item → same building, every time. The bodygraph becomes
 * the blueprint:
 *
 *   motors (Sacral/Heart/SolarPlexus/Root) → how tall it dares to grow
 *   Throat defined                        → a spire (manifestation point)
 *   G center defined                      → symmetry (identity in form)
 *   dominant circuit                      → the palette family
 *   personality/design Sun lines          → roof character
 *   gate count across dimensions          → ornament density
 *   the work item's own digest            → the footprint
 */

import type { HDChart } from "../hd/chart";

export interface BuildDNA {
  footprint: "square" | "round" | "hex";
  floors: number;            // 1–6
  floorTaper: number;        // how much each floor narrows
  spire: boolean;
  spireHeight: number;
  symmetry: boolean;
  palette: { wall: string; trim: string; roof: string; glow: string };
  windowsPerFloor: number;   // 0–6
  ornaments: number;         // 0–8 small scatter elements
  scale: number;
}

const CIRCUIT_PALETTES: Record<string, { wall: string; trim: string; roof: string; glow: string }> = {
  Understanding: { wall: "#4a5a8a", trim: "#8a9ac4", roof: "#2a3350", glow: "#6a8aff" },
  Sensing:       { wall: "#8a6a4a", trim: "#c4a077", roof: "#5a4030", glow: "#ffb066" },
  Knowing:       { wall: "#5a4a7a", trim: "#a08ac4", roof: "#3a2a50", glow: "#b47aff" },
  Ego:           { wall: "#8a4a4a", trim: "#c48a7a", roof: "#5a2a2a", glow: "#ff8a6a" },
  Integration:   { wall: "#3a6a5a", trim: "#7ab49a", roof: "#2a4a3a", glow: "#66ffb0" },
};

function hashStr(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
  return h >>> 0;
}

function prng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function growDNA(chart: HDChart | null, seedKey: string): BuildDNA {
  const rand = prng(hashStr(seedKey) ^ (chart ? hashStr(chart.being.activations.map(a => `${a.body}${a.position.gate}.${a.position.line}`).join("|")) : 7));

  // chart-derived quantities (defaults when no chart is spawned yet)
  const centers = chart?.being.centers ?? [];
  const def = (n: string) => centers.find(c => c.name === n)?.defined ?? false;
  const motors = ["Sacral", "Heart", "SolarPlexus", "Root"].filter(def).length;
  const throat = def("Throat");
  const gCenter = def("G");

  const sunP = chart?.being.activations.find(a => a.body === "Sun" && a.side === "personality");
  const sunD = chart?.being.activations.find(a => a.body === "Sun" && a.side === "design");

  const circuitCounts: Record<string, number> = {};
  for (const ch of chart?.being.definedChannels ?? []) {
    circuitCounts[ch.circuit] = (circuitCounts[ch.circuit] || 0) + 1;
  }
  const dominantCircuit = Object.entries(circuitCounts).sort((a, b) => b[1] - a[1])[0]?.[0] ?? "Understanding";
  const palette = CIRCUIT_PALETTES[dominantCircuit] ?? CIRCUIT_PALETTES.Understanding;

  const gateCount = chart
    ? chart.individuality.activations.length + chart.ego.activations.length + chart.being.activations.length
    : 26;

  const footprints: BuildDNA["footprint"][] = ["square", "round", "hex"];

  return {
    footprint: footprints[Math.floor(rand() * 3)],
    floors: 1 + motors + Math.floor(rand() * 2),               // motors = ambition
    floorTaper: 0.85 + rand() * 0.1,
    spire: throat,                                              // manifestation point
    spireHeight: throat ? 0.8 + rand() * 1.4 : 0,
    symmetry: gCenter,                                          // identity in form
    palette: { wall: palette.wall, trim: palette.trim, roof: palette.roof, glow: palette.glow },
    windowsPerFloor: Math.min(6, (sunP?.position.line ?? 2) + (sunD?.position.line ?? 2) - 2),
    ornaments: Math.min(8, Math.floor(gateCount / 12) + Math.floor(rand() * 3)),
    scale: 0.9 + rand() * 0.4,
  };
}

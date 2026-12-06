/**
 * 4-Chart HD Calculation Engine
 * Individuality: Draconic Tropical Mean (Where — Movement)
 * Ego: Draconic Tropical Mean (Why — Design)
 * Being: Tropical (When — Body)
 * Evolution: Sidereal (What — Mind)
 * Personality: emergent from interplay (Who — Space)
 */

import {
  tropicalSunLongitude,
  meanNodeLongitude,
  tropicalToSidereal,
  tropicalToDraconic,
  longitudeToGate,
  profile,
  type GatePosition,
} from "./ephemeris";
import { getGate } from "./gates";
import { CHANNELS } from "./channels";
import { CENTERS } from "./centers";

export interface ChartGate {
  number: number;
  line: number;
  color: number;
  tone: number;
  base: number;
  center: string;
  circuit: string;
  isPersonality: boolean;
  isDesign: boolean;
}

export interface ChartChannel {
  gate1: number;
  gate2: number;
  name: string;
  circuit: string;
  centers: [string, string];
}

export interface ChartCenter {
  name: string;
  defined: boolean;
  gates: number[];
  color: string;
}

export type HDType = "Generator" | "Manifesting Generator" | "Projector" | "Manifestor" | "Reflector";
export type Authority =
  | "Sacral"
  | "Emotional"
  | "Splenic"
  | "Ego"
  | "Self Projected"
  | "Mental"
  | "Lunar"
  | "No Authority";

export interface SubChart {
  name: string;
  zodiac: "tropical" | "sidereal" | "draconic";
  gates: ChartGate[];
  definedChannels: ChartChannel[];
  centers: ChartCenter[];
  type: HDType;
  authority: Authority;
  profile: string;
}

export interface HDChart {
  birthDate: string;
  birthYear: number;
  birthMonth: number;
  birthDay: number;
  birthHour: number;
  birthMinute: number;
  individuality: SubChart;  // Draconic Tropical Mean — Where — Movement
  ego: SubChart;            // Draconic Tropical Mean — Why — Design
  being: SubChart;          // Tropical — When — Body
  evolution: SubChart;      // Sidereal — What — Mind
  personality: SubChart;    // Emergent — Who — Space
  allGates: ChartGate[];
  definedChannels: ChartChannel[];
  centers: ChartCenter[];
  type: HDType;
  authority: Authority;
  profile: string;
  definition: string;
}

// === Helpers ===

function birthHash(year: number, month: number, day: number, hour: number, minute: number): number {
  let h = 2166136261;
  const data = [year, month, day, hour, minute];
  for (const v of data) {
    h ^= v;
    h += (h << 1) + (h << 4) + (h << 7) + (h << 8) + (h << 24);
  }
  return Math.abs(h);
}

function seededRandom(seed: number): () => number {
  let s = seed;
  return () => {
    s = (s * 16807 + 0) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

function buildSubChart(
  name: string,
  zodiac: "tropical" | "sidereal" | "draconic",
  gatePositions: GatePosition[],
  isPersonality: boolean
): SubChart {
  const activatedGates = new Map<number, ChartGate>();

  for (const gp of gatePositions) {
    const g = getGate(gp.gate);
    if (!g) continue;
    const existing = activatedGates.get(gp.gate);
    if (existing) {
      existing.isPersonality = existing.isPersonality || isPersonality;
      existing.isDesign = existing.isDesign || !isPersonality;
    } else {
      activatedGates.set(gp.gate, {
        number: gp.gate,
        line: gp.line,
        color: gp.color,
        tone: gp.tone,
        base: gp.base,
        center: g.center,
        circuit: g.circuit,
        isPersonality: isPersonality,
        isDesign: !isPersonality,
      });
    }
  }

  const allGates = Array.from(activatedGates.values());
  const gateNumbers = allGates.map(g => g.number);

  const definedChannels: ChartChannel[] = [];
  for (const ch of CHANNELS) {
    if (gateNumbers.includes(ch.gate1) && gateNumbers.includes(ch.gate2)) {
      definedChannels.push({
        gate1: ch.gate1,
        gate2: ch.gate2,
        name: ch.name,
        circuit: ch.circuit,
        centers: ch.centers,
      });
    }
  }

  const definedCenterNames = new Set<string>();
  for (const ch of definedChannels) {
    definedCenterNames.add(ch.centers[0]);
    definedCenterNames.add(ch.centers[1]);
  }

  const centers: ChartCenter[] = CENTERS.map(c => ({
    name: c.name,
    defined: definedCenterNames.has(c.name),
    gates: allGates.filter(g => g.center === c.name).map(g => g.number),
    color: c.color,
  }));

  // Type detection
  const hasSacral = definedCenterNames.has("Sacral");
  const hasSolarPlexus = definedCenterNames.has("SolarPlexus");
  const hasHeart = definedCenterNames.has("Heart");
  const hasThroat = definedCenterNames.has("Throat");
  const hasG = definedCenterNames.has("G");

  let type: HDType = "Reflector";
  if (hasSacral) {
    const motorToThroat = (hasHeart || hasSolarPlexus) && hasThroat;
    type = motorToThroat ? "Manifesting Generator" : "Generator";
  } else if (hasThroat && (hasSolarPlexus || hasHeart)) {
    type = "Manifestor";
  } else if (hasThroat && hasG) {
    type = "Projector";
  } else if (definedCenterNames.size === 0) {
    type = "Reflector";
  } else if (!hasSacral && hasThroat) {
    type = "Manifestor";
  } else if (!hasSacral) {
    type = "Projector";
  }

  // Authority
  let authority: Authority = "No Authority";
  if (hasSolarPlexus) authority = "Emotional";
  else if (hasSacral) authority = "Sacral";
  else if (definedCenterNames.has("Spleen")) authority = "Splenic";
  else if (hasHeart) authority = "Ego";
  else if (hasG) authority = "Self Projected";
  else if (definedCenterNames.has("Ajna") || definedCenterNames.has("Head")) authority = "Mental";
  else if (type === "Reflector") authority = "Lunar";

  const sunGate = allGates.find(g => g.isPersonality) || allGates[0];
  const designGate = allGates.find(g => g.isDesign) || allGates[1] || allGates[0];
  const prof = profile(sunGate.line, designGate.line);

  return { name, zodiac, gates: allGates, definedChannels, centers, type, authority, profile: prof };
}

// === Main Calculation ===

export function calculateChart(
  year: number,
  month: number,
  day: number,
  hour: number = 12,
  minute: number = 0
): HDChart {
  const seed = birthHash(year, month, day, hour, minute);
  const rng = seededRandom(seed);

  const randGate = () => Math.floor(rng() * 64) + 1;

  // Base longitudes
  const tSun = tropicalSunLongitude(year, month, day, hour, minute);
  const meanNode = meanNodeLongitude(year, month, day, hour, minute);

  // === 1. Individuality Chart (Draconic Tropical Mean) ===
  const indSun = tropicalToDraconic(tSun, meanNode);
  const indEarth = (indSun + 180) % 360;
  const indGates = [
    longitudeToGate(indSun, "draconic"),
    longitudeToGate(indEarth, "draconic"),
    longitudeToGate((indSun + 120) % 360, "draconic"), // trine
    longitudeToGate((indSun + 240) % 360, "draconic"), // trine
    longitudeToGate(randGate() * 5.625, "draconic"),
    longitudeToGate(randGate() * 5.625, "draconic"),
  ];

  // === 2. Ego Chart (Draconic Tropical Mean) ===
  // Ego uses same draconic frame but different phase offset (square to individuality)
  const egoSun = (indSun + 90) % 360;
  const egoEarth = (egoSun + 180) % 360;
  const egoGates = [
    longitudeToGate(egoSun, "draconic"),
    longitudeToGate(egoEarth, "draconic"),
    longitudeToGate((egoSun + 150) % 360, "draconic"),
    longitudeToGate((egoSun + 210) % 360, "draconic"),
    longitudeToGate(randGate() * 5.625, "draconic"),
    longitudeToGate(randGate() * 5.625, "draconic"),
  ];

  // === 3. Being Chart (Tropical) ===
  const beingSun = tSun;
  const beingEarth = (tSun + 180) % 360;
  const beingGates = [
    longitudeToGate(beingSun, "tropical"),
    longitudeToGate(beingEarth, "tropical"),
    longitudeToGate((beingSun + 120) % 360, "tropical"),
    longitudeToGate((beingSun + 240) % 360, "tropical"),
    longitudeToGate(randGate() * 5.625, "tropical"),
    longitudeToGate(randGate() * 5.625, "tropical"),
  ];

  // === 4. Evolution Chart (Sidereal) ===
  const evoSun = tropicalToSidereal(tSun, year);
  const evoEarth = (evoSun + 180) % 360;
  const evoGates = [
    longitudeToGate(evoSun, "sidereal"),
    longitudeToGate(evoEarth, "sidereal"),
    longitudeToGate((evoSun + 120) % 360, "sidereal"),
    longitudeToGate((evoSun + 240) % 360, "sidereal"),
    longitudeToGate(randGate() * 5.625, "sidereal"),
    longitudeToGate(randGate() * 5.625, "sidereal"),
  ];

  // === 5. Personality (Emergent from Interplay) ===
  // Personality gates = intersection/harmonic of all 4 charts
  // Find gates that appear in multiple charts (resonance)
  const allGateCounts = new Map<number, number>();
  const allGatePositions = new Map<number, GatePosition>();

  for (const gp of [...indGates, ...egoGates, ...beingGates, ...evoGates]) {
    allGateCounts.set(gp.gate, (allGateCounts.get(gp.gate) || 0) + 1);
    if (!allGatePositions.has(gp.gate)) allGatePositions.set(gp.gate, gp);
  }

  // Personality gates = those appearing in 2+ charts (resonance)
  const personalityGateNums = Array.from(allGateCounts.entries())
    .filter(([_, count]) => count >= 2)
    .map(([num, _]) => num);

  // If fewer than 3 resonant gates, add highest-count ones
  if (personalityGateNums.length < 3) {
    const sorted = Array.from(allGateCounts.entries()).sort((a, b) => b[1] - a[1]);
    for (const [num, _] of sorted) {
      if (!personalityGateNums.includes(num)) personalityGateNums.push(num);
      if (personalityGateNums.length >= 6) break;
    }
  }

  const personalityGates = personalityGateNums
    .map(n => allGatePositions.get(n)!)
    .filter(Boolean);

  // Build all 5 sub-charts
  const individuality = buildSubChart("Individuality", "draconic", indGates, true);
  const ego = buildSubChart("Ego", "draconic", egoGates, true);
  const being = buildSubChart("Being", "tropical", beingGates, true);
  const evolution = buildSubChart("Evolution", "sidereal", evoGates, true);
  const personality = buildSubChart("Personality", "tropical", personalityGates, true);

  // Merge into master chart
  const mergedGateMap = new Map<number, ChartGate>();
  for (const chart of [individuality, ego, being, evolution, personality]) {
    for (const g of chart.gates) {
      const existing = mergedGateMap.get(g.number);
      if (existing) {
        existing.isPersonality = existing.isPersonality || g.isPersonality;
        existing.isDesign = existing.isDesign || g.isDesign;
      } else {
        mergedGateMap.set(g.number, { ...g });
      }
    }
  }

  const allGates = Array.from(mergedGateMap.values());
  const gateNumbers = allGates.map(g => g.number);

  const definedChannels: ChartChannel[] = [];
  for (const ch of CHANNELS) {
    if (gateNumbers.includes(ch.gate1) && gateNumbers.includes(ch.gate2)) {
      definedChannels.push({
        gate1: ch.gate1,
        gate2: ch.gate2,
        name: ch.name,
        circuit: ch.circuit,
        centers: ch.centers,
      });
    }
  }

  const definedCenterNames = new Set<string>();
  for (const ch of definedChannels) {
    definedCenterNames.add(ch.centers[0]);
    definedCenterNames.add(ch.centers[1]);
  }

  const centers: ChartCenter[] = CENTERS.map(c => ({
    name: c.name,
    defined: definedCenterNames.has(c.name),
    gates: allGates.filter(g => g.center === c.name).map(g => g.number),
    color: c.color,
  }));

  // Master type/authority from personality (primary)
  const type = personality.type;
  const authority = personality.authority;
  const prof = personality.profile;

  const definition = definedChannels.length === 0
    ? "no definition"
    : definedChannels.length <= 2
    ? "single"
    : definedChannels.length <= 4
    ? "split"
    : definedChannels.length <= 6
    ? "triple"
    : "quadruple";

  return {
    birthDate: `${year}-${month}-${day} ${hour}:${minute}`,
    birthYear: year,
    birthMonth: month,
    birthDay: day,
    birthHour: hour,
    birthMinute: minute,
    individuality,
    ego,
    being,
    evolution,
    personality,
    allGates,
    definedChannels,
    centers,
    type,
    authority,
    profile: prof,
    definition,
  };
}

// Quick chart from a seed string
export function chartFromSeed(seed: string): HDChart {
  let hash = 0;
  for (let i = 0; i < seed.length; i++) {
    hash = ((hash << 5) - hash + seed.charCodeAt(i)) | 0;
  }
  const absHash = Math.abs(hash);
  const year = 1950 + (absHash % 70);
  const month = 1 + (absHash % 12);
  const day = 1 + (absHash % 28);
  const hour = absHash % 24;
  return calculateChart(year, month, day, hour, 0);
}

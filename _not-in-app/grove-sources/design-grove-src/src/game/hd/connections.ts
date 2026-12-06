/**
 * Connections — how two charts touch.
 *
 * Human Design is not a solo sport. When two charts meet:
 *  - Electromagnetic: one carries gate N, the other carries its harmonic
 *    gate M — together they complete a channel that belongs to NEITHER
 *    alone. Sparks. The function call executes across two bodies.
 *  - Companionship: both carry the same full channel — recognition.
 *  - Split bridging: a split-definition chart has islands of circuitry;
 *    another chart's channels can bridge the gap and make them feel whole.
 *  - Incarnation cross: the life theme, from the Sun/Earth gates and
 *    profile — what this agent is FOR.
 */

import { CHANNELS } from "./channels";
import type { HDChart } from "./chart";

export interface Connection {
  channelName: string;
  circuit: string;
  gates: [number, number];
  kind: "electromagnetic" | "companionship";
}

function gateSet(chart: HDChart): Set<number> {
  // the Being layer is the classical bodygraph — that's the circuitry
  // that meets other people
  return new Set(chart.being.activations.map(a => a.position.gate));
}

export function connectionsBetween(a: HDChart, b: HDChart): Connection[] {
  const gatesA = gateSet(a);
  const gatesB = gateSet(b);
  const out: Connection[] = [];
  for (const ch of CHANNELS) {
    const aHas1 = gatesA.has(ch.gate1), aHas2 = gatesA.has(ch.gate2);
    const bHas1 = gatesB.has(ch.gate1), bHas2 = gatesB.has(ch.gate2);
    if (aHas1 && aHas2 && bHas1 && bHas2) {
      out.push({ channelName: ch.name, circuit: ch.circuit, gates: [ch.gate1, ch.gate2], kind: "companionship" });
    } else if ((aHas1 && bHas2 && !bHas1) || (bHas1 && aHas2 && !aHas1)) {
      out.push({ channelName: ch.name, circuit: ch.circuit, gates: [ch.gate1, ch.gate2], kind: "electromagnetic" });
    }
  }
  return out;
}

// === Definition splits ===
// Defined centers form a graph through channels. Islands = splits.
export function definitionComponents(chart: HDChart): string[][] {
  const channels = chart.being.definedChannels;
  if (channels.length === 0) return [];
  const parent = new Map<string, string>();
  const find = (x: string): string => {
    if (!parent.has(x)) parent.set(x, x);
    if (parent.get(x) !== x) parent.set(x, find(parent.get(x)!));
    return parent.get(x)!;
  };
  const union = (x: string, y: string) => parent.set(find(x), find(y));
  for (const ch of channels) union(ch.centers[0], ch.centers[1]);
  const groups = new Map<string, string[]>();
  const centers = new Set<string>();
  for (const ch of channels) { centers.add(ch.centers[0]); centers.add(ch.centers[1]); }
  for (const c of centers) {
    const root = find(c);
    groups.set(root, [...(groups.get(root) ?? []), c]);
  }
  return [...groups.values()];
}

// Does chart B bridge chart A's split? (B's channels connect A's islands)
export function bridgesSplit(a: HDChart, b: HDChart): boolean {
  const comps = definitionComponents(a);
  if (comps.length < 2) return false;
  const island = new Map<string, number>();
  comps.forEach((centers, i) => centers.forEach(c => island.set(c, i)));
  for (const ch of b.being.definedChannels) {
    const i1 = island.get(ch.centers[0]);
    const i2 = island.get(ch.centers[1]);
    if (i1 !== undefined && i2 !== undefined && i1 !== i2) return true;
  }
  return false;
}

// === Incarnation cross ===
// Type from profile (declared mapping); quarter from where the
// personality Sun sits on the wheel; the four gates are the Sun/Earth
// pair of personality and design in the Being layer.
const CROSS_TYPE: Record<string, string> = {
  "1/3": "Right Angle", "1/4": "Right Angle", "2/4": "Right Angle",
  "2/5": "Right Angle", "3/5": "Right Angle", "3/6": "Right Angle",
  "4/6": "Right Angle",
  "4/1": "Juxtaposition",
  "5/1": "Left Angle", "5/2": "Left Angle", "6/2": "Left Angle", "6/3": "Left Angle",
};
const QUARTERS = ["Initiation", "Civilization", "Duality", "Mutation"];

export interface IncarnationCross {
  type: string;
  quarter: string;
  gates: { sunP: number; earthP: number; sunD: number; earthD: number };
  description: string;
}

export function incarnationCross(chart: HDChart): IncarnationCross | null {
  const sunP = chart.being.activations.find(a => a.body === "Sun" && a.side === "personality");
  const earthP = chart.being.activations.find(a => a.body === "Earth" && a.side === "personality");
  const sunD = chart.being.activations.find(a => a.body === "Sun" && a.side === "design");
  const earthD = chart.being.activations.find(a => a.body === "Earth" && a.side === "design");
  if (!sunP || !earthP || !sunD || !earthD) return null;

  const type = CROSS_TYPE[chart.personality.profile] ?? "Right Angle";
  // the wheel begins at gate 41 (≈302° tropical); quarter = 90° arc from there
  const offset = ((sunP.position.longitude - 302) % 360 + 360) % 360;
  const quarter = QUARTERS[Math.min(3, Math.floor(offset / 90))];

  return {
    type,
    quarter,
    gates: { sunP: sunP.position.gate, earthP: earthP.position.gate, sunD: sunD.position.gate, earthD: earthD.position.gate },
    description: `${type} Cross, Quarter of ${quarter} — Sun ${sunP.position.gate}/${sunD.position.gate}, Earth ${earthP.position.gate}/${earthD.position.gate}`,
  };
}

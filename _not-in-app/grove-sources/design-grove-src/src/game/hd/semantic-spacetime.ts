/**
 * Semantic Spacetime Engine
 * Based on Mark Burgess's "Spacetimes with Semantics" (arxiv:1509.08981)
 *
 * Core principles:
 * - Spacetime emerges from agent interactions, not pre-existing
 * - Agents are irreducible points with scalar (material) and vector (adjacency) properties
 * - Adjacency = directed promise between agents
 * - 4 relationship types: equivalence, containment, expression, sequence
 * - Coarse-graining creates super-agents (centers from gates)
 * - Knowledge = iterated equilibrium between observer and observed
 */

import type { HDChart } from "./chart";

// === Semantic Spacetime Primitives ===

export interface SemanticPoint {
  id: string;
  scalar: number;        // material magnitude (gate strength)
  vector: number[];      // adjacency direction (channel connections)
  address: number[];     // hierarchical address [dimension, planet, zodiac, gate, line, color, tone, base]
  quality: number;       // intrinsic quality from coordinate
  promises: Promise[];   // outgoing directed promises
  received: Promise[];   // incoming promises
}

export interface Promise {
  from: string;
  to: string;
  type: "equivalence" | "containment" | "expression" | "sequence";
  strength: number;
  polarity: "harmonic" | "dissonant";
}

export interface SuperAgent {
  id: string;
  name: string;
  points: string[];      // member gate IDs
  collectiveScalar: number;
  boundary: string[];    // boundary points (channels to other super-agents)
}

// === HD to Semantic Spacetime Mapping ===

export function chartToSpacetime(chart: HDChart): {
  points: Map<string, SemanticPoint>;
  superAgents: Map<string, SuperAgent>;
  adjacencyMatrix: number[][];
} {
  const points = new Map<string, SemanticPoint>();
  const superAgents = new Map<string, SuperAgent>();

  // Create semantic points from all gates across 4 charts + personality
  const allCharts = [
    { name: "individuality", chart: chart.individuality },
    { name: "ego", chart: chart.ego },
    { name: "being", chart: chart.being },
    { name: "evolution", chart: chart.evolution },
    { name: "personality", chart: chart.personality },
  ];

  for (const { name, chart: subChart } of allCharts) {
    for (const gate of subChart.gates) {
      const pointId = `${name}-${gate.number}`;

      // Scalar = line quality (1-6 normalized)
      const scalar = gate.line / 6;

      // Vector = which channels this gate participates in
      const vector = gate.number <= 64 ? [gate.number] : [0];

      // Address = [dimension, gate, line, color, tone, base]
      const address = [
        name === "individuality" ? 0 : name === "ego" ? 1 : name === "being" ? 2 : name === "evolution" ? 3 : 4,
        gate.number,
        gate.line,
        gate.color,
        gate.tone,
        gate.base,
      ];

      // Quality from coordinate (deterministic from address)
      const quality = (gate.line * 0.3 + gate.color * 0.2 + gate.tone * 0.2 + gate.base * 0.3) / 6;

      points.set(pointId, {
        id: pointId,
        scalar,
        vector,
        address,
        quality,
        promises: [],
        received: [],
      });
    }

    // Create super-agent from center
    for (const center of subChart.centers) {
      if (!center.defined) continue;
      const superId = `${name}-${center.name}`;
      const memberPoints = center.gates.map(g => `${name}-${g}`);
      const collectiveScalar = memberPoints.reduce((sum, pid) => {
        const p = points.get(pid);
        return sum + (p?.scalar || 0);
      }, 0) / Math.max(1, memberPoints.length);

      superAgents.set(superId, {
        id: superId,
        name: center.name,
        points: memberPoints,
        collectiveScalar,
        boundary: [], // will fill with channel connections
      });
    }
  }

  // Create promises from channels
  for (const { name, chart: subChart } of allCharts) {
    for (const channel of subChart.definedChannels) {
      const p1 = `${name}-${channel.gate1}`;
      const p2 = `${name}-${channel.gate2}`;

      const promiseType = determinePromiseType(channel.circuit);
      const strength = (points.get(p1)?.quality || 0.5) * (points.get(p2)?.quality || 0.5);
      const polarity = channel.circuit === "Integration" ? "harmonic" : "dissonant";

      // Directed promise p1 → p2
      points.get(p1)?.promises.push({
        from: p1,
        to: p2,
        type: promiseType,
        strength,
        polarity,
      });
      points.get(p2)?.received.push({
        from: p1,
        to: p2,
        type: promiseType,
        strength,
        polarity,
      });

      // Reverse promise p2 → p1 (channels are bidirectional in effect)
      points.get(p2)?.promises.push({
        from: p2,
        to: p1,
        type: promiseType,
        strength: strength * 0.8,
        polarity,
      });
      points.get(p1)?.received.push({
        from: p2,
        to: p1,
        type: promiseType,
        strength: strength * 0.8,
        polarity,
      });

      // Update super-agent boundaries
      const c1 = superAgents.get(`${name}-${channel.centers[0]}`);
      const c2 = superAgents.get(`${name}-${channel.centers[1]}`);
      if (c1 && !c1.boundary.includes(channel.centers[1])) c1.boundary.push(channel.centers[1]);
      if (c2 && !c2.boundary.includes(channel.centers[0])) c2.boundary.push(channel.centers[0]);
    }
  }

  // Build adjacency matrix
  const pointIds = Array.from(points.keys());
  const n = pointIds.length;
  const adjacencyMatrix: number[][] = Array(n).fill(0).map(() => Array(n).fill(0));
  const indexMap = new Map(pointIds.map((id, i) => [id, i]));

  for (const [id, point] of points) {
    for (const promise of point.promises) {
      const i = indexMap.get(id);
      const j = indexMap.get(promise.to);
      if (i !== undefined && j !== undefined) {
        adjacencyMatrix[i][j] = promise.strength;
      }
    }
  }

  return { points, superAgents, adjacencyMatrix };
}

function determinePromiseType(circuit: string): "equivalence" | "containment" | "expression" | "sequence" {
  // Map circuits to promise types
  switch (circuit) {
    case "Integration": return "equivalence";   // self-contained, equivalent states
    case "Understanding": return "containment"; // logical containment
    case "Knowing": return "expression";        // expressive output
    case "Sensing": return "sequence";          // temporal sequence
    case "Ego": return "containment";           // ego containment
    default: return "equivalence";
  }
}

// === Spacetime Field Dynamics ===

export interface SpacetimeField {
  points: Map<string, SemanticPoint>;
  superAgents: Map<string, SuperAgent>;
  time: number;
  fieldStrength: number;
}

export function evolveSpacetime(
  field: SpacetimeField,
  deltaTime: number
): SpacetimeField {
  const newPoints = new Map(field.points);
  const newSuperAgents = new Map(field.superAgents);

  // Each point evolves based on promises received
  for (const [, point] of newPoints) {
    let scalarDelta = 0;

    for (const promise of point.received) {
      const source = newPoints.get(promise.from);
      if (!source) continue;

      // Promise influence: source scalar flows to this point
      const influence = promise.strength * source.scalar * deltaTime;
      if (promise.polarity === "harmonic") {
        scalarDelta += influence * 0.1;
      } else {
        scalarDelta -= influence * 0.05; // dissonant promises drain
      }
    }

    // Decay toward baseline
    const baseline = point.quality * 0.5;
    const decay = (point.scalar - baseline) * 0.01 * deltaTime;

    point.scalar = Math.max(0, Math.min(1, point.scalar + scalarDelta - decay));
  }

  // Super-agents update from member points
  for (const [, superAgent] of newSuperAgents) {
    const memberScalars = superAgent.points
      .map(pid => newPoints.get(pid)?.scalar || 0)
      .filter(s => s > 0);

    superAgent.collectiveScalar = memberScalars.length > 0
      ? memberScalars.reduce((a, b) => a + b, 0) / memberScalars.length
      : 0;
  }

  // Field strength = total promise strength
  let totalStrength = 0;
  for (const point of newPoints.values()) {
    for (const promise of point.promises) {
      totalStrength += promise.strength;
    }
  }

  return {
    points: newPoints,
    superAgents: newSuperAgents,
    time: field.time + deltaTime,
    fieldStrength: totalStrength / Math.max(1, newPoints.size),
  };
}

// === Agent Behavior from Spacetime ===

export function deriveBehaviorFromSpacetime(
  field: SpacetimeField,
  _agentChart: HDChart
): {
  activity: string;
  energy: number;
  socialPull: number;
  stress: number;
  notes: string[];
} {
  const notes: string[] = [];

  // Get personality super-agent field strength
  const personalitySuper = field.superAgents.get("personality-G");
  const egoSuper = field.superAgents.get("ego-Heart");
  const beingSuper = field.superAgents.get("being-Root");
  const evolutionSuper = field.superAgents.get("evolution-Ajna");
  const individualitySuper = field.superAgents.get("individuality-Sacral");

  // Energy from Sacral + motor super-agents
  const sacralEnergy = individualitySuper?.collectiveScalar || 0.3;
  const motorEnergy = (
    (egoSuper?.collectiveScalar || 0) +
    (beingSuper?.collectiveScalar || 0)
  ) / 2;
  const energy = (sacralEnergy * 0.6 + motorEnergy * 0.4);

  // Social pull from G + Throat super-agents
  const socialPull = (
    (personalitySuper?.collectiveScalar || 0) +
    (field.superAgents.get("personality-Throat")?.collectiveScalar || 0)
  ) / 2;

  // Stress from undefined super-agents (low collective scalar = open to conditioning)
  const allSuperScalars = Array.from(field.superAgents.values()).map(s => s.collectiveScalar);
  const avgScalar = allSuperScalars.reduce((a, b) => a + b, 0) / Math.max(1, allSuperScalars.length);
  const undefinedCount = allSuperScalars.filter(s => s < avgScalar * 0.5).length;
  const stress = undefinedCount / Math.max(1, allSuperScalars.length);

  // Activity from dominant super-agent
  const supers = [
    { name: "creative", score: personalitySuper?.collectiveScalar || 0 },
    { name: "physical", score: individualitySuper?.collectiveScalar || 0 },
    { name: "social", score: socialPull },
    { name: "mental", score: evolutionSuper?.collectiveScalar || 0 },
    { name: "ego", score: egoSuper?.collectiveScalar || 0 },
  ].sort((a, b) => b.score - a.score);

  const activityMap: Record<string, string> = {
    creative: "creative_work",
    physical: "physical_labor",
    social: "social_gathering",
    mental: "learning",
    ego: "competing",
  };
  const activity = activityMap[supers[0].name] || "wandering";

  if (supers[0].score > 0.6) notes.push(`Strong ${supers[0].name} field`);
  if (stress > 0.5) notes.push("Open to conditioning — many undefined centers");

  return {
    activity,
    energy: Math.max(0, Math.min(1, energy)),
    socialPull: Math.max(0, Math.min(1, socialPull)),
    stress: Math.max(0, Math.min(1, stress)),
    notes,
  };
}

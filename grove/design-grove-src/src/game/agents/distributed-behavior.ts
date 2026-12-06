/**
 * Distributed Agent Behavior Engine
 * Based on Badalov (UMD 2026) + Burgess semantic spacetime
 *
 * Core principles:
 * - Fully distributed: no central controller, no scripted behavior
 * - Local feature vector: HD chart structural features + neighborhood distance features
 * - Gossip averaging: 5 rounds of local state exchange converges to consensus
 * - Shared weights: all agents use identical deterministic update function
 * - Behavior emerges from graph topology, not type-based scripts
 */

import type { Agent } from "./agent";

// === Feature Vector (Badalov Ch. 3) ===

export interface AgentFeatureVector {
  // 5D Structural features (from HD chart topology)
  definedCenterCount: number;      // δ(v) — degree of definition
  channelCount: number;            // active function calls
  circuitDiversity: number;        // λ(v) — unique circuits in channels
  motorCount: number;              // γ(v) — Sacral+Heart+SolarPlexus+Root defined
  undefinedCenterCount: number;    // openness to conditioning

  // 5D Distance features (from neighborhood)
  neighborCount: number;           // |N(v)|
  meanDistance: number;            // average distance to neighbors
  minDistance: number;             // closest neighbor
  maxDistance: number;             // farthest neighbor
  distanceSpread: number;          // std dev of distances
}

export function computeFeatureVector(
  agent: Agent,
  neighbors: Agent[]
): AgentFeatureVector {
  const chart = agent.chart;
  const personality = chart.personality;

  // Structural from HD chart
  const definedCenters = personality.centers.filter(c => c.defined);
  const motors = definedCenters.filter(c =>
    ["Sacral", "Heart", "SolarPlexus", "Root"].includes(c.name)
  );
  const circuits = new Set(personality.definedChannels.map(c => c.circuit));

  // Distance from neighborhood
  const distances = neighbors.map(n => {
    const dx = n.position[0] - agent.position[0];
    const dz = n.position[2] - agent.position[2];
    return Math.sqrt(dx * dx + dz * dz);
  });
  const meanDist = distances.length > 0
    ? distances.reduce((a, b) => a + b, 0) / distances.length
    : 0;
  const minDist = distances.length > 0 ? Math.min(...distances) : 0;
  const maxDist = distances.length > 0 ? Math.max(...distances) : 0;
  const variance = distances.length > 0
    ? distances.reduce((sum, d) => sum + Math.pow(d - meanDist, 2), 0) / distances.length
    : 0;

  return {
    definedCenterCount: definedCenters.length,
    channelCount: personality.definedChannels.length,
    circuitDiversity: circuits.size,
    motorCount: motors.length,
    undefinedCenterCount: 9 - definedCenters.length,
    neighborCount: neighbors.length,
    meanDistance: meanDist,
    minDistance: minDist,
    maxDistance: maxDist,
    distanceSpread: Math.sqrt(variance),
  };
}

// === Gossip Averaging (Badalov Ch. 4.2) ===

export interface GossipState {
  energy: number;
  mood: number;
  stress: number;
  activityAffinity: number; // scalar representing current activity pull
  socialPull: number;
  round: number;
}

export function gossipAverage(
  agent: Agent,
  neighbors: Agent[],
  currentRound: number
): GossipState {
  if (currentRound === 0) {
    // Round 0: broadcast own state
    return {
      energy: agent.state.energy,
      mood: agent.state.mood,
      stress: agent.state.stress,
      activityAffinity: agent.state.traits.energyLevel,
      socialPull: agent.state.traits.socialOrientation,
      round: 0,
    };
  }

  // Average own state with neighbor states
  let sumEnergy = agent.state.energy;
  let sumMood = agent.state.mood;
  let sumStress = agent.state.stress;
  let sumAffinity = agent.state.traits.energyLevel;
  let sumSocial = agent.state.traits.socialOrientation;
  let count = 1;

  for (const n of neighbors) {
    sumEnergy += n.state.energy;
    sumMood += n.state.mood;
    sumStress += n.state.stress;
    sumAffinity += n.state.traits.energyLevel;
    sumSocial += n.state.traits.socialOrientation;
    count++;
  }

  return {
    energy: sumEnergy / count,
    mood: sumMood / count,
    stress: sumStress / count,
    activityAffinity: sumAffinity / count,
    socialPull: sumSocial / count,
    round: currentRound,
  };
}

// === Distributed Update (Badalov Algorithm 1) ===

export interface DistributedUpdate {
  newEnergy: number;
  newMood: number;
  newStress: number;
  newAction: string;
  targetDirection: [number, number] | null; // [dx, dz] toward/away from neighbors
  gossipState: GossipState;
  conditioningNotes: string[];
}

export function distributedUpdate(
  agent: Agent,
  neighbors: Agent[],
  deltaTime: number,
  gossipRound: number
): DistributedUpdate {
  const notes: string[] = [];

  // Step 1: Compute local feature vector
  const features = computeFeatureVector(agent, neighbors);

  // Step 2: Gossip averaging (converges over 5 rounds)
  const gossip = gossipAverage(agent, neighbors, gossipRound);

  // Step 3: Conditioning from undefined centers (absorb from defined neighbors)
  const agentDefined = new Set(
    agent.chart.personality.centers.filter(c => c.defined).map(c => c.name)
  );

  let energy = gossip.energy;
  let mood = gossip.mood;
  let stress = gossip.stress;

  for (const neighbor of neighbors) {
    const neighborDefined = new Set(
      neighbor.chart.personality.centers.filter(c => c.defined).map(c => c.name)
    );

    // Find centers undefined in agent but defined in neighbor
    for (const centerName of neighborDefined) {
      if (!agentDefined.has(centerName)) {
        const dx = neighbor.position[0] - agent.position[0];
        const dz = neighbor.position[2] - agent.position[2];
        const dist = Math.sqrt(dx * dx + dz * dz);
        const proximity = Math.max(0, 1 - dist / 8);

        if (proximity > 0) {
          // Conditioning effect
          const effect = proximity * 0.05 * deltaTime;
          if (centerName === "Sacral") energy += effect;
          if (centerName === "SolarPlexus") mood += effect * 0.5;
          if (centerName === "Root") stress += effect * 0.3;
          if (centerName === "Heart") energy -= effect * 0.3; // overcommitment drain
          notes.push(`Conditioned by ${centerName}`);
        }
      }
    }
  }

  // Step 4: Determine action from feature vector (not scripted type)
  // Action emerges from: motor energy + social pull + undefined openness
  const motorEnergy = features.motorCount / 4;
  const socialPull = features.neighborCount > 0 ? gossip.socialPull : 0;
  const undefinedOpenness = features.undefinedCenterCount / 9;

  let newAction = "idle";
  let targetDirection: [number, number] | null = null;

  // High motor energy → physical activity
  if (motorEnergy > 0.6 && energy > 0.4) {
    newAction = "working";
    notes.push("Motor energy drives work");
  }
  // High social pull + neighbors → social activity
  else if (socialPull > 0.5 && features.neighborCount > 0) {
    newAction = "socializing";
    // Move toward nearest neighbor
    let nearest = neighbors[0];
    let minDist = Infinity;
    for (const n of neighbors) {
      const dx = n.position[0] - agent.position[0];
      const dz = n.position[2] - agent.position[2];
      const dist = Math.sqrt(dx * dx + dz * dz);
      if (dist < minDist) {
        minDist = dist;
        nearest = n;
      }
    }
    if (minDist > 1.5) {
      targetDirection = [nearest.position[0] - agent.position[0], nearest.position[2] - agent.position[2]];
    }
    notes.push("Social pull toward neighbors");
  }
  // Low energy → rest
  else if (energy < 0.2) {
    newAction = "resting";
    notes.push("Low energy — resting");
  }
  // High undefined openness + neighbors → seek solitude to avoid conditioning
  else if (undefinedOpenness > 0.6 && features.neighborCount > 2) {
    newAction = "solitude";
    // Move away from neighbors
    if (neighbors.length > 0) {
      let nearest = neighbors[0];
      let minDist = Infinity;
      for (const n of neighbors) {
        const dx = n.position[0] - agent.position[0];
        const dz = n.position[2] - agent.position[2];
        const dist = Math.sqrt(dx * dx + dz * dz);
        if (dist < minDist) {
          minDist = dist;
          nearest = n;
        }
      }
      if (minDist < 3) {
        targetDirection = [agent.position[0] - nearest.position[0], agent.position[2] - nearest.position[2]];
      }
    }
    notes.push("Seeking solitude — too open to conditioning");
  }
  // Default: wander based on feature vector
  else {
    newAction = "wandering";
    notes.push("Exploring environment");
  }

  // Energy depletion from activity
  if (newAction === "working") energy -= deltaTime * 0.1;
  if (newAction === "resting") energy += deltaTime * 0.2;
  if (newAction === "socializing") energy -= deltaTime * 0.03;

  return {
    newEnergy: Math.max(0, Math.min(1, energy)),
    newMood: Math.max(-1, Math.min(1, mood)),
    newStress: Math.max(0, Math.min(1, stress)),
    newAction,
    targetDirection,
    gossipState: gossip,
    conditioningNotes: notes,
  };
}

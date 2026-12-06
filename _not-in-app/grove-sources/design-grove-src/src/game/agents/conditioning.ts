/**
 * Center Conditioning System
 * Undefined centers absorb energy/pressure from nearby defined centers.
 * This is the core HD mechanic — you are conditioned by others' definition.
 */

import type { Agent } from "./agent";

export interface ConditioningEffect {
  center: string;
  sourceAgentId: string;
  strength: number; // 0-1, how much conditioning
  direction: "amplify" | "distort" | "stabilize";
}

// What each undefined center absorbs from defined ones
const CENTER_CONDITIONING: Record<string, { amplify: string; distort: string; stabilize: string }> = {
  Head: { amplify: "mental_pressure", distort: "overthinking", stabilize: "clarity" },
  Ajna: { amplify: "certainty", distort: "fixed_ideas", stabilize: "perspective" },
  Throat: { amplify: "expression", distort: "talking_too_much", stabilize: "articulation" },
  G: { amplify: "direction", distort: "identity_confusion", stabilize: "love" },
  Heart: { amplify: "willpower", distort: "overcommitment", stabilize: "worth" },
  SolarPlexus: { amplify: "emotional_depth", distort: "emotional_turbulence", stabilize: "emotional_clarity" },
  Sacral: { amplify: "energy", distort: "burnout", stabilize: "satisfaction" },
  Spleen: { amplify: "intuition", distort: "fear", stabilize: "survival_instinct" },
  Root: { amplify: "drive", distort: "stress", stabilize: "groundedness" },
};

export function calculateConditioning(
  agent: Agent,
  nearbyAgents: Agent[],
  maxDistance: number = 5
): ConditioningEffect[] {
  const effects: ConditioningEffect[] = [];

  const agentDefined = new Set(
    agent.chart.personality.centers.filter(c => c.defined).map(c => c.name)
  );

  for (const other of nearbyAgents) {
    if (other.id === agent.id) continue;

    const dx = other.position[0] - agent.position[0];
    const dz = other.position[2] - agent.position[2];
    const dist = Math.sqrt(dx * dx + dz * dz);

    if (dist > maxDistance) continue;

    // Closer = stronger conditioning
    const proximity = 1 - (dist / maxDistance);

    const otherDefined = new Set(
      other.chart.personality.centers.filter(c => c.defined).map(c => c.name)
    );

    // Find centers that are undefined in agent but defined in other
    for (const centerName of otherDefined) {
      if (!agentDefined.has(centerName)) {
        const strength = proximity * 0.8; // 0-0.8 based on distance

        // Direction depends on compatibility of circuits
        const agentCircuits = new Set(agent.chart.personality.definedChannels.map(c => c.circuit));
        const otherCircuits = new Set(other.chart.personality.definedChannels.map(c => c.circuit));

        let direction: "amplify" | "distort" | "stabilize" = "amplify";
        const sharedCircuits = [...agentCircuits].filter(c => otherCircuits.has(c));
        if (sharedCircuits.length > 0) {
          direction = "stabilize";
        } else if (agentCircuits.size === 0 || otherCircuits.size === 0) {
          direction = "distort";
        }

        effects.push({
          center: centerName,
          sourceAgentId: other.id,
          strength,
          direction,
        });
      }
    }
  }

  return effects;
}

// Apply conditioning effects to agent state
export function applyConditioning(
  currentEnergy: number,
  currentMood: number,
  currentStress: number,
  effects: ConditioningEffect[]
): { energy: number; mood: number; stress: number; notes: string[] } {
  let energy = currentEnergy;
  let mood = currentMood;
  let stress = currentStress;
  const notes: string[] = [];

  for (const effect of effects) {
    const cond = CENTER_CONDITIONING[effect.center];
    if (!cond) continue;

    const impact = effect.strength * 0.1;

    switch (effect.direction) {
      case "amplify":
        // Undefined center absorbs the defined quality
        if (effect.center === "Sacral") energy += impact;
        if (effect.center === "SolarPlexus") mood += impact * 0.5;
        if (effect.center === "Root") stress += impact * 0.3;
        notes.push(`Feeling ${cond.amplify} from proximity`);
        break;
      case "distort":
        // Conditioning creates pressure/distortion
        if (effect.center === "Sacral") energy -= impact * 0.5;
        if (effect.center === "SolarPlexus") mood -= impact * 0.7;
        stress += impact * 0.5;
        notes.push(`Experiencing ${cond.distort} from conditioning`);
        break;
      case "stabilize":
        // Compatible circuits create stability
        if (effect.center === "Sacral") energy += impact * 0.5;
        mood += impact * 0.3;
        stress -= impact * 0.2;
        notes.push(`Finding ${cond.stabilize} through connection`);
        break;
    }
  }

  return {
    energy: Math.max(0, Math.min(1, energy)),
    mood: Math.max(-1, Math.min(1, mood)),
    stress: Math.max(0, Math.min(1, stress)),
    notes,
  };
}

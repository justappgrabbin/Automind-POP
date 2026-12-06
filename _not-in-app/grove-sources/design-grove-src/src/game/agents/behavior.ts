/**
 * Chart-Driven Agent Behavior Engine
 * Behavior emerges from: gate affinities + center conditioning + channel resonance.
 * No scripted type-based if/else. The chart IS the program.
 */

import type { HDChart, HDType, Authority } from "../hd/chart";
import { getDominantActivity, getAffinitiesForGates, type Activity } from "./gate-behavior";
import { calculateConditioning, applyConditioning } from "./conditioning";
import type { Agent } from "./agent";

export interface AgentTraits {
  strategy: string;
  decisionStyle: string;
  rolePattern: string;
  energyLevel: number;
  emotionalDepth: number;
  intuitionStrength: number;
  willpower: number;
  mentalPressure: number;
  socialOrientation: number;
  dominantActivity: Activity;
  activityAffinities: Map<Activity, number>;
  dominantCircuit: string;
  individualityDrive: number;
  egoWill: number;
  beingPresence: number;
  evolutionGrowth: number;
}

export interface AgentState {
  traits: AgentTraits;
  currentAction: string;
  targetPosition: [number, number, number] | null;
  energy: number;
  mood: number;
  stress: number;
  focus: string | null;
  companions: string[];
  isResting: boolean;
  lastDecision: string;
  conditioningNotes: string[];
}

const TYPE_STRATEGY: Record<HDType, string> = {
  Generator: "Respond to life. Wait for sacral engagement.",
  "Manifesting Generator": "Respond, then inform. Act with sacral energy.",
  Projector: "Wait for invitation. Guide from recognition.",
  Manifestor: "Inform before acting. Initiate with clarity.",
  Reflector: "Wait a lunar cycle. Mirror the community.",
};

const AUTHORITY_STYLE: Record<Authority, string> = {
  Sacral: "Gut response — body knows first.",
  Emotional: "Wait through the emotional wave for clarity.",
  Splenic: "Instant knowing in the now.",
  Ego: "Speak it to know it.",
  "Self Projected": "Listen to your own voice.",
  Mental: "Talk it out with others.",
  Lunar: "Wait 28 days through all experiences.",
  "No Authority": "Follow the mechanics.",
};

const PROFILE_PATTERNS: Record<string, string> = {
  "1/3": "Investigator-Martyr: Research, trial and error.",
  "1/4": "Investigator-Opportunist: Research for the network.",
  "2/4": "Hermit-Opportunist: Natural talent called out.",
  "2/5": "Hermit-Heretic: Natural talent projected upon.",
  "3/5": "Martyr-Heretic: Learn by doing, lead others.",
  "3/6": "Martyr-Role Model: Trial in youth, example later.",
  "4/6": "Opportunist-Role Model: Network, then live as example.",
  "4/1": "Opportunist-Investigator: Foundation through friends.",
  "5/1": "Heretic-Investigator: Projected leadership backed by knowledge.",
  "5/2": "Heretic-Hermit: Projected leadership, needs alone time.",
  "6/2": "Role Model-Hermit: Live as example, retreat to process.",
  "6/3": "Role Model-Martyr: Live as example through trial.",
};

export function deriveTraits(chart: HDChart): AgentTraits {
  const { personality, individuality, ego, being, evolution } = chart;
  const pCenters = new Map(personality.centers.map(c => [c.name, c]));

  // 4-chart trait derivation
  const indSacral = individuality.centers.find(c => c.name === "Sacral")?.defined ?? false;
  const indG = individuality.centers.find(c => c.name === "G")?.defined ?? false;
  const egoHeart = ego.centers.find(c => c.name === "Heart")?.defined ?? false;
  const egoThroat = ego.centers.find(c => c.name === "Throat")?.defined ?? false;
  const beingSolar = being.centers.find(c => c.name === "SolarPlexus")?.defined ?? false;
  const beingRoot = being.centers.find(c => c.name === "Root")?.defined ?? false;
  const evoAjna = evolution.centers.find(c => c.name === "Ajna")?.defined ?? false;
  const evoHead = evolution.centers.find(c => c.name === "Head")?.defined ?? false;

  const individualityDrive = (indSacral ? 0.4 : 0.1) + (indG ? 0.4 : 0.1) + individuality.gates.length * 0.02;
  const egoWill = (egoHeart ? 0.4 : 0.1) + (egoThroat ? 0.4 : 0.1) + ego.gates.length * 0.02;
  const beingPresence = (beingSolar ? 0.4 : 0.1) + (beingRoot ? 0.4 : 0.1) + being.gates.length * 0.02;
  const evolutionGrowth = (evoAjna ? 0.4 : 0.1) + (evoHead ? 0.4 : 0.1) + evolution.gates.length * 0.02;

  // Energy from motors
  const hasSacral = pCenters.get("Sacral")?.defined ?? false;
  const motors = ["Heart", "SolarPlexus", "Root"].filter(m => pCenters.get(m)?.defined);
  const energyLevel = hasSacral ? 0.6 + motors.length * 0.13 : motors.length * 0.25;

  const emotionalDepth = pCenters.get("SolarPlexus")?.defined ? 0.7 + Math.random() * 0.3 : 0.2 + Math.random() * 0.2;
  const intuitionStrength = pCenters.get("Spleen")?.defined ? 0.7 + Math.random() * 0.3 : 0.1 + Math.random() * 0.2;
  const willpower = pCenters.get("Heart")?.defined ? 0.6 + Math.random() * 0.4 : 0.1 + Math.random() * 0.2;
  const headDef = pCenters.get("Head")?.defined ?? false;
  const ajnaDef = pCenters.get("Ajna")?.defined ?? false;
  const mentalPressure = (headDef ? 0.4 : 0.1) + (ajnaDef ? 0.4 : 0.1);
  const gDef = pCenters.get("G")?.defined ?? false;
  const throatDef = pCenters.get("Throat")?.defined ?? false;
  const socialOrientation = (gDef ? 0.35 : 0.05) + (throatDef ? 0.35 : 0.05) + (personality.definedChannels.length * 0.05);

  // Dominant circuit from channels
  const circuitCounts: Record<string, number> = {};
  for (const ch of personality.definedChannels) {
    circuitCounts[ch.circuit] = (circuitCounts[ch.circuit] || 0) + 1;
  }
  let dominantCircuit = "Understanding";
  let maxCount = 0;
  for (const [c, count] of Object.entries(circuitCounts)) {
    if (count > maxCount) {
      maxCount = count;
      dominantCircuit = c;
    }
  }

  // Gate-driven activity affinities — the chart determines what the agent wants to do
  const allGateNums = personality.gates.map(g => g.number);
  const activityAffinities = getAffinitiesForGates(allGateNums);
  const dominantActivity = getDominantActivity(allGateNums);

  const rolePattern = PROFILE_PATTERNS[personality.profile] || "Generalist";

  return {
    strategy: TYPE_STRATEGY[personality.type],
    decisionStyle: AUTHORITY_STYLE[personality.authority],
    rolePattern,
    energyLevel: Math.min(1, energyLevel),
    emotionalDepth: Math.min(1, emotionalDepth),
    intuitionStrength: Math.min(1, intuitionStrength),
    willpower: Math.min(1, willpower),
    mentalPressure: Math.min(1, mentalPressure),
    socialOrientation: Math.min(1, socialOrientation),
    dominantActivity,
    activityAffinities,
    dominantCircuit,
    individualityDrive: Math.min(1, individualityDrive),
    egoWill: Math.min(1, egoWill),
    beingPresence: Math.min(1, beingPresence),
    evolutionGrowth: Math.min(1, evolutionGrowth),
  };
}

export function createAgentState(chart: HDChart): AgentState {
  const traits = deriveTraits(chart);
  return {
    traits,
    currentAction: traits.dominantActivity,
    targetPosition: null,
    energy: traits.energyLevel,
    mood: 0,
    stress: 0,
    focus: null,
    companions: [],
    isResting: false,
    lastDecision: "spawned",
    conditioningNotes: [],
  };
}

export function updateAgentState(
  state: AgentState,
  chart: HDChart,
  deltaTime: number,
  environment: { agents: Agent[]; resources: string[]; timeOfDay: number }
): AgentState {
  const newState = { ...state };

  // === CENTER CONDITIONING ===
  // Undefined centers absorb from nearby defined centers
  const conditioning = calculateConditioning(
    { id: "temp", chart, position: [0, 0, 0] } as Agent,
    environment.agents,
    5
  );
  const conditioned = applyConditioning(state.energy, state.mood, state.stress, conditioning);
  newState.energy = conditioned.energy;
  newState.mood = conditioned.mood;
  newState.stress = conditioned.stress;
  newState.conditioningNotes = conditioned.notes;

  // === GATE-DRIVEN ACTIVITY SELECTION ===
  // The agent's gates pull it toward specific activities
  const affinities = state.traits.activityAffinities;
  const topActivity = state.traits.dominantActivity;

  // Energy depletion depends on activity type
  const activityCost: Record<Activity, number> = {
    physical_labor: 0.15,
    competing: 0.12,
    exploring: 0.08,
    building: 0.10,
    creative_work: 0.06,
    learning: 0.05,
    teaching: 0.05,
    caretaking: 0.07,
    leading: 0.08,
    following: 0.04,
    social_gathering: 0.03,
    conversing: 0.02,
    playing: 0.04,
    planning: 0.03,
    solitude: 0.01,
    resting: -0.20, // resting restores
    waiting: 0.01,
    healing: 0.06,
    wandering: 0.03,
  };

  if (newState.isResting) {
    newState.energy = Math.min(1, newState.energy + deltaTime * 0.25);
    if (newState.energy > 0.8) {
      newState.isResting = false;
      newState.currentAction = topActivity;
    }
  } else {
    const cost = activityCost[newState.currentAction as Activity] || 0.05;
    newState.energy = Math.max(0, newState.energy - deltaTime * cost);

    // Low energy forces rest or low-energy activities
    if (newState.energy < 0.15) {
      newState.isResting = true;
      newState.currentAction = "resting";
    } else if (newState.energy < 0.3 && affinities.get("resting") !== undefined) {
      newState.currentAction = "resting";
    } else {
      // Gate affinities pull toward activities
      // Social activities require nearby agents
      const socialActivities: Activity[] = ["social_gathering", "conversing", "caretaking", "leading", "playing", "competing", "teaching"];
      const isSocial = socialActivities.includes(newState.currentAction as Activity);
      const hasCompanions = environment.agents.length > 0;

      if (isSocial && !hasCompanions) {
        // Seek companions or switch to solitary activity
        const solitary = [...affinities.entries()]
          .filter(([act]) => !socialActivities.includes(act))
          .sort((a, b) => b[1] - a[1]);
        if (solitary.length > 0) {
          newState.currentAction = solitary[0][0];
        } else {
          newState.currentAction = "wandering"; // seek others
        }
      }

      // Mood affects activity choice
      if (newState.mood < -0.3 && affinities.get("solitude") !== undefined) {
        newState.currentAction = "solitude";
      }
      if (newState.mood > 0.3 && affinities.get("social_gathering") !== undefined) {
        newState.currentAction = "social_gathering";
      }
    }
  }

  // === EMOTIONAL WAVE (if emotional authority) ===
  if (chart.personality.authority === "Emotional") {
    const hasSolar = chart.personality.centers.find(c => c.name === "SolarPlexus")?.defined;
    if (hasSolar) {
      // Emotional wave from Solar Plexus — not random, deterministic from time
      const wave = Math.sin(Date.now() / 12000 + chart.birthDay) * 0.4;
      newState.mood = wave + newState.stress * -0.3;
    }
  }

  // === STRESS ===
  const crowding = environment.agents.length > 3 ? 0.05 : 0;
  newState.stress = Math.min(1, newState.stress + deltaTime * crowding);
  newState.stress = Math.max(0, newState.stress - deltaTime * 0.08);

  // === DECISION RECORDING ===
  if (newState.currentAction !== state.currentAction) {
    newState.lastDecision = `switched from ${state.currentAction} to ${newState.currentAction}`;
  }

  return newState;
}

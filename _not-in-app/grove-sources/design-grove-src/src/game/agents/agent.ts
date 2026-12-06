/**
 * Agent Entity
 * Each agent is a fractal node with a deterministic HD chart as its seed program.
 */

import { calculateChart, chartFromSeed, type HDChart } from "../hd/chart";
import { createAgentState, type AgentState } from "./behavior";
import { distributedUpdate } from "./distributed-behavior";

export interface Agent {
  id: string;
  name: string;
  chart: HDChart;
  state: AgentState;
  position: [number, number, number];
  rotation: number;
  homePosition: [number, number, number];
  age: number; // in game days
  generation: number;
  parentId?: string;
  // Visual
  color: string;
  scale: number;
}

const AGENT_NAMES = [
  "Ael", "Bri", "Cael", "Dru", "Eos", "Fen", "Gia", "Hem", "Ira", "Jor",
  "Kai", "Lea", "Mae", "Nox", "Ori", "Pax", "Quo", "Rae", "Sol", "Tia",
  "Ura", "Ves", "Wyn", "Xia", "Yen", "Zoe", "Ash", "Bex", "Cob", "Dex",
];

function nameFromSeed(seed: string): string {
  let hash = 0;
  for (let i = 0; i < seed.length; i++) {
    hash = ((hash << 5) - hash + seed.charCodeAt(i)) | 0;
  }
  const idx = Math.abs(hash) % AGENT_NAMES.length;
  const suffix = Math.abs(hash >> 8) % 100;
  return `${AGENT_NAMES[idx]}${suffix}`;
}

export function createAgent(
  id: string,
  birthSeed: string,
  position: [number, number, number] = [0, 0, 0]
): Agent {
  const chart = chartFromSeed(birthSeed);
  const state = createAgentState(chart);

  // Color derived from dominant circuit
  const circuitColors: Record<string, string> = {
    Understanding: "#7c6fae", // violet
    Knowing: "#5a9e9e", // teal
    Sensing: "#d4a574", // amber
    Ego: "#c44d4d", // red
    Integration: "#e8c547", // gold
    Centering: "#8b7cb3", // lavender
  };

  return {
    id,
    name: nameFromSeed(birthSeed),
    chart,
    state,
    position: [...position],
    rotation: Math.random() * Math.PI * 2,
    homePosition: [...position],
    age: 0,
    generation: 1,
    color: circuitColors[chart.definedChannels[0]?.circuit || "Understanding"],
    scale: 0.8 + chart.allGates.length * 0.02,
  };
}

export function createAgentFromBirth(
  id: string,
  year: number,
  month: number,
  day: number,
  hour: number,
  minute: number,
  position: [number, number, number] = [0, 0, 0]
): Agent {
  const chart = calculateChart(year, month, day, hour, minute);
  const state = createAgentState(chart);
  const seed = `${year}-${month}-${day}-${hour}-${minute}`;

  const circuitColors: Record<string, string> = {
    Understanding: "#7c6fae",
    Knowing: "#5a9e9e",
    Sensing: "#d4a574",
    Ego: "#c44d4d",
    Integration: "#e8c547",
    Centering: "#8b7cb3",
  };

  return {
    id,
    name: nameFromSeed(seed),
    chart,
    state,
    position: [...position],
    rotation: Math.random() * Math.PI * 2,
    homePosition: [...position],
    age: 0,
    generation: 1,
    color: circuitColors[chart.definedChannels[0]?.circuit || "Understanding"],
    scale: 0.8 + chart.allGates.length * 0.02,
  };
}

export function tickAgent(
  agent: Agent,
  deltaTime: number,
  environment: { agents: Agent[]; resources: string[]; timeOfDay: number; gossipRound: number }
): Agent {
  // Distributed behavior update (Badalov + Burgess)
  const update = distributedUpdate(agent, environment.agents, deltaTime, environment.gossipRound);

  const newState: AgentState = {
    ...agent.state,
    energy: update.newEnergy,
    mood: update.newMood,
    stress: update.newStress,
    currentAction: update.newAction,
    conditioningNotes: update.conditioningNotes,
  };

  // Movement from distributed update
  let newPos: [number, number, number] = [...agent.position];
  if (update.targetDirection) {
    const [dx, dz] = update.targetDirection;
    const dist = Math.sqrt(dx * dx + dz * dz);
    if (dist > 0.1) {
      const speed = 0.3 * newState.energy;
      newPos[0] += (dx / dist) * speed * deltaTime;
      newPos[2] += (dz / dist) * speed * deltaTime;
      agent.rotation = Math.atan2(dx, dz);
    }
  }

  // Default wander if no target
  if (!update.targetDirection && newState.currentAction === "wandering") {
    const wanderRange = 4;
    const dx = agent.homePosition[0] - agent.position[0];
    const dz = agent.homePosition[2] - agent.position[2];
    const dist = Math.sqrt(dx * dx + dz * dz);
    if (dist > wanderRange) {
      const speed = 0.2;
      newPos[0] += (dx / dist) * speed * deltaTime;
      newPos[2] += (dz / dist) * speed * deltaTime;
      agent.rotation = Math.atan2(dx, dz);
    } else if (Math.random() < 0.008) {
      const angle = Math.random() * Math.PI * 2;
      agent.rotation = angle;
      newPos[0] += Math.sin(angle) * 0.015;
      newPos[2] += Math.cos(angle) * 0.015;
    }
  }

  return {
    ...agent,
    state: newState,
    position: newPos,
  };
}

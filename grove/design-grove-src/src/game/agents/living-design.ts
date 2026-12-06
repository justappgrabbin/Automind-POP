/**
 * Living Your Design — the HD law layer.
 *
 * The chart's type and authority are not labels; they are the rules of
 * engagement. Each type has a strategy for entering things correctly and
 * a felt theme that tells you whether it's working:
 *
 *   Generator / MG  → respond, don't initiate   → satisfaction / frustration
 *   Manifestor      → initiate, then inform     → peace / anger
 *   Projector       → wait to be recognized     → success / bitterness
 *   Reflector       → sample the field, wait    → surprise / disappointment
 *
 * Authority sets how long a true decision takes to land — a sacral gut is
 * instant, an emotional wave needs time, a lunar cycle needs the most.
 * Living by strategy + authority accrues signature; violating them accrues
 * the not-self theme. Health follows.
 */

import type { HDType, Authority } from "../hd/chart";
import type { Agent } from "./agent";

export const TYPE_THEME: Record<HDType, { signature: string; notSelf: string; law: string }> = {
  Generator: {
    signature: "satisfaction",
    notSelf: "frustration",
    law: "responds to what shows up — never initiates",
  },
  "Manifesting Generator": {
    signature: "satisfaction",
    notSelf: "frustration",
    law: "responds first, then moves fast",
  },
  Manifestor: {
    signature: "peace",
    notSelf: "anger",
    law: "initiates freely — peace comes from informing",
  },
  Projector: {
    signature: "success",
    notSelf: "bitterness",
    law: "waits to be recognized — guidance lands only when invited",
  },
  Reflector: {
    signature: "surprise",
    notSelf: "disappointment",
    law: "samples the whole field before deciding",
  },
};

// The six line roles — how a profile costume reads in the world.
export const LINE_ROLES: Record<number, { name: string; gift: string }> = {
  1: { name: "Investigator", gift: "foundation through study" },
  2: { name: "Hermit", gift: "natural talent, called out" },
  3: { name: "Martyr", gift: "learns by trial and error" },
  4: { name: "Opportunist", gift: "the network is the path" },
  5: { name: "Heretic", gift: "practical leadership under projection" },
  6: { name: "Role Model", gift: "becomes the example" },
};

// How long a decision takes to land, in game-seconds at 1x.
export const AUTHORITY_LATENCY: Record<Authority, number> = {
  Sacral: 0.2,          // the gut answers now
  Splenic: 0.1,         // the spleen is faster than thought
  Emotional: 8.0,       // clarity only after the wave moves through
  Ego: 2.0,             // has to hear itself say it
  "Self Projected": 3.0,
  Mental: 4.0,          // talk it out
  Lunar: 12.0,          // the longest truth
  "No Authority": 2.0,
};

// === Strategy gate ===
// Given the action the distributed engine proposes, decide whether the
// chart's strategy permits it — and what that costs or earns.

export interface StrategyVerdict {
  action: string;        // possibly rewritten
  correct: boolean | null; // null = neutral (rest, wander, eat)
  note: string | null;
}

export function strategyGate(
  agent: Agent,
  neighbors: Agent[],
  proposedAction: string,
  hunger: number,
  recognition: number
): StrategyVerdict {
  const type = agent.chart.personality.type;

  // neutral actions — the body just lives
  if (["idle", "wandering", "resting", "eating", "solitude", "resting at home"].includes(proposedAction)) {
    return { action: proposedAction, correct: null, note: null };
  }

  // A stimulus is something life put in front of you: hunger, or work
  // already happening nearby that you can respond to.
  const stimulusNearby = neighbors.some(n => n.state.currentAction === "working");
  const bodyCalling = hunger > 0.5;

  if (proposedAction === "working") {
    if (type === "Generator" || type === "Manifesting Generator") {
      if (bodyCalling || stimulusNearby || agent.isPlayer) {
        return { action: "working", correct: true, note: "responded — sacral engaged" };
      }
      // initiating without response: the engine holds them available instead
      return { action: "available to respond", correct: false, note: "no response — waiting instead of pushing" };
    }
    if (type === "Projector") {
      if (recognition > 0.5) {
        return { action: "guiding", correct: true, note: "invited — guidance lands" };
      }
      return { action: "waiting for recognition", correct: false, note: "uninvited effort — bitterness risk" };
    }
    if (type === "Manifestor") {
      return { action: "working", correct: true, note: "initiated" };
    }
    // Reflector: works slowly, sampling as they go
    return { action: "sampling the field", correct: true, note: "present, tasting the day" };
  }

  if (proposedAction === "socializing") {
    if (type === "Projector") {
      // socializing is how a projector gets seen — always correct
      return { action: "socializing", correct: true, note: "being seen — recognition grows" };
    }
    if (type === "Manifestor") {
      return { action: "informing", correct: true, note: "informing — keeping the peace" };
    }
    return { action: proposedAction, correct: null, note: null };
  }

  return { action: proposedAction, correct: null, note: null };
}

// === Living tick ===
// Signature / not-self accrual, recognition, authority wave, health.

export interface LivingTick {
  signature: number;
  notSelf: number;
  health: number;
  recognition: number;
  wave: number; // 0..1, where an emotional authority currently sits in its wave
  notes: string[];
}

export function livingTick(
  agent: Agent,
  neighbors: Agent[],
  verdict: StrategyVerdict,
  dt: number,
  timeOfDay: number,
  day: number
): LivingTick {
  const type = agent.chart.personality.type;
  const authority = agent.chart.personality.authority;
  const notes: string[] = [];

  let signature = agent.state.signature;
  let notSelf = agent.state.notSelf;
  let recognition = agent.state.recognition;

  // --- signature / not-self ---
  if (verdict.correct === true) {
    signature = Math.min(100, signature + dt * 0.4);
    notSelf = Math.max(0, notSelf - dt * 0.15);
  } else if (verdict.correct === false) {
    notSelf = Math.min(100, notSelf + dt * 0.3);
  }

  // --- profile lines: the costume the life is lived in ---
  // personality line shapes HOW signature accrues
  const pLine = parseInt(agent.chart.personality.profile.split("/")[0] ?? "1", 10);
  const act = agent.state.currentAction;
  if (pLine === 1 && (act === "working" || act === "guiding")) {
    signature = Math.min(100, signature + dt * 0.15); // Investigator: foundation through study
  }
  if (pLine === 2) {
    if (act === "solitude" || act === "resting" || act === "resting at home") {
      signature = Math.min(100, signature + dt * 0.15); // Hermit: correct when called out, fed by alone time
    } else if (act === "socializing") {
      notSelf = Math.min(100, notSelf + dt * 0.05); // too much field drains the hermit
    }
  }
  if (pLine === 3 && verdict.correct === true) {
    signature = Math.min(100, signature + dt * 0.1); // Martyr: learns fastest — trials pay double
  }
  if (pLine === 4 && (act === "socializing" || act === "gathering at the well" || act === "informing")) {
    signature = Math.min(100, signature + dt * 0.2); // Opportunist: the network IS the path
  }
  if (pLine === 5 && (act === "guiding" || act === "working")) {
    signature = Math.min(100, signature + dt * 0.15); // Heretic: practical leadership fulfills the projection
  }

  // --- recognition: a projector is seen by sustained company ---
  if (type === "Projector") {
    const closeBy = neighbors.filter(n => {
      const dx = n.position[0] - agent.position[0];
      const dz = n.position[2] - agent.position[2];
      return dx * dx + dz * dz < 9;
    }).length;
    if (closeBy > 0 && (agent.state.currentAction === "socializing" || agent.state.currentAction === "gathering at the well")) {
      const lineBoost = parseInt(agent.chart.personality.profile.split("/")[0] ?? "1", 10) === 4 ? 1.5 : 1;
      recognition = Math.min(1, recognition + dt * 0.04 * closeBy * lineBoost);
    } else {
      recognition = Math.max(0, recognition - dt * 0.01);
    }
  }

  // --- manifestor informing: peace spreads to the informed ---
  // (handled on the receiving side: neighbors of an informing manifestor
  // get a stress easement in the main loop)

  // --- authority wave: emotional authority rides a two-day sine ---
  let wave = 0.5;
  if (authority === "Emotional") {
    wave = 0.5 + 0.5 * Math.sin(((day + timeOfDay) / 2) * Math.PI * 2);
  } else if (authority === "Lunar") {
    wave = 0.5 + 0.5 * Math.sin(((day % 28) / 28) * Math.PI * 2);
  }

  // --- reflector sampling: mood follows the field around them ---
  // (mood lerp applied in agent tick where neighbors are known)

  // --- health: follows signature vs not-self, punished by neglect ---
  const total = signature + notSelf;
  const balance = total < 1 ? 0 : (signature - notSelf) / total; // -1..1
  let target = 0.6 + 0.35 * balance;
  if (agent.state.hunger > 0.9) target -= 0.25;          // starving
  const isNight = timeOfDay > 0.82 || timeOfDay < 0.12;
  if (isNight && agent.state.isResting) target += 0.1;   // sleeping properly
  if (agent.state.stress > 0.8) target -= 0.1;
  target = Math.max(0.05, Math.min(1, target));
  const health = agent.state.health + (target - agent.state.health) * Math.min(1, dt * 0.05);

  if (verdict.note) notes.push(verdict.note);

  return {
    signature: Math.round(signature * 100) / 100,
    notSelf: Math.round(notSelf * 100) / 100,
    health,
    recognition,
    wave,
    notes,
  };
}

// === Sleep by type ===
// Sacral beings sleep best when the battery is spent; non-sacral beings
// need to lie down before they're empty.
export function sleepRestoreRate(agent: Agent, isNight: boolean, atHome: boolean): number {
  if (!atHome) return 0;
  const sacral = agent.chart.personality.centers.find(c => c.name === "Sacral")?.defined ?? false;
  const base = isNight ? 0.16 : 0.05;
  if (sacral) {
    // the more depleted the battery, the deeper the recharge
    return base * (1.2 + (1 - agent.state.energy) * 0.8);
  }
  // non-sacral: gentle, always-available restoration, best at night
  return base * (isNight ? 1.1 : 0.7);
}

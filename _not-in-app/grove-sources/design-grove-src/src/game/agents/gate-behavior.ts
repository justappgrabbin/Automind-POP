/**
 * Gate Behavioral Attractors
 * Each of the 64 gates pulls the agent toward specific activities.
 * Behavior emerges from which gates are active, not from type scripts.
 */

export type Activity =
  | "creative_work"
  | "physical_labor"
  | "social_gathering"
  | "solitude"
  | "learning"
  | "teaching"
  | "caretaking"
  | "leading"
  | "following"
  | "building"
  | "exploring"
  | "resting"
  | "playing"
  | "planning"
  | "waiting"
  | "conversing"
  | "competing"
  | "healing"
  | "wandering";

export interface ActivityAffinity {
  activity: Activity;
  strength: number; // 0-1, how strongly this gate pulls
  condition?: string; // when this affinity activates
}

// Map each gate to its behavioral pull
export const GATE_AFFINITIES: Record<number, ActivityAffinity[]> = {
  1: [{ activity: "creative_work", strength: 0.9 }, { activity: "solitude", strength: 0.4 }],
  2: [{ activity: "planning", strength: 0.8 }, { activity: "leading", strength: 0.6 }],
  3: [{ activity: "building", strength: 0.8 }, { activity: "wandering", strength: 0.3 }],
  4: [{ activity: "learning", strength: 0.9 }, { activity: "teaching", strength: 0.5 }],
  5: [{ activity: "resting", strength: 0.7 }, { activity: "planning", strength: 0.4 }],
  6: [{ activity: "social_gathering", strength: 0.8 }, { activity: "conversing", strength: 0.7 }],
  7: [{ activity: "leading", strength: 0.8 }, { activity: "social_gathering", strength: 0.5 }],
  8: [{ activity: "creative_work", strength: 0.8 }, { activity: "social_gathering", strength: 0.4 }],
  9: [{ activity: "learning", strength: 0.7 }, { activity: "solitude", strength: 0.5 }],
  10: [{ activity: "wandering", strength: 0.7 }, { activity: "social_gathering", strength: 0.4 }],
  11: [{ activity: "learning", strength: 0.8 }, { activity: "teaching", strength: 0.5 }],
  12: [{ activity: "waiting", strength: 0.8 }, { activity: "conversing", strength: 0.5 }],
  13: [{ activity: "conversing", strength: 0.9 }, { activity: "caretaking", strength: 0.5 }],
  14: [{ activity: "physical_labor", strength: 0.9 }, { activity: "building", strength: 0.6 }],
  15: [{ activity: "social_gathering", strength: 0.8 }, { activity: "playing", strength: 0.6 }],
  16: [{ activity: "playing", strength: 0.8 }, { activity: "learning", strength: 0.6 }],
  17: [{ activity: "teaching", strength: 0.8 }, { activity: "conversing", strength: 0.6 }],
  18: [{ activity: "healing", strength: 0.8 }, { activity: "learning", strength: 0.5 }],
  19: [{ activity: "waiting", strength: 0.8 }, { activity: "following", strength: 0.5 }],
  20: [{ activity: "conversing", strength: 0.9 }, { activity: "social_gathering", strength: 0.7 }],
  21: [{ activity: "competing", strength: 0.8 }, { activity: "leading", strength: 0.6 }],
  22: [{ activity: "conversing", strength: 0.8 }, { activity: "social_gathering", strength: 0.6 }],
  23: [{ activity: "creative_work", strength: 0.8 }, { activity: "teaching", strength: 0.5 }],
  24: [{ activity: "learning", strength: 0.8 }, { activity: "solitude", strength: 0.5 }],
  25: [{ activity: "healing", strength: 0.8 }, { activity: "caretaking", strength: 0.6 }],
  26: [{ activity: "competing", strength: 0.9 }, { activity: "social_gathering", strength: 0.5 }],
  27: [{ activity: "caretaking", strength: 0.9 }, { activity: "physical_labor", strength: 0.5 }],
  28: [{ activity: "exploring", strength: 0.8 }, { activity: "competing", strength: 0.6 }],
  29: [{ activity: "physical_labor", strength: 0.8 }, { activity: "building", strength: 0.6 }],
  30: [{ activity: "social_gathering", strength: 0.8 }, { activity: "conversing", strength: 0.6 }],
  31: [{ activity: "leading", strength: 0.9 }, { activity: "social_gathering", strength: 0.5 }],
  32: [{ activity: "planning", strength: 0.8 }, { activity: "building", strength: 0.5 }],
  33: [{ activity: "solitude", strength: 0.8 }, { activity: "resting", strength: 0.6 }],
  34: [{ activity: "physical_labor", strength: 0.9 }, { activity: "competing", strength: 0.6 }],
  35: [{ activity: "exploring", strength: 0.8 }, { activity: "wandering", strength: 0.6 }],
  36: [{ activity: "social_gathering", strength: 0.7 }, { activity: "exploring", strength: 0.6 }],
  37: [{ activity: "caretaking", strength: 0.9 }, { activity: "social_gathering", strength: 0.6 }],
  38: [{ activity: "competing", strength: 0.9 }, { activity: "physical_labor", strength: 0.5 }],
  39: [{ activity: "conversing", strength: 0.7 }, { activity: "competing", strength: 0.6 }],
  40: [{ activity: "solitude", strength: 0.9 }, { activity: "resting", strength: 0.5 }],
  41: [{ activity: "planning", strength: 0.8 }, { activity: "creative_work", strength: 0.5 }],
  42: [{ activity: "physical_labor", strength: 0.8 }, { activity: "building", strength: 0.6 }],
  43: [{ activity: "teaching", strength: 0.8 }, { activity: "creative_work", strength: 0.6 }],
  44: [{ activity: "competing", strength: 0.8 }, { activity: "social_gathering", strength: 0.5 }],
  45: [{ activity: "leading", strength: 0.8 }, { activity: "social_gathering", strength: 0.6 }],
  46: [{ activity: "physical_labor", strength: 0.8 }, { activity: "social_gathering", strength: 0.5 }],
  47: [{ activity: "learning", strength: 0.8 }, { activity: "solitude", strength: 0.6 }],
  48: [{ activity: "learning", strength: 0.8 }, { activity: "teaching", strength: 0.6 }],
  49: [{ activity: "leading", strength: 0.8 }, { activity: "competing", strength: 0.6 }],
  50: [{ activity: "caretaking", strength: 0.9 }, { activity: "healing", strength: 0.6 }],
  51: [{ activity: "exploring", strength: 0.8 }, { activity: "competing", strength: 0.5 }],
  52: [{ activity: "resting", strength: 0.9 }, { activity: "solitude", strength: 0.6 }],
  53: [{ activity: "building", strength: 0.8 }, { activity: "exploring", strength: 0.5 }],
  54: [{ activity: "competing", strength: 0.9 }, { activity: "physical_labor", strength: 0.6 }],
  55: [{ activity: "social_gathering", strength: 0.8 }, { activity: "conversing", strength: 0.6 }],
  56: [{ activity: "conversing", strength: 0.9 }, { activity: "teaching", strength: 0.5 }],
  57: [{ activity: "healing", strength: 0.8 }, { activity: "solitude", strength: 0.5 }],
  58: [{ activity: "physical_labor", strength: 0.8 }, { activity: "playing", strength: 0.6 }],
  59: [{ activity: "social_gathering", strength: 0.9 }, { activity: "conversing", strength: 0.7 }],
  60: [{ activity: "resting", strength: 0.8 }, { activity: "planning", strength: 0.5 }],
  61: [{ activity: "learning", strength: 0.8 }, { activity: "solitude", strength: 0.6 }],
  62: [{ activity: "teaching", strength: 0.8 }, { activity: "conversing", strength: 0.6 }],
  63: [{ activity: "learning", strength: 0.9 }, { activity: "solitude", strength: 0.5 }],
  64: [{ activity: "creative_work", strength: 0.8 }, { activity: "learning", strength: 0.6 }],
};

// Get activity affinities for a set of gate numbers
export function getAffinitiesForGates(gateNumbers: number[]): Map<Activity, number> {
  const scores = new Map<Activity, number>();
  for (const num of gateNumbers) {
    const affinities = GATE_AFFINITIES[num] || [];
    for (const aff of affinities) {
      const current = scores.get(aff.activity) || 0;
      scores.set(aff.activity, Math.max(current, aff.strength));
    }
  }
  return scores;
}

// Get the dominant activity pull for a gate set
export function getDominantActivity(gateNumbers: number[]): Activity {
  const scores = getAffinitiesForGates(gateNumbers);
  let best: Activity = "wandering";
  let bestScore = 0;
  for (const [activity, score] of scores) {
    if (score > bestScore) {
      bestScore = score;
      best = activity;
    }
  }
  return best;
}

/**
 * 36 Channels — function calls between centers.
 * Each channel connects two gates and carries emergent quality.
 */

export interface ChannelDef {
  gate1: number;
  gate2: number;
  name: string;
  circuit: string;
  centers: [string, string];
  keywords: string[];
}

export const CHANNELS: ChannelDef[] = [
  { gate1: 1, gate2: 8, name: "Inspiration", circuit: "Knowing", centers: ["Throat", "G"], keywords: ["creativity", "expression"] },
  { gate1: 2, gate2: 14, name: "Beat", circuit: "Knowing", centers: ["G", "Sacral"], keywords: ["direction", "power"] },
  { gate1: 3, gate2: 60, name: "Mutation", circuit: "Understanding", centers: ["Sacral", "Root"], keywords: ["change", "limitation"] },
  { gate1: 4, gate2: 63, name: "Logic", circuit: "Understanding", centers: ["Ajna", "Head"], keywords: ["answers", "doubt"] },
  { gate1: 5, gate2: 15, name: "Rhythm", circuit: "Understanding", centers: ["Sacral", "G"], keywords: ["patterns", "extremes"] },
  { gate1: 6, gate2: 59, name: "Mating", circuit: "Ego", centers: ["SolarPlexus", "Sacral"], keywords: ["intimacy", "sexuality"] },
  { gate1: 7, gate2: 31, name: "Alpha", circuit: "Understanding", centers: ["G", "Throat"], keywords: ["direction", "leading"] },
  { gate1: 9, gate2: 52, name: "Concentration", circuit: "Understanding", centers: ["Sacral", "Root"], keywords: ["focus", "inaction"] },
  { gate1: 10, gate2: 20, name: "Awakening", circuit: "Integration", centers: ["G", "Throat"], keywords: ["behavior", "now"] },
  { gate1: 10, gate2: 34, name: "Exploration", circuit: "Integration", centers: ["G", "Sacral"], keywords: ["self", "power"] },
  { gate1: 11, gate2: 56, name: "Curiosity", circuit: "Sensing", centers: ["Ajna", "Throat"], keywords: ["ideas", "stimulation"] },
  { gate1: 12, gate2: 22, name: "Openness", circuit: "Sensing", centers: ["Throat", "SolarPlexus"], keywords: ["caution", "emotion"] },
  { gate1: 13, gate2: 33, name: "Prodigal", circuit: "Sensing", centers: ["G", "Throat"], keywords: ["listener", "privacy"] },
  { gate1: 16, gate2: 48, name: "Wavelength", circuit: "Understanding", centers: ["Throat", "Spleen"], keywords: ["skills", "depth"] },
  { gate1: 17, gate2: 62, name: "Acceptance", circuit: "Understanding", centers: ["Ajna", "Throat"], keywords: ["opinions", "detail"] },
  { gate1: 18, gate2: 58, name: "Judgment", circuit: "Understanding", centers: ["Spleen", "Root"], keywords: ["correction", "vitality"] },
  { gate1: 19, gate2: 49, name: "Synthesis", circuit: "Ego", centers: ["Root", "SolarPlexus"], keywords: ["wanting", "principles"] },
  { gate1: 20, gate2: 57, name: "Brainwave", circuit: "Integration", centers: ["Throat", "Spleen"], keywords: ["now", "intuition"] },
  { gate1: 20, gate2: 34, name: "Charisma", circuit: "Integration", centers: ["Throat", "Sacral"], keywords: ["now", "power"] },
  { gate1: 21, gate2: 45, name: "Money Line", circuit: "Ego", centers: ["Heart", "Throat"], keywords: ["control", "gatherer"] },
  { gate1: 23, gate2: 43, name: "Structuring", circuit: "Knowing", centers: ["Throat", "Ajna"], keywords: ["assimilation", "insight"] },
  { gate1: 24, gate2: 61, name: "Awareness", circuit: "Knowing", centers: ["Ajna", "Head"], keywords: ["rationalization", "inner"] },
  { gate1: 25, gate2: 51, name: "Initiation", circuit: "Ego", centers: ["G", "Heart"], keywords: ["spirit", "shock"] },
  { gate1: 26, gate2: 44, name: "Surrender", circuit: "Ego", centers: ["Heart", "Spleen"], keywords: ["ego", "alertness"] },
  { gate1: 27, gate2: 50, name: "Preservation", circuit: "Ego", centers: ["Sacral", "Spleen"], keywords: ["caring", "values"] },
  { gate1: 28, gate2: 38, name: "Struggle", circuit: "Knowing", centers: ["Spleen", "Root"], keywords: ["meaning", "opposition"] },
  { gate1: 29, gate2: 46, name: "Discovery", circuit: "Sensing", centers: ["Sacral", "G"], keywords: ["perseverance", "determination"] },
  { gate1: 30, gate2: 41, name: "Recognition", circuit: "Sensing", centers: ["SolarPlexus", "Root"], keywords: ["feelings", "fantasy"] },
  { gate1: 32, gate2: 54, name: "Transformation", circuit: "Ego", centers: ["Spleen", "Root"], keywords: ["continuity", "drive"] },
  { gate1: 34, gate2: 57, name: "Power", circuit: "Integration", centers: ["Sacral", "Spleen"], keywords: ["power", "intuition"] },
  { gate1: 35, gate2: 36, name: "Transitoriness", circuit: "Sensing", centers: ["Throat", "SolarPlexus"], keywords: ["change", "crisis"] },
  { gate1: 37, gate2: 40, name: "Community", circuit: "Ego", centers: ["SolarPlexus", "Heart"], keywords: ["friendship", "aloneness"] },
  { gate1: 39, gate2: 55, name: "Emoting", circuit: "Sensing", centers: ["Root", "SolarPlexus"], keywords: ["provocation", "spirit"] },
  { gate1: 42, gate2: 53, name: "Maturation", circuit: "Understanding", centers: ["Sacral", "Root"], keywords: ["growth", "beginnings"] },
  { gate1: 47, gate2: 64, name: "Abstract", circuit: "Sensing", centers: ["Ajna", "Head"], keywords: ["realization", "confusion"] },
];

export function getChannelByGates(g1: number, g2: number): ChannelDef | undefined {
  return CHANNELS.find(c => (c.gate1 === g1 && c.gate2 === g2) || (c.gate1 === g2 && c.gate2 === g1));
}

export function getChannelsForGate(gate: number): ChannelDef[] {
  return CHANNELS.filter(c => c.gate1 === gate || c.gate2 === gate);
}

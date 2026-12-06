/**
 * 64 Gates — canonical HD computational opcodes.
 * Each gate carries: number, name, center, circuit, astrological sign,
 * exaltation/detriment keywords, and biological mapping.
 */

export interface GateDef {
  number: number;
  name: string;
  center: string; // Head, Ajna, Throat, G, Heart, SolarPlexus, Sacral, Spleen, Root
  circuit: string; // Understanding (DFF), Knowing (LSM), Sensing (MC), Ego (HMM), Integration, Centering
  sign: string;
  exaltation: string;
  detriment: string;
  keywords: string[];
  codon: string;
}

export const GATES: GateDef[] = [
  { number: 1, name: "Creative Self-Expression", center: "Throat", circuit: "Knowing", sign: "Libra", exaltation: "Creative identity", detriment: "Self-absorption", keywords: ["creativity", "expression", "identity"], codon: "UUA" },
  { number: 2, name: "Direction of the Self", center: "G", circuit: "Understanding", sign: "Leo", exaltation: "Higher knowing", detriment: "Disorientation", keywords: ["direction", "purpose", "higher"], codon: "UUG" },
  { number: 3, name: "Ordering", center: "Sacral", circuit: "Understanding", sign: "Aries", exaltation: "Innovation", detriment: "Mutation", keywords: ["order", "change", "beginning"], codon: "CUU" },
  { number: 4, name: "Formulization", center: "Ajna", circuit: "Understanding", sign: "Taurus", exaltation: "Answers", detriment: "Assumption", keywords: ["answers", "formulas", "logic"], codon: "CUC" },
  { number: 5, name: "Fixed Patterns", center: "Sacral", circuit: "Understanding", sign: "Taurus", exaltation: "Rhythm", detriment: "Rigidity", keywords: ["patterns", "rhythm", "habits"], codon: "CUA" },
  { number: 6, name: "Conflict", center: "SolarPlexus", circuit: "Sensing", sign: "Taurus", exaltation: "Peace", detriment: "Friction", keywords: ["conflict", "intimacy", "growth"], codon: "CUG" },
  { number: 7, name: "Self in Interaction", center: "G", circuit: "Understanding", sign: "Leo", exaltation: "Leadership", detriment: "Interference", keywords: ["role", "interaction", "direction"], codon: "AUU" },
  { number: 8, name: "Contribution", center: "Throat", circuit: "Knowing", sign: "Leo", exaltation: "Fulfillment", detriment: "Incompetence", keywords: ["contribution", "style", "manifestation"], codon: "AUC" },
  { number: 9, name: "Focus", center: "Sacral", circuit: "Understanding", sign: "Leo", exaltation: "Concentration", detriment: "Obsession", keywords: ["focus", "detail", "power"], codon: "AUA" },
  { number: 10, name: "Behavior of the Self", center: "G", circuit: "Integration", sign: "Taurus", exaltation: "Self-love", detriment: "Self-hate", keywords: ["behavior", "love", "identity"], codon: "AUG" },
  { number: 11, name: "Ideas", center: "Ajna", circuit: "Sensing", sign: "Sagittarius", exaltation: "Inspiration", detriment: "Realism", keywords: ["ideas", "inspiration", "seeking"], codon: "GUU" },
  { number: 12, name: "Caution", center: "Throat", circuit: "Sensing", sign: "Gemini", exaltation: "Discrimination", detriment: "Vanity", keywords: ["caution", "articulation", "standstill"], codon: "GUC" },
  { number: 13, name: "Listener", center: "G", circuit: "Sensing", sign: "Virgo", exaltation: "Empathy", detriment: "Bigotry", keywords: ["listening", "secrets", "leadership"], codon: "GUA" },
  { number: 14, name: "Power Skills", center: "Sacral", circuit: "Knowing", sign: "Scorpio", exaltation: "Competence", detriment: "Compromise", keywords: ["power", "skills", "wealth"], codon: "GUG" },
  { number: 15, name: "Extremes", center: "G", circuit: "Sensing", sign: "Gemini", exaltation: "Fluctuation", detriment: "Dullness", keywords: ["extremes", "rhythm", "flow"], codon: "UCU" },
  { number: 16, name: "Skills", center: "Throat", circuit: "Understanding", sign: "Gemini", exaltation: "Enthusiasm", detriment: "Identification", keywords: ["skills", "talent", "experimentation"], codon: "UCC" },
  { number: 17, name: "Opinions", center: "Ajna", circuit: "Understanding", sign: "Aries", exaltation: "Understanding", detriment: "Opinionated", keywords: ["opinions", "views", "organization"], codon: "UCA" },
  { number: 18, name: "Correction", center: "Spleen", circuit: "Understanding", sign: "Virgo", exaltation: "Perfection", detriment: "Judgment", keywords: ["correction", "insight", "authority"], codon: "UCG" },
  { number: 19, name: "Wanting", center: "Root", circuit: "Sensing", sign: "Pisces", exaltation: "Approach", detriment: "Neediness", keywords: ["wanting", "needs", "resources"], codon: "CCU" },
  { number: 20, name: "Now", center: "Throat", circuit: "Integration", sign: "Gemini", exaltation: "Self-awareness", detriment: "Superficiality", keywords: ["now", "presence", "understanding"], codon: "CCC" },
  { number: 21, name: "Control", center: "Heart", circuit: "Ego", sign: "Virgo", exaltation: "Responsibility", detriment: "Interference", keywords: ["control", "authority", "power"], codon: "CCA" },
  { number: 22, name: "Openness", center: "SolarPlexus", circuit: "Sensing", sign: "Pisces", exaltation: "Grace", detriment: "Dishonor", keywords: ["openness", "emotion", "sensitivity"], codon: "CCG" },
  { number: 23, name: "Assimilation", center: "Throat", circuit: "Knowing", sign: "Taurus", exaltation: "Individuality", detriment: "Fragmentation", keywords: ["assimilation", "mutation", "structure"], codon: "ACU" },
  { number: 24, name: "Rationalization", center: "Ajna", circuit: "Knowing", sign: "Taurus", exaltation: "Invention", detriment: "Confusion", keywords: ["rationalization", "understanding", "return"], codon: "ACC" },
  { number: 25, name: "Spirit of the Self", center: "G", circuit: "Sensing", sign: "Virgo", exaltation: "Universal love", detriment: "Pretension", keywords: ["spirit", "love", "innocence"], codon: "ACA" },
  { number: 26, name: "Egoist", center: "Heart", circuit: "Ego", sign: "Libra", exaltation: "Influence", detriment: "Pride", keywords: ["ego", "memory", "transmitter"], codon: "ACG" },
  { number: 27, name: "Caring", center: "Sacral", circuit: "Sensing", sign: "Libra", exaltation: "Altruism", detriment: "Selfishness", keywords: ["caring", "nurturing", "responsibility"], codon: "GCU" },
  { number: 28, name: "Struggle", center: "Spleen", circuit: "Knowing", sign: "Scorpio", exaltation: "Discovery", detriment: "Purposelessness", keywords: ["struggle", "meaning", "risk"], codon: "GCC" },
  { number: 29, name: "Perseverance", center: "Sacral", circuit: "Sensing", sign: "Leo", exaltation: "Commitment", detriment: "Indecision", keywords: ["perseverance", "depth", "determination"], codon: "GCA" },
  { number: 30, name: "Feelings", center: "SolarPlexus", circuit: "Sensing", sign: "Leo", exaltation: "Intensity", detriment: "Excess", keywords: ["feelings", "desire", "fantasy"], codon: "GCG" },
  { number: 31, name: "Leading", center: "Throat", circuit: "Ego", sign: "Leo", exaltation: "Influence", detriment: "Arrogance", keywords: ["leading", "influence", "democracy"], codon: "UAU" },
  { number: 32, name: "Continuity", center: "Spleen", circuit: "Ego", sign: "Virgo", exaltation: "Conservation", detriment: "Failure", keywords: ["continuity", "memory", "transformation"], codon: "UAC" },
  { number: 33, name: "Privacy", center: "Throat", circuit: "Sensing", sign: "Virgo", exaltation: "Disclosure", detriment: "Withdrawal", keywords: ["privacy", "retreat", "memory"], codon: "UAA" },
  { number: 34, name: "Power", center: "Sacral", circuit: "Integration", sign: "Sagittarius", exaltation: "Strength", detriment: "Brutality", keywords: ["power", "energy", "transformation"], codon: "UAG" },
  { number: 35, name: "Change", center: "Throat", circuit: "Sensing", sign: "Capricorn", exaltation: "Progress", detriment: "Impatience", keywords: ["change", "experience", "hunger"], codon: "UGU" },
  { number: 36, name: "Crisis", center: "SolarPlexus", circuit: "Sensing", sign: "Capricorn", exaltation: "Transcendence", detriment: "Collapse", keywords: ["crisis", "experience", "growth"], codon: "UGC" },
  { number: 37, name: "Friendship", center: "SolarPlexus", circuit: "Ego", sign: "Capricorn", exaltation: "Community", detriment: "Over-sensitivity", keywords: ["friendship", "loyalty", "bargain"], codon: "UGA" },
  { number: 38, name: "Opposition", center: "Root", circuit: "Knowing", sign: "Capricorn", exaltation: "Perseverance", detriment: "Rejection", keywords: ["opposition", "struggle", "fighter"], codon: "UGG" },
  { number: 39, name: "Provocation", center: "Root", circuit: "Ego", sign: "Capricorn", exaltation: "Timing", detriment: "Immaturity", keywords: ["provocation", "duality", "moodiness"], codon: "CGU" },
  { number: 40, name: "Aloneness", center: "Heart", circuit: "Ego", sign: "Virgo", exaltation: "Deliverance", detriment: "Loneliness", keywords: ["aloneness", "resources", "deliverance"], codon: "CGC" },
  { number: 41, name: "Fantasy", center: "Root", circuit: "Sensing", sign: "Aquarius", exaltation: "Imagination", detriment: "Depression", keywords: ["fantasy", "dreams", "anticipation"], codon: "CGA" },
  { number: 42, name: "Growth", center: "Sacral", circuit: "Understanding", sign: "Capricorn", exaltation: "Expansion", detriment: "Maturity", keywords: ["growth", "natural", "middling"], codon: "CGG" },
  { number: 43, name: "Insight", center: "Ajna", circuit: "Knowing", sign: "Sagittarius", exaltation: "Breakthrough", detriment: "Detachment", keywords: ["insight", "epiphany", "inner"], codon: "AGU" },
  { number: 44, name: "Alertness", center: "Spleen", circuit: "Ego", sign: "Scorpio", exaltation: "Instincts", detriment: "Interference", keywords: ["alertness", "instinct", "patterns"], codon: "AGC" },
  { number: 45, name: "Gatherer", center: "Throat", circuit: "Ego", sign: "Virgo", exaltation: "Materialism", detriment: "Madness", keywords: ["gathering", "distribution", "possession"], codon: "AGA" },
  { number: 46, name: "Determination of the Self", center: "G", circuit: "Ego", sign: "Libra", exaltation: "Impact", detriment: "Seriousness", keywords: ["determination", "serendipity", "push"], codon: "AGG" },
  { number: 47, name: "Realization", center: "Ajna", circuit: "Sensing", sign: "Capricorn", exaltation: "Transmutation", detriment: "Oppression", keywords: ["realization", "abstract", "oppression"], codon: "GAU" },
  { number: 48, name: "Depth", center: "Spleen", circuit: "Understanding", sign: "Libra", exaltation: "Wisdom", detriment: "Inadequacy", keywords: ["depth", "competence", "solution"], codon: "GAC" },
  { number: 49, name: "Principles", center: "SolarPlexus", circuit: "Ego", sign: "Pisces", exaltation: "Revolution", detriment: "Reaction", keywords: ["principles", "ideals", "rejection"], codon: "GAA" },
  { number: 50, name: "Values", center: "Spleen", circuit: "Ego", sign: "Virgo", exaltation: "Balance", detriment: "Corruption", keywords: ["values", "caring", "law"], codon: "GAG" },
  { number: 51, name: "Shock", center: "Heart", circuit: "Ego", sign: "Aries", exaltation: "Initiation", detriment: "Agitation", keywords: ["shock", "awakening", "adaptation"], codon: "UUU" },
  { number: 52, name: "Inaction", center: "Root", circuit: "Understanding", sign: "Cancer", exaltation: "Concentration", detriment: "Stress", keywords: ["inaction", "stillness", "concentration"], codon: "UUC" },
  { number: 53, name: "Beginnings", center: "Root", circuit: "Understanding", sign: "Cancer", exaltation: "Development", detriment: "Immaturity", keywords: ["beginnings", "start", "expansion"], codon: "UUA" },
  { number: 54, name: "Drive", center: "Root", circuit: "Ego", sign: "Capricorn", exaltation: "Ambition", detriment: "Greed", keywords: ["drive", "ambition", "material"], codon: "UUG" },
  { number: 55, name: "Spirit", center: "SolarPlexus", circuit: "Sensing", sign: "Sagittarius", exaltation: "Freedom", detriment: "Victimization", keywords: ["spirit", "abundance", "mood"], codon: "CUU" },
  { number: 56, name: "Stimulation", center: "Throat", circuit: "Sensing", sign: "Pisces", exaltation: "Enrichment", detriment: "Distraction", keywords: ["stimulation", "search", "wanderer"], codon: "CUC" },
  { number: 57, name: "Intuitive Insight", center: "Spleen", circuit: "Integration", sign: "Libra", exaltation: "Clarity", detriment: "Uncertainty", keywords: ["intuition", "insight", "instinct"], codon: "CUA" },
  { number: 58, name: "Vitality", center: "Root", circuit: "Understanding", sign: "Capricorn", exaltation: "Stamina", detriment: "Dissatisfaction", keywords: ["vitality", "joy", "life"], codon: "CUG" },
  { number: 59, name: "Sexuality", center: "Sacral", circuit: "Ego", sign: "Scorpio", exaltation: "Intimacy", detriment: "Dishonesty", keywords: ["sexuality", "intimacy", "dissemination"], codon: "AUU" },
  { number: 60, name: "Limitation", center: "Root", circuit: "Understanding", sign: "Capricorn", exaltation: "Realism", detriment: "Mutiny", keywords: ["limitation", "acceptance", "mutation"], codon: "AUC" },
  { number: 61, name: "Inner Truth", center: "Head", circuit: "Knowing", sign: "Capricorn", exaltation: "Certainty", detriment: "Psychosis", keywords: ["inner", "truth", "mystery"], codon: "AUA" },
  { number: 62, name: "Detail", center: "Throat", circuit: "Understanding", sign: "Capricorn", exaltation: "Caution", detriment: "Hypocrisy", keywords: ["detail", "facts", "logic"], codon: "AUG" },
  { number: 63, name: "Doubt", center: "Head", circuit: "Understanding", sign: "Cancer", exaltation: "Inquiry", detriment: "Confusion", keywords: ["doubt", "inquiry", "after"], codon: "GUU" },
  { number: 64, name: "Confusion", center: "Head", circuit: "Understanding", sign: "Cancer", exaltation: "Illumination", detriment: "Imagination", keywords: ["confusion", "before", "understanding"], codon: "GUC" },
];

export function getGate(number: number): GateDef | undefined {
  return GATES.find(g => g.number === number);
}

// Gate → I Ching hexagram mapping (canonical)
export const GATE_TO_HEXAGRAM: Record<number, number> = {
  1: 1, 2: 23, 3: 8, 4: 20, 5: 16, 6: 35, 7: 45, 8: 12,
  9: 15, 10: 52, 11: 56, 12: 30, 13: 50, 14: 28, 15: 44, 16: 24,
  17: 27, 18: 4, 19: 60, 20: 41, 21: 54, 22: 38, 23: 58, 24: 47,
  25: 6, 26: 18, 27: 48, 28: 57, 29: 32, 30: 50, 31: 28, 32: 44,
  33: 13, 34: 10, 35: 21, 36: 3, 37: 51, 38: 42, 39: 3, 40: 27,
  41: 24, 42: 2, 43: 23, 44: 8, 45: 20, 46: 16, 47: 35, 48: 45,
  49: 12, 50: 15, 51: 52, 52: 56, 53: 30, 54: 50, 55: 28, 56: 44,
  57: 24, 58: 27, 59: 4, 60: 60, 61: 41, 62: 54, 63: 38, 64: 58,
};

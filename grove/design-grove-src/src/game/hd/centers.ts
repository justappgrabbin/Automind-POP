/**
 * 9 Centers — the CPUs of the HD computational substrate.
 * Defined = active CPU with energy. Undefined = open, conditioning-prone.
 */

export interface CenterDef {
  name: string;
  label: string;
  color: string; // hex
  biological: string;
  function: string;
  neuralMap: string;
  keywords: string[];
}

export const CENTERS: CenterDef[] = [
  {
    name: "Head",
    label: "Head",
    color: "#c8a2c8", // lilac
    biological: "Pineal",
    function: "Pressure to think, questions, inspiration",
    neuralMap: "DFF/LSM input",
    keywords: ["inspiration", "questions", "pressure"],
  },
  {
    name: "Ajna",
    label: "Ajna",
    color: "#6b8e6b", // sage
    biological: "Pituitary / Frontal Cortex",
    function: "Mental awareness, concepts, analysis",
    neuralMap: "DFF/LSM processor",
    keywords: ["mind", "concepts", "analysis"],
  },
  {
    name: "Throat",
    label: "Throat",
    color: "#e8c547", // amber
    biological: "Thyroid / Vocal apparatus",
    function: "Communication, manifestation, action",
    neuralMap: "Output / speech",
    keywords: ["communication", "action", "manifestation"],
  },
  {
    name: "G",
    label: "G Center",
    color: "#d4a574", // tan
    biological: "Liver / Blood",
    function: "Identity, direction, love",
    neuralMap: "DRN/DAE core",
    keywords: ["identity", "direction", "love"],
  },
  {
    name: "Heart",
    label: "Heart / Ego",
    color: "#c44d4d", // red
    biological: "Heart / Stomach",
    function: "Willpower, ego, material world",
    neuralMap: "HMM controller",
    keywords: ["will", "ego", "material"],
  },
  {
    name: "SolarPlexus",
    label: "Solar Plexus",
    color: "#e89a3c", // orange
    biological: "Pancreas / Solar plexus nerve",
    function: "Emotions, desire, passion",
    neuralMap: "MC sensor",
    keywords: ["emotions", "desire", "passion"],
  },
  {
    name: "Sacral",
    label: "Sacral",
    color: "#d94e8f", // magenta
    biological: "Ovaries / Testes",
    function: "Life force, work force, sexuality",
    neuralMap: "Motor / generator core",
    keywords: ["energy", "work", "sexuality"],
  },
  {
    name: "Spleen",
    label: "Spleen",
    color: "#5a9e6b", // green
    biological: "Spleen / Lymphatic",
    function: "Intuition, survival, health",
    neuralMap: "LSM survival",
    keywords: ["intuition", "survival", "health"],
  },
  {
    name: "Root",
    label: "Root",
    color: "#8b4513", // brown
    biological: "Adrenals",
    function: "Adrenaline, stress, drive",
    neuralMap: "DFF motor",
    keywords: ["stress", "drive", "adrenaline"],
  },
];

export function getCenter(name: string): CenterDef | undefined {
  return CENTERS.find(c => c.name === name);
}

// Center positions for bodygraph visualization (normalized 0-1 coords)
export const CENTER_POSITIONS: Record<string, { x: number; y: number }> = {
  Head: { x: 0.5, y: 0.05 },
  Ajna: { x: 0.5, y: 0.18 },
  Throat: { x: 0.5, y: 0.32 },
  G: { x: 0.5, y: 0.48 },
  Heart: { x: 0.72, y: 0.48 },
  SolarPlexus: { x: 0.72, y: 0.65 },
  Sacral: { x: 0.5, y: 0.65 },
  Spleen: { x: 0.28, y: 0.55 },
  Root: { x: 0.5, y: 0.82 },
};

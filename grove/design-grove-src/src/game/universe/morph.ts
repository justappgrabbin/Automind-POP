/**
 * Morph Engine — the world becomes what you tell it to be.
 *
 * Same intent string → same world, every time. Deterministic substrate:
 * the words are hashed (BHANTUGH-style: the letters are the seed) and
 * unfolded into a full theme. No randomness, no hidden state — say it
 * again and you get it again.
 */

export interface ThemeParams {
  intent: string;
  label: string;          // short human-readable world name
  sky: string;
  fog: string;
  fogDensity: number;     // three.js fog near-far driver
  ground: string;
  sunTint: string;
  ambientTint: string;
  treeColors: string[];
  treeCount: number;
  treeShape: "cone" | "blob";
  trunkColor: string;
  rockColor: string;
  rockCount: number;
  housePalette: string[];
  roofPalette: string[];
  nightSky: string;       // sky tint when timeOfDay is night
}

// --- deterministic hash → PRNG (mulberry32 over an FNV-ish seed) ---
function seedFromIntent(intent: string): number {
  let h = 2166136261;
  const s = intent.toLowerCase().trim();
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function prng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// --- palette helpers ---
function hsl(h: number, s: number, l: number): string {
  h = ((h % 360) + 360) % 360;
  s = Math.min(1, Math.max(0, s)); l = Math.min(1, Math.max(0, l));
  const c = (1 - Math.abs(2 * l - 1)) * s;
  const x = c * (1 - Math.abs(((h / 60) % 2) - 1));
  const m = l - c / 2;
  let r = 0, g = 0, b = 0;
  if (h < 60) [r, g, b] = [c, x, 0];
  else if (h < 120) [r, g, b] = [x, c, 0];
  else if (h < 180) [r, g, b] = [0, c, x];
  else if (h < 240) [r, g, b] = [0, x, c];
  else if (h < 300) [r, g, b] = [x, 0, c];
  else [r, g, b] = [c, 0, x];
  const to = (v: number) => Math.round((v + m) * 255).toString(16).padStart(2, "0");
  return `#${to(r)}${to(g)}${to(b)}`;
}

// --- mood lexicon: declared keywords steer hue family; the hash does the rest ---
interface MoodAnchor {
  keywords: string[];
  label: string;
  groundHue: number; groundSat: number; groundLit: number;
  skyHue: number; skySat: number; skyLit: number;
  treeHue: number;
  shape: "cone" | "blob";
  nightish?: boolean;
}

const MOODS: MoodAnchor[] = [
  { keywords: ["cyber", "neon", "synth", "vapor"], label: "Neon Grid", groundHue: 270, groundSat: 0.35, groundLit: 0.14, skyHue: 300, skySat: 0.5, skyLit: 0.2, treeHue: 180, shape: "cone", nightish: true },
  { keywords: ["autumn", "fall", "cozy", "harvest"], label: "Autumn Hearth", groundHue: 35, groundSat: 0.45, groundLit: 0.3, skyHue: 25, skySat: 0.5, skyLit: 0.6, treeHue: 20, shape: "blob" },
  { keywords: ["ocean", "underwater", "sea", "reef"], label: "Tide Hollow", groundHue: 180, groundSat: 0.3, groundLit: 0.35, skyHue: 200, skySat: 0.6, skyLit: 0.55, treeHue: 160, shape: "blob" },
  { keywords: ["desert", "dune", "mesa"], label: "Dune Field", groundHue: 40, groundSat: 0.5, groundLit: 0.5, skyHue: 45, skySat: 0.6, skyLit: 0.7, treeHue: 90, shape: "cone" },
  { keywords: ["night", "midnight", "moon", "star"], label: "Moonmere", groundHue: 230, groundSat: 0.25, groundLit: 0.16, skyHue: 240, skySat: 0.4, skyLit: 0.12, treeHue: 220, shape: "cone", nightish: true },
  { keywords: ["candy", "pink", "dream", "plush"], label: "Sugarthicket", groundHue: 320, groundSat: 0.4, groundLit: 0.5, skyHue: 300, skySat: 0.5, skyLit: 0.7, treeHue: 340, shape: "blob" },
  { keywords: ["snow", "winter", "frost", "ice"], label: "Frostreach", groundHue: 210, groundSat: 0.15, groundLit: 0.8, skyHue: 220, skySat: 0.3, skyLit: 0.75, treeHue: 180, shape: "cone" },
  { keywords: ["volcano", "ember", "ash", "lava"], label: "Emberlands", groundHue: 10, groundSat: 0.3, groundLit: 0.18, skyHue: 15, skySat: 0.5, skyLit: 0.35, treeHue: 25, shape: "cone", nightish: true },
  { keywords: ["forest", "jungle", "moss", "grove"], label: "Deepgrove", groundHue: 120, groundSat: 0.4, groundLit: 0.25, skyHue: 140, skySat: 0.3, skyLit: 0.5, treeHue: 115, shape: "blob" },
];

const DEFAULT_MOOD: MoodAnchor = {
  keywords: [], label: "Meadowlark", groundHue: 130, groundSat: 0.3, groundLit: 0.38,
  skyHue: 210, skySat: 0.45, skyLit: 0.6, treeHue: 125, shape: "cone",
};

export function morphWorld(intent: string): ThemeParams {
  const rand = prng(seedFromIntent(intent));
  const lower = intent.toLowerCase();
  const mood = MOODS.find(m => m.keywords.some(k => lower.includes(k))) ?? DEFAULT_MOOD;

  const jitter = (base: number, span: number) => base + (rand() - 0.5) * span;

  const groundHue = jitter(mood.groundHue, 30);
  const skyHue = jitter(mood.skyHue, 25);
  const treeHue = jitter(mood.treeHue, 35);

  const treeColors = [0, 1, 2, 3].map(i =>
    hsl(treeHue + (i - 1.5) * 12, 0.35 + rand() * 0.25, 0.28 + rand() * 0.18)
  );
  const housePalette = [0, 1, 2].map(i =>
    hsl(jitter(groundHue, 60) + i * 10, 0.25 + rand() * 0.2, 0.55 + rand() * 0.2)
  );
  const roofPalette = [0, 1, 2].map(i =>
    hsl(jitter(mood.groundHue, 40) + i * 8, 0.4 + rand() * 0.2, 0.25 + rand() * 0.15)
  );

  return {
    intent,
    label: mood.label,
    sky: hsl(skyHue, mood.skySat, mood.skyLit),
    fog: hsl(skyHue, mood.skySat * 0.7, Math.min(0.9, mood.skyLit + 0.1)),
    fogDensity: 0.25 + rand() * 0.5,
    ground: hsl(groundHue, mood.groundSat, mood.groundLit),
    sunTint: mood.nightish ? hsl(skyHue + 30, 0.4, 0.7) : hsl(45, 0.5 + rand() * 0.2, 0.85),
    ambientTint: hsl(skyHue + 10, 0.3, 0.7),
    treeColors,
    treeCount: 20 + Math.floor(rand() * 40),
    treeShape: mood.shape,
    trunkColor: hsl(jitter(25, 20), 0.35, 0.2 + rand() * 0.1),
    rockColor: hsl(jitter(skyHue, 60), 0.08 + rand() * 0.1, 0.4 + rand() * 0.2),
    rockCount: 8 + Math.floor(rand() * 18),
    housePalette,
    roofPalette,
    nightSky: hsl(skyHue, mood.skySat * 0.8, Math.max(0.06, mood.skyLit * 0.25)),
  };
}

export const PRESET_INTENTS = [
  "cozy autumn forest",
  "neon cyber night",
  "underwater reef",
  "winter frost",
  "candy dream meadow",
  "volcanic embers",
];

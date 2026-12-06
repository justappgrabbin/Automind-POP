/**
 * Scene Orchestrator — content-aware morphing for the world.
 *
 * After SAIDO (Hu et al. 2025): the world keeps a library of scene
 * experts. Incoming content is classified into a known scene → that
 * expert's frozen theme activates (stability). Content that fits no
 * known scene spawns a NEW expert seeded from the content itself
 * (plasticity). Experts never mutate — old scenes are never forgotten,
 * new scenes are always learnable.
 */

import { morphWorld, type ThemeParams } from "./morph";
import { digestContent } from "./ingest";

export interface SceneExpert {
  id: string;
  label: string;        // human-readable scene name
  seedIntent: string;   // the words this scene's world is grown from
  theme: ThemeParams;   // frozen at birth — core knowledge, never rewritten
  hits: number;         // how often content has routed here
  bornDay: number;
}

// Declared scene lexicons — the known world. Each scene seeds its own
// morph theme. Keywords steer classification only; the theme itself is
// grown deterministically from the seed intent.
const KNOWN_SCENES: { label: string; seedIntent: string; keywords: string[] }[] = [
  {
    label: "Workshop",
    seedIntent: "focused workshop morning",
    keywords: ["project", "build", "task", "deadline", "todo", "code", "ship", "milestone", "sprint", "fix"],
  },
  {
    label: "Market",
    seedIntent: "bustling market day",
    keywords: ["customer", "price", "revenue", "sales", "business", "client", "offer", "product", "launch", "market"],
  },
  {
    label: "Hearth",
    seedIntent: "cozy hearth evening",
    keywords: ["friend", "family", "love", "partner", "team", "community", "call", "meet", "together", "home"],
  },
  {
    label: "Library",
    seedIntent: "quiet library afternoon",
    keywords: ["research", "paper", "study", "learn", "read", "notes", "theory", "chapter", "knowledge", "write"],
  },
  {
    label: "Garden",
    seedIntent: "wild garden bloom",
    keywords: ["grow", "plant", "health", "body", "food", "recipe", "sleep", "rest", "nature", "walk"],
  },
  {
    label: "Studio",
    seedIntent: "neon studio night",
    keywords: ["art", "design", "music", "draw", "paint", "video", "create", "render", "sound", "color"],
  },
];

export function classifyScene(text: string): { label: string; seedIntent: string } | null {
  const lower = text.toLowerCase();
  let best: { label: string; seedIntent: string } | null = null;
  let bestScore = 0;
  for (const scene of KNOWN_SCENES) {
    const score = scene.keywords.reduce((s, k) => {
      const re = new RegExp(`\\b${k}`, "g");
      return s + (lower.match(re)?.length ?? 0);
    }, 0);
    if (score > bestScore) {
      bestScore = score;
      best = { label: scene.label, seedIntent: scene.seedIntent };
    }
  }
  // need at least two keyword hits to count as recognition —
  // one stray word isn't a scene
  return bestScore >= 2 ? best : null;
}

/**
 * Route content through the scene library.
 * Known scene → its expert activates (theme frozen since birth).
 * Unknown content → a new expert is born, seeded from the content's
 * own top terms, and the library grows. Nothing is ever forgotten.
 */
export function orchestrateScene(
  library: SceneExpert[],
  name: string,
  raw: string,
  day: number
): { library: SceneExpert[]; scene: SceneExpert; isNew: boolean } {
  const known = classifyScene(`${name} ${raw}`);

  if (known) {
    const existing = library.find(s => s.label === known.label);
    if (existing) {
      // stability: activate the frozen expert, no rewriting
      return {
        library: library.map(s => (s.id === existing.id ? { ...s, hits: s.hits + 1 } : s)),
        scene: existing,
        isNew: false,
      };
    }
    // first time this known scene appears — birth its expert
    const scene: SceneExpert = {
      id: `scene-${known.label.toLowerCase()}`,
      label: known.label,
      seedIntent: known.seedIntent,
      theme: { ...morphWorld(known.seedIntent), label: known.label },
      hits: 1,
      bornDay: day,
    };
    return { library: [...library, scene], scene, isNew: true };
  }

  // unknown content → plasticity: grow a scene from the content itself
  const digest = digestContent(raw);
  const seed = digest.topTerms.length >= 2
    ? digest.topTerms.slice(0, 3).map(([t]) => t).join(" ")
    : name.toLowerCase();
  const top = digest.topTerms[0]?.[0];
  const label = top ? top[0].toUpperCase() + top.slice(1) : "Unnamed";
  const id = `scene-${seed.replace(/\s+/g, "-")}`;

  const existing = library.find(s => s.id === id);
  if (existing) {
    return {
      library: library.map(s => (s.id === id ? { ...s, hits: s.hits + 1 } : s)),
      scene: existing,
      isNew: false,
    };
  }

  const scene: SceneExpert = {
    id,
    label: `${label} Field`,
    seedIntent: seed,
    theme: { ...morphWorld(seed), label: `${label} Field` },
    hits: 1,
    bornDay: day,
  };
  return { library: [...library, scene], scene, isNew: true };
}

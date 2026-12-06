/**
 * You-N-I-Verse Ingestion Engine
 * Upload → Digest → Classify → Materialize
 *
 * Fully deterministic: no LLM calls, no hidden inference. Every classification
 * ships with the rule trace that produced it, and the user can override the
 * class at upload time — the system never silently re-guesses.
 */

export type WorkClass = "project" | "business" | "connection" | "artifact";

export interface Digest {
  wordCount: number;
  lineCount: number;
  sectionCount: number;      // headings / blank-line separated blocks
  topTerms: [string, number][];  // most frequent content terms
  entities: string[];        // capitalized multi-letter tokens (names, places)
  urls: string[];
  emails: string[];
  checkboxTotal: number;     // markdown-style checkboxes found
  checkboxDone: number;      // of those, checked
  signals: Record<string, number>; // keyword-signal tallies used by classifier
}

export interface ClassificationResult {
  workClass: WorkClass;
  trace: string[];           // which rules fired, in order, human-readable
  completion: number;        // 0..1 initial completion estimate
}

export interface WorkItem {
  id: string;
  name: string;
  workClass: WorkClass;
  digest: Digest;
  completion: number;        // 0..1, advances as the agent works
  trace: string[];
  createdDay: number;        // village day of upload
  overridden: boolean;       // user chose the class manually
}

// === Signal lexicons (declared, inspectable) ===

const SIGNALS: Record<string, string[]> = {
  connection: ["http://", "https://", "www.", "@", "email", "contact", "linkedin", "github.com", "phone", "meet", "introduction", "referral"],
  business: ["revenue", "customer", "client", "price", "pricing", "invoice", "product", "sales", "market", "subscription", "profit", "business plan", "startup", "funding", "investor", "shop", "store", "checkout", "order"],
  project: ["todo", "task", "milestone", "roadmap", "deadline", "wip", "draft", "in progress", "sprint", "backlog", "deliverable", "spec", "prototype", "version", "phase", "- [ ]", "- [x]"],
  completion: ["done", "complete", "completed", "finished", "shipped", "launched", "released", "published", "- [x]", "[x]"],
};

const STOPWORDS = new Set(
  "the a an and or but of to in for on with as at by from is are was were be been it its this that these those we you i they he she not no yes do does did have has had will would can could should".split(" ")
);

// === Digestion ===

export function digestContent(raw: string): Digest {
  const text = raw.slice(0, 200_000); // hard cap: digest the head of large uploads
  const lines = text.split(/\r?\n/);
  const lineCount = lines.length;
  const sectionCount = lines.filter(l => l.trim() === "").length + lines.filter(l => /^\s*#{1,6}\s/.test(l)).length;

  const urls = Array.from(text.matchAll(/https?:\/\/[^\s)\]"']+/g)).map(m => m[0]).slice(0, 50);
  const emails = Array.from(text.matchAll(/[\w.+-]+@[\w-]+\.[\w.]+/g)).map(m => m[0]).slice(0, 50);

  const checkboxTotal = (text.match(/- \[[ xX]\]/g) || []).length;
  const checkboxDone = (text.match(/- \[[xX]\]/g) || []).length;

  // Term frequencies
  const tokens = text.toLowerCase().match(/[a-z][a-z0-9'-]{2,}/g) || [];
  const freq = new Map<string, number>();
  for (const t of tokens) {
    if (STOPWORDS.has(t)) continue;
    freq.set(t, (freq.get(t) || 0) + 1);
  }
  const topTerms = Array.from(freq.entries()).sort((a, b) => b[1] - a[1]).slice(0, 12);

  // Entities: capitalized tokens (not sentence-initial heuristics — keep it simple and declared)
  const entityTokens = text.match(/(?<=[.?!]\s|^|\s)[A-Z][a-zA-Z]{3,}/g) || [];
  const entityFreq = new Map<string, number>();
  for (const e of entityTokens) entityFreq.set(e, (entityFreq.get(e) || 0) + 1);
  const entities = Array.from(entityFreq.entries())
    .filter(([, n]) => n >= 2)           // must recur to count as an entity
    .sort((a, b) => b[1] - a[1])
    .slice(0, 10)
    .map(([e]) => e);

  // Signal tallies
  const lower = text.toLowerCase();
  const signals: Record<string, number> = {};
  for (const [key, words] of Object.entries(SIGNALS)) {
    signals[key] = words.reduce((acc, w) => acc + lower.split(w).length - 1, 0);
  }

  return {
    wordCount: tokens.length,
    lineCount,
    sectionCount,
    topTerms,
    entities,
    urls,
    emails,
    checkboxTotal,
    checkboxDone,
    signals,
  };
}

// === Classification (ordered, declared rules — first decisive rule wins) ===

export function classifyDigest(digest: Digest): ClassificationResult {
  const trace: string[] = [];
  const s = digest.signals;
  const words = Math.max(digest.wordCount, 1);

  const density = (k: string) => (s[k] || 0) / words;

  // Completion estimate: checkbox ratio if present, else completion-signal hint
  let completion = 0.1;
  if (digest.checkboxTotal > 0) {
    completion = digest.checkboxDone / digest.checkboxTotal;
    trace.push(`completion = ${digest.checkboxDone}/${digest.checkboxTotal} checked boxes = ${(completion * 100).toFixed(0)}%`);
  } else if (density("completion") > 0.01) {
    completion = 0.6;
    trace.push("completion language is dense — estimated 60% complete (override if wrong)");
  } else {
    trace.push("no checkbox structure — starting at 10% (override by working it)");
  }

  // Rule 1: a thing whose substance is pointers to people/places is a connection
  const pointerCount = digest.urls.length + digest.emails.length;
  if (pointerCount >= 3 && pointerCount > digest.sectionCount) {
    trace.push(`rule 1: ${pointerCount} URLs/emails dominate the content → connection`);
    return { workClass: "connection", trace, completion: 1 };
  }

  // Rule 2: commerce vocabulary at working density → business
  if (density("business") > 0.008 && s.business >= 5) {
    trace.push(`rule 2: ${s.business} commerce signals (${(density("business") * 100).toFixed(1)}% of words) → business`);
    return { workClass: "business", trace, completion };
  }

  // Rule 3: work-structure signals → project
  if (s.project >= 3 || digest.checkboxTotal >= 2) {
    trace.push(`rule 3: ${s.project} work-structure signals, ${digest.checkboxTotal} checkboxes → project`);
    return { workClass: "project", trace, completion };
  }

  // Rule 4: commerce present but below business threshold → still a project, flagged
  if (s.business >= 2) {
    trace.push(`rule 4: some commerce signals (${s.business}) but below business density → project (consider overriding to business)`);
    return { workClass: "project", trace, completion };
  }

  // Default: knowledge / raw material → artifact
  trace.push("rule 5: no dominant work, commerce, or pointer structure → artifact (reference material)");
  return { workClass: "artifact", trace, completion: 1 };
}

export function ingestUpload(id: string, name: string, raw: string, createdDay: number, override: WorkClass | null = null): WorkItem {
  const digest = digestContent(raw);
  const result = classifyDigest(digest);
  if (override) {
    result.trace.push(`user override: classified as ${override} by explicit choice`);
  }
  return {
    id,
    name,
    workClass: override ?? result.workClass,
    digest,
    completion: override === "project" && result.completion >= 1 ? 0.1 : result.completion,
    trace: result.trace,
    createdDay,
    overridden: override !== null,
  };
}

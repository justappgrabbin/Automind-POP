// Adapter for the original bundled Evidence Memory engine; no app or network I/O.
import { retrieveEvidence, verifyEvidence } from "../../sources/here-evidence-memory/dist/index.js";

export function verifiedEvidence({ sources, options }) {
  if (!Array.isArray(sources) || !options || typeof options.ownerId !== "string" ||
      typeof options.query !== "string" || !sources.every(s => s.ownerId === options.ownerId)) {
    throw new TypeError("Evidence must be scoped to one resident.");
  }
  const result = retrieveEvidence(sources, options);
  const byId = new Map(sources.map(source => [source.id, source]));
  if (!result.evidence.every(evidence => {
    const source = byId.get(evidence.sourceId);
    return source && verifyEvidence(evidence, source, options);
  })) throw new Error("Evidence verification failed");
  return { ...result, verified: true };
}

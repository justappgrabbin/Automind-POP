import { retrieveEvidence, verifyEvidence } from "../../sources/here-evidence-memory/dist/index.js";

let input = "";
for await (const chunk of process.stdin) input += chunk;
try {
  const { sources, options } = JSON.parse(input);
  const result = retrieveEvidence(sources, options);
  const byId = new Map(sources.map(source => [source.id, source]));
  const verified = result.evidence.every(evidence => {
    const source = byId.get(evidence.sourceId);
    return source && verifyEvidence(evidence, source, options);
  });
  if (!verified) throw new Error("Evidence verification failed");
  process.stdout.write(JSON.stringify({ ...result, verified: true }));
} catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  process.exit(1);
}

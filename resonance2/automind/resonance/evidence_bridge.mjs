import { verifiedEvidence } from "./evidence-core.mjs";

let input = "";
for await (const chunk of process.stdin) input += chunk;
try {
  process.stdout.write(JSON.stringify(verifiedEvidence(JSON.parse(input))));
} catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  process.exit(1);
}

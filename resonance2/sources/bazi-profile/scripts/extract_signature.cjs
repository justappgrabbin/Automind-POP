#!/usr/bin/env node

const path = require("node:path");
const {
  buildSignature,
  chartFromArgs,
  parseArgs,
  writeJson,
} = require("./lib/profile_core.cjs");

function usage(exitCode = 0) {
  const text = [
    "Usage:",
    '  node scripts/extract_signature.cjs --solar "1999-06-24 14:00:00" --gender male --sect 2',
    '  node scripts/extract_signature.cjs --chart ./chart.json',
    "",
    "Options:",
    "  --chart   Existing chart JSON from calc_bazi.cjs",
    "  --solar   Local civil Gregorian datetime, YYYY-MM-DD [HH:mm[:ss]]",
    "  --lunar   Local civil lunar datetime, YYYY-MM-DD [HH:mm[:ss]]",
    "  --gender  male|female|男|女",
    "  --sect    1 or 2",
    "  --out     Write result JSON to file",
  ].join("\n");
  console.error(text);
  process.exit(exitCode);
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || args.h) {
    usage(0);
  }

  const chart = chartFromArgs(args);
  const signature = buildSignature(chart);

  if (args.out) {
    writeJson(path.resolve(args.out), signature);
  }

  console.log(JSON.stringify(signature, null, 2));
}

try {
  main();
} catch (error) {
  console.error(error && error.message ? error.message : String(error));
  process.exit(1);
}

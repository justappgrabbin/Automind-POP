#!/usr/bin/env node

const fs = require("node:fs");
const path = require("node:path");
const {
  GENERIC_BANNED_PHRASES,
  ensureSignature,
  overlapRatio,
  parseArgs,
  readJson,
} = require("./lib/profile_core.cjs");

function usage(exitCode = 0) {
  const text = [
    "Usage:",
    "  node scripts/lint_distinctiveness.cjs --report ./report.md --signature ./signature.json [--previous-report ./old.md] [--fail-on-error]",
    "",
    "Checks:",
    "  - banned generic phrases",
    "  - anchor coverage",
    "  - exclusion coverage",
    "  - confidence markers",
    "  - overlap with previous report",
  ].join("\n");
  console.error(text);
  process.exit(exitCode);
}

function occurrences(text, phrase) {
  const matches = String(text).match(new RegExp(phrase.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "g"));
  return matches ? matches.length : 0;
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || args.h) {
    usage(0);
  }
  if (!args.report) {
    usage(1);
  }

  const report = fs.readFileSync(path.resolve(args.report), "utf8");
  const signature = args.signature ? ensureSignature(readJson(path.resolve(args.signature))) : null;
  const previousReport = args["previous-report"] ? fs.readFileSync(path.resolve(args["previous-report"]), "utf8") : "";

  const checks = [];
  let score = 100;

  const genericHits = GENERIC_BANNED_PHRASES.map((phrase) => ({
    phrase,
    count: occurrences(report, phrase),
  })).filter((item) => item.count > 0);
  const bannedPass = genericHits.length === 0;
  checks.push({
    name: "banned_generic_phrases",
    pass: bannedPass,
    detail: genericHits,
  });
  if (!bannedPass) {
    score -= Math.min(30, genericHits.reduce((sum, item) => sum + item.count * 6, 0));
  }

  if (signature) {
    const anchors = signature.structural_signature.unique_anchors || [];
    const precisionMarkers = signature.structural_signature.precision_markers || [];
    const anchorHits = anchors.filter((anchor) => report.includes(anchor.label));
    const markerHits = precisionMarkers.filter((marker) => report.includes(marker.label));
    const relationHits = markerHits.filter((marker) => marker.source === "relation");
    const anchorPass =
      anchorHits.length >= Math.min(3, anchors.length) ||
      anchorHits.length >= 2 ||
      (anchorHits.length >= 1 && relationHits.length >= 1 && markerHits.length >= 3) ||
      markerHits.length >= 4;
    checks.push({
      name: "anchor_coverage",
      pass: anchorPass,
      detail: {
        hit_count: anchorHits.length,
        required: Math.min(3, anchors.length),
        hits: anchorHits.map((item) => item.label),
        precision_hit_count: markerHits.length,
        precision_hits: markerHits.map((item) => `${item.source}:${item.label}`),
      },
    });
    if (!anchorPass) {
      score -= 20;
    }

    const antiPatterns = signature.structural_signature.anti_patterns || [];
    const antiHits = antiPatterns.filter((item) => report.includes(item.label));
    const exclusionPass = antiHits.length >= Math.min(1, antiPatterns.length) || occurrences(report, "不是") >= 2;
    checks.push({
      name: "exclusion_layer",
      pass: exclusionPass,
      detail: {
        hits: antiHits.map((item) => item.label),
        not_count: occurrences(report, "不是"),
      },
    });
    if (!exclusionPass) {
      score -= 15;
    }
  }

  const confidenceCount =
    occurrences(report, "高置信") +
    occurrences(report, "中置信") +
    occurrences(report, "需要现实验证") +
    occurrences(report, "低置信");
  const confidencePass = confidenceCount >= 2;
  checks.push({
    name: "confidence_markers",
    pass: confidencePass,
    detail: { count: confidenceCount },
  });
  if (!confidencePass) {
    score -= 15;
  }

  if (previousReport) {
    const overlap = overlapRatio(report, previousReport);
    const overlapPass = overlap < 0.35;
    checks.push({
      name: "previous_report_overlap",
      pass: overlapPass,
      detail: { ratio: Number(overlap.toFixed(3)) },
    });
    if (!overlapPass) {
      score -= 20;
    }
  }

  const result = {
    pass: score >= 70 && checks.every((item) => item.pass),
    score,
    checks,
  };

  console.log(JSON.stringify(result, null, 2));
  if (!result.pass && args["fail-on-error"]) {
    process.exit(1);
  }
}

try {
  main();
} catch (error) {
  console.error(error && error.message ? error.message : String(error));
  process.exit(1);
}

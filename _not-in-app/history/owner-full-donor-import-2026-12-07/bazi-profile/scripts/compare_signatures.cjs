#!/usr/bin/env node

const path = require("node:path");
const {
  parseArgs,
  readJson,
  ensureSignature,
} = require("./lib/profile_core.cjs");

function usage(exitCode = 0) {
  const text = [
    "Usage:",
    "  node scripts/compare_signatures.cjs --a ./a-signature.json --b ./b-signature.json",
    "",
    "Options:",
    "  --a    Signature JSON or chart JSON for person A",
    "  --b    Signature JSON or chart JSON for person B",
    "  --out  Optional output file",
  ].join("\n");
  console.error(text);
  process.exit(exitCode);
}

function addDifference(bucket, item) {
  if (!item || !item.label) {
    return;
  }
  bucket.push(item);
}

function topRoleName(signature) {
  return signature.structural_signature.role_counts.sorted[0]?.name || null;
}

function relationStyleName(signature) {
  return signature.structural_signature.style_flags.relation_style;
}

function compare(a, b) {
  const differences = [];

  if (a.source["日主"] !== b.source["日主"]) {
    addDifference(differences, {
      label: "日主不同",
      summary: `A 是 ${a.source["日主"]} 日主，B 是 ${b.source["日主"]} 日主，底层能量组织方式不是一类。`,
      confidence: "高置信",
      evidence: [`A=${a.source["八字"]}`, `B=${b.source["八字"]}`],
      score: 5,
    });
  }

  if (relationStyleName(a) !== relationStyleName(b)) {
    addDifference(differences, {
      label: "关系结构节奏不同",
      summary: `A 更偏 ${relationStyleName(a)}，B 更偏 ${relationStyleName(b)}，推进和关系体感不会像同一型。`,
      confidence: "高置信",
      evidence: [
        `A关系风格=${relationStyleName(a)}`,
        `B关系风格=${relationStyleName(b)}`,
      ],
      score: 4,
    });
  }

  if (topRoleName(a) !== topRoleName(b)) {
    addDifference(differences, {
      label: "主导十神类别不同",
      summary: `A 的重心在 ${topRoleName(a) || "未知"}，B 的重心在 ${topRoleName(b) || "未知"}，强项和防御方式都会分叉。`,
      confidence: "高置信",
      evidence: [
        `A=${topRoleName(a) || "未知"}`,
        `B=${topRoleName(b) || "未知"}`,
      ],
      score: 4,
    });
  }

  if (Boolean(a.structural_signature.style_flags.day_hour_same) !== Boolean(b.structural_signature.style_flags.day_hour_same)) {
    addDifference(differences, {
      label: "自我重复强化程度不同",
      summary: `只有 ${a.structural_signature.style_flags.day_hour_same ? "A" : "B"} 有明显的日时同柱/自我重复强化信号，稳定性和固着度不同。`,
      confidence: "高置信",
      evidence: [
        `A日时同柱=${Boolean(a.structural_signature.style_flags.day_hour_same)}`,
        `B日时同柱=${Boolean(b.structural_signature.style_flags.day_hour_same)}`,
      ],
      score: 4,
    });
  }

  const aAnchors = new Set(a.structural_signature.unique_anchors.map((item) => item.label));
  const bAnchors = new Set(b.structural_signature.unique_anchors.map((item) => item.label));
  const onlyA = [...aAnchors].filter((item) => !bAnchors.has(item));
  const onlyB = [...bAnchors].filter((item) => !aAnchors.has(item));
  if (onlyA.length || onlyB.length) {
    addDifference(differences, {
      label: "独特点不重合",
      summary: `A 更像 ${onlyA.slice(0, 2).join(" / ") || "无"}；B 更像 ${onlyB.slice(0, 2).join(" / ") || "无"}。`,
      confidence: "中置信",
      evidence: [`onlyA=${onlyA.join(", ")}`, `onlyB=${onlyB.join(", ")}`],
      score: 3,
    });
  }

  return differences
    .sort((x, y) => y.score - x.score || x.label.localeCompare(y.label, "zh-Hans-CN"))
    .slice(0, 5);
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || args.h) {
    usage(0);
  }
  if (!args.a || !args.b) {
    usage(1);
  }

  const a = ensureSignature(readJson(path.resolve(args.a)));
  const b = ensureSignature(readJson(path.resolve(args.b)));
  const output = {
    a: a.source,
    b: b.source,
    differences: compare(a, b),
  };
  console.log(JSON.stringify(output, null, 2));
}

module.exports = { compare };
if (require.main === module) {
  try {
    main();
  } catch(error) {
    console.error(error && error.message ? error.message : String(error));
    process.exitCode = 1;
  }
}

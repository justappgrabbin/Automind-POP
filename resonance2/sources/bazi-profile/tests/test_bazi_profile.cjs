#!/usr/bin/env node

const assert = require("node:assert/strict");
const cp = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const productRoot = "/Users/zhangzhaoyang/Desktop/禅拍课程/bazi-profile";
const extractPath = path.join(productRoot, "scripts", "extract_signature.cjs");
const comparePath = path.join(productRoot, "scripts", "compare_signatures.cjs");
const followupPath = path.join(productRoot, "scripts", "generate_followup_flow.cjs");
const lintPath = path.join(productRoot, "scripts", "lint_distinctiveness.cjs");

function runJson(scriptPath, args) {
  const stdout = cp.execFileSync("node", [scriptPath, ...args], {
    cwd: productRoot,
    encoding: "utf8",
  });
  return JSON.parse(stdout);
}

function runLint(args) {
  return cp.spawnSync("node", [lintPath, ...args], {
    cwd: productRoot,
    encoding: "utf8",
  });
}

function main() {
  const userSig = runJson(extractPath, ["--solar", "1995-03-03 18:30:00", "--gender", "male", "--sect", "2"]);
  const galaSig = runJson(extractPath, ["--solar", "1999-06-24 14:00:00", "--gender", "male", "--sect", "2"]);

  assert.equal(userSig.source["八字"], "乙亥 戊寅 癸巳 辛酉");
  assert.equal(galaSig.source["八字"], "己卯 庚午 丁未 丁未");

  const userAnchorLabels = userSig.structural_signature.unique_anchors.map((item) => item.label);
  const galaAnchorLabels = galaSig.structural_signature.unique_anchors.map((item) => item.label);
  const galaPrecisionLabels = galaSig.structural_signature.precision_markers.map((item) => item.label);
  assert.ok(userAnchorLabels.some((label) => label.includes("亥巳相冲")));
  assert.ok(galaAnchorLabels.some((label) => label.includes("日时同柱")));
  assert.ok(galaAnchorLabels.some((label) => label.includes("地支重复:未x2")));
  assert.ok(galaPrecisionLabels.includes("月干正财透出"));
  assert.ok(galaPrecisionLabels.includes("合:午未合火"));

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "bazi-profile-"));
  const userPath = path.join(tmpDir, "user-signature.json");
  const galaPath = path.join(tmpDir, "gala-signature.json");
  fs.writeFileSync(userPath, JSON.stringify(userSig, null, 2));
  fs.writeFileSync(galaPath, JSON.stringify(galaSig, null, 2));

  const comparison = runJson(comparePath, ["--a", userPath, "--b", galaPath]);
  assert.ok(comparison.differences.some((item) => item.label === "日主不同"));
  assert.ok(comparison.differences.length >= 3);

  const followup = runJson(followupPath, [
    "--solar",
    "1995-03-03 18:30:00",
    "--gender",
    "male",
    "--sect",
    "2",
    "--format",
    "json",
    "--year",
    "2026",
  ]);
  assert.equal(followup.mode, "deep_followup");
  assert.equal(followup.source["当前大运"], "乙亥");
  assert.ok(followup.overview_round.recommended_next_tracks.length >= 3);
  assert.ok(
    followup.overview_round.recommended_next_tracks.some((item) => item.id === "intimacy"),
  );
  assert.ok(
    followup.overview_round.recommended_next_tracks.some((item) => item.id === "timing"),
  );
  assert.ok(followup.domain_rounds.career.starter_prompt.includes("不要重讲整张盘"));
  assert.ok(followup.domain_rounds.intimacy.evidence_to_recap.length >= 2);

  const genericReportPath = path.join(tmpDir, "generic.md");
  fs.writeFileSync(
    genericReportPath,
    [
      "你感受力很强，你有表达天赋，你需要边界。",
      "你适合有意义的工作，也容易内耗。",
    ].join("\n"),
  );
  const genericLint = runLint(["--report", genericReportPath, "--signature", galaPath, "--fail-on-error"]);
  assert.notEqual(genericLint.status, 0);
  const genericResult = JSON.parse(genericLint.stdout);
  assert.equal(genericResult.pass, false);

  const specificReportPath = path.join(tmpDir, "specific.md");
  fs.writeFileSync(
    specificReportPath,
    [
      "高置信判断：这盘最特别的是日时同柱，日柱与时柱同为丁未，所以自我风格会不断自我强化。",
      "高置信判断：地支重复:未x2，再加合:午未合火，不是外部冲突驱动型。",
      "中置信判断：月干正财透出，说明现实交换感不会完全缺位。",
      "这盘不是冷控制现实先行型，也不是高度分散变形型。",
    ].join("\n"),
  );
  const specificLint = runLint(["--report", specificReportPath, "--signature", galaPath, "--fail-on-error"]);
  assert.equal(specificLint.status, 0);
  const specificResult = JSON.parse(specificLint.stdout);
  assert.equal(specificResult.pass, true);
  assert.ok(
    specificResult.checks.find((item) => item.name === "anchor_coverage").detail.precision_hits.length >= 4,
  );

  const overlapLint = runLint([
    "--report",
    specificReportPath,
    "--signature",
    galaPath,
    "--previous-report",
    specificReportPath,
    "--fail-on-error",
  ]);
  assert.notEqual(overlapLint.status, 0);
  const overlapResult = JSON.parse(overlapLint.stdout);
  assert.equal(overlapResult.pass, false);
  assert.equal(
    overlapResult.checks.find((item) => item.name === "previous_report_overlap").pass,
    false,
  );

  console.log("PASS test_bazi_profile");
}

try {
  main();
} catch (error) {
  console.error(error);
  process.exit(1);
}

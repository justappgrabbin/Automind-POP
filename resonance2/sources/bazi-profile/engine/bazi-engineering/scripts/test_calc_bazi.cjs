#!/usr/bin/env node

const assert = require("node:assert/strict");
const cp = require("node:child_process");
const path = require("node:path");

const skillRoot = "/Users/zhangzhaoyang/.codex/skills/bazi-engineering";
const scriptPath = path.join(skillRoot, "scripts/calc_bazi.cjs");

function jsonNormalized(value) {
  return JSON.parse(JSON.stringify(value));
}

function runCalc(args) {
  const stdout = cp.execFileSync("node", [scriptPath, ...args], {
    cwd: skillRoot,
    encoding: "utf8",
  });
  return JSON.parse(stdout);
}

async function main() {
  const { buildBaziFromSolar, buildBaziFromLunar } = await import(path.join(skillRoot, "node_modules/cantian-tymext/dist/index.js"));

  const case1 = runCalc(["--solar", "1998-07-31 14:10:00", "--gender", "male", "--sect", "2"]);
  const ref1 = buildBaziFromSolar({ solarTime: "1998-07-31 14:10:00", sect: 2, gender: 1 });
  assert.equal(case1["八字"], "戊寅 己未 己卯 辛未");
  assert.equal(case1["八字"], ref1["八字"]);
  assert.deepEqual(case1["年柱"], jsonNormalized(ref1["年柱"]));
  assert.deepEqual(case1["月柱"], jsonNormalized(ref1["月柱"]));
  assert.deepEqual(case1["日柱"], jsonNormalized(ref1["日柱"]));
  assert.deepEqual(case1["时柱"], jsonNormalized(ref1["时柱"]));
  assert.deepEqual(case1["神煞"], jsonNormalized(ref1["神煞"]));
  assert.deepEqual(case1["刑冲合会"], jsonNormalized(ref1["刑冲合会"]));
  assert.deepEqual(case1["大运"], jsonNormalized(ref1["大运"]));

  const lateZiSect1 = runCalc(["--solar", "1988-02-15 23:30:00", "--gender", "female", "--sect", "1"]);
  const lateZiSect2 = runCalc(["--solar", "1988-02-15 23:30:00", "--gender", "female", "--sect", "2"]);
  assert.equal(lateZiSect1["八字"], "戊辰 甲寅 辛丑 戊子");
  assert.equal(lateZiSect2["八字"], "戊辰 甲寅 庚子 戊子");
  assert.notEqual(lateZiSect1["八字"], lateZiSect2["八字"]);

  const lunarInput = runCalc(["--lunar", "1998-06-09 14:10:00", "--gender", "male", "--sect", "2"]);
  const refLunar = buildBaziFromLunar({ lunarTime: "1998-06-09 14:10:00", sect: 2, gender: 1 });
  assert.equal(lunarInput["八字"], refLunar["八字"]);
  assert.equal(lunarInput["阳历"], "1998年7月31日 14:10:00");

  let invalidGenderFailed = false;
  try {
    runCalc(["--solar", "1998-07-31 14:10:00", "--gender", "robot"]);
  } catch (error) {
    invalidGenderFailed = true;
  }
  assert.equal(invalidGenderFailed, true);

  console.log("PASS test_calc_bazi");
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});

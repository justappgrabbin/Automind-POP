#!/usr/bin/env node

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i += 1) {
    const part = argv[i];
    if (!part.startsWith("--")) {
      continue;
    }
    const key = part.slice(2);
    const next = argv[i + 1];
    if (!next || next.startsWith("--")) {
      args[key] = true;
      continue;
    }
    args[key] = next;
    i += 1;
  }
  return args;
}

function usage(exitCode = 0) {
  const text = [
    "Usage:",
    '  node scripts/calc_bazi.cjs --solar "1998-07-31 14:10:00" --gender male --sect 2',
    '  node scripts/calc_bazi.cjs --lunar "1998-06-09 14:10:00" --gender female --sect 1',
    "",
    "Options:",
    "  --solar   Local civil Gregorian datetime, YYYY-MM-DD [HH:mm[:ss]]",
    "  --lunar   Local civil lunar datetime, YYYY-MM-DD [HH:mm[:ss]], leap month can use a negative month",
    "  --gender  male|female|男|女, default male",
    "  --sect    1 or 2, default 2",
  ].join("\n");
  console.error(text);
  process.exit(exitCode);
}

function parseDateTime(input) {
  const normalized = String(input).trim().replace("T", " ");
  const parts = normalized.split(/\s+/);
  const datePart = parts[0];
  const timePart = parts[1] || "00:00:00";
  const dateMatch = datePart.match(/^(-?\d{1,4})-(-?\d{1,2})-(\d{1,2})$/);
  if (!dateMatch) {
    throw new Error(`Invalid date: ${input}`);
  }
  const timePieces = timePart.split(":");
  if (timePieces.length < 2 || timePieces.length > 3) {
    throw new Error(`Invalid time: ${input}`);
  }
  const [year, month, day] = dateMatch.slice(1).map(Number);
  const hour = Number(timePieces[0]);
  const minute = Number(timePieces[1]);
  const second = Number(timePieces[2] || 0);
  if ([year, month, day, hour, minute, second].some((v) => Number.isNaN(v))) {
    throw new Error(`Invalid datetime: ${input}`);
  }
  return {
    year,
    month,
    day,
    hour,
    minute,
    second,
    normalized: [
      `${year}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`,
      `${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}:${String(second).padStart(2, "0")}`,
    ].join(" "),
  };
}

function parseGender(value) {
  const normalized = String(value || "male").toLowerCase();
  if (normalized === "male" || normalized === "m" || normalized === "男" || normalized === "1") {
    return { code: 1, label: "男" };
  }
  if (normalized === "female" || normalized === "f" || normalized === "女" || normalized === "0") {
    return { code: 0, label: "女" };
  }
  throw new Error(`Invalid gender: ${value}`);
}

function parseSect(value) {
  const sect = Number(value || 2);
  if (sect !== 1 && sect !== 2) {
    throw new Error(`Invalid sect: ${value}`);
  }
  return sect;
}

async function calculateBazi(args) {
  const { buildBaziFromLunar, buildBaziFromSolar } = await import("cantian-tymext");

  const hasSolar = Boolean(args.solar);
  const hasLunar = Boolean(args.lunar);
  if (hasSolar === hasLunar) {
    throw new Error('Choose exactly one of solar or lunar time.');
  }

  const gender = parseGender(args.gender);
  const sect = parseSect(args.sect);

  let inputMode;
  let inputText;
  let normalizedInput;
  let result;

  if (hasSolar) {
    inputMode = "solar";
    inputText = args.solar;
    normalizedInput = parseDateTime(args.solar).normalized;
    result = buildBaziFromSolar({
      solarTime: normalizedInput,
      sect,
      gender: gender.code,
    });
  } else {
    inputMode = "lunar";
    inputText = args.lunar;
    normalizedInput = parseDateTime(args.lunar).normalized;
    result = buildBaziFromLunar({
      lunarTime: normalizedInput,
      sect,
      gender: gender.code,
    });
  }

  const output = {
    输入模式: inputMode,
    输入时间: inputText,
    标准化输入: normalizedInput,
    性别: gender.label,
    子时流派: sect,
    说明: [
      "输入时间应为出生地的当地民用时间。",
      "当前脚本未做真太阳时修正；若任务要求严谨讨论，经度修正需要单独设计。",
      "排盘主结构来自 cantian-tymext，底层历法依赖 tyme4ts。",
    ],
    ...result,
  };

  return output;
}

module.exports = { calculateBazi };
if (require.main === module) {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || args.h) usage(0);
  calculateBazi(args).then(output => console.log(JSON.stringify(output, null, 2))).catch(error => {
    console.error(error && error.message ? error.message : String(error));
    process.exitCode = 1;
  });
}

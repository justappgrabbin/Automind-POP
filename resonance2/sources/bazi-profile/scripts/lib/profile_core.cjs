#!/usr/bin/env node

const cp = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const PRODUCT_ROOT = path.resolve(__dirname, "..", "..");
const ENGINE_ROOT = path.join(PRODUCT_ROOT, "engine", "bazi-engineering");
const CALC_SCRIPT = path.join(ENGINE_ROOT, "scripts", "calc_bazi.cjs");

const PILLARS = [
  { key: "年柱", short: "年" },
  { key: "月柱", short: "月" },
  { key: "日柱", short: "日" },
  { key: "时柱", short: "时" },
];

const STEM_TO_ELEMENT = {
  甲: "木",
  乙: "木",
  丙: "火",
  丁: "火",
  戊: "土",
  己: "土",
  庚: "金",
  辛: "金",
  壬: "水",
  癸: "水",
};

const RELATION_KIND_WEIGHT = {
  冲: 4,
  刑: 4,
  害: 3,
  伏吟: 3,
  破: 2,
  合: 2,
  半合: 2,
  暗合: 1,
};

const GENERIC_BANNED_PHRASES = [
  "你感受力很强",
  "你有表达天赋",
  "你需要边界",
  "你适合有意义的工作",
  "你容易内耗",
  "你很在意关系",
  "你适合创作",
  "你适合艺术",
];

const TEN_GOD_CATEGORY = {
  比肩: "比劫",
  劫财: "比劫",
  食神: "食伤",
  伤官: "食伤",
  偏财: "财",
  正财: "财",
  七杀: "官杀",
  正官: "官杀",
  偏印: "印",
  正印: "印",
};

const CATEGORY_LABEL = {
  比劫: "比劫",
  食伤: "食伤",
  财: "财",
  官杀: "官杀",
  印: "印",
};

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i += 1) {
    const current = argv[i];
    if (!current.startsWith("--")) {
      continue;
    }
    const key = current.slice(2);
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

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(filePath, "utf8"));
}

function writeJson(filePath, value) {
  fs.writeFileSync(filePath, JSON.stringify(value, null, 2) + "\n", "utf8");
}

function runCalc(calcArgs) {
  const stdout = cp.execFileSync("node", [CALC_SCRIPT, ...calcArgs], {
    cwd: ENGINE_ROOT,
    encoding: "utf8",
  });
  return JSON.parse(stdout);
}

function chartFromArgs(args) {
  if (args.chart) {
    return readJson(path.resolve(args.chart));
  }

  const calcArgs = [];
  for (const name of ["solar", "lunar", "gender", "sect"]) {
    if (args[name]) {
      calcArgs.push(`--${name}`, String(args[name]));
    }
  }

  if (!calcArgs.length) {
    throw new Error("Need --chart or calc args such as --solar/--lunar.");
  }

  return runCalc(calcArgs);
}

function pillarText(chart, pillarKey) {
  const pillar = chart[pillarKey];
  return `${pillar.天干.天干}${pillar.地支.地支}`;
}

function normalizeSentence(text) {
  return String(text || "")
    .replace(/\s+/g, " ")
    .replace(/[，。！？、；：“”"'`~!@#$%^&*()_+\-=[\]{}|\\;:,./<>?]/g, "")
    .trim();
}

function collectVisibleStems(chart) {
  return PILLARS.map(({ key, short }) => {
    const stem = chart[key].天干;
    return {
      pillar: short,
      stem: stem.天干,
      element: stem.五行,
      tenGod: stem.十神 || null,
    };
  });
}

function collectVisibleBranches(chart) {
  return PILLARS.map(({ key, short }) => {
    const branch = chart[key].地支;
    return {
      pillar: short,
      branch: branch.地支,
      element: branch.五行,
    };
  });
}

function collectHiddenStemTokens(chart) {
  const tokens = [];
  for (const { key, short } of PILLARS) {
    const hidden = chart[key].地支.藏干 || {};
    for (const slot of Object.keys(hidden)) {
      const item = hidden[slot];
      if (!item || !item.天干) {
        continue;
      }
      tokens.push({
        pillar: short,
        slot,
        stem: item.天干,
        tenGod: item.十神 || null,
        element: STEM_TO_ELEMENT[item.天干] || null,
      });
    }
  }
  return tokens;
}

function weightedCount(items, keyName, weight) {
  const counts = {};
  for (const item of items) {
    const key = item[keyName];
    if (!key) {
      continue;
    }
    counts[key] = (counts[key] || 0) + weight;
  }
  return counts;
}

function mergeCounts(...groups) {
  const merged = {};
  for (const group of groups) {
    for (const [key, value] of Object.entries(group)) {
      merged[key] = (merged[key] || 0) + value;
    }
  }
  return merged;
}

function sortCounts(counts) {
  return Object.entries(counts)
    .sort((a, b) => b[1] - a[1] || String(a[0]).localeCompare(String(b[0]), "zh-Hans-CN"))
    .map(([name, value]) => ({ name, value }));
}

function buildRoleCounts(chart) {
  const visibleStems = collectVisibleStems(chart).filter((item) => item.pillar !== "日" && item.tenGod);
  const hiddenStems = collectHiddenStemTokens(chart).filter((item) => item.tenGod);

  const visibleCounts = {};
  for (const item of visibleStems) {
    const category = TEN_GOD_CATEGORY[item.tenGod];
    if (!category) {
      continue;
    }
    visibleCounts[category] = (visibleCounts[category] || 0) + 2;
  }

  const hiddenCounts = {};
  for (const item of hiddenStems) {
    const category = TEN_GOD_CATEGORY[item.tenGod];
    if (!category) {
      continue;
    }
    hiddenCounts[category] = (hiddenCounts[category] || 0) + 1;
  }

  const combined = mergeCounts(visibleCounts, hiddenCounts);
  return {
    visible: visibleCounts,
    hidden: hiddenCounts,
    combined,
    sorted: sortCounts(combined),
  };
}

function buildElementCounts(chart) {
  const visibleStems = weightedCount(collectVisibleStems(chart), "element", 2);
  const visibleBranches = weightedCount(collectVisibleBranches(chart), "element", 2);
  const hiddenStems = weightedCount(collectHiddenStemTokens(chart), "element", 1);
  const combined = mergeCounts(visibleStems, visibleBranches, hiddenStems);
  return {
    visibleStems,
    visibleBranches,
    hiddenStems,
    combined,
    sorted: sortCounts(combined),
  };
}

function buildRepetitionStats(chart) {
  const stemTexts = collectVisibleStems(chart).map((item) => item.stem);
  const branchTexts = collectVisibleBranches(chart).map((item) => item.branch);
  const pillarTexts = PILLARS.map(({ key }) => pillarText(chart, key));

  const stemCounts = mergeCounts(weightedCount(stemTexts.map((stem) => ({ stem })), "stem", 1));
  const branchCounts = mergeCounts(weightedCount(branchTexts.map((branch) => ({ branch })), "branch", 1));
  const pillarCounts = mergeCounts(weightedCount(pillarTexts.map((value) => ({ value })), "value", 1));

  return {
    stems: sortCounts(stemCounts),
    branches: sortCounts(branchCounts),
    pillars: sortCounts(pillarCounts),
    dayHourSame: pillarText(chart, "日柱") === pillarText(chart, "时柱"),
  };
}

function collectRelations(chart) {
  const relations = [];
  const source = chart["刑冲合会"] || {};
  for (const [pillar, payload] of Object.entries(source)) {
    for (const scope of ["天干", "地支"]) {
      const node = payload[scope] || {};
      for (const [kind, entries] of Object.entries(node)) {
        for (const entry of entries || []) {
          relations.push({
            pillar,
            scope,
            kind,
            targetPillar: entry.柱,
            label: entry.知识点,
            element: entry.元素 || null,
            weight: RELATION_KIND_WEIGHT[kind] || 1,
          });
        }
      }
    }
    for (const kind of ["伏吟"]) {
      for (const entry of payload[kind] || []) {
        relations.push({
          pillar,
          scope: "特殊",
          kind,
          targetPillar: entry.柱,
          label: entry.知识点,
          element: entry.元素 || null,
          weight: RELATION_KIND_WEIGHT[kind] || 1,
        });
      }
    }
  }

  const dedup = new Map();
  for (const item of relations) {
    const key = [item.kind, item.label, item.pillar, item.targetPillar].join("|");
    if (!dedup.has(key)) {
      dedup.set(key, item);
    }
  }

  const list = Array.from(dedup.values()).sort((a, b) => b.weight - a.weight || a.label.localeCompare(b.label, "zh-Hans-CN"));
  const counts = {};
  for (const item of list) {
    counts[item.kind] = (counts[item.kind] || 0) + 1;
  }

  const tensionScore = (counts["冲"] || 0) * 4 + (counts["刑"] || 0) * 4 + (counts["害"] || 0) * 3 + (counts["破"] || 0) * 2;
  const harmonyScore = (counts["合"] || 0) * 2 + (counts["半合"] || 0) * 2 + (counts["暗合"] || 0);
  const repetitionScore = (counts["伏吟"] || 0) * 3;

  return {
    list,
    counts,
    tensionScore,
    harmonyScore,
    repetitionScore,
  };
}

function confidenceLabel(score) {
  if (score >= 4) {
    return "高置信";
  }
  if (score >= 2) {
    return "中置信";
  }
  return "需要现实验证";
}

function pushCandidate(bucket, candidate) {
  if (!candidate || !candidate.label) {
    return;
  }
  bucket.push(candidate);
}

function finalizeCandidates(items, limit) {
  const dedup = new Map();
  for (const item of items.sort((a, b) => b.score - a.score || a.label.localeCompare(b.label, "zh-Hans-CN"))) {
    if (!dedup.has(item.label)) {
      dedup.set(item.label, item);
    }
  }
  const pool = Array.from(dedup.values());
  return {
    pool,
    selected: typeof limit === "number" ? pool.slice(0, limit) : pool,
  };
}

function buildUniqueAnchors(chart, derived) {
  const anchors = [];

  if (derived.repetition.dayHourSame) {
    pushCandidate(anchors, {
      label: "日时同柱",
      reason: `日柱与时柱同为 ${pillarText(chart, "日柱")}，说明自我风格与后天表现会反复自我强化。`,
      evidence: [`日柱=${pillarText(chart, "日柱")}`, `时柱=${pillarText(chart, "时柱")}`],
      confidence: "高置信",
      score: 5,
    });
  }

  for (const item of derived.repetition.branches) {
    if (item.value >= 2) {
      pushCandidate(anchors, {
        label: `地支重复:${item.name}x${item.value}`,
        reason: `地支 ${item.name} 重复 ${item.value} 次，说明相关场景会被不断重复放大。`,
        evidence: collectVisibleBranches(chart)
          .filter((branch) => branch.branch === item.name)
          .map((branch) => `${branch.pillar}支=${branch.branch}`),
        confidence: confidenceLabel(item.value + 2),
        score: 4,
      });
    }
  }

  for (const item of derived.repetition.stems) {
    if (item.value >= 2) {
      pushCandidate(anchors, {
        label: `天干重复:${item.name}x${item.value}`,
        reason: `天干 ${item.name} 重复 ${item.value} 次，说明对应的输出方式或反应方式容易一再出现。`,
        evidence: collectVisibleStems(chart)
          .filter((stem) => stem.stem === item.name)
          .map((stem) => `${stem.pillar}干=${stem.stem}`),
        confidence: confidenceLabel(item.value + 1),
        score: 3,
      });
    }
  }

  for (const relation of derived.relations.list.slice(0, 3)) {
    pushCandidate(anchors, {
      label: `${relation.kind}:${relation.label}`,
      reason: `盘里最强的关系之一是 ${relation.label}，它会明显影响推进方式与关系节奏。`,
      evidence: [`${relation.pillar}柱->${relation.targetPillar}柱`, `${relation.kind}`],
      confidence: confidenceLabel(relation.weight),
      score: relation.weight,
    });
  }

  const monthStemTenGod = chart["月柱"]?.天干?.十神;
  if (monthStemTenGod) {
    pushCandidate(anchors, {
      label: `月干${monthStemTenGod}透出`,
      reason: `月干直接透出 ${monthStemTenGod}，说明这类动力会在社会角色和现实处理中更显眼。`,
      evidence: [`月干=${chart["月柱"].天干.天干}`, `十神=${monthStemTenGod}`],
      confidence: "中置信",
      score: 2,
    });
  }

  const weakElements = derived.elements.sorted.filter((item) => item.value <= 2);
  if (weakElements.length) {
    const weakest = weakElements[0];
    pushCandidate(anchors, {
      label: `显性${weakest.name}弱`,
      reason: `${weakest.name} 在显性与加权结构里偏弱，意味着这类能力或调节方式不是天然主轴。`,
      evidence: [`${weakest.name}权重=${weakest.value}`],
      confidence: "中置信",
      score: 2,
    });
  }

  const dominantRole = derived.roles.sorted[0];
  if (dominantRole) {
    pushCandidate(anchors, {
      label: `十神重心:${CATEGORY_LABEL[dominantRole.name] || dominantRole.name}`,
      reason: `${CATEGORY_LABEL[dominantRole.name] || dominantRole.name} 在可见与藏干里权重最高，说明相关驱动力更容易成为解释主轴。`,
      evidence: [`${dominantRole.name}=${dominantRole.value}`],
      confidence: confidenceLabel(dominantRole.value >= 5 ? 4 : 2),
      score: 2,
    });
  }

  return finalizeCandidates(anchors, 5);
}

function buildAntiPatterns(derived) {
  const results = [];
  const topRole = derived.roles.sorted[0]?.name || null;

  if (derived.relations.tensionScore >= 6) {
    pushCandidate(results, {
      label: "不是低摩擦顺流型",
      reason: "冲、刑、害、破偏多，说明这盘的推进与关系感受更容易带张力，不是天然轻松顺滑型。",
      evidence: [`张力分=${derived.relations.tensionScore}`],
      confidence: "高置信",
      score: 4,
    });
  }

  if (derived.relations.harmonyScore + derived.relations.repetitionScore >= 5 && derived.relations.tensionScore <= 2) {
    pushCandidate(results, {
      label: "不是外部冲突驱动型",
      reason: "合、半合或伏吟比冲刑更显眼，说明更多是内部节奏强化或顺流靠近，而不是一路靠碰撞往前推。",
      evidence: [
        `和合分=${derived.relations.harmonyScore}`,
        `重复分=${derived.relations.repetitionScore}`,
        `张力分=${derived.relations.tensionScore}`,
      ],
      confidence: "高置信",
      score: 4,
    });
  }

  const internalScore = (derived.roles.combined["食伤"] || 0) + (derived.roles.combined["印"] || 0);
  const externalScore = (derived.roles.combined["财"] || 0) + (derived.roles.combined["官杀"] || 0);
  if (internalScore >= externalScore + 2) {
    pushCandidate(results, {
      label: "不是冷控制现实先行型",
      reason: "内在解释、表达、打磨动力明显高于现实控制与结果压力，所以重点不在硬压或纯现实先行。",
      evidence: [`内在分=${internalScore}`, `外在分=${externalScore}`],
      confidence: "中置信",
      score: 3,
    });
  }

  if ((derived.roles.combined["财"] || 0) >= 2) {
    pushCandidate(results, {
      label: "不是纯幻想不落地型",
      reason: "财星有落点，说明现实交换、资源感或结果意识并非完全缺位。",
      evidence: [`财=${derived.roles.combined["财"] || 0}`],
      confidence: "中置信",
      score: 2,
    });
  }

  if (derived.repetition.dayHourSame || (derived.repetition.branches[0] && derived.repetition.branches[0].value >= 2)) {
    pushCandidate(results, {
      label: "不是高度分散变形型",
      reason: "重复柱或重复支明显，说明自我风格有很强的一致性，不太像完全随环境漂移的类型。",
      evidence: [
        derived.repetition.dayHourSame ? "日时同柱" : null,
        derived.repetition.branches[0] ? `${derived.repetition.branches[0].name}x${derived.repetition.branches[0].value}` : null,
      ].filter(Boolean),
      confidence: "高置信",
      score: 3,
    });
  }

  if (topRole === "官杀") {
    pushCandidate(results, {
      label: "不是完全松散自流型",
      reason: "官杀主导时，责任、标准、外部要求会更明显，不会只按感觉散着走。",
      evidence: [`主导=${topRole}`],
      confidence: "中置信",
      score: 2,
    });
  }

  return finalizeCandidates(results, 4);
}

function buildCoreTensions(derived) {
  const tensions = [];
  const outputScore = derived.roles.combined["食伤"] || 0;
  const resourceScore = derived.roles.combined["印"] || 0;
  const peerScore = derived.roles.combined["比劫"] || 0;
  const wealthScore = derived.roles.combined["财"] || 0;
  const officialScore = derived.roles.combined["官杀"] || 0;

  if (outputScore + resourceScore >= 5 && wealthScore + officialScore >= 3) {
    pushCandidate(tensions, {
      label: "内在表达/理解 vs 现实结果/要求",
      reason: "内在加工与现实压力同时不弱，容易一边重视对味和理解，一边又被现实结果推着走。",
      evidence: [
        `食伤=${outputScore}`,
        `印=${resourceScore}`,
        `财=${wealthScore}`,
        `官杀=${officialScore}`,
      ],
      confidence: "高置信",
      score: 4,
    });
  }

  if (derived.relations.harmonyScore >= 2 && derived.relations.tensionScore >= 4) {
    pushCandidate(tensions, {
      label: "想靠近/想顺流 vs 容易被拉扯",
      reason: "盘里既有合局，也有明显张力关系，说明关系与推进模式常常不是单纯顺或单纯冲，而是两股力并存。",
      evidence: [
        `和合分=${derived.relations.harmonyScore}`,
        `张力分=${derived.relations.tensionScore}`,
      ],
      confidence: "高置信",
      score: 4,
    });
  }

  if (derived.repetition.dayHourSame || derived.relations.repetitionScore >= 3) {
    pushCandidate(tensions, {
      label: "固定自我节奏 vs 外部变化要求",
      reason: "重复柱或伏吟会强化自我节奏与熟悉处理方式，但现实变化未必按这个节奏来。",
      evidence: [
        derived.repetition.dayHourSame ? "日时同柱" : null,
        `重复分=${derived.relations.repetitionScore}`,
      ].filter(Boolean),
      confidence: "高置信",
      score: 4,
    });
  }

  if (peerScore + outputScore >= 4 && wealthScore >= 2) {
    pushCandidate(tensions, {
      label: "按自己方法来 vs 接受市场反馈",
      reason: "自我节奏与表达驱动力偏强时，容易先按自己的方法做，再去面对现实回报与评价。",
      evidence: [
        `比劫=${peerScore}`,
        `食伤=${outputScore}`,
        `财=${wealthScore}`,
      ],
      confidence: "中置信",
      score: 3,
    });
  }

  if (!tensions.length) {
    pushCandidate(tensions, {
      label: "优势集中 vs 盲区补课",
      reason: "这盘不是完全平均型，更像几种能力很集中，另一部分能力需要后天补结构。",
      evidence: derived.roles.sorted.slice(0, 2).map((item) => `${item.name}=${item.value}`),
      confidence: "需要现实验证",
      score: 1,
    });
  }

  return tensions
    .sort((a, b) => b.score - a.score || a.label.localeCompare(b.label, "zh-Hans-CN"))
    .slice(0, 4);
}

function buildStyleFlags(derived) {
  let relationStyle = "mixed";
  if (derived.relations.tensionScore >= derived.relations.harmonyScore + derived.relations.repetitionScore + 3) {
    relationStyle = "tension-led";
  } else if (derived.relations.harmonyScore + derived.relations.repetitionScore >= derived.relations.tensionScore + 3) {
    relationStyle = "harmony-repetition-led";
  }

  const topRole = derived.roles.sorted[0]?.name || null;
  const secondaryRole = derived.roles.sorted[1]?.name || null;

  return {
    relation_style: relationStyle,
    top_role: topRole,
    secondary_role: secondaryRole,
    day_hour_same: derived.repetition.dayHourSame,
    weak_elements: derived.elements.sorted.filter((item) => item.value <= 2).map((item) => item.name),
  };
}

function buildPrecisionMarkers(chart, derived, anchorPool, antiPatternPool, tensions) {
  const markers = [];
  for (const item of anchorPool) {
    markers.push({ label: item.label, source: "anchor" });
  }
  for (const item of antiPatternPool) {
    markers.push({ label: item.label, source: "anti_pattern" });
  }
  for (const item of tensions) {
    markers.push({ label: item.label, source: "tension" });
  }

  for (const relation of derived.relations.list) {
    markers.push({ label: relation.label, source: "relation" });
    markers.push({ label: `${relation.kind}:${relation.label}`, source: "relation" });
  }

  const monthStemTenGod = chart["月柱"]?.天干?.十神;
  if (monthStemTenGod) {
    markers.push({ label: `月干${monthStemTenGod}透出`, source: "role_marker" });
  }

  if (derived.repetition.dayHourSame) {
    markers.push({ label: "日时同柱", source: "repetition" });
  }

  for (const item of derived.repetition.branches) {
    if (item.value >= 2) {
      markers.push({ label: `地支重复:${item.name}x${item.value}`, source: "repetition" });
    }
  }

  for (const item of derived.repetition.stems) {
    if (item.value >= 2) {
      markers.push({ label: `天干重复:${item.name}x${item.value}`, source: "repetition" });
    }
  }

  return finalizeCandidates(markers).pool;
}

function buildSignature(chart) {
  const derived = {
    roles: buildRoleCounts(chart),
    elements: buildElementCounts(chart),
    repetition: buildRepetitionStats(chart),
    relations: collectRelations(chart),
  };

  const anchorCandidates = buildUniqueAnchors(chart, derived);
  const antiPatternCandidates = buildAntiPatterns(derived);
  const tensions = buildCoreTensions(derived);
  const styleFlags = buildStyleFlags(derived);
  const precisionMarkers = buildPrecisionMarkers(
    chart,
    derived,
    anchorCandidates.pool,
    antiPatternCandidates.pool,
    tensions,
  );

  return {
    source: {
      八字: chart["八字"],
      日主: chart["日主"],
      阳历: chart["阳历"],
      农历: chart["农历"],
      性别: chart["性别"] || null,
    },
    structural_signature: {
      unique_anchors: anchorCandidates.selected,
      anchor_pool: anchorCandidates.pool,
      anti_patterns: antiPatternCandidates.selected,
      anti_pattern_pool: antiPatternCandidates.pool,
      core_tensions: tensions,
      precision_markers: precisionMarkers,
      role_counts: derived.roles,
      element_counts: derived.elements,
      repetition: derived.repetition,
      relations: derived.relations,
      style_flags: styleFlags,
    },
  };
}

function ensureSignature(input) {
  if (input && input.structural_signature && input.source) {
    return input;
  }
  return buildSignature(input);
}

function loadSignatureOrChart(filePath) {
  return ensureSignature(readJson(filePath));
}

function sentenceList(text) {
  return String(text || "")
    .split(/[\n。！？!?]/)
    .map(normalizeSentence)
    .filter((line) => line.length >= 8);
}

function overlapRatio(textA, textB) {
  const a = sentenceList(textA);
  const b = sentenceList(textB);
  if (!a.length || !b.length) {
    return 0;
  }
  const setB = new Set(b);
  let shared = 0;
  for (const line of a) {
    if (setB.has(line)) {
      shared += 1;
    }
  }
  return shared / Math.max(a.length, 1);
}

module.exports = {
  CALC_SCRIPT,
  CATEGORY_LABEL,
  GENERIC_BANNED_PHRASES,
  PRODUCT_ROOT,
  buildSignature,
  chartFromArgs,
  confidenceLabel,
  ensureSignature,
  loadSignatureOrChart,
  normalizeSentence,
  overlapRatio,
  parseArgs,
  readJson,
  runCalc,
  sentenceList,
  writeJson,
};

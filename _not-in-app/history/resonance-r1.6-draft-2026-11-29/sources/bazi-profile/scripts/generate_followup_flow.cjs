#!/usr/bin/env node

const path = require("node:path");
const {
  buildSignature,
  chartFromArgs,
  ensureSignature,
  parseArgs,
  readJson,
  writeJson,
} = require("./lib/profile_core.cjs");

const TRACK_META = {
  career: {
    title: "事业",
    summary_question: "这盘在事业上最值得先深挖什么？",
    must_cover: [
      "工作强项落点",
      "不适合的环境",
      "为什么当前阶段会把事业推上来",
      "下一步最值得补的能力",
    ],
    user_replies: ["继续讲事业", "继续讲工作模式", "继续讲职业升级"],
  },
  intimacy: {
    title: "关系",
    summary_question: "这盘的亲密关系或重要关系模式怎么继续展开？",
    must_cover: [
      "真正想要的连接",
      "最容易触发的摩擦循环",
      "冲突后的修复方式",
      "最容易误解自己的地方",
    ],
    user_replies: ["继续讲关系", "继续讲亲密模式", "继续讲冲突和修复"],
  },
  wealth: {
    title: "财富",
    summary_question: "这盘的钱和价值创造方式怎么继续展开？",
    must_cover: [
      "价值创造方式",
      "变现习惯",
      "留财与花钱模式",
      "当前阶段的金钱课题",
    ],
    user_replies: ["继续讲财富", "继续讲赚钱方式", "继续讲财务节奏"],
  },
  health: {
    title: "健康/精力",
    summary_question: "这盘的身体能量和压力模式怎么继续展开？",
    must_cover: [
      "压力怎么进身体",
      "最耗能的环境",
      "最适合的恢复方式",
      "需要提醒的过度使用模式",
    ],
    user_replies: ["继续讲健康", "继续讲精力", "继续讲恢复方式"],
  },
  timing: {
    title: "阶段运势",
    summary_question: "这步大运和未来几年最值得继续问什么？",
    must_cover: [
      "当前大运主题",
      "为什么这运和上一运不一样",
      "未来 3-5 年先推哪个领域",
      "这一步的成长重点",
    ],
    user_replies: ["继续讲运势", "继续讲这十年", "继续讲未来3到5年"],
  },
  blockage: {
    title: "卡点",
    summary_question: "这盘最容易反复出现的内耗/卡点是什么？",
    must_cover: [
      "原本的优点",
      "过度使用后的卡点",
      "现实里怎么触发",
      "更成熟的替代动作",
    ],
    user_replies: ["继续讲卡点", "继续讲阴影", "继续讲为什么总这样"],
  },
  spiritual: {
    title: "灵性/意义",
    summary_question: "这盘的意义感和修行路径怎么继续展开？",
    must_cover: [
      "意义感来源",
      "灵性/修行倾向",
      "最容易走偏的地方",
      "怎样落进生活",
    ],
    user_replies: ["继续讲灵性", "继续讲意义感", "继续讲人生课题"],
  },
};

function usage(exitCode = 0) {
  const text = [
    "Usage:",
    '  node scripts/generate_followup_flow.cjs --solar "1995-03-03 18:30:00" --gender male --sect 2',
    "  node scripts/generate_followup_flow.cjs --chart ./chart.json [--signature ./signature.json]",
    "  node scripts/generate_followup_flow.cjs --signature ./signature.json --format json",
    "",
    "Options:",
    "  --chart      Chart JSON from calc_bazi.cjs",
    "  --signature  Signature JSON from extract_signature.cjs",
    "  --solar      Local civil Gregorian datetime, YYYY-MM-DD [HH:mm[:ss]]",
    "  --lunar      Local civil lunar datetime, YYYY-MM-DD [HH:mm[:ss]]",
    "  --gender     male|female|男|女",
    "  --sect       1 or 2",
    "  --focus      overview|career|intimacy|wealth|health|timing|blockage|spiritual",
    "  --format     markdown|json, default markdown",
    "  --year       Current year override for timing, default system year",
    "  --out        Optional output file",
  ].join("\n");
  console.error(text);
  process.exit(exitCode);
}

function loadInput(args) {
  let chart = null;
  let signature = null;

  if (args.chart) {
    chart = readJson(path.resolve(args.chart));
  } else if (args.solar || args.lunar) {
    chart = chartFromArgs(args);
  }

  if (args.signature) {
    signature = ensureSignature(readJson(path.resolve(args.signature)));
  }

  if (!chart && !signature) {
    throw new Error("Need --chart, --signature, or calc args such as --solar/--lunar.");
  }

  if (!signature && chart) {
    signature = buildSignature(chart);
  }

  return { chart, signature };
}

function currentYear(args) {
  const value = Number(args.year || new Date().getFullYear());
  if (Number.isNaN(value)) {
    throw new Error(`Invalid year: ${args.year}`);
  }
  return value;
}

function pickCurrentDaYun(chart, year) {
  const items = chart?.["大运"]?.["大运"] || [];
  return items.find((item) => year >= item["开始年份"] && year <= item["结束"]) || null;
}

function pickNextDaYun(chart, year) {
  const items = chart?.["大运"]?.["大运"] || [];
  return items.find((item) => item["开始年份"] > year) || null;
}

function addReason(bucket, value) {
  if (value && !bucket.includes(value)) {
    bucket.push(value);
  }
}

function scoreTracks(signature, chart, year) {
  const scores = {
    career: 2,
    intimacy: 2,
    wealth: 1,
    health: 1,
    timing: 2,
    blockage: 2,
    spiritual: 1,
  };

  const reasons = {
    career: [],
    intimacy: [],
    wealth: [],
    health: [],
    timing: [],
    blockage: [],
    spiritual: [],
  };

  const styleFlags = signature.structural_signature.style_flags || {};
  const coreTensions = (signature.structural_signature.core_tensions || []).map((item) => item.label);
  const topRole = styleFlags.top_role || null;
  const secondaryRole = styleFlags.secondary_role || null;
  const weakElements = styleFlags.weak_elements || [];
  const currentDaYun = pickCurrentDaYun(chart, year);

  if (styleFlags.relation_style === "tension-led") {
    scores.intimacy += 3;
    scores.blockage += 2;
    scores.health += 1;
    addReason(reasons.intimacy, "关系结构本身带明显张力，适合优先展开亲密/边界/修复模式。");
    addReason(reasons.blockage, "张力型结构常伴随过度顶住、过度拉开或修复困难。");
    addReason(reasons.health, "高张力结构更容易把压力推入身体和神经系统。");
  } else if (styleFlags.relation_style === "harmony-repetition-led") {
    scores.blockage += 1;
    scores.intimacy += 1;
    addReason(reasons.blockage, "重复/顺流型结构更适合追问固着模式和长期惯性。");
    addReason(reasons.intimacy, "关系节奏更像靠近与保留并存，适合继续拆关系模式。");
  }

  if (topRole === "官杀") {
    scores.career += 2;
    scores.intimacy += 1;
    scores.blockage += 1;
    addReason(reasons.career, "官杀重心明显，现实角色、责任和结构感值得优先展开。");
    addReason(reasons.intimacy, "官杀重心也会把关系里的控制感、标准感和边界议题推到前台。");
  }
  if (topRole === "食伤" || secondaryRole === "食伤") {
    scores.career += 2;
    scores.spiritual += 1;
    addReason(reasons.career, "食伤/输出动力不弱，适合继续追问表达、创作、工作输出方式。");
  }
  if (topRole === "财" || secondaryRole === "财") {
    scores.wealth += 3;
    scores.career += 1;
    addReason(reasons.wealth, "财的动力较强，适合继续追问变现、交换和现实回报。");
  }
  if (topRole === "印" || secondaryRole === "印") {
    scores.spiritual += 2;
    scores.health += 1;
    scores.blockage += 1;
    addReason(reasons.spiritual, "印的动力偏强，适合继续追问意义感、理解系统和精神整理方式。");
    addReason(reasons.blockage, "印也常常和“理解代替行动”的卡点有关。");
  }
  if (topRole === "比劫") {
    scores.career += 1;
    scores.blockage += 1;
    addReason(reasons.blockage, "比劫偏重时，更值得继续追问自我节奏、独立性和抗拒支持的模式。");
  }

  for (const label of coreTensions) {
    if (label.includes("现实结果/要求")) {
      scores.career += 1;
      scores.wealth += 1;
      addReason(reasons.career, "主矛盾里已经出现“表达/理解 vs 现实结果/要求”。");
      addReason(reasons.wealth, "现实结果/要求会直接影响金钱和价值交换议题。");
    }
    if (label.includes("想靠近/想顺流")) {
      scores.intimacy += 2;
      addReason(reasons.intimacy, "主矛盾里已经出现关系里的靠近与拉扯。");
    }
    if (label.includes("市场反馈")) {
      scores.career += 1;
      scores.wealth += 1;
      addReason(reasons.career, "主矛盾里已经出现“按自己方法来 vs 接受市场反馈”。");
      addReason(reasons.wealth, "市场反馈相关矛盾适合继续追问钱和价值。");
    }
    if (label.includes("外部变化要求")) {
      scores.timing += 1;
      scores.blockage += 1;
      addReason(reasons.timing, "主矛盾里已经出现当前阶段与外部变化的拉扯。");
    }
  }

  if (weakElements.length) {
    scores.health += 1;
    addReason(reasons.health, `弱元素提示这盘在调节和恢复上有天然短板：${weakElements.join(" / ")}。`);
  }

  if (currentDaYun) {
    scores.timing += 4;
    addReason(reasons.timing, `当前大运是 ${currentDaYun["干支"]}，阶段性主题值得优先展开。`);
    const tenGod = currentDaYun["天干十神"];
    if (tenGod === "食神" || tenGod === "伤官") {
      scores.career += 1;
      addReason(reasons.career, `当前大运天干十神是 ${tenGod}，会把输出、自我表达和职业路径推到台前。`);
    }
    if (tenGod === "正财" || tenGod === "偏财") {
      scores.wealth += 2;
      addReason(reasons.wealth, `当前大运天干十神是 ${tenGod}，钱和现实交换会更值得追问。`);
    }
    if (tenGod === "正官" || tenGod === "七杀") {
      scores.career += 1;
      scores.intimacy += 1;
      scores.blockage += 1;
      addReason(reasons.career, `当前大运天干十神是 ${tenGod}，结构、责任和关系里的压强会上来。`);
    }
    if (tenGod === "正印" || tenGod === "偏印") {
      scores.spiritual += 1;
      scores.blockage += 1;
      addReason(reasons.spiritual, `当前大运天干十神是 ${tenGod}，意义感和理解方式值得继续展开。`);
    }
  }

  return Object.keys(TRACK_META)
    .map((id) => ({
      id,
      title: TRACK_META[id].title,
      score: scores[id],
      reasons: reasons[id].length ? reasons[id] : ["这是完整解读中的标准主题之一。"],
    }))
    .sort((a, b) => b.score - a.score || a.title.localeCompare(b.title, "zh-Hans-CN"));
}

function buildOverview(signature, chart, recommendations, year) {
  const currentDaYun = pickCurrentDaYun(chart, year);
  return {
    title: "总览首轮",
    goal: "先给结构总览，再把后续最值得追问的主题排出优先级。",
    output_sections: [
      "排盘层确定结果",
      "3-5 个结构锚点",
      "2-3 个这盘不是什么",
      "2-4 个主矛盾",
      "当前大运 / 当前阶段",
      "最值得继续追问的 3 个主题",
    ],
    must_not_do: [
      "不要第一轮就把所有领域讲完。",
      "不要把每个主题都讲成一篇长文。",
      "不要丢掉置信度和排除层。",
    ],
    current_da_yun: currentDaYun
      ? {
          干支: currentDaYun["干支"],
          天干十神: currentDaYun["天干十神"],
          开始年份: currentDaYun["开始年份"],
          结束年份: currentDaYun["结束"],
        }
      : null,
    recommended_next_tracks: recommendations.slice(0, 3).map((item) => ({
      id: item.id,
      title: item.title,
      reason: item.reasons[0],
      starter_user_reply: TRACK_META[item.id].user_replies[0],
    })),
  };
}

function domainEvidence(signature, chart, trackId, year) {
  const anchors = (signature.structural_signature.unique_anchors || []).map((item) => item.label);
  const antiPatterns = (signature.structural_signature.anti_patterns || []).map((item) => item.label);
  const tensions = (signature.structural_signature.core_tensions || []).map((item) => item.label);
  const styleFlags = signature.structural_signature.style_flags || {};
  const currentDaYun = pickCurrentDaYun(chart, year);

  const common = [];
  if (anchors[0]) common.push(anchors[0]);
  if (tensions[0]) common.push(tensions[0]);

  const byTrack = {
    career: [
      styleFlags.top_role ? `主导十神=${styleFlags.top_role}` : null,
      tensions.find((item) => item.includes("现实结果/要求") || item.includes("市场反馈")) || null,
      currentDaYun ? `当前大运=${currentDaYun["干支"]}` : null,
    ],
    intimacy: [
      styleFlags.relation_style ? `关系风格=${styleFlags.relation_style}` : null,
      tensions.find((item) => item.includes("想靠近/想顺流")) || null,
      anchors.find((item) => item.includes("冲:") || item.includes("刑:") || item.includes("合:")) || null,
    ],
    wealth: [
      tensions.find((item) => item.includes("市场反馈") || item.includes("现实结果/要求")) || null,
      antiPatterns.find((item) => item.includes("不是纯幻想不落地型")) || null,
      currentDaYun ? `当前大运=${currentDaYun["干支"]}` : null,
    ],
    health: [
      antiPatterns.find((item) => item.includes("不是低摩擦顺流型")) || null,
      styleFlags.weak_elements?.length ? `弱元素=${styleFlags.weak_elements.join("/")}` : null,
      tensions[0] || null,
    ],
    timing: [
      currentDaYun ? `当前大运=${currentDaYun["干支"]}` : null,
      tensions[0] || null,
      anchors[0] || null,
    ],
    blockage: [
      styleFlags.top_role ? `主导十神=${styleFlags.top_role}` : null,
      antiPatterns[0] || null,
      tensions[0] || null,
    ],
    spiritual: [
      styleFlags.top_role ? `主导十神=${styleFlags.top_role}` : null,
      currentDaYun ? `当前大运=${currentDaYun["干支"]}` : null,
      tensions[0] || null,
    ],
  };

  return [...common, ...(byTrack[trackId] || [])].filter(Boolean).filter((item, idx, arr) => arr.indexOf(item) === idx).slice(0, 4);
}

function buildTrack(signature, chart, year, recommendation, trackId) {
  const meta = TRACK_META[trackId];
  const evidence = domainEvidence(signature, chart, trackId, year);
  return {
    id: trackId,
    title: meta.title,
    why_now: recommendation.reasons,
    evidence_to_recap: evidence,
    output_shape: [
      "先回扣总览里和本主题最相关的 1-2 个结构证据",
      "只展开当前主题，不重讲整张盘",
      "盘面依据 -> 行为模式 -> 现实场景 -> 价值 -> 风险 -> 更成熟的用法",
      "结尾给 2-3 个自然的继续追问方向",
    ],
    must_cover: meta.must_cover,
    starter_prompt: [
      `先用这些证据回扣总览：${evidence.join(" / ") || "结构签名与当前大运"}`,
      `然后只展开“${meta.title}”，不要重讲整张盘。`,
      "每个关键判断都要带盘面依据和现实场景。",
      "结尾给 2-3 个可继续追问的方向。",
    ].join(" "),
    suggested_user_replies: meta.user_replies,
  };
}

function buildFlow(chart, signature, year, focus) {
  const recommendations = scoreTracks(signature, chart, year);
  const currentDaYun = pickCurrentDaYun(chart, year);
  const nextDaYun = pickNextDaYun(chart, year);

  const overview = buildOverview(signature, chart, recommendations, year);
  const tracks = {};
  for (const item of recommendations) {
    tracks[item.id] = buildTrack(signature, chart, year, item, item.id);
  }

  const flow = {
    mode: "deep_followup",
    year,
    source: {
      ...(signature.source || {}),
      当前大运: currentDaYun ? currentDaYun["干支"] : null,
      下一步大运: nextDaYun ? nextDaYun["干支"] : null,
    },
    global_rules: [
      "第一轮先做总览，不要把所有主题一次讲完。",
      "用户说“继续”时，默认沿上一轮最自然的主题往下，不要重开整张盘。",
      "没有时柱时，不要假装时柱级别的关系或运势判断已经确定。",
      "每轮结尾都给 2-3 个最自然的继续追问方向。",
    ],
    overview_round: overview,
    domain_rounds: focus && focus !== "overview"
      ? { [focus]: tracks[focus] }
      : tracks,
  };

  return flow;
}

function toMarkdown(flow, focus) {
  const lines = [];
  lines.push("# Deep Follow-Up Flow");
  lines.push("");
  lines.push("## Source");
  lines.push(`- 八字：\`${flow.source["八字"] || "未知"}\``);
  lines.push(`- 日主：\`${flow.source["日主"] || "未知"}\``);
  if (flow.source["当前大运"]) {
    lines.push(`- 当前大运：\`${flow.source["当前大运"]}\``);
  }
  if (flow.source["下一步大运"]) {
    lines.push(`- 下一步大运：\`${flow.source["下一步大运"]}\``);
  }
  lines.push("");
  lines.push("## Global Rules");
  for (const item of flow.global_rules) {
    lines.push(`- ${item}`);
  }
  lines.push("");
  lines.push(`## ${flow.overview_round.title}`);
  lines.push(`- 目标：${flow.overview_round.goal}`);
  lines.push("- 首轮必须覆盖：");
  for (const item of flow.overview_round.output_sections) {
    lines.push(`  - ${item}`);
  }
  lines.push("- 首轮最值得继续追问：");
  for (const item of flow.overview_round.recommended_next_tracks) {
    lines.push(`  - ${item.title}：${item.reason} 回复口：\`${item.starter_user_reply}\``);
  }
  lines.push("");

  const trackEntries = Object.values(flow.domain_rounds);
  if (!trackEntries.length) {
    return lines.join("\n");
  }

  lines.push("## Domain Rounds");
  for (const track of trackEntries) {
    lines.push(`### ${track.title}`);
    lines.push(`- 为什么先讲：${track.why_now[0]}`);
    lines.push(`- 回扣证据：${track.evidence_to_recap.join(" / ")}`);
    lines.push(`- 会话提示：${track.starter_prompt}`);
    lines.push("- 必须覆盖：");
    for (const item of track.must_cover) {
      lines.push(`  - ${item}`);
    }
    lines.push("- 用户可直接回复：");
    for (const item of track.suggested_user_replies) {
      lines.push(`  - \`${item}\``);
    }
    lines.push("");
  }

  if (focus && focus !== "overview") {
    lines.push(`## Focus`);
    lines.push(`- 当前只输出：\`${focus}\``);
    lines.push("");
  }

  return lines.join("\n");
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || args.h) {
    usage(0);
  }

  const format = String(args.format || "markdown").toLowerCase();
  if (!["markdown", "json"].includes(format)) {
    throw new Error(`Invalid format: ${args.format}`);
  }

  const focus = args.focus || null;
  if (focus && focus !== "overview" && !TRACK_META[focus]) {
    throw new Error(`Invalid focus: ${focus}`);
  }

  const { chart, signature } = loadInput(args);
  const year = currentYear(args);
  const flow = buildFlow(chart, signature, year, focus);
  const output = format === "json" ? JSON.stringify(flow, null, 2) : toMarkdown(flow, focus);

  if (args.out) {
    const resolved = path.resolve(args.out);
    if (format === "json") {
      writeJson(resolved, JSON.parse(output));
    } else {
      require("node:fs").writeFileSync(resolved, output + "\n", "utf8");
    }
  }

  console.log(output);
}

try {
  main();
} catch (error) {
  console.error(error && error.message ? error.message : String(error));
  process.exit(1);
}

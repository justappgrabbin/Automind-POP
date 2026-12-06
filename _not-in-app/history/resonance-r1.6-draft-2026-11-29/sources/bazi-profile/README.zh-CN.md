# Bazi Profile

面向 Codex 的结构化八字 / 四柱命理工作流，重点解决四件事：可靠排盘、高区分度解读、连续追问会话流、反模板化质检。

[English README](./README.md)

## 这是什么

`bazi-profile` 不是一个 UI 产品，也不是一段“大而泛”的算命提示词。

它是一个本地优先、可开源复用的八字分析工具包，包含：

- 确定性八字排盘
- 面向自我理解与人物分析的结构化解读
- 命盘结构签名提取
- 双人命盘差异化比较
- 反 Barnum 风格的泛话质检
- 适合连续深聊的“总览 -> 分主题展开”会话流

这套工程优先服务 Codex / AI agent 场景，但 CLI 也可以单独使用。

## 为什么要做它

大多数 AI 八字产品有两个常见问题：

1. 排盘内核不够稳，节气 / 换日 / 大运容易算错
2. 解读虽然顺，但太泛，换一个盘也能套

这个项目就是针对这两个问题做工程化收口：

- 底层先用可靠排盘内核，不靠手写节气表
- 解读前先抽取结构签名，不直接从 JSON 写散文
- 强制加入“此盘不是什么”“置信度”“和别人最不同的点”
- 支持多轮追问，不把所有话一次说完

## 核心能力

### 1. 确定性排盘

底层在 [`engine/bazi-engineering`](./engine/bazi-engineering)。

### 2. 结构签名提取

`scripts/extract_signature.cjs` 会把命盘转成：

- 独特点
- 排除层
- 主矛盾
- 十神重心
- 五行结构
- 精度 marker

### 3. 双人差异化比较

`scripts/compare_signatures.cjs` 会强制输出两盘最不同的地方，避免两份报告越写越像。

### 4. 反泛化质检

`scripts/lint_distinctiveness.cjs` 会拦：

- 高频泛话
- 缺少排除层
- 缺少置信度
- 结构证据覆盖不足
- 与上一份报告重复过高

### 5. 深度追问会话流

`scripts/generate_followup_flow.cjs` 会生成：

- 第一轮总览怎么答
- 最值得继续追问的 3 个主题
- 每个主题单独展开时该回扣哪些结构证据
- 每轮结束该给哪些自然追问口

## 目录结构

```text
bazi-profile/
├── SKILL.md
├── engine/bazi-engineering/
├── references/
├── scripts/
├── templates/
└── tests/
```

关键文件：

- [`SKILL.md`](./SKILL.md)：主 skill 入口
- [`scripts/extract_signature.cjs`](./scripts/extract_signature.cjs)：结构签名提取
- [`scripts/compare_signatures.cjs`](./scripts/compare_signatures.cjs)：两盘比较
- [`scripts/lint_distinctiveness.cjs`](./scripts/lint_distinctiveness.cjs)：反泛化质检
- [`scripts/generate_followup_flow.cjs`](./scripts/generate_followup_flow.cjs)：连续追问会话流生成
- [`references/deep-followup-flow.md`](./references/deep-followup-flow.md)：会话流规则
- [`marketing/`](./marketing)：GitHub 封面图与 SEO / 社交文案物料

## 快速开始

### 安装引擎依赖

```bash
cd engine/bazi-engineering
npm install
```

### 跑测试

```bash
npm test
```

### 生成结构签名

```bash
node scripts/extract_signature.cjs --solar "1995-03-03 18:30:00" --gender male --sect 2
```

### 生成连续追问会话流

```bash
node scripts/generate_followup_flow.cjs --solar "1995-03-03 18:30:00" --gender male --sect 2 --year 2026
```

### 比较两张盘

```bash
node scripts/compare_signatures.cjs --a ./a-signature.json --b ./b-signature.json
```

### 给解读草稿做质检

```bash
node scripts/lint_distinctiveness.cjs --report ./report.md --signature ./signature.json --fail-on-error
```

## 推荐工作流

推荐顺序：

1. 用确定性引擎排盘
2. 提取结构签名
3. 生成“总览首轮 + 深度追问”会话流
4. 起草解读
5. 用 lint 把泛话和重复拦掉

这也是它比“长提示词八字”更稳的地方。

## SEO / 搜索关键词

这个仓库专门围绕以下搜索词做了可发现性设计：

- 八字
- 四柱
- 生辰八字
- 八字排盘
- 八字分析
- 四柱命理
- 命理解读
- 大运分析
- Bazi
- Four Pillars of Destiny
- Chinese astrology
- Bazi calculator
- AI Bazi analysis
- Codex skill

## 使用边界

适合：

- 自我理解
- 人际 / 亲密关系 / 事业 / 财富 / 健康能量讨论
- AI 八字解读流程设计

不适合：

- 医疗诊断
- 法律或投资承诺
- 伪精确的时柱判断
- 夸张宿命论或身份膨胀叙事

## 当前版本状态

这个仓库是 `bazi-profile` 当前阶段的收官版：

- 排盘层已接入
- 结构签名层已完成
- 差异化比较已完成
- 反泛化质检已完成
- 深度追问会话流已完成
- 开源包装与 SEO 已完成

## 参与贡献

请先看 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## 协议

MIT，见 [LICENSE](./LICENSE)。

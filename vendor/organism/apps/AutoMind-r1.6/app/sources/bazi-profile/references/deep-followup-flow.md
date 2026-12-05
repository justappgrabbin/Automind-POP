# Deep Follow-Up Conversation Flow

Use this when the user is not asking for one long report, but for a continuous, layered conversation.

Typical triggers:

- `继续`
- `展开讲事业`
- `先讲总览，再讲关系`
- `讲讲未来几年`
- `继续深挖`
- `按主题一个一个讲`

## Goal

Turn the existing stack:

- deterministic chart output
- structural signature
- domain references
- distinctiveness lint

into a reusable multi-turn session flow.

The point is not to repeat the whole chart every turn.
The point is to preserve continuity while moving from overview to deeper domain work.

## Existing Layers To Reuse

### Deterministic chart layer

Source:

- `engine/bazi-engineering/scripts/calc_bazi.cjs`

This gives:

- 八字
- 四柱细项
- 十神
- 神煞
- 刑冲合会
- 大运

### Structural interpretation layer

Source:

- `scripts/extract_signature.cjs`

This gives:

- 结构签名
- 排除层
- 主矛盾
- 置信度标签

### Domain references

Use the existing modules:

- `career-analysis.md`
- `intimacy-analysis.md`
- `wealth-analysis.md`
- `health-energy-analysis.md`
- `blockage-analysis.md`
- `spiritual-analysis.md`

## Multi-Turn Contract

### Turn 1: Overview

Do not answer every domain in full.

Turn 1 should give:

1. `排盘层确定结果`
2. `3-5 个结构锚点`
3. `2-3 个此盘不是什么`
4. `2-4 个主矛盾`
5. `当前大运 / 当前阶段`
6. `最值得继续追问的 3 个主题`

End Turn 1 by offering a menu like:

- `继续讲事业`
- `继续讲关系`
- `继续讲财富`
- `继续讲健康/精力`
- `继续讲这十年和未来 3-5 年`

### Turn 2+: Domain Deep Dive

Each deeper turn should:

1. Briefly hook back to the overview
2. Expand only one domain
3. Use domain-specific evidence
4. Give scene-level patterns
5. End with 2-3 next possible follow-up directions

Do not reopen all domains every turn.

## Domain Turn Shape

For every domain turn, prefer this structure:

1. `先回扣总览里和本主题最相关的 1-2 个结构锚点`
2. `这个主题为什么会成为关键议题`
3. `现实里怎么表现`
4. `价值 / 优势`
5. `代价 / 风险`
6. `更成熟的用法`
7. `下一步还能怎么追问`

## Recommended Domain Order

Default broad order:

1. `总览`
2. `事业 / 关系 / 阶段运势` from the top priorities
3. `财富 / 健康 / 卡点`
4. `灵性 / 意义 / 综合收口`

Do not hardcode one universal order.
The actual priority should come from:

- relation style
- top Ten God category
- core tensions
- weak elements
- current Da Yun

## Follow-Up Prioritization Heuristics

### Prioritize intimacy when:

- relation style is `tension-led`
- the chart has obvious branch conflict in relationship-relevant places
- core tensions include closeness vs pulling away

### Prioritize career when:

- output / officer / resource signals dominate
- tensions include expression vs result
- current Da Yun clearly pushes role or output change

### Prioritize wealth when:

- wealth star is materially present
- tensions include market feedback / exchange / conversion
- the user is already asking about money

### Prioritize health-energy when:

- tension score is high
- weak elements are clear
- the person asks about pressure, tiredness, or body effects

### Prioritize blockage when:

- the same pattern keeps repeating
- overused strengths are obvious
- the user asks `为什么我总这样`

### Prioritize timing when:

- current Da Yun is clearly different from the last one
- user asks `这几年为什么变化这么大`
- current decisions depend on timing

## Conversation Memory Rule

When the user says `继续`, do not restart from scratch.

Carry forward:

- chart facts
- anchors already established
- exclusions already established
- earlier domain conclusions

Only add:

- the new domain
- the new evidence chain
- the new next-step options

## Guardrails

- If hour data is missing, do not pretend hour-level intimacy or timing details are fixed.
- Do not convert every turn into a personality essay.
- Do not repeat the same high-level language in every domain.
- Do not offer all domains at once if the user only asked to continue one.
- Always end with the next most natural follow-up branches.

## Best Fit With Tooling

Use:

1. `calc_bazi.cjs` for chart
2. `extract_signature.cjs` for chart signature
3. `generate_followup_flow.cjs` for session outline
4. `lint_distinctiveness.cjs` for final draft lint when needed

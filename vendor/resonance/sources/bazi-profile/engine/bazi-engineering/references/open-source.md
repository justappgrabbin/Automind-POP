# Open-Source Bazi Stack Notes

Use this file when the user asks which GitHub projects are worth using.

## Recommended by Layer

### 1. Core engine

`6tail/lunar-python`

- Strong choice for Python-based agents and local scripts
- Covers solar terms, eight characters, ten gods, Na Yin, Xun Kong, and Yun/Da Yun flows
- Good when the surrounding system is Python

`6tail/lunar-javascript`

- Strong choice for Node/Codex local tooling
- Mature, widely reused, and easy to script
- Good for fast prototypes and local CLIs

`6tail/tyme4ts`

- Newer 6tail stack, positioned as an upgrade path
- Good when you want a more modern TypeScript-oriented API
- Also used by some Bazi MCP projects

### 2. Agent / MCP layer

`cantian-ai/bazi-mcp`

- Already shaped as an MCP server
- Good reference for turning calendar output into structured agent-facing JSON
- Uses `tyme4ts` and `cantian-tymext`, so it is better as an interface reference than as the only source of truth

### 3. Product/UI reference

`axbug/8Char-Uni-App`

- Good full-product reference with multiple result screens
- Uses `lunar-javascript`
- Useful when building web/app/mobile UI around Bazi

### 4. Interpretation-heavy reference

`china-testing/bazi`

- Strong as a reference for presentation style, relation display, and interpretation ideas
- Depends on `lunar_python`
- More opinionated on interpretation, so do not treat every judgment as universally accepted rule

## Selection Advice

If you are building:

- a Codex skill: start from `lunar-javascript` or `lunar-python`
- an MCP server: study `cantian-ai/bazi-mcp`
- a consumer-facing product: study `axbug/8Char-Uni-App`
- a research/analysis CLI: study `china-testing/bazi`

## Accuracy Checklist

Before adopting any repo, verify:

- exact solar-term handling instead of approximate fixed dates
- explicit `立春` year boundary
- explicit late-zi-hour rule
- structured output for hidden stems and ten gods
- Da Yun start-age/start-date logic

## Practical Recommendation

Default recommendation for Codex local work:

1. `lunar-javascript` for the first working calculator
2. `cantian-ai/bazi-mcp` as the MCP interface reference
3. `axbug/8Char-Uni-App` only when product UI is needed
4. `china-testing/bazi` only as an interpretation/reference supplement

# Recommended Open-Source Stack For This Skill

This skill is best built by combining multiple open-source layers instead of forcing one repo to do everything.

## Best Combination

### 1. Deterministic calculation layer

Use:

- `6tail/lunar-javascript`

Why:

- good local Node fit for Codex
- reliable solar-term and EightChar support
- easy to script

### 2. Extra structured metaphysics layer

Use:

- `cantian-tymext`

Why:

- adds `神煞`
- adds `刑冲合会`
- useful for structured JSON beyond the raw chart

### 3. Interpretation reference layer

Use as references, not as the only engine:

- local `bazi-mingli` reference files
- `china-testing/bazi` as style/reference

### 4. MCP/interface reference layer

Use:

- `cantian-ai/bazi-mcp`

Why:

- shows how to expose Bazi data to agents
- useful if later you want a standalone MCP server

## Why Not A UI Repo

UI repos are useful only if you want screens.

For a Codex-native skill, what matters is:

- deterministic chart JSON
- reusable scripts
- strong analysis workflow
- low-friction local execution

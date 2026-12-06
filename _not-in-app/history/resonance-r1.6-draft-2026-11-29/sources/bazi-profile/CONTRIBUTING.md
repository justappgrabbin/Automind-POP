# Contributing

Thanks for contributing to `bazi-profile`.

## Scope

Good contributions include:

- chart engine accuracy improvements
- better structural signature extraction
- better follow-up conversation design
- stronger anti-generic lint rules
- clearer documentation
- new regression tests for confusing chart pairs

## Setup

### Root tests

```bash
npm test
```

### Engine setup

```bash
cd engine/bazi-engineering
npm install
```

## Development Rules

- Keep deterministic charting separate from interpretive prose.
- Prefer structured evidence over generic narrative.
- Do not add “Barnum” language unless it is immediately grounded in chart evidence.
- When changing interpretation behavior, update tests if the change is intended.
- Do not pretend uncertain hour data is fixed.

## Pull Request Checklist

- [ ] Tests pass
- [ ] New behavior is documented
- [ ] High-level claims still use confidence tiers
- [ ] Distinctiveness is preserved across charts
- [ ] No copyrighted long-form source text was copied into the repo

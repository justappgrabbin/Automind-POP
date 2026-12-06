# Bazi Profile Precision Roadmap

This file is for product development, not end-user interpretation.

## Current Core Problem

The system is currently:

- strong at deterministic chart calculation
- weak at distinctive interpretation

The main failure is not missing metaphysical vocabulary.
The main failure is that interpretation is still mostly prompt-driven prose generation.

## Implemented Local Components

These are already live in this product folder:

- `scripts/extract_signature.cjs`
  Extracts machine-readable chart signature, including unique anchors, exclusion layer, tensions, confidence labels, and precision markers.
- `scripts/compare_signatures.cjs`
  Produces pairwise differentiation so two charts do not collapse into the same language.
- `scripts/lint_distinctiveness.cjs`
  Blocks generic wording, missing exclusion, missing confidence labels, weak structural coverage, and over-overlap with a previous report.
- `tests/test_bazi_profile.cjs`
  Covers signature extraction, pairwise comparison, generic-report rejection, specific-report acceptance, and prior-report overlap rejection.

That creates four problems:

1. generic summaries survive too easily
2. two different charts can receive similar language
3. confidence is not enforced by evidence
4. there is no automated quality gate against Barnum-style blur

## What A Better System Looks Like

The product should become a pipeline:

1. `Chart JSON`
2. `Feature extraction`
3. `Tension graph`
4. `Domain hypotheses`
5. `Evidence-backed narrative`
6. `Distinctiveness lint`
7. `Reality-check questions`

## Gap Analysis

### Gap 1: No Structured Signature Layer

Right now the system reads the chart and jumps too quickly into narrative.

Needed:

- a machine-readable chart signature
- repeated pillars / repeated branches
- dominant visible Ten Gods
- strongest branch relations
- element concentration and absence
- support vs pressure map
- top contradictions

Without this layer, the model falls back to high-frequency human-sounding language.

### Gap 2: No Exclusion Layer

The system says what the chart is, but does not strongly say what it is not.

Needed:

- nearest-neighbor exclusion
- "not cold-control type"
- "not brute-force expansion type"
- "not pure fantasy-without-landing type"

This is necessary for distinctiveness.

### Gap 3: No Confidence Engine

The system can mention confidence, but it does not compute it from evidence.

Needed:

- `high confidence`: repeated or strongly overdetermined signals
- `medium confidence`: plausible but environment-sensitive
- `needs verification`: multiple possible life expressions

This should be generated from structured rules, not ad hoc style.

### Gap 4: No Pairwise Differentiation

The system does not actively compare current chart against:

- earlier charts in the thread
- a small internal set of archetype charts

Needed:

- pairwise difference output
- nearest-confusable archetype
- why this chart is different

### Gap 5: No Interpretation Test Harness

There is no test saying:

- would this paragraph still fit a different chart?
- did the report mention 3+ unique anchors?
- did it overuse banned generic lines?

Without tests, prompt quality drifts.

## Product Architecture Proposal

### A. Keep The Current Deterministic Engine

Keep:

- `engine/bazi-engineering/scripts/calc_bazi.cjs`

This part is already the strongest layer.

### B. Add A Signature Extractor Script

Create:

- `scripts/extract_signature.cjs`

Output:

- unique anchors
- dominant visible gods
- repeated structures
- strongest branch relations
- major absences
- support/pressure matrix
- candidate tensions

This should be concise JSON, not prose.

### C. Add Domain Hypothesis Builders

Create structured hypothesis builders for:

- capability
- career
- intimacy
- wealth
- health-energy
- blockage
- spirituality

Each hypothesis should include:

- evidence
- mechanism
- scene pattern
- confidence

### D. Add A Distinctiveness Linter

Create:

- `scripts/lint_report_distinctiveness.py` or `scripts/lint_report_distinctiveness.cjs`

Checks:

- banned generic phrases
- missing exclusion lines
- missing confidence labels
- fewer than 3 chart-specific anchors
- too much overlap with prior report text

### E. Build A Small Evaluation Set

Need a `tests/fixtures/` dataset with:

- 10-20 real charts
- expected signature anchors
- paired charts that are easy to confuse
- known differences

Test types:

- pairwise differentiation test
- swap test
- generic phrase count test
- evidence coverage test

## Interpretation Standard

The report should not begin with personality.

It should begin with:

1. unique anchors
2. what this chart is not
3. top tensions
4. only then domain interpretation

This is the minimum viable anti-generic structure.

## Development Milestones

### Milestone 1

Goal:

- stop the worst generic output

Build:

- signature extractor
- exclusion generator
- confidence rule table

### Milestone 2

Goal:

- make reports distinguishable across people

Build:

- pairwise chart comparer
- distinctiveness linter
- banned phrase lint

### Milestone 3

Goal:

- improve real-world accuracy

Build:

- labeled case set
- user feedback loop
- correction memory by chart pattern

## Hard Truth

This product does not mainly need:

- more poetic language
- more metaphysical jargon
- more life domains

It mainly needs:

- structured intermediate representations
- automated anti-generic checks
- comparison-based reasoning
- feedback-calibrated interpretation

That is how it becomes a system instead of a long prompt.

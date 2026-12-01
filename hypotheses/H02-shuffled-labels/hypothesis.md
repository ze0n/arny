---
id: H02
title: "Negative control: shuffled labels must score zero"
status: tested          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  data.shuffle_labels: true
requires:
  - data.shuffle_labels
falsified_if: >
  |rho| > 0.1 on any axis -- then a feature is leaking the label and every other result is void
---
# H02 — Negative control: shuffled labels must score zero

**Claim.** With brightness values randomly permuted across pairs, the pipeline must predict nothing.

**Why it might be false.** If it scores above zero, something in the feature or split code carries the answer.

**What we measure.** Spearman on all four axes with labels permuted. Expect |rho| <= 0.05.

**Falsified if:** |rho| > 0.1 on any axis -- then a feature is leaking the label and every other result is void

## Status

`tested` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline

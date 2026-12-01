---
id: H19
title: "Pairwise interaction terms capture epistasis"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~2h build + ~1h GPU"
patch:
  model.name: "epistasis"
requires:
  - model.name
falsified_if: >
  interaction terms add nothing over additive features, confirming H04's additive picture
---
# H19 — Pairwise interaction terms capture epistasis

**Claim.** Explicit pairwise position couplings model the non-additivity that the organisers' combinatorial framing implies.

**Why it might be false.** Pairwise terms scale quadratically and need far more data than a short SELEX library provides.

**What we measure.** rho vs H01 and vs H04, with the learned coupling matrix as an interpretability artifact.

**Falsified if:** interaction terms add nothing over additive features, confirming H04's additive picture

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline

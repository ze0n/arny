---
id: H18
title: "A heterogeneous ensemble is the cheapest real gain"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "free once members exist"
patch:
  model.name: "ensemble"
requires:
  - model.name
falsified_if: >
  the ensemble does not beat its best member on any axis
---
# H18 — A heterogeneous ensemble is the cheapest real gain

**Claim.** Z-scoring and averaging structurally different models (GBDT + CNN + embedding model) beats any single one.

**Why it might be false.** If the members are highly correlated, averaging buys nothing but costs a slide.

**What we measure.** rho per axis vs the best individual member, paired bootstrap.

**Falsified if:** the ensemble does not beat its best member on any axis

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline

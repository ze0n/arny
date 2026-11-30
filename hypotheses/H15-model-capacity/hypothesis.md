---
id: H15
title: "The baseline is under-fitting"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "~minutes"
patch:
  model.depth: 8
  model.iterations: 2000
requires:
  - model.depth
  - model.iterations
falsified_if: >
  deeper and longer training gives no gain, or improves random while degrading unseen_both
---
# H15 — The baseline is under-fitting

**Claim.** 600 iterations at depth 6 leaves signal on the table; a larger model finds more.

**Why it might be false.** More capacity on a small library memorises clusters and widens the leakage gap rather than closing it.

**What we measure.** rho per axis at depth 8 / 2000 iterations vs the default.

**Falsified if:** deeper and longer training gives no gain, or improves random while degrading unseen_both

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline

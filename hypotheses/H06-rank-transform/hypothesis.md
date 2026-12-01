---
id: H06
title: "Rank-transforming brightness beats raw values"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  data.y_transform: "rank"
requires:
  - data.y_transform
falsified_if: >
  no gain on any axis, and RMSE degrades
---
# H06 — Rank-transforming brightness beats raw values

**Claim.** Because brightness saturates at both ends, modelling the rank rather than the value fits better.

**Why it might be false.** Ranking throws away the magnitude information that the circuit model in H12 exploits.

**What we measure.** Spearman with y rank-transformed before fitting. Spearman is rank-based, so gains here mean the loss was fighting the saturation.

**Falsified if:** no gain on any axis, and RMSE degrades

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline

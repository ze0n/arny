---
id: H06
title: "Rank-transforming rscore beats raw values"
status: validated          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  data.y_transform: rank
requires:
  - data.y_transform
falsified_if: >
  rank and raw targets score within the seed noise on every axis, i.e. the heavy negative tail does not actually distort the L2 fit
---
# H06 — Rank-transforming rscore beats raw values

**Claim.** `rscore` is an unbounded log-likelihood ratio with a median of −0.86 and a minimum of −249. Under L2, the 13.5% of rows below −20 dominate the gradient. Fitting ranks — or any robust monotone transform — beats fitting raw values on rank metrics, and by a wide margin.

**Why it might be false.** If the extreme negative rows are themselves informative and structured (H27 argues they are), ranking them away may lose a real signal that a two-part model would have captured properly.

**What we measure.** Raw, rank, and signed-log targets on identical folds, scored by Spearman. Report RMSE too, and expect it to get worse — that is the trade, not a bug.

**Falsified if:** rank and raw targets score within the seed noise on every axis, i.e. the heavy negative tail does not actually distort the L2 fit

## Revised on the reveal

> Rewritten **2026-12-01**, when the problem statement and dataset landed. Upgraded from `proposed` to `validated`, and from a hunch to near-certainty. Prep assumed a **bounded** brightness readout saturating at both ends; the real label is unbounded below and spans −249 to +42.7 around a median of −0.86. One row at −249 carries the L2 weight of roughly 80,000 median rows. This should be run against H01 in the first hour, and it composes with H28 as `rank_per_protein`.

## Status

`validated` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline

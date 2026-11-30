---
id: H13
title: "Deleting censored rows beats modelling them"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  data.drop_censored: true
requires:
  - data.drop_censored
falsified_if: >
  dropping rows loses to keeping them, which would vindicate H12's premise
---
# H13 — Deleting censored rows beats modelling them

**Claim.** Saturated measurements are uninformative noise and the model does better without them.

**Why it might be false.** Censored rows are exactly the tightest and weakest binders -- the extremes you most want to predict.

**What we measure.** rho with censored rows removed from training AND test, vs H01 on the same seeds.

**Falsified if:** dropping rows loses to keeping them, which would vindicate H12's premise

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline

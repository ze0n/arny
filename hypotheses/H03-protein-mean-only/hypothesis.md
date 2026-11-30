---
id: H03
title: "Per-protein mean is most of the signal"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  model.name: "mean"
requires:
  - model.name
falsified_if: >
  rho < 0.3 on the random split -- then protein identity alone explains little and the aptamer side carries the signal
---
# H03 — Per-protein mean is most of the signal

**Claim.** Predicting each protein's average brightness, ignoring the aptamer entirely, already gets most of the achievable correlation.

**Why it might be false.** If aptamer identity drives binding, this should be near-useless.

**What we measure.** Spearman of a model that sees ONLY which protein a row belongs to. Compare against H01.

**Falsified if:** rho < 0.3 on the random split -- then protein identity alone explains little and the aptamer side carries the signal

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline

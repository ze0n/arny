---
id: H01
title: "Baseline: k-mers + physchem into CatBoost"
status: validated          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch: {}            # the baseline IS the unpatched config
requires:
  []
falsified_if: >
  nothing -- this is the reference every other hypothesis is paired against
---
# H01 — Baseline: k-mers + physchem into CatBoost

**Claim.** A gradient-boosted tree on k-mer counts and physico-chemical descriptors is a serious baseline, not a strawman.

**Why it might be false.** On a genuinely non-additive binding landscape it should fail badly, and anything deep should crush it.

**What we measure.** Spearman rho on all four split axes, 5 seeds. Every other hypothesis is compared to THIS, on the same folds, by paired bootstrap.

**Falsified if:** nothing -- this is the reference every other hypothesis is paired against

## Revised on the reveal

> **2026-12-01.** Status reset from `tested` to `validated`: the recorded run was on `data/raw/synthetic_pairs.csv`, which was generated to be k-mer-additive. Must be re-measured on the real `interactions.csv` before any number from it is shown to anyone. H01 is also no longer the only baseline — **H26** (length + suffix + mfe) is the floor that matters, and every gain should be quoted against both.

## Status

`tested` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
